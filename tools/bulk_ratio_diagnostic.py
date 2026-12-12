#!/usr/bin/env python3
"""Run the frozen post-outcome GSE291420 common-scale log-ratio diagnostic.

The three supplied-value vectors come only from the pinned archived derivative,
not a new raw-matrix extraction. No pseudocount or fitted marker weight is used.
The public plan freeze is required even though the contrast is post-outcome.
--verify recomputes locally without downloads or writes.
"""

import sys

sys.dont_write_bytecode = True

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import subprocess

import numpy as np
import scipy

import bulk_analysis
import bulk_replication
from bulk_analysis import (
    AGE_TERM, AnalysisError, check_freeze, compare_results, file_digest, fit_hc3,
    json_text, table_csv, verify_artifacts,
)


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_DIR = ROOT / "research/analyses/OH-0002/normalization-robustness"
PARENT_DIR = "research/analyses/OH-0002/replication"
GENES = ("Cd38", "Adgre1", "Csf1r")
ROLE = {
    "evidence_role": "post_outcome_exploratory_diagnostic",
    "prior_outcomes_known": True,
    "confirmatory_evidence": False,
    "measurement_provisional": True,
    "normalization_provenance_resolved": False,
}
WEIGHTS = {
    "equal_markers": {"Cd38": 1, "Adgre1": -0.5, "Csf1r": -0.5},
    "Adgre1_only": {"Cd38": 1, "Adgre1": -1, "Csf1r": 0},
    "Csf1r_only": {"Cd38": 1, "Adgre1": 0, "Csf1r": -1},
}
SAMPLE_FIELDS = [
    "matrix_column", "geo_accession", "source_title", "age_months", "sex", "genotype",
    "biosample", "sra_experiment", "library_name", "uninterpreted_et_code",
    "uninterpreted_c_code", "explicit_b_alias",
]
ARCHIVE_NAMES = ("sample-derived.csv", "samples.csv", "results.json", "execution.json", "matrix-source.json")
OUTPUT_NAMES = ("results.json", "sample-derived.csv", "model-results.csv", "execution.json")


def validate_protocol(protocol):
    """Reject settings that would silently change this one frozen question."""
    required = {
        **ROLE, "schema_version": 1, "hypothesis": "OH-0002",
        "analysis_id": "post-outcome-common-scale-diagnostic-GSE291420",
        "genes": list(GENES), "primary_log2_weights": WEIGHTS["equal_markers"],
        "pseudocount": 0, "strictly_positive_targets_required": True,
        "sample_count": 45, "expected_age_counts": {"3": 7, "5": 9, "8": 8, "14": 9, "20": 7, "26": 5},
        "age_center_months": 3, "age_scale_months": 12, "technical_batch_adjustment": None,
        "covariance": "HC3", "interval_reference": "student_t_residual_df", "marginal_confidence": 0.95,
        "minimum_samples_per_fit": 20, "minimum_distinct_ages_per_fit": 4, "minimum_residual_df": 10,
        "maximum_scaled_condition_number": 100000000, "leverage_one_tolerance": 1e-10,
        "endpoint_sensitivity_max_months": 20, "expected_endpoint_subset_samples": 40,
        "expected_sensitivity_fits": 48,
        "sensitivities": ["single_marker_ratios", "age_3_to_20", "leave_one_animal_out"],
        "classification": ["analysis_infeasible", "negative_relative_association",
                           "positive_relative_association", "inconclusive"],
        "direction_requires_all_sensitivities_estimable_and_same_sign": True,
        "randomness": "none", "verification_atol": 1e-10, "verification_rtol": 1e-9,
    }
    for key, value in required.items():
        if key not in protocol or type(protocol[key]) is not type(value) or protocol[key] != value:
            raise AnalysisError("protocol", f"Unsupported frozen setting: {key}")
    if set(protocol["inputs"]) != set(ARCHIVE_NAMES):
        raise AnalysisError("protocol_inputs", "Exactly the five archived parent inputs are required")
    for name, record in protocol["inputs"].items():
        if record.get("path") != f"{PARENT_DIR}/{name}" or set(record) != {"path", "bytes", "sha256"}:
            raise AnalysisError("protocol_inputs", f"Unexpected archived path or fields for {name}")
        if (type(record["bytes"]) is not int or record["bytes"] <= 0
                or not re.fullmatch(r"[0-9a-f]{64}", record["sha256"])):
            raise AnalysisError("protocol_inputs", f"Invalid archived byte/hash identity for {name}")
    if not re.fullmatch(r"[0-9a-f]{40}", protocol["parent_public_release_commit"]):
        raise AnalysisError("protocol_inputs", "Invalid published parent release commit")
    if not re.fullmatch(r"[0-9a-f]{64}", protocol["source_matrix_sha256"]):
        raise AnalysisError("protocol_inputs", "Invalid original source matrix hash")


