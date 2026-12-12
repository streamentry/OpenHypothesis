#!/usr/bin/env python3
"""Execute the frozen OH-0002 bulk RNA association protocol.

The real count download requires an explicit public-freeze commit argument.
Raw matrices stay in data/raw; outputs contain only the declared cohort and
models. Synthetic numerical tests do not download data. This is not DESeq2.
"""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import platform
import re
import subprocess
import sys
from urllib.request import urlopen

import numpy as np
import scipy
from scipy.stats import t as student_t

from bulk_metadata import SAMPLE_PATTERN, audit_rows, validate_manifest
from bulk_format import read_annotation
from tms_metadata import acquire_source


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_DIR = ROOT / "research/analyses/OH-0002"
GENE_PATTERN = re.compile(r"(ENSMUSG[0-9]{11})(?:\.[0-9]+)?")
ERCC_PATTERN = re.compile(r"ERCC-[0-9]{5}")
AGE_TERM = "age_per_12_months"
PRIMARY_NAMES = ("age_plus_plate", "age_plus_plate_plus_both_markers")
VERIFY_ATOL = 1e-10
VERIFY_RTOL = 1e-9


class AnalysisError(ValueError):
    """A declared scientific or source-integrity gate failed."""

    def __init__(self, code, message):
        self.code = code
        super().__init__(message)


def file_digest(path):
    digest = hashlib.sha256()
    size = 0
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    return {"bytes": size, "sha256": digest.hexdigest()}


def json_text(value):
    return json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"


