#!/usr/bin/env python3
"""Run the separately frozen, measurement-provisional GSE291420 repeat.

Only supplied values are analyzed; their exact normalization is unresolved.
The public protocol, plan and sample map must be frozen before acquisition.
--verify performs no network request and writes no outputs or source records.
"""

import sys

sys.dont_write_bytecode = True

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import platform
import re
import subprocess
from urllib.request import urlopen

import numpy as np
import scipy
from scipy.stats import spearmanr

import bulk_analysis
from bulk_analysis import (
    AnalysisError, build_design, compare_results, file_digest, fit_hc3,
    json_text, table_csv, verify_artifacts,
)


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_DIR = ROOT / "research/analyses/OH-0002/replication"
GENE_PATTERN = re.compile(r"(ENSMUSG[0-9]{11})(?:\.[0-9]+)?")
SOURCE_PATTERN = re.compile(r"GMC_BL6J_\s*(\d+)[mM]_ET(\d+)_(c\d+)_liver")
COLUMN_PATTERN = re.compile(r"Lv_(\d+)M_(c\d+)(b?)")
SOURCE_URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE291nnn/GSE291420/suppl/GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz"
GENES = ("Cd38", "Adgre1", "Csf1r")
VERIFY_ATOL, VERIFY_RTOL = 1e-10, 1e-9
MEASUREMENT = "publisher_supplied_values_measurement_provisional"