def git_bytes(commit, relative, root=ROOT):
    try:
        return subprocess.check_output(
            ["git", "show", f"{commit}:{relative}"], cwd=root, stderr=subprocess.PIPE
        )
    except subprocess.CalledProcessError as error:
        raise AnalysisError("parent_release", f"Cannot recover published parent input {relative}") from error


def verify_archived_inputs(protocol, root=ROOT):
    """Check pinned bytes and their published lineage before reading values.

    The parent protocol is recovered from the already pinned release commit and
    its hash is checked against the pinned parent result. It is used solely by
    the unchanged sample-identity validator, never to choose a new model.
    """
    paths, hashes = {}, {}
    for name, expected in protocol["inputs"].items():
        path = Path(root) / expected["path"]
        actual = file_digest(path)
        if actual != {key: expected[key] for key in ("bytes", "sha256")}:
            raise AnalysisError("archive_hash", f"Archived parent input differs from its frozen hash: {name}")
        if path.read_bytes() != git_bytes(protocol["parent_public_release_commit"], expected["path"], root):
            raise AnalysisError("parent_release", f"Archived input differs from the published parent release: {name}")
        paths[name], hashes[name] = path, {"path": expected["path"], **actual}
    parent = json.loads(paths["results.json"].read_text())
    execution = json.loads(paths["execution.json"].read_text())
    source = json.loads(paths["matrix-source.json"].read_text())
    if (parent.get("dataset") != "GSE291420" or parent.get("sample_count") != protocol["sample_count"]
            or parent.get("measurement_provisional") is not True
            or execution.get("measurement_provisional") is not True
            or source.get("measurement_provisional") is not True):
        raise AnalysisError("parent_role", "Pinned parent is not the declared provisional 45-animal cohort")
    if source.get("sha256") != protocol["source_matrix_sha256"]:
        raise AnalysisError("parent_source", "Parent source matrix does not match the declared lineage")
    if parent["provenance"] != execution["provenance"] or parent["provenance"]["matrix"] != source:
        raise AnalysisError("parent_provenance", "Parent result/execution/source provenance disagrees")
    if parent["provenance"].get("sample_map_sha256") != hashes["samples.csv"]["sha256"]:
        raise AnalysisError("parent_provenance", "Parent result identifies another sample map")
    for name in ("results.json", "sample-derived.csv", "matrix-source.json"):
        if execution["output_hashes"].get(name) != {key: hashes[name][key] for key in ("bytes", "sha256")}:
            raise AnalysisError("parent_provenance", f"Parent execution does not authenticate {name}")
    dependencies = {
        "shared_fit_engine": {"path": "tools/bulk_analysis.py", **file_digest(Path(bulk_analysis.__file__))},
        "parent_identity_reader": {"path": "tools/bulk_replication.py", **file_digest(Path(bulk_replication.__file__))},
    }
    if (dependencies["shared_fit_engine"]["sha256"] != parent["provenance"]["shared_engine"]["sha256"]
            or dependencies["parent_identity_reader"]["sha256"] != parent["provenance"]["engine_sha256"]):
        raise AnalysisError("changed_dependency", "Reviewed parent identity reader or shared HC3 engine changed")
    parent_protocol_bytes = git_bytes(protocol["parent_public_release_commit"], f"{PARENT_DIR}/protocol.json", root)
    parent_protocol_hash = hashlib.sha256(parent_protocol_bytes).hexdigest()
    if parent_protocol_hash != parent["provenance"]["protocol_sha256"]:
        raise AnalysisError("parent_provenance", "Published parent protocol differs from its executed protocol")
    return paths, parent, json.loads(parent_protocol_bytes), {
        "archived_inputs": hashes, "parent_public_release_commit": protocol["parent_public_release_commit"],
        "parent_protocol": {"path": f"{PARENT_DIR}/protocol.json", "bytes": len(parent_protocol_bytes),
                            "sha256": parent_protocol_hash, "retrieved_from": "parent_public_release_commit"},
        "source_matrix": source, "code_dependencies": dependencies,
        "input_lineage": "Three supplied-value vectors inherited from archived replication/sample-derived.csv; "
                         "checked against its archived parent result. No raw-source matrix re-extraction.",
        "raw_source_reextracted": False, "new_independent_dataset": False,
    }


