#!/usr/bin/env python3
"""Replay the measurement audit without requiring the original Python patch.

Read-only and offline. Only runtime-version equality is waived; source,
implementation, freeze, verdict, every count, and serialized numerical
summaries must still match exactly. No new comparison tolerance is introduced.
The original engine and execution record are preserved byte-for-byte.
"""

import sys

sys.dont_write_bytecode = True

import argparse
import json
from pathlib import Path
import platform

import gse291420_measurement_audit as audit


def require_identity_except_python(current, original):
    if not isinstance(current.get("python"), str) or not isinstance(original.get("python"), str):
        raise audit.AuditError("verification", "Both original and current Python versions must be recorded")
    current_identity = {key: value for key, value in current.items() if key != "python"}
    original_identity = {key: value for key, value in original.items() if key != "python"}
    if current_identity != original_identity:
        raise audit.AuditError("verification", "Source, engine, freeze or other non-runtime provenance differs")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-commit", required=True)
    parser.add_argument("--cache", type=Path, default=audit.ROOT / "data/raw/gse291420-provenance")
    parser.add_argument("--output-dir", type=Path, default=audit.ANALYSIS)
    args = parser.parse_args(argv)

    paths_to_preserve = [args.output_dir / name for name in audit.OUTPUTS]
    before = {path.name: audit.digest(path) for path in paths_to_preserve}
    execution = json.loads((args.output_dir / "execution.json").read_text())
    original = execution["provenance"]
    audit.check_freeze(args.freeze_commit)
    protocol = json.loads(audit.PROTOCOL.read_text())
    audit.validate_protocol(protocol)
    current_python = platform.python_version()
    provenance = {
        "public_freeze_commit": args.freeze_commit,
        "public_freeze_url": f"https://github.com/streamentry/OpenHypothesis/commit/{args.freeze_commit}",
        "public_visibility_attested_by_caller": True,
        "plan_sha256": audit.digest(audit.PLAN)["sha256"],
        "protocol_sha256": audit.digest(audit.PROTOCOL)["sha256"],
        "sample_map_sha256": audit.digest(audit.SAMPLES)["sha256"],
        "engine_sha256": audit.digest(audit.__file__)["sha256"],
        "python": current_python, "arithmetic": "IEEE-754 binary64", "sources": {},
    }
    # Reject a changed implementation/freeze before parsing expression values.
    known_current = {key: value for key, value in provenance.items() if key != "sources"}
    known_original = {key: value for key, value in original.items() if key != "sources"}
    require_identity_except_python(known_current, known_original)

    result = {"schema_version": 1, "analysis_id": protocol["analysis_id"], "protocol_version": 1,
              "post_outcome_source_audit": True, "independent_biological_replication": False,
              "age_models_fitted": 0, "ratio_outcomes_computed": False,
              "numeric_policy": protocol["numeric_policy"]}
    samples = audit.read_samples(audit.SAMPLES, protocol)
    source_paths = {}
    for key in ("geo", "table_s1"):
        path, identity = audit.acquire(protocol["sources"][key], args.cache, download=False)
        source_paths[key] = path
        provenance["sources"][key] = identity
    require_identity_except_python(provenance, original)

    comparison, columns = audit.compare_rows(
        audit.geo_rows(source_paths["geo"], samples),
        audit.workbook_rows(source_paths["table_s1"], samples, protocol["sources"]["table_s1"]),
        samples, protocol["matrix"], protocol["numeric_policy"],
    )
    result.update(comparison)
    # This is the original execution's provenance, not a claim that today's
    # runtime is the old one. Both actual versions are printed below. All
    # non-runtime identity fields were recomputed and checked above.
    result["provenance"] = original
    generated = audit.comparison_artifacts(result, columns)
    audit.verify_outputs(args.output_dir, generated, original)
    after = {path.name: audit.digest(path) for path in paths_to_preserve}
    if after != before:
        raise audit.AuditError("verification", "A recorded artifact changed during read-only replay")
    print(audit.json_text({
        "verification": "exact_scientific_outputs_match",
        "decision": result["decision"],
        "original_python": original["python"],
        "current_python": current_python,
        "original_platform": execution["platform"],
        "current_platform": platform.platform(),
        "runtime_version_equality_required": False,
        "source_engine_and_freeze_identity_match": True,
        "numerical_summary_equality": "exact; no additional tolerance",
        "original_artifacts_unchanged": True,
    }), end="")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (audit.AuditError, OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"Measurement audit replay failed: {error}", file=sys.stderr)
        sys.exit(1)
