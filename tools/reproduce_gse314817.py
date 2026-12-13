#!/usr/bin/env python3
"""Reproduce both preserved GSE314817 records using one checksum-pinned cache.

The original integer-gate stop and its fractional-count amendment are two
records on the same animals, not independent biological replications. Only a
new directory outside the repository receives verification.json/md. The
historical four-analysis reproduction runner is not changed or invoked.
"""

import argparse
import json
from pathlib import Path
import sys

from reproduce_release import (
    digest, environment, git, run_command, snapshot_digest, tracked_snapshot,
    utc_now, workflow_context,
)


ROOT = Path(__file__).resolve().parents[1]
RUNNER = "tools/reproduce_gse314817.py"
FREEZES = {
    "integer_protocol": "9a854fd62ae933a5846ab63b960d0c0c3d4b9ce2",
    "preserved_integer_stop": "80e67b37c98980dc21baa283159faf229eb22cd3",
    "fractional_protocol": "05374881d05ae0d975b42ea3a2dc2743aaaee014",
}
ANALYSES = (
    ("v1-integer-input-stop", "research/analyses/OH-0002/gse314817-descriptive"),
    ("v1.1-fractional-count-amendment", "research/analyses/OH-0002/gse314817-fractional-descriptive"),
)
ARTIFACT_NAMES = ("results.json", "sample-derived.csv", "cohort-summaries.csv", "model-results.csv", "execution.json", "counts-source.json")
SCIENTIFIC_PATHS = tuple(f"{directory}/{name}" for _, directory in ANALYSES for name in ARTIFACT_NAMES)
SOURCE = {
    "filename": "GSE314817_mouse_raw_counts_wo_muscle.txt.gz",
    "url": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE314nnn/GSE314817/suppl/GSE314817_mouse_raw_counts_wo_muscle.txt.gz",
    "bytes": 80287289,
    "sha256": "8ce8d807e0bf76afc740a5459e2f473c33ca49bc5e7ea5c2bae6cf3658e0c338",
}
SOURCE_PATH = "data/raw/GSE314817/" + SOURCE["filename"]
COMMANDS = (
    ("verify-preserved-integer-stop", ("tools/gse314817_descriptive.py", "--freeze-commit", FREEZES["integer_protocol"],
                                       "--matrix", SOURCE_PATH, "--verify", "--download")),
    ("verify-fractional-amendment", ("tools/gse314817_fractional_descriptive.py", "--freeze-commit", FREEZES["fractional_protocol"],
                                    "--matrix", SOURCE_PATH, "--verify")),
)
EXPECTED_RUNTIME = {"python": "3.12.16", "numpy": "2.3.5", "scipy": "1.17.0"}
ALLOWED_CLASSIFICATIONS = {
    "descriptive_check_infeasible", "descriptive_sensitivity_family_incomplete",
    "uniformly_positive_descriptive_direction", "uniformly_negative_descriptive_direction",
    "mixed_or_numerically_zero_descriptive_direction",
}


def scientific_snapshot(root, tracked):
    snapshot = {}
    for relative in SCIENTIFIC_PATHS:
        path = root / relative
        exists = path.is_file()
        snapshot[relative] = {"tracked": relative in tracked, "exists": exists,
                              "bytes": path.stat().st_size if exists else None,
                              "sha256": digest(path) if exists else None}
    return snapshot


def check_source_manifests(root):
    for _, directory in ANALYSES:
        record = json.loads((root / directory / "counts-source.json").read_text())
        if record.get("identity") != SOURCE or record.get("upstream_matrix_redistributed") is not False:
            raise ValueError("Both tracked source manifests must identify the same pinned source without redistribution")


def inspect_source(root, cached_at_start):
    path = root / SOURCE_PATH
    exists = path.is_file()
    observed = {"bytes": path.stat().st_size, "sha256": digest(path)} if exists else None
    return {"path": SOURCE_PATH, "expected": SOURCE, "cached_at_start": cached_at_start,
            "observed": observed,
            "verified": observed == {key: SOURCE[key] for key in ("bytes", "sha256")}}