def read_archived_values(path, records, parent):
    """Require exact sample order, all metadata, values and provisional labels."""
    with Path(path).open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        expected_fields = SAMPLE_FIELDS + ["measurement_provisional"]
        for gene in GENES:
            expected_fields.extend((f"{gene}_supplied_value", f"{gene}_log2p1_supplied"))
        if reader.fieldnames != expected_fields:
            raise AnalysisError("archive_schema", "Archived derivative has unexpected columns/order")
        rows = list(reader)
    parent_rows = parent.get("sample_derived", [])
    if len(rows) != len(records) or len(parent_rows) != len(records):
        raise AnalysisError("archive_identity", "Derivative/parent result/sample map lengths disagree")
    values = {gene: [] for gene in GENES}
    for record, row, prior in zip(records, rows, parent_rows):
        for field in SAMPLE_FIELDS:
            if row.get(field) != str(record[field]) or prior.get(field) != record[field]:
                raise AnalysisError("archive_identity", f"Archived sample identity/order differs at {record['matrix_column']}:{field}")
        if row.get("measurement_provisional") != "True" or prior.get("measurement_provisional") is not True:
            raise AnalysisError("parent_role", "Every archived sample must retain its provisional label")
        for gene in GENES:
            field = f"{gene}_supplied_value"
            try:
                value = float(row[field])
            except (ValueError, TypeError) as error:
                raise AnalysisError("archive_value", f"Invalid archived numeric value: {record['matrix_column']}:{gene}") from error
            if not isinstance(prior.get(field), (int, float)) or value != prior[field]:
                raise AnalysisError("archive_value", f"CSV/parent result target value differs: {record['matrix_column']}:{gene}")
            values[gene].append(value)
    return {gene: np.asarray(vector, dtype=float) for gene, vector in values.items()}


def log_ratios(values, n):
    """Compute log differences only after the full strict positivity gate."""
    if set(values) != set(GENES):
        raise AnalysisError("target_genes", "Exactly Cd38, Adgre1 and Csf1r are required")
    logged = {}
    for gene in GENES:
        vector = np.asarray(values[gene], dtype=float)
        if vector.shape != (n,) or np.any(~np.isfinite(vector)) or np.any(vector <= 0):
            raise AnalysisError("positive_targets", f"All {n} supplied {gene} values must be finite and strictly positive; no repair or sample removal")
        logged[gene] = np.log2(vector)
    return {
        name: sum(weight[gene] * logged[gene] for gene in GENES)
        for name, weight in WEIGHTS.items()
    }


