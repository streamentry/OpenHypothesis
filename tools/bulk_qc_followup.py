#!/usr/bin/env python3
"""Explicit post-QC OH-0002 exploratory analysis; never overwrite its parent.

The original primary analysis stays infeasible. This separate runner requires a
new public freeze and uses only the originally specified >=4M count threshold.
"""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import gzip
import io
import json
from pathlib import Path
import platform
import sys

import numpy as np
import scipy

import bulk_analysis as engine
from bulk_format import read_annotation
from bulk_metadata import validate_manifest
from tms_metadata import acquire_source


ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT / "research/analyses/OH-0002"
FOLLOWUP = PARENT / "qc-followup"


def protect_output_directory(path):
    protected = {PARENT.resolve(), (PARENT / "format-check-v1").resolve(), (PARENT / "replication").resolve()}
    if path.resolve() in protected:
        raise engine.AnalysisError("protected_output", "The exploratory runner cannot overwrite original or independent analysis artifacts")
    existing = path / "results.json"
    if existing.exists() and json.loads(existing.read_text()).get("confirmatory_evidence") is not False:
        raise engine.AnalysisError("protected_output", "The output directory contains another analysis without the exploratory role")


def followup_artifacts(result):
    generated = engine.artifacts(result)
    for filename in ("sample-derived.csv", "model-results.csv"):
        reader = csv.DictReader(io.StringIO(generated[filename]))
        fields = ["analysis_role", "confirmatory_evidence", *reader.fieldnames]
        rows = [{"analysis_role": result["analysis_role"], "confirmatory_evidence": False, **row} for row in reader]
        generated[filename] = engine.table_csv(rows, fields)
    return generated


def verify_exploratory_role(output_dir, result):
    execution = json.loads((output_dir / "execution.json").read_text())
    if execution.get("confirmatory_evidence") is not False or execution.get("analysis_role") != result["analysis_role"]:
        raise engine.AnalysisError("verification", "Execution sidecar must retain the exact exploratory, nonconfirmatory evidence role")


def validate_followup_config(protocol, original):
    allowed_changed = {"protocol_version", "parent_protocol", "cohort"}
    changed = [key for key, value in original.items() if key not in allowed_changed and protocol.get(key) != value]
    if changed:
        raise engine.AnalysisError("changed_science", f"Exploratory follow-up changed original numerical/source settings: {changed}")
    for key in ("tissue", "sex", "ages_months"):
        if protocol["cohort"][key] != original["cohort"][key]:
            raise engine.AnalysisError("changed_cohort", "Tissue, sex and source age range must remain unchanged")
    if protocol.get("followup_assigned_count_threshold") != original["high_depth_sensitivity_assigned_counts"]:
        raise engine.AnalysisError("changed_threshold", "Only the original S5 assigned-count threshold is allowed")
    if protocol.get("confirmatory_evidence") is not False or protocol.get("protocol_version") != "1.1-qc-exploratory":
        raise engine.AnalysisError("evidence_role", "This runner must remain explicitly exploratory")