def read_outcomes(root):
    outcomes = []
    for label, directory in ANALYSES:
        result = json.loads((root / directory / "results.json").read_text())
        if result.get("classification") not in ALLOWED_CLASSIFICATIONS:
            raise ValueError("A recorded outcome is not one of the fixed descriptive classifications")
        if (result.get("sample_count") != 51 or type(result.get("completed_model_fits")) is not int
                or not 0 <= result["completed_model_fits"] <= 14):
            raise ValueError("A recorded cohort or model count differs from the fixed family")
        for key in ("strict_cohort_screen_passed", "inferential_intervals_or_p_values", "confirmatory_evidence"):
            if result.get(key) is not False:
                raise ValueError(f"A fixed evidence limit changed: {key}")
        if label == "v1-integer-input-stop" and (result["classification"] != "descriptive_check_infeasible" or result["completed_model_fits"] != 0):
            raise ValueError("The original integer-gate stop was not preserved")
        if label == "v1.1-fractional-count-amendment" and result.get("is_new_cohort_relative_to_parent") is not False:
            raise ValueError("The amendment must retain its same-cohort relationship")
        outcomes.append({"id": label, "path": f"{directory}/results.json",
                         "classification": result["classification"], "samples": result["sample_count"],
                         "completed_model_fits": result["completed_model_fits"], "expected_model_records": 14,
                         "measurement": result.get("measurement"), "strict_cohort_screen_passed": False,
                         "inferential_intervals_or_p_values": False, "confirmatory_evidence": False})
    return outcomes


def render_markdown(record):
    lines = ["# GSE314817 computational reproduction", "", f"**Execution status:** {record['status']}", "",
             f"Checked-out commit: `{record.get('commit', 'unavailable')}`.", "",
             "This checks two preserved records on the same animals. It is not independent biological replication, human review, an age-causal result or a stronger scientific classification.", "",
             "| Preserved record | Classification | Animals | Completed model fits |", "| --- | --- | ---: | ---: |"]
    for outcome in record.get("analyses", []):
        lines.append(f"| {outcome['id']} | {outcome['classification']} | {outcome['samples']} | {outcome['completed_model_fits']} / 14 |")
    lines.extend(["", "## Verifier processes", "", "| Process | Execution status | Exit code |", "| --- | --- | ---: |"])
    for step in record["commands"]:
        lines.append(f"| {step['phase']} | {step['status']} | {step['exit_code'] if step['exit_code'] is not None else 'Not run'} |")
    lines.extend(["", "## Pinned source and history", "", f"Source object: `{SOURCE['filename']}`.",
                  f"Compressed bytes: `{SOURCE['bytes']}`; SHA-256: `{SOURCE['sha256']}`.", ""])
    for label, commit in FREEZES.items():
        lines.append(f"- {label}: `{commit}`")
    lines.extend(["", f"Fresh cache required: `{record['require_empty_cache']}`; canonical cache absent at start: `{record.get('source_cache_empty_at_start', 'not assessed')}`.",
                  f"Final source identity verified: `{record.get('source', {}).get('verified', False)}`.",
                  f"All 12 scientific records unchanged: `{record.get('scientific_records_unchanged', 'not assessed')}`.",
                  f"Tracked repository files unchanged: `{record.get('tracked_files', {}).get('unchanged', 'not assessed')}`.",
                  f"Staged content matches HEAD before/after: `{record.get('index_matches_head_before', 'not assessed')}` / `{record.get('index_matches_head_after', 'not assessed')}`.", ""])
    if record.get("workflow", {}).get("run_url"):
        lines.extend([f"[Workflow run]({record['workflow']['run_url']})", ""])
    if record["status"] != "verified":
        lines.extend(["## Verification failure", "", "This execution did not verify both records. The JSON retains the failed gate, child exit codes and integrity evidence; unexecuted processes are explicitly marked.", ""])
    lines.extend(["A successful replay includes preserving the original infeasible integer-gate result. Both analyses retain the failed age/collection-cohort screen and have no confidence intervals or p-values.", "",
                  "verification.json contains exact before/after hashes for all 12 scientific files, tracked-tree snapshot hashes, runtime versions and command logs. No upstream matrix is uploaded.", ""])
    return "\n".join(lines)