def make_specs(records, protocol):
    full = tuple(range(len(records)))
    early = tuple(i for i, record in enumerate(records) if record["age_months"] <= protocol["endpoint_sensitivity_max_months"])
    if len(records) != protocol["sample_count"] or len(early) != protocol["expected_endpoint_subset_samples"]:
        raise AnalysisError("sample_count", "Full/endpoint subset count differs from the fixed cohort")
    if dict(Counter(str(r["age_months"]) for r in records)) != protocol["expected_age_counts"]:
        raise AnalysisError("age_counts", "Age-group counts differ from the fixed cohort")
    if len({r["matrix_column"] for r in records}) != len(records):
        raise AnalysisError("sample_identity", "Duplicate animal in diagnostic cohort")
    specs = [{"fit_id": "primary:equal_markers", "family": "primary", "contrast": "equal_markers", "subset": full}]
    for marker in ("Adgre1", "Csf1r"):
        specs.append({"fit_id": f"S1_single_marker:{marker}", "family": "S1_single_marker",
                      "contrast": f"{marker}_only", "subset": full})
    specs.append({"fit_id": "S2_age_3_to_20:equal_markers", "family": "S2_age_3_to_20", "contrast": "equal_markers", "subset": early})
    for i, record in enumerate(records):
        specs.append({"fit_id": f"S3_leave_one_animal_out:{record['matrix_column']}", "family": "S3_leave_one_animal_out",
                      "contrast": "equal_markers", "subset": tuple(j for j in full if j != i),
                      "omitted_sample": record["matrix_column"]})
    if len(specs) != 1 + protocol["expected_sensitivity_fits"]:
        raise AnalysisError("model_inventory", "Model inventory differs from the frozen 1+48 family")
    return specs


def classify(primary, sensitivity, protocol):
    if primary["status"] != "estimable":
        return "analysis_infeasible", "The primary fit did not pass its declared eligibility/inference gates."
    complete = (len(sensitivity) == protocol["expected_sensitivity_fits"]
                and all(fit["status"] == "estimable" for fit in sensitivity))
    coefficient = primary["age_coefficient"]
    if complete and coefficient["interval_upper"] < 0 and all(fit["age_coefficient"]["estimate"] < 0 for fit in sensitivity):
        return "negative_relative_association", "The primary 95% interval is below zero and all 48 fixed sensitivity age slopes are negative."
    if complete and coefficient["interval_lower"] > 0 and all(fit["age_coefficient"]["estimate"] > 0 for fit in sensitivity):
        return "positive_relative_association", "The primary 95% interval is above zero and all 48 fixed sensitivity age slopes are positive."
    return "inconclusive", "The fixed primary-interval/all-sensitivity direction rule was not met."