def check_freeze(commit, protocol_path, plan_path, samples_path, root=ROOT):
    """Check all three documents, not just model configuration, before access.

    Public visibility is attested by the caller; local Git can check contents.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", commit or ""):
        raise AnalysisError("freeze_commit", "A full 40-character public freeze commit is required")
    for path in (protocol_path, plan_path, samples_path):
        path = Path(path)
        try:
            relative = path.resolve().relative_to(Path(root).resolve()).as_posix()
            frozen = subprocess.check_output(
                ["git", "show", f"{commit}:{relative}"], cwd=root, stderr=subprocess.PIPE
            )
        except (ValueError, subprocess.CalledProcessError) as error:
            raise AnalysisError("freeze_commit", f"Cannot recover frozen document {path}") from error
        if frozen != path.read_bytes():
            raise AnalysisError("freeze_changed", f"{relative} differs from the public freeze")


def validate_protocol(protocol):
    required = {
        "hypothesis": "OH-0002", "protocol_version": "1.0", "dataset": "GSE291420",
        "measurement": MEASUREMENT, "normalization_verified": False,
        "independent_raw_count_replication_gate": "unresolved",
        "normalization_policy": "none_use_supplied_values_without_renormalizing",
        "primary_models": ["age_only", "age_plus_both_markers"],
        "integer_counts_required": False, "pseudocount": 1, "log_base": 2,
        "expected_sensitivity_fits": 94, "spearman_is_classification_gate": False,
        "partial_correlation_planned": False,
    }
    for key, value in required.items():
        if key not in protocol or protocol[key] != value:
            raise AnalysisError("protocol", f"Unsupported or missing frozen setting: {key}")
    if protocol["matrix_url"] != SOURCE_URL:
        raise AnalysisError("matrix_url", "Unexpected matrix source URL")
    if set(protocol["genes"]) != set(GENES) or len(set(protocol["genes"].values())) != 3:
        raise AnalysisError("protocol_genes", "The protocol must identify exactly three distinct fixed genes")


def read_samples(path, protocol):
    if file_digest(path)["sha256"] != protocol["sample_map_sha256"]:
        raise AnalysisError("sample_map_hash", "Sample map does not match the frozen SHA-256")
    with Path(path).open(encoding="utf-8", newline="") as handle:
        records = list(csv.DictReader(handle))
    if len(records) != protocol["cohort"]["expected_samples"]:
        raise AnalysisError("sample_count", "Sample map has an unexpected number of animals")
    unique_fields = ("matrix_column", "geo_accession", "source_title", "biosample", "sra_experiment", "library_name")
    for key in unique_fields:
        values = [r.get(key, "") for r in records]
        if any(not value for value in values) or len(set(values)) != len(values):
            raise AnalysisError("sample_identity", f"Missing or duplicate {key}")
    aliases = set(protocol["explicit_b_alias_columns"])
    seen_aliases = set()
    for record in records:
        source = SOURCE_PATTERN.fullmatch(record["source_title"])
        column = COLUMN_PATTERN.fullmatch(record["matrix_column"])
        if source is None or column is None:
            raise AnalysisError("sample_schema", "Sample name does not follow the prospectively inspected schema")
        try:
            age = int(record["age_months"])
        except (ValueError, KeyError) as error:
            raise AnalysisError("sample_age", "Invalid sample age") from error
        if str(age) != record["age_months"]:
            raise AnalysisError("sample_age", "Age is not a canonical integer month")
        source_age, et_code, source_code = source.groups()
        column_age, column_code, suffix = column.groups()
        if not (age == int(source_age) == int(column_age)) or source_code != column_code:
            raise AnalysisError("sample_identity", "Source/matrix age or source code conflicts")
        if record.get("uninterpreted_et_code") != et_code or record.get("uninterpreted_c_code") != source_code:
            raise AnalysisError("sample_identity", "Uninterpreted source codes differ from the source title")
        is_alias = record["matrix_column"] in aliases
        if bool(suffix) != is_alias or record.get("explicit_b_alias") != str(is_alias).lower():
            raise AnalysisError("sample_alias", "A b suffix is missing or was not explicitly frozen")
        if is_alias:
            seen_aliases.add(record["matrix_column"])
        if record.get("sex") != protocol["cohort"]["sex"] or record.get("genotype") != protocol["cohort"]["genotype"]:
            raise AnalysisError("sample_cohort", "Sex/genotype differs from the frozen cohort")
        for key, pattern in (("geo_accession", r"GSM\d+"), ("biosample", r"SAMN\d+"), ("sra_experiment", r"SRX\d+")):
            if re.fullmatch(pattern, record[key]) is None:
                raise AnalysisError("sample_identifier", f"Invalid {key}")
        record["age_months"] = age
    if seen_aliases != aliases:
        raise AnalysisError("sample_alias", "The complete fixed alias set is not present")
    if dict(Counter(str(r["age_months"]) for r in records)) != protocol["cohort"]["expected_age_counts"]:
        raise AnalysisError("age_counts", "Age-group counts differ from the frozen cohort")
    return records


def acquire_matrix(url, path, source_path, expected_bytes, download=False, verify=False):
    """Check/record source identity before parsing values; never write in verify."""
    path, source_path = Path(path), Path(source_path)
    if url != SOURCE_URL:
        raise AnalysisError("matrix_url", "Unexpected matrix source URL")
    prior = json.loads(source_path.read_text()) if source_path.exists() else None
    if verify and prior is None:
        raise AnalysisError("source_manifest", "Verification requires a recorded matrix-source manifest")
    if not path.exists():
        if verify or not download:
            raise AnalysisError("missing_matrix", "Missing cached matrix; acquisition requires the public freeze and --download")
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".part")
        try:
            with urlopen(url, timeout=30) as response, temporary.open("wb") as output:
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    output.write(chunk)
            if temporary.stat().st_size != expected_bytes:
                raise AnalysisError("matrix_size", "Downloaded matrix differs from the frozen HEAD size")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    identity = {"filename": path.name, "url": url, **file_digest(path), "measurement_provisional": True}
    if identity["bytes"] != expected_bytes:
        raise AnalysisError("matrix_size", "Cached matrix differs from the frozen HEAD size")
    if prior is not None and prior != identity:
        raise AnalysisError("matrix_changed", "Matrix bytes, URL or checksum differ from the recorded source")
    if prior is None:
        source_path.parent.mkdir(parents=True, exist_ok=True)
        source_path.write_text(json_text(identity))
    return identity


def read_matrix(path, records, protocol):
    """Validate every supplied value, retaining only the three specified genes."""
    n = len(records)
    expected_header = [r["matrix_column"] for r in records]
    wanted_ensembl = {identifier: symbol for symbol, identifier in protocol["genes"].items()}
    seen, canonical_ids, found, target_schemes, target_ids = set(), set(), {}, {}, {}
    sample_has_positive = np.zeros(n, dtype=bool)
    row_count = 0
    try:
        with gzip.open(path, "rb") as compressed:
            header_bytes = compressed.readline()
            if hashlib.sha256(header_bytes).hexdigest() != protocol["matrix_header_sha256"]:
                raise AnalysisError("matrix_header_hash", "Matrix header differs from its pre-outcome snapshot")
            header = next(csv.reader([header_bytes.decode("utf-8")], delimiter="\t", strict=True))
            if len(header) != protocol["schema"]["header_fields"] or header != expected_header:
                raise AnalysisError("matrix_header", "Header order or sample identity differs from the frozen map")
            reader = csv.reader(io.TextIOWrapper(compressed, encoding="utf-8", newline=""), delimiter="\t", strict=True)
            for line_number, row in enumerate(reader, 2):
                if len(row) != protocol["schema"]["data_row_fields"] or len(row) != n + 1:
                    raise AnalysisError("matrix_width", f"Unexpected field count at line {line_number}")
                identifier = row[0]
                if not identifier or identifier != identifier.strip() or identifier in seen:
                    raise AnalysisError("gene_identifier", f"Missing, padded or duplicate gene identifier at line {line_number}")
                seen.add(identifier)
                match = GENE_PATTERN.fullmatch(identifier)
                if match:
                    canonical = match.group(1)
                    if canonical in canonical_ids:
                        raise AnalysisError("duplicate_gene", f"Duplicate canonical Ensembl identifier at line {line_number}")
                    canonical_ids.add(canonical)
                    symbol, scheme = wanted_ensembl.get(canonical), "ensembl_optional_version"
                else:
                    if identifier.startswith("ENS") or re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", identifier):
                        raise AnalysisError("gene_scheme", f"Unsupported gene identifier scheme at line {line_number}")
                    symbol, scheme = (identifier if identifier in GENES else None), "exact_official_gene_symbol"
                try:
                    values = np.asarray([float(value) for value in row[1:]], dtype=float)
                except ValueError as error:
                    raise AnalysisError("matrix_value", f"Nonnumeric supplied value at line {line_number}") from error
                if np.any(~np.isfinite(values)) or np.any(values < 0):
                    raise AnalysisError("matrix_value", f"Negative or nonfinite supplied value at line {line_number}")
                sample_has_positive |= values > 0
                row_count += 1
                if symbol is not None:
                    if symbol in found:
                        raise AnalysisError("ambiguous_target", f"Multiple source rows match {symbol}")
                    found[symbol], target_schemes[symbol], target_ids[symbol] = values, scheme, identifier
    except (csv.Error, UnicodeError, gzip.BadGzipFile, EOFError) as error:
        raise AnalysisError("matrix_schema", f"Cannot parse the declared gzip/tabular schema: {error}") from error
    if not np.all(sample_has_positive):
        names = [expected_header[i] for i in np.flatnonzero(~sample_has_positive)]
        raise AnalysisError("zero_sample", "All-zero supplied sample columns: " + ", ".join(names))
    if set(found) != set(GENES):
        raise AnalysisError("missing_target", "Missing fixed genes: " + ", ".join(sorted(set(GENES) - set(found))))
    if len(set(target_schemes.values())) != 1:
        raise AnalysisError("mixed_target_scheme", "The three fixed genes use inconsistent identifier schemes")
    return found, {
        "source_gene_rows": row_count, "sample_columns": n, "target_identifiers": target_ids,
        "target_identifier_scheme": next(iter(target_schemes.values())),
        "all_values_nonnegative_and_finite": True, "all_samples_have_positive_values": True,
        "measurement_provisional": True, "renormalization_performed": False,
    }


def transform_genes(values, protocol):
    transformed, checks = {}, {}
    for gene in GENES:
        supplied = np.asarray(values[gene], dtype=float)
        if supplied.ndim != 1 or np.any(~np.isfinite(supplied)) or np.any(supplied < 0):
            raise AnalysisError("supplied_values", f"Invalid supplied values for {gene}")
        threshold = math.ceil(len(supplied) * protocol["minimum_gene_positive_sample_fraction"])
        positive = int(np.count_nonzero(supplied > 0))
        if len(supplied) == 0 or positive < threshold:
            raise AnalysisError("gene_availability", f"{gene} positive in {positive}/{len(supplied)} samples; require {threshold}")
        log_values = np.log1p(supplied) / np.log(2.0)
        if not np.all(np.isfinite(log_values)) or np.ptp(log_values) == 0:
            raise AnalysisError("gene_variation", f"{gene} is constant or nonfinite after log2(1+x)")
        transformed[gene] = log_values
        checks[gene] = {"positive_samples": positive, "minimum_positive_samples": threshold}
    return transformed, checks


def make_specs(records, protocol):
    full = tuple(range(len(records)))
    specs = []

    def pair(family, subset=full, suffix=""):
        for adjusted in (False, True):
            specs.append({"fit_id": f"{family}{suffix}:" + ("marker_adjusted" if adjusted else "age"),
                          "family": family, "subset": subset,
                          "markers": ("Adgre1", "Csf1r") if adjusted else ()})

    pair("primary")
    for marker in ("Adgre1", "Csf1r"):
        specs.append({"fit_id": f"R1_single_markers:{marker}", "family": "R1_single_markers",
                      "subset": full, "markers": (marker,)})
    pair("R2_age_3_to_20", tuple(i for i, r in enumerate(records) if r["age_months"] <= protocol["endpoint_sensitivity_max_months"]))
    for omitted, record in enumerate(records):
        pair("R3_leave_one_animal_out", tuple(i for i in full if i != omitted), f":omit={record['matrix_column']}")
    return specs


def classify(primary, sensitivities, expected):
    if len(primary) != 2 or any(fit["status"] != "estimable" for fit in primary):
        return "analysis_infeasible", "At least one primary identity, availability or model gate failed"
    contradicted = [f["fit_id"] for f in primary if f["age_coefficient"]["interval_upper"] <= 0]
    if contradicted:
        return "contradiction", "Nonpositive primary upper age bound on supplied values: " + ", ".join(contradicted)
    if (all(f["age_coefficient"]["interval_lower"] > 0 for f in primary)
            and len(sensitivities) == expected
            and all(f["status"] == "estimable" and f["age_coefficient"]["estimate"] > 0 for f in sensitivities)):
        return "provisional_directional_support", "Both lower age bounds and all required sensitivity age slopes are positive on supplied values"
    return "inconclusive", "The prespecified uncertainty and complete sensitivity rule was not met"


def run_analysis(values, records, protocol):
    n = len(records)
    if any(np.asarray(values[gene]).shape != (n,) for gene in GENES):
        raise AnalysisError("target_shape", "Target arrays do not match the fixed sample map")
    expected = protocol["expected_sensitivity_fits"]
    specs = make_specs(records, protocol)
    if len(specs) - 2 != expected:
        raise AnalysisError("sensitivity_count", "The specified family does not contain the frozen number of fits")
    endpoint_n = sum(r["age_months"] <= protocol["endpoint_sensitivity_max_months"] for r in records)
    if endpoint_n != protocol["expected_endpoint_subset_samples"]:
        raise AnalysisError("endpoint_count", "Endpoint subset differs from the frozen sample count")
    primary, sensitivity = [], []
    for spec in specs:
        if spec["family"] != "primary" and any(fit["status"] != "estimable" for fit in primary):
            break
        subset = list(spec["subset"])
        selected = [records[i] for i in subset]
        fit = {"fit_id": spec["fit_id"], "family": spec["family"], "sample_count": len(subset),
               "sample_columns": [r["matrix_column"] for r in selected], "markers": list(spec["markers"]),
               "measurement_provisional": True, "normalization": "none_supplied_values"}
        try:
            transformed, availability = transform_genes({gene: np.asarray(values[gene])[subset] for gene in GENES}, protocol)
            design, terms, ages = build_design(selected, transformed, protocol, markers=spec["markers"], plate=False)
            fit.update(fit_hc3(transformed["Cd38"], design, terms, ages, protocol))
            fit["gene_availability"] = availability
        except AnalysisError as error:
            fit.update(status="failed", failure_code=error.code, failure_reason=str(error))
        (primary if spec["family"] == "primary" else sensitivity).append(fit)
    classification, reason = classify(primary, sensitivity, expected)
    samples = []
    for i, record in enumerate(records):
        sample = dict(record, measurement_provisional=True)
        for gene in GENES:
            sample[f"{gene}_supplied_value"] = float(values[gene][i])
            sample[f"{gene}_log2p1_supplied"] = float(np.log1p(values[gene][i]) / np.log(2.0))
        samples.append(sample)
    ages = [r["age_months"] for r in records]
    if np.ptp(values["Cd38"]) == 0:
        spearman = {"status": "undefined", "reason": "Constant supplied Cd38 values", "classification_gate": False}
    else:
        rho = float(spearmanr(ages, values["Cd38"]).statistic)
        spearman = {"status": "descriptive", "rho": rho, "tie_method": "average_ranks", "classification_gate": False}
    return {
        "schema_version": 1, "hypothesis": "OH-0002", "analysis_id": protocol["analysis_id"],
        "protocol_version": protocol["protocol_version"], "dataset": "GSE291420",
        "measurement": MEASUREMENT, "measurement_provisional": True,
        "independent_raw_count_replication_gate": "unresolved", "renormalization_performed": False,
        "classification": classification, "classification_reason": reason, "sample_count": n,
        "primary_models": primary, "sensitivity_models": sensitivity,
        "expected_sensitivity_fits": expected, "completed_sensitivity_fits": len(sensitivity),
        "estimable_sensitivity_fits": sum(f["status"] == "estimable" for f in sensitivity),
        "spearman_age_Cd38": spearman, "sample_derived": samples,
    }


def artifacts(result):
    samples = result.get("sample_derived", [])
    sample_fields = list(samples[0]) if samples else ["matrix_column", "age_months", "measurement_provisional"]
    fields = ["fit_id", "family", "status", "measurement_provisional", "sample_count", "rank", "residual_df",
              "term", "estimate", "standard_error_hc3", "interval_lower", "interval_upper", "marginal_confidence",
              "scaled_condition_number", "maximum_leverage", "failure_code", "failure_reason"]
    rows = []
    for fit in result.get("primary_models", []) + result.get("sensitivity_models", []):
        common = {key: fit[key] for key in fields if key in fit}
        common.update({key: fit.get("diagnostics", {}).get(key) for key in ("scaled_condition_number", "maximum_leverage")})
        if fit["status"] == "estimable":
            rows.extend(common | coefficient for coefficient in fit["coefficients"])
        else:
            rows.append(common)
    return {"results.json": json_text(result), "sample-derived.csv": table_csv(samples, sample_fields),
            "model-results.csv": table_csv(rows, fields)}


def verify_execution(output_dir, generated, provenance):
    """Check recorded provenance and hashes as well as numerical reproduction."""
    output_dir = Path(output_dir)
    execution_path = output_dir / "execution.json"
    if not execution_path.exists():
        raise AnalysisError("verification", "Missing execution provenance")
    execution = json.loads(execution_path.read_text())
    compare_results(execution["provenance"], provenance, "execution.provenance", VERIFY_ATOL, VERIFY_RTOL)
    expected_names = set(generated) | {"matrix-source.json"}
    if set(execution["output_hashes"]) != expected_names:
        raise AnalysisError("verification", "Execution output inventory differs")
    for name in expected_names:
        if not (output_dir / name).exists() or file_digest(output_dir / name) != execution["output_hashes"][name]:
            raise AnalysisError("verification", f"Recorded artifact checksum differs: {name}")
    result = json.loads(generated["results.json"])
    if execution.get("classification") != result["classification"] or execution.get("measurement_provisional") is not True:
        raise AnalysisError("verification", "Execution classification or provisional measurement label differs")
    verify_artifacts(output_dir, generated)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=ANALYSIS_DIR / "protocol.json")
    parser.add_argument("--plan", type=Path, default=ANALYSIS_DIR / "plan.md")
    parser.add_argument("--samples", type=Path, default=ANALYSIS_DIR / "samples.csv")
    parser.add_argument("--cache", type=Path, default=ROOT / "data/raw/OH-0002-replication")
    parser.add_argument("--output-dir", type=Path, default=ANALYSIS_DIR)
    parser.add_argument("--freeze-commit", required=True)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--verify", action="store_true", help="Recompute with no network access or writes")
    args = parser.parse_args(argv)
    if args.verify and args.download:
        parser.error("--verify never downloads or writes; use an existing recorded matrix")
    check_freeze(args.freeze_commit, args.protocol, args.plan, args.samples)
    protocol = json.loads(args.protocol.read_text())
    validate_protocol(protocol)
    records = read_samples(args.samples, protocol)
    source_path = args.output_dir / "matrix-source.json"
    matrix_path = args.cache / protocol["matrix_url"].rsplit("/", 1)[1]
    source = acquire_matrix(protocol["matrix_url"], matrix_path, source_path,
                            protocol["expected_compressed_bytes"], args.download, args.verify)
    provenance = {
        "public_freeze_commit": args.freeze_commit,
        "public_freeze_url": f"https://github.com/streamentry/OpenHypothesis/commit/{args.freeze_commit}",
        "protocol_sha256": file_digest(args.protocol)["sha256"], "plan_sha256": file_digest(args.plan)["sha256"],
        "sample_map_sha256": file_digest(args.samples)["sha256"], "matrix": source,
        "engine_sha256": file_digest(Path(__file__))["sha256"],
        "shared_engine": {"filename": "tools/bulk_analysis.py", **file_digest(Path(bulk_analysis.__file__))},
        "numerical_versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "verification_tolerances": {"absolute": VERIFY_ATOL, "relative": VERIFY_RTOL},
        "measurement_provisional": True, "independent_raw_count_replication_gate": "unresolved",
    }
    try:
        values, schema = read_matrix(matrix_path, records, protocol)
        result = run_analysis(values, records, protocol)
        result["source_schema"] = schema
    except AnalysisError as error:
        result = {"schema_version": 1, "hypothesis": "OH-0002", "analysis_id": protocol["analysis_id"],
                  "protocol_version": protocol["protocol_version"], "dataset": "GSE291420",
                  "measurement": MEASUREMENT, "measurement_provisional": True,
                  "independent_raw_count_replication_gate": "unresolved", "renormalization_performed": False,
                  "classification": "analysis_infeasible", "classification_reason": str(error), "failure_code": error.code,
                  "sample_count": len(records), "primary_models": [], "sensitivity_models": [],
                  "expected_sensitivity_fits": protocol["expected_sensitivity_fits"], "completed_sensitivity_fits": 0,
                  "sample_derived": [dict(record, measurement_provisional=True) for record in records]}
    result["provenance"] = provenance
    generated = artifacts(result)
    if args.verify:
        verify_execution(args.output_dir, generated, provenance)
        print(f"OH-0002 provisional repeat verified: {result['classification']}")
    else:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for name, text in generated.items():
            (args.output_dir / name).write_text(text)
        names = list(generated) + ["matrix-source.json"]
        execution = {
            "executed_at_utc": datetime.now(timezone.utc).isoformat(),
            "command": ["python3", "tools/bulk_replication.py", *(sys.argv[1:] if argv is None else argv)],
            "platform": platform.platform(), "provenance": provenance,
            "output_hashes": {name: file_digest(args.output_dir / name) for name in names},
            "classification": result["classification"], "measurement_provisional": True,
            "independent_raw_count_replication_gate": "unresolved", "raw_matrix_redistributed": False,
        }
        (args.output_dir / "execution.json").write_text(json_text(execution))
        print(f"OH-0002 provisional repeat completed: {result['classification']}; {result['completed_sensitivity_fits']} sensitivity fits")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AnalysisError, OSError, ValueError, KeyError) as error:
        print(f"OH-0002 provisional repeat failed: {error}", file=sys.stderr)
        sys.exit(1)