def check_freeze(commit, protocol_path, plan_path):
    """Check local files against the supplied Git commit before acquisition.

    The caller must verify that this commit is publicly published. Local Git
    cannot itself attest to the visibility of a remote repository.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", commit or ""):
        raise AnalysisError("freeze_commit", "A full 40-character public freeze commit is required")
    for path in (protocol_path, plan_path):
        relative = path.resolve().relative_to(ROOT).as_posix()
        try:
            frozen = subprocess.check_output(["git", "show", f"{commit}:{relative}"], cwd=ROOT, stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as error:
            raise AnalysisError("freeze_commit", f"Cannot recover frozen {relative} from {commit}") from error
        if frozen != path.read_bytes():
            raise AnalysisError("freeze_changed", f"{relative} differs from the supplied freeze commit")


def acquire_counts(url, path, source_manifest, download=False, verify=False, expected_source=None):
    """Record source bytes/hash before parsing; reject changes on later runs."""
    path = Path(path)
    source_manifest = Path(source_manifest)
    prior = json.loads(source_manifest.read_text()) if source_manifest.exists() else None
    if verify and prior is None:
        raise AnalysisError("missing_source_manifest", "Verification requires a recorded count-source manifest")
    if not path.exists():
        if not download or verify:
            raise AnalysisError("missing_counts", f"Missing {path}; use --download after the public freeze")
        if not url.startswith("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE132nnn/GSE132040/suppl/"):
            raise AnalysisError("count_url", "Unexpected count source URL")
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".part")
        try:
            with urlopen(url, timeout=30) as response, temporary.open("wb") as output:
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    output.write(chunk)
            if temporary.stat().st_size == 0:
                raise AnalysisError("empty_download", "The count source download was empty")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    record = {"filename": path.name, "url": url, **file_digest(path)}
    if expected_source is not None and record != expected_source:
        raise AnalysisError("count_source_changed", "Count source differs from the public amendment's pinned source")
    if prior is not None and record != prior:
        raise AnalysisError("count_source_changed", "Count source bytes, checksum or URL differ from the recorded source")
    if prior is None:
        source_manifest.parent.mkdir(parents=True, exist_ok=True)
        source_manifest.write_text(json_text(record))
    return record


def acquire_annotation(source, cache, download=False):
    filename = source["filename"]
    if Path(filename).name != filename:
        raise AnalysisError("annotation_filename", "Annotation filename must be a basename")
    expected_url = "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_mouse/release_M19/gencode.vM19.annotation.gtf.gz"
    if source["url"] != expected_url:
        raise AnalysisError("annotation_source", "Expected the official GENCODE M19 annotation URL")
    path = cache / filename
    if not path.exists():
        if not download:
            raise AnalysisError("missing_annotation", "Pinned GENCODE M19 annotation is absent; use --download")
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".part")
        try:
            with urlopen(source["url"], timeout=30) as response, temporary.open("wb") as output:
                received = 0
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    received += len(chunk)
                    if received > source["bytes"]:
                        raise AnalysisError("annotation_size", "Annotation exceeds its pinned byte count")
                    output.write(chunk)
            if file_digest(temporary) != {key: source[key] for key in ("bytes", "sha256")}:
                raise AnalysisError("annotation_hash", "Downloaded annotation does not match its pinned source")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    if file_digest(path) != {key: source[key] for key in ("bytes", "sha256")}:
        raise AnalysisError("annotation_hash", "Cached annotation does not match its pinned source")
    return path


def read_cohort(metadata_path, candidate_path, protocol):
    with gzip.open(metadata_path, "rt", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    audit_rows(rows)  # Detect source/SRA/BioSample reuse before selecting a cohort.
    cohort = protocol["cohort"]
    records = []
    for row in rows:
        source = row["source name"]
        if not source.startswith(cohort["tissue"] + "_"):
            continue
        age = int(row["characteristics: age"])
        if row["characteristics: sex"] != cohort["sex"] or age not in cohort["ages_months"]:
            continue
        match = SAMPLE_PATTERN.fullmatch(row["Sample name"])
        if match is None:
            raise AnalysisError("sample_identity", "Selected sample name has an unknown plate layout")
        records.append({
            "sample_name": row["Sample name"], "source_name": source,
            "age_months": age, "sex": row["characteristics: sex"],
            "sample_name_plate_label": match[2], "sra_run": row["raw file"],
            "biosample": row["BioSample"],
        })
    ages = {str(age): count for age, count in Counter(r["age_months"] for r in records).items()}
    if len(records) != cohort["expected_samples"] or ages != cohort["expected_age_counts"]:
        raise AnalysisError("cohort_size", f"Frozen cohort counts do not match metadata: n={len(records)}, ages={ages}")
    with candidate_path.open(encoding="utf-8", newline="") as handle:
        candidates = list(csv.DictReader(handle))
    by_name = {r["sample_name"]: r for r in candidates}
    if len(by_name) != len(candidates) or set(by_name) != {r["sample_name"] for r in records}:
        raise AnalysisError("candidate_identity", "Candidate CSV sample set does not equal the metadata-derived cohort")
    for record in records:
        if any(str(value) != by_name[record["sample_name"]].get(key) for key, value in record.items()):
            raise AnalysisError("candidate_identity", f"Conflicting candidate metadata for {record['sample_name']}")
    return records


def parse_count(text, line, sample):
    try:
        value = int(text) if text.isdigit() else Decimal(text)
    except (ValueError, TypeError, InvalidOperation) as error:
        raise AnalysisError("invalid_count", f"Nonnumeric count at row {line}, sample {sample}") from error
    if not math.isfinite(value) or value < 0 or value != int(value) or value > 2**53 - 1:
        raise AnalysisError("invalid_count", f"Count is not a finite, nonnegative, exactly representable integer at row {line}, sample {sample}")
    return float(value)


def read_count_matrix(path, records, protocol, annotation=None, metadata_sample_names=None):
    """Read only the exact selected columns; never guess or remap gene names."""
    names = [r["sample_name"] for r in records]
    required_genes = protocol["genes"]
    symbols = protocol.get("gene_identifier_format") == "GENCODE_M19_gene_name_exact"
    if symbols:
        if annotation is None or metadata_sample_names is None:
            raise AnalysisError("annotation_missing", "Symbol format requires pinned annotation and all metadata sample names")
        by_id, by_symbol = annotation
        for symbol, identifier in required_genes.items():
            if by_id.get(identifier) != {symbol} or by_symbol.get(symbol) != {identifier}:
                raise AnalysisError("target_mapping", f"Fixed identifier is not an exact one-to-one annotation mapping: {symbol}, {identifier}")
        if protocol.get("fixed_gene_symbol_mapping") != required_genes:
            raise AnalysisError("target_mapping", "Amendment must retain the original fixed gene identities")
    opener = gzip.open if str(path).endswith(".gz") else open
    gene_ids, gene_counts, excluded = [], [], []
    seen = set()
    with opener(path, "rt", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration as error:
            raise AnalysisError("empty_matrix", "Count matrix is empty") from error
        if len(header) < 2 or len(set(header[1:])) != len(header[1:]):
            raise AnalysisError("matrix_header", "Count matrix has insufficient or duplicate sample columns")
        sample_headers = header[1:]
        if symbols:
            suffix = protocol["sample_column_literal_suffix"]
            if suffix != ".gencode.vM19" or not all(name.endswith(suffix) for name in sample_headers):
                raise AnalysisError("sample_suffix", "Every source sample must have the exact .gencode.vM19 suffix")
            sample_headers = [name[:-len(suffix)] for name in sample_headers]
            expected_count = protocol["all_source_metadata_samples_must_join"]
            if (len(sample_headers) != expected_count or len(metadata_sample_names) != expected_count
                    or len(set(sample_headers)) != len(sample_headers)
                    or len(set(metadata_sample_names)) != len(metadata_sample_names)
                    or set(sample_headers) != set(metadata_sample_names)):
                raise AnalysisError("sample_bijection", "Suffix-decoded source columns do not biject to every metadata sample")
        missing = sorted(set(names) - set(sample_headers))
        if missing:
            raise AnalysisError("missing_samples", f"Eligible sample columns missing from matrix: {missing}")
        columns = [sample_headers.index(name) + 1 for name in names]
        total_rows = 0
        for line, row in enumerate(reader, start=2):
            if len(row) != len(header):
                raise AnalysisError("matrix_shape", f"Row {line} has {len(row)} fields; expected {len(header)}")
            identifier = row[0]
            gene_match = GENE_PATTERN.fullmatch(identifier)
            if symbols and identifier in by_symbol:
                row_type = "mouse_gene"
            elif not symbols and gene_match:
                identifier = gene_match[1]
                row_type = "mouse_gene"
            elif identifier.startswith("__"):
                row_type = "htseq_summary"
            elif ERCC_PATTERN.fullmatch(identifier):
                row_type = "ercc_spike_in"
            else:
                raise AnalysisError("unexpected_gene_identifier", f"Unexpected row identifier at row {line}: {identifier!r}")
            if identifier in seen:
                raise AnalysisError("duplicate_gene", f"Duplicate row identifier after version removal: {identifier}")
            seen.add(identifier)
            values = [parse_count(row[column], line, name) for column, name in zip(columns, names)]
            total_rows += 1
            if row_type != "mouse_gene":
                excluded.append({"identifier": identifier, "kind": row_type, "selected_sample_count_sum": int(sum(values))})
                continue
            gene_ids.append(identifier)
            gene_counts.append(values)
    if not gene_ids:
        raise AnalysisError("no_genes", "No mouse Ensembl genes were found")
    index = {identifier: i for i, identifier in enumerate(gene_ids)}
    lookup = {symbol: symbol if symbols else identifier for symbol, identifier in required_genes.items()}
    missing_genes = {symbol: identifier for symbol, identifier in lookup.items() if identifier not in index}
    if missing_genes:
        raise AnalysisError("missing_target_gene", f"Fixed genes absent from count matrix: {missing_genes}")
    counts = np.asarray(gene_counts, dtype=np.float64)
    totals = counts.sum(axis=0)
    if np.any(~np.isfinite(totals)) or np.any(totals <= 0):
        raise AnalysisError("zero_library", "At least one eligible sample has zero/nonfinite mouse gene-assigned counts")
    return counts, {symbol: index[identifier] for symbol, identifier in lookup.items()}, {
        "orientation": "mouse genes in rows; exact metadata sample names in columns",
        "column_identifier_field": header[0], "input_sample_columns": len(header) - 1,
        "input_rows": total_rows, "mouse_gene_rows": len(gene_ids),
        "selected_sample_columns": len(names), "gene_identifier_version_suffix_removed": not symbols,
        "gene_identifier_format": "GENCODE M19 gene_name, exact" if symbols else "Ensembl stable ID",
        "sample_column_literal_suffix_removed": protocol.get("sample_column_literal_suffix"),
        "all_source_metadata_samples_biject": True if symbols else None,
        "ambiguous_nontarget_symbol_rows_kept_once": sum(len(by_symbol[name]) > 1 for name in gene_ids) if symbols else None,
        "excluded_rows": excluded, "excluded_row_counts": dict(Counter(r["kind"] for r in excluded)),
        "count_validation_scope": "All rows in the 35 metadata-selected columns; excluded organs are not analysis inputs.",
    }


def median_ratio_size_factors(counts, minimum_reference_genes):
    counts = np.asarray(counts, dtype=float)
    if counts.ndim != 2 or not counts.shape[1] or np.any(~np.isfinite(counts)) or np.any(counts < 0):
        raise AnalysisError("normalization_input", "Normalization requires a finite nonnegative gene-by-sample matrix")
    keep = np.all(counts > 0, axis=1)
    reference_count = int(keep.sum())
    if reference_count < minimum_reference_genes:
        raise AnalysisError("reference_genes", f"Only {reference_count} all-positive reference genes; require {minimum_reference_genes}")
    log_counts = np.log(counts[keep])
    ratios = np.exp(log_counts - log_counts.mean(axis=1, keepdims=True))
    factors = np.median(ratios, axis=0)
    if np.any(~np.isfinite(factors)) or np.any(factors <= 0):
        raise AnalysisError("size_factors", "Median-ratio size factors are nonfinite or nonpositive")
    factors /= np.exp(np.mean(np.log(factors)))
    return factors, reference_count


def count_depth(counts, gene_indices, protocol):
    needed = math.ceil(counts.shape[1] * protocol["minimum_gene_count_sample_fraction"])
    report = {}
    for symbol, index in gene_indices.items():
        values = counts[index]
        passing = int(np.sum(values >= protocol["minimum_gene_count"]))
        report[symbol] = {
            "counts_in_sample_order": [int(v) for v in values],
            "minimum_count": protocol["minimum_gene_count"], "required_samples": needed,
            "passing_samples": passing, "passes": passing >= needed,
            "minimum": int(values.min()) if len(values) else None,
            "median": float(np.median(values)) if len(values) else None,
            "maximum": int(values.max()) if len(values) else None,
        }
    return report


def transformed_genes(counts, gene_indices, protocol, method):
    totals = counts.sum(axis=0)
    if np.any(~np.isfinite(totals)) or np.any(totals <= 0):
        raise AnalysisError("zero_library", "A retained sample has a zero/nonfinite gene-assigned count total")
    if method == "median_ratio":
        factors, references = median_ratio_size_factors(counts, protocol["minimum_reference_genes"])
        transformed = {symbol: np.log2(1 + counts[index] / factors) for symbol, index in gene_indices.items()}
        info = {"method": method, "all_positive_reference_genes": references,
                "size_factors_in_sample_order": factors.tolist()}
    elif method == "cpm":
        transformed = {symbol: np.log2(1 + 1e6 * counts[index] / totals) for symbol, index in gene_indices.items()}
        factors = None
        info = {"method": method, "all_positive_reference_genes": None, "size_factors_in_sample_order": None}
    else:
        raise AnalysisError("normalization_method", f"Unknown normalization method: {method}")
    return transformed, factors, info


def build_design(records, transformed, protocol, markers=(), plate=True, housing=False):
    ages = np.asarray([r["age_months"] for r in records], dtype=float)
    columns = [np.ones(len(records)), (ages - protocol["age_center_months"]) / protocol["age_scale_months"]]
    names = ["intercept", AGE_TERM]
    if plate:
        labels = sorted({r["sample_name_plate_label"] for r in records})
        for label in labels[1:]:
            columns.append(np.asarray([r["sample_name_plate_label"] == label for r in records], dtype=float))
            names.append(f"plate[{label}]")
    if housing:
        columns.append((ages > protocol["housing_indicator_age_greater_than_months"]).astype(float))
        names.append("age_over_18_months_housing_indicator")
    for marker in markers:
        columns.append(transformed[marker])
        names.append(f"log2_{marker}")
    return np.column_stack(columns), names, ages


def fit_hc3(y, design, terms, ages, protocol):
    y, design, ages = np.asarray(y, dtype=float), np.asarray(design, dtype=float), np.asarray(ages, dtype=float)
    if design.ndim != 2 or y.ndim != 1 or len(y) != len(design) or len(ages) != len(y):
        raise AnalysisError("model_shape", "Inconsistent response/design/age dimensions")
    if np.any(~np.isfinite(y)) or np.any(~np.isfinite(design)) or np.any(~np.isfinite(ages)):
        raise AnalysisError("nonfinite_model", "Model contains nonfinite inputs")
    n, p = design.shape
    if n < protocol["minimum_samples_per_fit"]:
        raise AnalysisError("minimum_samples", f"Fit has {n} animals; require {protocol['minimum_samples_per_fit']}")
    if len(np.unique(ages)) < protocol["minimum_distinct_ages_per_fit"]:
        raise AnalysisError("minimum_ages", "Fit has fewer than the required distinct ages")
    if len(terms) != p or AGE_TERM not in terms:
        raise AnalysisError("model_terms", "Design names do not identify the declared age coefficient")
    u, singular, vt = np.linalg.svd(design, full_matrices=False)
    tolerance = singular[0] * max(design.shape) * np.finfo(float).eps
    rank = int(np.sum(singular > tolerance))
    if rank != p:
        raise AnalysisError("rank", f"Design rank {rank} is less than {p} columns")
    residual_df = n - rank
    if residual_df < protocol["minimum_residual_df"]:
        raise AnalysisError("residual_df", f"Only {residual_df} residual degrees of freedom")
    scales = np.std(design, axis=0, ddof=0)
    scales[scales == 0] = 1  # The intercept is intentionally constant.
    scaled_condition = float(np.linalg.cond(design / scales))
    if not math.isfinite(scaled_condition) or scaled_condition > protocol["maximum_scaled_condition_number"]:
        raise AnalysisError("condition_number", f"Scaled design condition number is {scaled_condition}")
    beta = vt.T @ ((u.T @ y) / singular)
    fitted = design @ beta
    residual = y - fitted
    leverage = np.sum(u * u, axis=1)
    if np.any(leverage >= 1 - protocol["leverage_one_tolerance"]):
        raise AnalysisError("leverage", "At least one leverage is too close to one for HC3 inference")
    b = (vt.T / singular) @ u.T
    weighted = b * (residual / (1 - leverage))
    covariance = weighted @ weighted.T
    covariance = (covariance + covariance.T) / 2
    variances = np.diag(covariance)
    if np.any(~np.isfinite(variances)) or np.any(variances <= 0):
        raise AnalysisError("coefficient_se", "At least one coefficient variance is zero, negative or nonfinite")
    se = np.sqrt(variances)
    critical = float(student_t.ppf((1 + protocol["marginal_confidence"]) / 2, residual_df))
    if not np.isfinite(critical) or np.any(~np.isfinite(beta)):
        raise AnalysisError("inference", "Nonfinite coefficient or Student-t critical value")
    coefficients = [{
        "term": term, "estimate": float(estimate), "standard_error_hc3": float(error),
        "interval_lower": float(estimate - critical * error),
        "interval_upper": float(estimate + critical * error),
    } for term, estimate, error in zip(terms, beta, se)]
    age_coefficient = next(value for value in coefficients if value["term"] == AGE_TERM)
    return {
        "status": "estimable", "sample_count": n, "rank": rank, "residual_df": residual_df,
        "marginal_confidence": protocol["marginal_confidence"], "t_critical": critical,
        "coefficients": coefficients, "age_coefficient": age_coefficient,
        "hc3_covariance": covariance.tolist(),
        "diagnostics": {
            "scaled_condition_number": scaled_condition,
            "condition_scaling": "Divide nonconstant columns by population SD without centering; intercept unchanged",
            "maximum_leverage": float(leverage.max()), "minimum_leverage": float(leverage.min()),
            "residual_rmse": float(np.sqrt(np.mean(residual**2))),
        },
        "fitted_in_sample_order": fitted.tolist(), "residuals_in_sample_order": residual.tolist(),
        "leverage_in_sample_order": leverage.tolist(),
    }


def make_specs(records, totals, protocol):
    full = tuple(range(len(records)))
    specs = []

    def pair(family, subset=full, method="median_ratio", plate=True, housing=False, suffix=""):
        for adjusted in (False, True):
            name = "marker_adjusted" if adjusted else "age"
            specs.append({"fit_id": f"{family}{suffix}:{name}", "family": family, "subset": subset,
                          "method": method, "plate": plate, "housing": housing,
                          "markers": ("Adgre1", "Csf1r") if adjusted else ()})

    pair("primary")
    pair("S1_cpm", method="cpm")
    for marker in ("Adgre1", "Csf1r"):
        specs.append({"fit_id": f"S2_single_markers:{marker}", "family": "S2_single_markers", "subset": full,
                      "method": "median_ratio", "plate": True, "housing": False, "markers": (marker,)})
    pair("S3_no_plate", plate=False)
    pair("S4_housing_indicator", housing=True)
    pair("S5_high_assigned_depth", subset=tuple(i for i, total in enumerate(totals) if total >= protocol["high_depth_sensitivity_assigned_counts"]))
    pair("S6_age_3_to_18", subset=tuple(i for i, record in enumerate(records) if record["age_months"] <= protocol["early_age_sensitivity_max_months"]))
    for omitted, record in enumerate(records):
        pair("S7_leave_one_animal_out", subset=tuple(i for i in full if i != omitted), suffix=f":omit={record['sample_name']}")
    return specs


def classify(primary, sensitivities, expected_sensitivities):
    if len(primary) != 2 or any(fit.get("status") != "estimable" for fit in primary):
        return "analysis_infeasible", "At least one primary source, normalization, count-depth or fit gate failed"
    contradicted = [fit["fit_id"] for fit in primary if fit["age_coefficient"]["interval_upper"] <= 0]
    if contradicted:
        return "contradiction", "Nonpositive primary upper age bound: " + ", ".join(contradicted)
    positive_primary = all(fit["age_coefficient"]["interval_lower"] > 0 for fit in primary)
    all_sensitive = len(sensitivities) == expected_sensitivities and all(
        fit.get("status") == "estimable" and fit["age_coefficient"]["estimate"] > 0 for fit in sensitivities
    )
    if positive_primary and all_sensitive:
        return "conditional_support", "Both primary lower age bounds and every prespecified sensitivity age slope are positive"
    return "inconclusive", "The prespecified primary uncertainty and complete sensitivity rule for support was not met"


def run_analysis(counts, records, gene_indices, protocol):
    counts = np.asarray(counts, dtype=float)
    if counts.ndim != 2 or counts.shape[1] != len(records) or np.any(~np.isfinite(counts)) or np.any(counts < 0) or np.any(counts != np.floor(counts)):
        raise AnalysisError("invalid_matrix", "Analysis requires integer nonnegative counts matching the fixed sample list")
    totals = counts.sum(axis=0)
    if np.any(totals <= 0) or np.any(~np.isfinite(totals)):
        raise AnalysisError("zero_library", "An eligible source has zero or nonfinite assigned counts")
    specs = make_specs(records, totals, protocol)
    cache = {}
    fits = []
    for spec in specs:
        if spec["family"] != "primary" and any(fit["status"] != "estimable" for fit in fits[:2]):
            break  # A primary failure stops analysis; no replacement primary test.
        subset = spec["subset"]
        selected_records = [records[i] for i in subset]
        selected = counts[:, list(subset)]
        report = {key: value for key, value in spec.items() if key != "subset"}
        report["markers"] = list(report["markers"])
        report["sample_count"] = len(subset)
        report["included_samples"] = [record["sample_name"] for record in selected_records]
        report["count_depth"] = count_depth(selected, gene_indices, protocol)
        try:
            if len(subset) < protocol["minimum_samples_per_fit"]:
                raise AnalysisError("minimum_samples", f"Fit has {len(subset)} animals; require {protocol['minimum_samples_per_fit']}")
            failed_depth = [symbol for symbol, result in report["count_depth"].items() if not result["passes"]]
            if failed_depth:
                raise AnalysisError("count_depth", "Fixed genes fail count depth: " + ", ".join(failed_depth))
            key = (subset, spec["method"])
            if key not in cache:
                cache[key] = transformed_genes(selected, gene_indices, protocol, spec["method"])
            transformed, factors, normalization = cache[key]
            report["normalization"] = normalization
            x, terms, ages = build_design(selected_records, transformed, protocol, markers=spec["markers"], plate=spec["plate"], housing=spec["housing"])
            model = fit_hc3(transformed["Cd38"], x, terms, ages, protocol)
            markers = [transformed["Adgre1"], transformed["Csf1r"]]
            correlation = float(np.corrcoef(markers)[0, 1]) if all(np.std(marker) > 0 for marker in markers) else None
            model["diagnostics"]["Adgre1_Csf1r_log_expression_correlation"] = correlation
            report.update(model)
        except AnalysisError as error:
            report.update({"status": "failed", "failure_code": error.code, "failure_reason": str(error)})
        fits.append(report)
    primary = [fit for fit in fits if fit["family"] == "primary"]
    sensitivities = [fit for fit in fits if fit["family"] != "primary"]
    expected = len(specs) - 2
    classification, reason = classify(primary, sensitivities, expected)
    full_key = (tuple(range(len(records))), "median_ratio")
    full_transform = cache.get(full_key)
    samples = []
    for i, record in enumerate(records):
        sample = dict(record)
        sample["gene_assigned_count_total"] = int(totals[i])
        sample["high_assigned_depth_sensitivity_eligible"] = bool(totals[i] >= protocol["high_depth_sensitivity_assigned_counts"])
        sample["median_ratio_size_factor"] = float(full_transform[1][i]) if full_transform is not None else None
        for symbol, index in gene_indices.items():
            sample[f"{symbol}_raw_count"] = int(counts[index, i])
            sample[f"{symbol}_log2_cpm_plus_one"] = float(np.log2(1 + counts[index, i] * 1e6 / totals[i]))
            sample[f"{symbol}_log2_normalized_plus_one"] = float(full_transform[0][symbol][i]) if full_transform is not None else None
        for name, fit in zip(("age", "marker_adjusted"), primary):
            for field, column in (("fitted_in_sample_order", "fitted"), ("residuals_in_sample_order", "residual"), ("leverage_in_sample_order", "leverage")):
                sample[f"primary_{name}_{column}"] = fit[field][i] if fit["status"] == "estimable" else None
        samples.append(sample)
    return {
        "schema_version": 1, "hypothesis": "OH-0002", "protocol_version": protocol["protocol_version"],
        "classification": classification, "classification_reason": reason,
        "sample_count": len(records), "mouse_gene_rows": int(counts.shape[0]),
        "primary_models": primary, "sensitivity_models": sensitivities,
        "expected_sensitivity_fits": expected, "completed_sensitivity_fits": len(sensitivities),
        "estimable_sensitivity_fits": sum(fit["status"] == "estimable" for fit in sensitivities),
        "failed_sensitivity_fits": [fit["fit_id"] for fit in sensitivities if fit["status"] != "estimable"],
        "nonpositive_sensitivity_age_slopes": [fit["fit_id"] for fit in sensitivities if fit["status"] == "estimable" and fit["age_coefficient"]["estimate"] <= 0],
        "count_depth_primary_cohort": count_depth(counts, gene_indices, protocol),
        "sample_derived": samples,
        "interpretation_limit": "Descriptive conditional association in deposited male liver specimens. No causal cell-composition, treatment, protein or NAD conclusion; housing/diet history remains confounded with age.",
    }


def table_csv(rows, fields):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def artifacts(result):
    samples = result.get("sample_derived", [])
    sample_fields = list(samples[0]) if samples else ["sample_name", "source_name", "age_months", "sex", "sample_name_plate_label"]
    model_rows = []
    model_fields = ["fit_id", "family", "status", "sample_count", "residual_df", "term", "estimate", "standard_error_hc3", "interval_lower", "interval_upper", "marginal_confidence", "failure_code", "failure_reason"]
    for fit in result.get("primary_models", []) + result.get("sensitivity_models", []):
        common = {key: fit.get(key) for key in model_fields if key in fit}
        if fit["status"] == "estimable":
            model_rows.extend(common | coefficient for coefficient in fit["coefficients"])
        else:
            model_rows.append(common)
    return {
        "results.json": json_text(result),
        "sample-derived.csv": table_csv(samples, sample_fields),
        "model-results.csv": table_csv(model_rows, model_fields),
    }


def compare_results(expected, actual, path="result", atol=VERIFY_ATOL, rtol=VERIFY_RTOL):
    """Strict structure/labels; declared tolerance for finite numeric values."""
    if isinstance(expected, bool) or expected is None or isinstance(expected, str):
        if expected != actual or type(expected) is not type(actual):
            raise AnalysisError("verification", f"Mismatch at {path}: {expected!r} != {actual!r}")
    elif isinstance(expected, (int, float)):
        if isinstance(actual, bool) or not isinstance(actual, (int, float)) or not math.isfinite(actual) or not math.isclose(expected, actual, abs_tol=atol, rel_tol=rtol):
            raise AnalysisError("verification", f"Numeric mismatch at {path}: {expected!r} != {actual!r}")
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(expected) != len(actual):
            raise AnalysisError("verification", f"List shape mismatch at {path}")
        for i, (left, right) in enumerate(zip(expected, actual)):
            compare_results(left, right, f"{path}[{i}]", atol, rtol)
    elif isinstance(expected, dict):
        if not isinstance(actual, dict) or set(expected) != set(actual):
            raise AnalysisError("verification", f"Object keys mismatch at {path}")
        for key in expected:
            compare_results(expected[key], actual[key], f"{path}.{key}", atol, rtol)
    else:
        raise AnalysisError("verification", f"Unsupported value at {path}")


def verify_artifacts(output_dir, generated):
    for name, text in generated.items():
        path = output_dir / name
        if not path.exists():
            raise AnalysisError("verification", f"Missing recorded output {path}")
        if name.endswith(".json"):
            compare_results(json.loads(path.read_text()), json.loads(text), name)
        else:
            left, right = list(csv.reader(io.StringIO(path.read_text()))), list(csv.reader(io.StringIO(text)))
            if len(left) != len(right):
                raise AnalysisError("verification", f"CSV row-count mismatch in {name}")
            for i, (old, new) in enumerate(zip(left, right)):
                if len(old) != len(new):
                    raise AnalysisError("verification", f"CSV column-count mismatch in {name}, row {i}")
                for j, (old_cell, new_cell) in enumerate(zip(old, new)):
                    if old_cell == new_cell:
                        continue
                    try:
                        old_number, new_number = float(old_cell), float(new_cell)
                    except ValueError as error:
                        raise AnalysisError("verification", f"CSV label mismatch in {name}[{i},{j}]") from error
                    compare_results(old_number, new_number, f"{name}[{i},{j}]")


def verify_execution(output_dir, result, generated):
    path = output_dir / "execution.json"
    if not path.exists():
        raise AnalysisError("verification", "Recorded execution.json is missing")
    execution = json.loads(path.read_text())
    compare_results(execution.get("provenance"), result["provenance"], "execution.provenance")
    if execution.get("classification") != result["classification"]:
        raise AnalysisError("verification", "Recorded execution classification differs from reproduced result")
    expected_hashes = execution.get("output_hashes", {})
    if set(expected_hashes) != set(generated):
        raise AnalysisError("verification", "Execution output-file inventory differs from generated artifacts")
    for name in generated:
        if file_digest(output_dir / name) != expected_hashes[name]:
            raise AnalysisError("verification", f"Recorded execution checksum differs from committed {name}")
    command = execution.get("command")
    if not isinstance(command, list) or not all(isinstance(part, str) for part in command) or "--freeze-commit" not in command:
        raise AnalysisError("verification", "Execution is missing its actual reproducible command")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=ANALYSIS_DIR / "protocol.json")
    parser.add_argument("--plan", type=Path, default=ANALYSIS_DIR / "plan.md")
    parser.add_argument("--amendment", type=Path, default=ANALYSIS_DIR / "format-amendment-v1.1.md")
    parser.add_argument("--manifest", type=Path, default=ROOT / "data/manifests/oh-0002-candidate.json")
    parser.add_argument("--candidate-samples", type=Path, default=ANALYSIS_DIR / "candidate-samples.csv")
    parser.add_argument("--cache", type=Path, default=ROOT / "data/raw/OH-0002")
    parser.add_argument("--output-dir", type=Path, default=ANALYSIS_DIR)
    parser.add_argument("--freeze-commit", required=True, help="Full commit publicly published before count acquisition")
    parser.add_argument("--amendment-commit", help="Full public format amendment commit, required with protocol v1.1")
    parser.add_argument("--download", action="store_true", help="Acquire absent source files after checking the frozen plan")
    parser.add_argument("--verify", action="store_true", help="Recompute and compare committed output; no downloads or writes")
    args = parser.parse_args(argv)
    if args.verify and args.download:
        parser.error("--verify never downloads; use a previously recorded local count file")
    protocol = json.loads(args.protocol.read_text())
    if protocol.get("hypothesis") != "OH-0002" or protocol.get("protocol_version") not in {"1.0", "1.1"}:
        raise AnalysisError("protocol", "Unsupported protocol identity/version")
    if protocol["protocol_version"] == "1.1":
        check_freeze(args.freeze_commit, ANALYSIS_DIR / "protocol.json", args.plan)
        check_freeze(args.amendment_commit, args.protocol, args.amendment)
        if protocol["original_public_freeze_commit"] != args.freeze_commit:
            raise AnalysisError("freeze_commit", "Amendment does not identify the original frozen protocol commit")
    else:
        check_freeze(args.freeze_commit, args.protocol, args.plan)
        if args.amendment_commit:
            raise AnalysisError("amendment_commit", "An amendment commit may only accompany protocol v1.1")
    source = validate_manifest(json.loads(args.manifest.read_text()))
    metadata_path = acquire_source(source, args.cache, args.download)
    if file_digest(metadata_path)["sha256"] != protocol["metadata_sha256"]:
        raise AnalysisError("metadata_hash", "Metadata does not match the frozen protocol")
    records = read_cohort(metadata_path, args.candidate_samples, protocol)
    annotation = None
    metadata_names = None
    if protocol["protocol_version"] == "1.1":
        annotation_path = acquire_annotation(protocol["annotation_source"], args.cache, args.download and not args.verify)
        annotation = read_annotation(annotation_path)
        with gzip.open(metadata_path, "rt", encoding="utf-8", newline="") as handle:
            metadata_names = [row["Sample name"] for row in csv.DictReader(handle)]
    counts_path = args.cache / protocol["counts_url"].rsplit("/", 1)[1]
    count_source = acquire_counts(protocol["counts_url"], counts_path, args.output_dir / "counts-source.json", args.download, args.verify, protocol.get("counts_source"))
    provenance = {
        "public_freeze_commit": args.freeze_commit,
        "public_freeze_url": f"https://github.com/streamentry/OpenHypothesis/commit/{args.freeze_commit}",
        "protocol_sha256": file_digest(args.protocol)["sha256"],
        "plan_sha256": file_digest(args.plan)["sha256"],
        "metadata": {"filename": metadata_path.name, **file_digest(metadata_path)},
        "candidate_samples_sha256": file_digest(args.candidate_samples)["sha256"],
        "counts": count_source,
        "engine_sha256": file_digest(Path(__file__))["sha256"],
        "numerical_versions": {"numpy": np.__version__, "scipy": scipy.__version__},
        "verification_tolerances": {"absolute": VERIFY_ATOL, "relative": VERIFY_RTOL},
    }
    if protocol["protocol_version"] == "1.1":
        provenance.update({
            "public_format_amendment_commit": args.amendment_commit,
            "public_format_amendment_url": f"https://github.com/streamentry/OpenHypothesis/commit/{args.amendment_commit}",
            "format_amendment_sha256": file_digest(args.amendment)["sha256"],
            "annotation_source": protocol["annotation_source"],
            "format_parser_sha256": file_digest(ROOT / "tools/bulk_format.py")["sha256"],
        })
    try:
        counts, indices, schema = read_count_matrix(counts_path, records, protocol, annotation, metadata_names)
        result = run_analysis(counts, records, indices, protocol)
        result["source_schema"] = schema
    except AnalysisError as error:
        result = {
            "schema_version": 1, "hypothesis": "OH-0002", "protocol_version": protocol["protocol_version"],
            "classification": "analysis_infeasible", "classification_reason": str(error),
            "failure_code": error.code, "sample_count": len(records),
            "primary_models": [], "sensitivity_models": [], "sample_derived": records,
        }
    result["provenance"] = provenance
    generated = artifacts(result)
    if args.verify:
        verify_artifacts(args.output_dir, generated)
        verify_execution(args.output_dir, result, generated)
        print(f"OH-0002 verification passed: {result['classification']} (atol={VERIFY_ATOL}, rtol={VERIFY_RTOL})")
    else:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for name, text in generated.items():
            (args.output_dir / name).write_text(text)
        execution = {
            "executed_at_utc": datetime.now(timezone.utc).isoformat(),
            "command": ["python3", "tools/bulk_analysis.py", *(sys.argv[1:] if argv is None else argv)],
            "python": platform.python_version(), "platform": platform.platform(),
            "provenance": provenance,
            "output_hashes": {name: file_digest(args.output_dir / name) for name in generated},
            "classification": result["classification"],
            "raw_count_matrix_redistributed": False,
        }
        (args.output_dir / "execution.json").write_text(json_text(execution))
        print(f"OH-0002 completed: {result['classification']}; {result.get('completed_sensitivity_fits', 0)} sensitivity fits recorded")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AnalysisError, OSError, ValueError, KeyError) as error:
        print(f"OH-0002 execution failed: {error}", file=sys.stderr)
        sys.exit(1)