def run_analysis(values, records, protocol):
    """Run the entire fixed family; global input or primary failure stops fits."""
    specs = make_specs(records, protocol)
    gate_error, ratios = None, None
    try:
        ratios = log_ratios(values, len(records))
    except AnalysisError as error:
        gate_error = error
    models = []
    for index, spec in enumerate(specs):
        subset = list(spec["subset"])
        selected = [records[i] for i in subset]
        ages = np.asarray([record["age_months"] for record in selected], dtype=float)
        fit = {
            **ROLE, **{key: value for key, value in spec.items() if key != "subset"},
            "log2_weights": WEIGHTS[spec["contrast"]], "pseudocount": 0,
            "sample_count": len(subset), "sample_names": [r["matrix_column"] for r in selected],
            "sample_geo_accessions": [r["geo_accession"] for r in selected],
            "sample_indices_in_full_cohort": subset, "design_terms": ["intercept", AGE_TERM],
            "marginal_confidence": protocol["marginal_confidence"],
            "interval_role": "primary_within_post_outcome_diagnostic" if index == 0 else "descriptive_sensitivity",
        }
        if gate_error is not None:
            fit.update(status="not_executed", failure_code=gate_error.code, failure_reason=str(gate_error), attempted=False)
        elif index and models[0]["status"] != "estimable":
            fit.update(status="not_executed", failure_code="primary_failed",
                       failure_reason="Primary fit failed; retain inventory without fitting further models.", attempted=False)
        else:
            y = ratios[spec["contrast"]][subset]
            design = np.column_stack((np.ones(len(subset)), (ages - protocol["age_center_months"]) / protocol["age_scale_months"]))
            fit["response_in_sample_order"] = y.tolist()
            fit["design_in_sample_order"] = design.tolist()
            fit["attempted"] = True
            try:
                fit.update(fit_hc3(y, design, fit["design_terms"], ages, protocol))
            except AnalysisError as error:
                fit.update(status="failed", failure_code=error.code, failure_reason=str(error))
        models.append(fit)
    classification, reason = classify(models[0], models[1:], protocol)
    samples = []
    for i, record in enumerate(records):
        sample = {**ROLE, **record}
        for gene in GENES:
            vector = np.asarray(values.get(gene, []))
            value = float(vector[i]) if vector.shape == (len(records),) else None
            sample[f"{gene}_supplied_value"] = value if value is not None and math.isfinite(value) else None
        for name in WEIGHTS:
            sample[f"log2_ratio_{name}"] = None if ratios is None else float(ratios[name][i])
        sample[AGE_TERM] = (record["age_months"] - protocol["age_center_months"]) / protocol["age_scale_months"]
        samples.append(sample)
    return {
        "schema_version": 1, "hypothesis": "OH-0002", "analysis_id": protocol["analysis_id"], "dataset": "GSE291420", **ROLE,
        "measurement": "archived_publisher_supplied_values_with_unresolved_processing",
        "response": "log2(Cd38) - 0.5*log2(Adgre1) - 0.5*log2(Csf1r)",
        "estimand": "Fixed relative transcript contrast; different from the previous learned-marker conditional coefficient.",
        "pseudocount": 0, "renormalization_performed": False, "raw_source_reextracted": False,
        "new_independent_dataset": False, "independent_raw_count_replication_gate": "unresolved",
        "classification": classification, "classification_reason": reason,
        "classification_scope": "This post-outcome diagnostic only; does not change the original prediction classification.",
        "global_gate_failure": None if gate_error is None else {"code": gate_error.code, "reason": str(gate_error)},
        "sample_count": len(records), "primary_models": models[:1], "sensitivity_models": models[1:],
        "expected_sensitivity_fits": protocol["expected_sensitivity_fits"],
        "recorded_sensitivity_models": len(models) - 1,
        "completed_sensitivity_fits": sum(fit["attempted"] for fit in models[1:]),
        "estimable_sensitivity_fits": sum(fit["status"] == "estimable" for fit in models[1:]),
        "sample_derived": samples,
    }


def artifacts(result):
    model_fields = [*ROLE, "fit_id", "family", "contrast", "status", "attempted", "sample_count", "rank", "residual_df",
                    "term", "estimate", "standard_error_hc3", "interval_lower", "interval_upper", "marginal_confidence",
                    "interval_role", "scaled_condition_number", "maximum_leverage", "omitted_sample", "failure_code", "failure_reason"]
    rows = []
    for fit in result["primary_models"] + result["sensitivity_models"]:
        common = {key: fit[key] for key in model_fields if key in fit}
        common.update({key: fit.get("diagnostics", {}).get(key) for key in ("scaled_condition_number", "maximum_leverage")})
        if fit["status"] == "estimable":
            rows.extend(common | coefficient for coefficient in fit["coefficients"])
        else:
            rows.append(common)
    return {
        "results.json": json_text(result),
        "sample-derived.csv": table_csv(result["sample_derived"], list(result["sample_derived"][0])),
        "model-results.csv": table_csv(rows, model_fields),
    }


def protect_output_dir(path, root=ROOT):
    """Allow only the new analysis directory or an external reproduction directory.

    Resolve symlinks and inspect existing targets so a redirect cannot replace
    any parent result, source, plan, configuration or engine.
    """
    path, root = Path(path).resolve(), Path(root).resolve()
    canonical = root / "research/analyses/OH-0002/normalization-robustness"
    if path.is_relative_to(root) and path != canonical:
        raise AnalysisError("output_directory", "Inside this repository, outputs must stay in normalization-robustness")
    for name in OUTPUT_NAMES:
        target = path / name
        if target.is_symlink() or (target.exists() and (not target.is_file() or target.stat().st_nlink > 1)):
            raise AnalysisError("output_directory", f"Output target is a link or nonregular file: {name}")
    return path