def reproduce(root, output_dir, require_empty_cache=False):
    root, output_dir = Path(root).resolve(), Path(output_dir).resolve()
    if output_dir == root or root in output_dir.parents:
        raise ValueError("Verification output must be a new directory outside the repository")
    output_dir.mkdir(parents=True, exist_ok=False)
    runtime = environment()
    record = {"schema_version": 1, "status": "failed", "started_at_utc": utc_now(),
              "verification_scope": "two_preserved_same_cohort_computational_records",
              "independent_biological_replication": False, "human_editorial_review": False,
              "strict_cohort_screen_passed": False, "confirmatory_evidence": False,
              "require_empty_cache": require_empty_cache, "environment": runtime,
              "workflow": workflow_context(), "freeze_commits": FREEZES,
              "expected_source": {"path": SOURCE_PATH, **SOURCE},
              "commands": [{"phase": phase, "command": [sys.executable, *arguments], "status": "not_run", "exit_code": None} for phase, arguments in COMMANDS]}
    before = None
    before_science = None
    cached_at_start = None
    try:
        record["commit"] = git(root, "rev-parse", "HEAD")
        record["git_tree"] = git(root, "rev-parse", "HEAD^{tree}")
        before = tracked_snapshot(root)
        before_science = scientific_snapshot(root, before)
        for path in (RUNNER, "tools/reproduce_release.py", *(arguments[0] for _, arguments in COMMANDS)):
            if not before.get(path):
                raise ValueError("The runner, shared helpers and both engines must be tracked in the checked-out commit")
        if any(not item["tracked"] or not item["exists"] for item in before_science.values()):
            raise ValueError("A required scientific artifact is missing or untracked")
        if record["workflow"].get("sha") not in (None, record["commit"]):
            raise ValueError("Checked-out commit differs from the triggering workflow SHA")
        git(root, "diff", "--exit-code", "HEAD", "--")
        record["index_matches_head_before"] = False
        git(root, "diff", "--cached", "--exit-code", "HEAD", "--")
        record["index_matches_head_before"] = True
        for commit in FREEZES.values():
            git(root, "cat-file", "-e", f"{commit}^{{commit}}")
        actual_runtime = {"python": runtime.get("python", "").split()[0] if runtime.get("python") else None,
                          "numpy": runtime.get("numpy"), "scipy": runtime.get("scipy")}
        if actual_runtime != EXPECTED_RUNTIME:
            raise ValueError("Reproduction requires the exact frozen Python/NumPy/SciPy versions")
        check_source_manifests(root)
        source_path = root / SOURCE_PATH
        cached_at_start = source_path.exists() or source_path.is_symlink()
        record["source_cache_empty_at_start"] = not cached_at_start
        if require_empty_cache and cached_at_start:
            raise ValueError("Fresh-source reproduction refuses an existing canonical cache")
        for index, (phase, arguments) in enumerate(COMMANDS):
            step = run_command(root, phase, arguments)
            step["status"] = "passed" if type(step.get("exit_code")) is int and step["exit_code"] == 0 else "failed"
            record["commands"][index] = step
            if step["status"] != "passed":
                raise RuntimeError(f"{phase} failed with exit code {step.get('exit_code')}")
        record["source"] = inspect_source(root, cached_at_start)
        if not record["source"]["verified"]:
            raise ValueError("The shared source cache failed final size/SHA-256 verification")
        record["analyses"] = read_outcomes(root)
        record["status"] = "verified"
    except Exception as error:
        record["error"] = f"{type(error).__name__}: {error}"
    finally:
        try:
            if cached_at_start is not None and "source" not in record:
                record["source"] = inspect_source(root, cached_at_start)
            if before is not None:
                after = tracked_snapshot(root)
                after_science = scientific_snapshot(root, after)
                changes = {path for path in before.keys() | after.keys() if before.get(path) != after.get(path)}
                changes.update(git(root, "diff", "--name-only", "HEAD", "--").splitlines())
                index_changes = git(root, "diff", "--cached", "--name-only", "HEAD", "--").splitlines()
                changes.update(index_changes)
                record["index_matches_head_after"] = not index_changes
                current_commit = git(root, "rev-parse", "HEAD")
                unchanged = not changes and current_commit == record["commit"]
                record["tracked_files"] = {"count_before": len(before), "count_after": len(after), "unchanged": unchanged,
                                           "before_snapshot_sha256": snapshot_digest(before), "after_snapshot_sha256": snapshot_digest(after),
                                           "changed_paths": sorted(changes), "index_changed_paths": sorted(index_changes),
                                           "commit_after": current_commit}
                record["scientific_records"] = [{"path": path, "before": before_science[path], "after": after_science[path],
                                                  "unchanged": before_science[path] == after_science[path]} for path in SCIENTIFIC_PATHS]
                record["scientific_records_unchanged"] = all(item["unchanged"] for item in record["scientific_records"])
                if not unchanged or not record["scientific_records_unchanged"]:
                    raise ValueError("Tracked files, scientific records or checked-out commit changed during reproduction")
        except Exception as error:
            record["status"] = "failed"
            record["integrity_error"] = f"{type(error).__name__}: {error}"
        if record["status"] != "verified":
            record.pop("analyses", None)
        record["completed_at_utc"] = utc_now()
        for filename, content in (("verification.json", json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n"),
                                  ("verification.md", render_markdown(record))):
            with (output_dir / filename).open("x", encoding="utf-8", newline="") as handle:
                handle.write(content)
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True, help="New directory outside the repository")
    parser.add_argument("--require-empty-cache", action="store_true", help="Require the canonical shared source cache to be absent initially")
    args = parser.parse_args(argv)
    try:
        record = reproduce(ROOT, args.output_dir, args.require_empty_cache)
    except (OSError, ValueError) as error:
        print(f"Cannot create verification record: {error}", file=sys.stderr)
        return 1
    print(f"GSE314817 reproduction: {record['status']}; record: {args.output_dir / 'verification.json'}")
    return 0 if record["status"] == "verified" else 1


if __name__ == "__main__":
    raise SystemExit(main())