def select_fixed_subset(counts, records, protocol):
    totals = counts.sum(axis=0)
    selected = [i for i, value in enumerate(totals) if value >= protocol["followup_assigned_count_threshold"]]
    kept = [records[i] for i in selected]
    names = [record["sample_name"] for record in kept]
    if names != protocol["retained_sample_names_in_metadata_order"]:
        raise engine.AnalysisError("changed_subset", "Observed high-depth subset differs from the newly frozen specimen list")
    age_counts = {str(age): n for age, n in Counter(record["age_months"] for record in kept).items()}
    if len(kept) != protocol["cohort"]["expected_samples"] or age_counts != protocol["cohort"]["expected_age_counts"]:
        raise engine.AnalysisError("changed_subset", "Retained specimen age/count distribution changed")
    excluded = [{"sample_name": record["sample_name"], "source_name": record["source_name"],
                 "age_months": record["age_months"], "gene_assigned_count_total": int(totals[i])}
                for i, record in enumerate(records) if i not in selected]
    if excluded != protocol["excluded_source_records"]:
        raise engine.AnalysisError("changed_exclusions", "Excluded source identities/counts differ from the explicit follow-up freeze")
    return counts[:, selected], kept, excluded


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, default=FOLLOWUP / "protocol.json")
    parser.add_argument("--plan", type=Path, default=FOLLOWUP / "plan.md")
    parser.add_argument("--fixed-samples", type=Path, default=FOLLOWUP / "fixed-samples.csv")
    parser.add_argument("--cache", type=Path, default=ROOT / "data/raw/OH-0002")
    parser.add_argument("--output-dir", type=Path, default=FOLLOWUP)
    parser.add_argument("--freeze-commit", required=True, help="New public freeze of this explicitly exploratory follow-up")
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args(argv)
    if args.verify and args.download:
        parser.error("--verify never downloads")
    protect_output_directory(args.output_dir)
    protocol = json.loads(args.protocol.read_text())
    original = json.loads((PARENT / "protocol-v1.1.json").read_text())
    validate_followup_config(protocol, original)
    engine.check_freeze(protocol["original_public_freeze_commit"], PARENT / "protocol.json", PARENT / "plan.md")
    engine.check_freeze(protocol["parent_format_amendment_commit"], PARENT / "protocol-v1.1.json", PARENT / "format-amendment-v1.1.md")
    engine.check_freeze(args.freeze_commit, args.protocol, args.plan)
    engine.check_freeze(args.freeze_commit, args.fixed_samples, args.plan)
    for name, key in (("results.json", "original_result_sha256"), ("execution.json", "original_execution_sha256")):
        if engine.file_digest(PARENT / name)["sha256"] != protocol[key]:
            raise engine.AnalysisError("original_changed", f"Preserved parent {name} differs from the follow-up's pinned original failure")
    original_result = json.loads((PARENT / "results.json").read_text())
    if original_result.get("classification") != "analysis_infeasible":
        raise engine.AnalysisError("original_outcome", "The original primary failure must remain visible and unchanged")
    source = validate_manifest(json.loads((ROOT / "data/manifests/oh-0002-candidate.json").read_text()))
    metadata_path = acquire_source(source, args.cache, args.download)
    records = engine.read_cohort(metadata_path, PARENT / "candidate-samples.csv", original)
    annotation_path = engine.acquire_annotation(original["annotation_source"], args.cache, args.download)
    annotation = read_annotation(annotation_path)
    with gzip.open(metadata_path, "rt", newline="") as handle:
        metadata_names = [row["Sample name"] for row in csv.DictReader(handle)]
    counts_path = args.cache / original["counts_source"]["filename"]
    source_record = engine.acquire_counts(original["counts_url"], counts_path, args.output_dir / "counts-source.json",
                                          args.download, args.verify, original["counts_source"])
    counts, indices, schema = engine.read_count_matrix(counts_path, records, original, annotation, metadata_names)
    counts, kept, excluded = select_fixed_subset(counts, records, protocol)
    with args.fixed_samples.open(newline="") as handle:
        fixed = list(csv.DictReader(handle))
    if [row["sample_name"] for row in fixed] != [record["sample_name"] for record in kept]:
        raise engine.AnalysisError("fixed_csv", "Fixed sample CSV and retained specimens differ")
    result = engine.run_analysis(counts, kept, indices, protocol)
    if result["expected_sensitivity_fits"] != protocol["expected_sensitivity_fits"]:
        raise engine.AnalysisError("sensitivity_inventory", "Unexpected exploratory sensitivity family size")
    result.update({
        "analysis_role": protocol["analysis_role"], "confirmatory_evidence": False,
        "original_primary_outcome": "analysis_infeasible", "source_cohort_samples": len(records),
        "excluded_source_records": excluded, "source_schema": schema,
        "interpretation_limit": "Post-QC exploratory association after raw target counts and provisional independent contrary evidence were seen. This does not replace the original infeasible outcome or provide primary confirmation. All original causal and generalizability limits remain.",
        "provenance": {
            "public_exploratory_freeze_commit": args.freeze_commit,
            "public_exploratory_freeze_url": f"https://github.com/streamentry/OpenHypothesis/commit/{args.freeze_commit}",
            "original_public_freeze_commit": protocol["original_public_freeze_commit"],
            "parent_format_amendment_commit": protocol["parent_format_amendment_commit"],
            "original_result_sha256": protocol["original_result_sha256"],
            "original_execution_sha256": protocol["original_execution_sha256"],
            "protocol_sha256": engine.file_digest(args.protocol)["sha256"],
            "plan_sha256": engine.file_digest(args.plan)["sha256"],
            "fixed_samples_sha256": engine.file_digest(args.fixed_samples)["sha256"],
            "metadata": {"filename": metadata_path.name, **engine.file_digest(metadata_path)},
            "counts": source_record, "annotation_source": original["annotation_source"],
            "engine_sha256": engine.file_digest(Path(engine.__file__))["sha256"],
            "followup_runner_sha256": engine.file_digest(Path(__file__))["sha256"],
            "format_parser_sha256": engine.file_digest(ROOT / "tools/bulk_format.py")["sha256"],
            "numerical_versions": {"numpy": np.__version__, "scipy": scipy.__version__},
            "verification_tolerances": {"absolute": engine.VERIFY_ATOL, "relative": engine.VERIFY_RTOL},
        },
    })
    generated = followup_artifacts(result)
    if args.verify:
        engine.verify_artifacts(args.output_dir, generated)
        engine.verify_execution(args.output_dir, result, generated)
        verify_exploratory_role(args.output_dir, result)
        print(f"OH-0002 post-QC exploratory verification passed: {result['classification']}")
    else:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for name, text in generated.items():
            (args.output_dir / name).write_text(text)
        execution = {
            "executed_at_utc": datetime.now(timezone.utc).isoformat(),
            "command": ["python3", "tools/bulk_qc_followup.py", *(sys.argv[1:] if argv is None else argv)],
            "python": platform.python_version(), "platform": platform.platform(),
            "provenance": result["provenance"], "analysis_role": protocol["analysis_role"],
            "classification": result["classification"], "confirmatory_evidence": False,
            "output_hashes": {name: engine.file_digest(args.output_dir / name) for name in generated},
            "raw_count_matrix_redistributed": False,
        }
        (args.output_dir / "execution.json").write_text(engine.json_text(execution))
        print(f"OH-0002 post-QC exploratory result: {result['classification']}; {result['completed_sensitivity_fits']} sensitivities")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (engine.AnalysisError, OSError, ValueError, KeyError) as error:
        print(f"Post-QC exploratory execution failed: {error}", file=sys.stderr)
        sys.exit(1)