def verify_execution(output_dir, result, generated):
    verify_artifacts(output_dir, generated)
    bulk_analysis.verify_execution(output_dir, result, generated)
    execution = json.loads((output_dir / "execution.json").read_text())
    for key, expected in ROLE.items():
        if type(execution.get(key)) is not type(expected) or execution.get(key) != expected:
            raise AnalysisError("verification", f"Execution lost its evidence-role label: {key}")
    command = execution["command"]
    freeze_arg = command.index("--freeze-commit")
    if (freeze_arg + 1 >= len(command) or command[freeze_arg + 1] != result["provenance"]["public_freeze_commit"]
            or command[:2] != ["python3", "tools/bulk_ratio_diagnostic.py"] or "--verify" in command):
        raise AnalysisError("verification", "Execution command does not record this runner and its public freeze")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=ANALYSIS_DIR / "protocol.json")
    parser.add_argument("--plan", type=Path, default=ANALYSIS_DIR / "plan.md")
    parser.add_argument("--output-dir", type=Path, default=ANALYSIS_DIR)
    parser.add_argument("--freeze-commit", required=True, help="Full commit publicly published before this diagnostic was computed")
    parser.add_argument("--verify", action="store_true", help="Recompute archived inputs and compare outputs; no network access or writes")
    args = parser.parse_args(argv)
    output_dir = protect_output_dir(args.output_dir)
    check_freeze(args.freeze_commit, args.protocol, args.plan)
    protocol = json.loads(args.protocol.read_text())
    validate_protocol(protocol)
    paths, parent, parent_protocol, lineage = verify_archived_inputs(protocol)
    records = bulk_replication.read_samples(paths["samples.csv"], parent_protocol)
    values = read_archived_values(paths["sample-derived.csv"], records, parent)
    result = run_analysis(values, records, protocol)
    result["provenance"] = {
        **ROLE, **lineage, "public_freeze_commit": args.freeze_commit,
        "public_freeze_url": f"https://github.com/streamentry/OpenHypothesis/commit/{args.freeze_commit}",
        "protocol_sha256": file_digest(args.protocol)["sha256"], "plan_sha256": file_digest(args.plan)["sha256"],
        "engine": {"path": "tools/bulk_ratio_diagnostic.py", **file_digest(Path(__file__))},
        "numerical_versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "verification_tolerances": {"absolute": protocol["verification_atol"], "relative": protocol["verification_rtol"]},
    }
    generated = artifacts(result)
    if args.verify:
        verify_execution(output_dir, result, generated)
        print(f"OH-0002 post-outcome ratio diagnostic verified: {result['classification']}")
    else:
        output_dir.mkdir(parents=True, exist_ok=True)
        for name, content in generated.items():
            (output_dir / name).write_text(content)
        execution = {
            **ROLE, "executed_at_utc": datetime.now(timezone.utc).isoformat(),
            "command": ["python3", "tools/bulk_ratio_diagnostic.py", *(sys.argv[1:] if argv is None else argv)],
            "platform": platform.platform(), "provenance": result["provenance"],
            "classification": result["classification"], "raw_source_reextracted": False,
            "output_hashes": {name: file_digest(output_dir / name) for name in generated},
        }
        (output_dir / "execution.json").write_text(json_text(execution))
        print(f"OH-0002 post-outcome ratio diagnostic completed: {result['classification']}; "
              f"{result['estimable_sensitivity_fits']}/{result['expected_sensitivity_fits']} estimable sensitivities")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AnalysisError, OSError, ValueError, KeyError) as error:
        print(f"OH-0002 post-outcome ratio diagnostic failed: {error}", file=sys.stderr)
        sys.exit(1)
