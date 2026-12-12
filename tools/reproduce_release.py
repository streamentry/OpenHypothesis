#!/usr/bin/env python3
"""Verify three OH-0002 analyses plus their separate post-outcome ratio diagnostic.

The record describes computational reproduction in this execution environment.
It is not independent biological replication, human review, or an upgraded result.
Only a new output directory outside the repository receives verification artifacts.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
FREEZES = (
    "d2a07ec2faa20723569a8ae203528f542f7f07ee",
    "88a4963790d38248f6a6a28fcc98f2a1833873ce",
    "f84049c17ef6e4d6b3365cc8f8346544575e7924",
    "b9ccd7e403fb959ef98b46ecda00e93aa4750de0",
)
ANALYSES = (
    ("original", "research/analyses/OH-0002"),
    ("supplied-value-repeat", "research/analyses/OH-0002/replication"),
    ("post-QC-exploratory", "research/analyses/OH-0002/qc-followup"),
    ("post-outcome-ratio-diagnostic", "research/analyses/OH-0002/normalization-robustness"),
)
COMMANDS = (
    ("acquire-pinned-inputs", ("tools/acquire_bulk_inputs.py", "--download")),
    ("verify-original", ("tools/bulk_analysis.py", "--protocol", "research/analyses/OH-0002/protocol-v1.1.json",
                         "--freeze-commit", FREEZES[0], "--amendment-commit", FREEZES[1], "--verify")),
    ("verify-supplied-value-repeat", ("tools/bulk_replication.py", "--freeze-commit", FREEZES[1], "--verify")),
    ("verify-post-QC-exploratory", ("tools/bulk_qc_followup.py", "--freeze-commit", FREEZES[2], "--verify")),
    ("verify-post-outcome-ratio-diagnostic", ("tools/bulk_ratio_diagnostic.py", "--freeze-commit", FREEZES[3], "--verify")),
)
OFFICIAL_ANNOTATION_MIRROR = "https://g-a8b222.dd271.03c0.data.globus.org/pub/databases/gencode/Gencode_mouse/release_M19/gencode.vM19.annotation.gtf.gz"


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def tracked_snapshot(root):
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    return {path: digest(root / path) if (root / path).is_file() else None for path in sorted(paths) if path}


def snapshot_digest(snapshot):
    return hashlib.sha256(json.dumps(snapshot, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def input_sources(root):
    protocol = json.loads((root / "research/analyses/OH-0002/protocol-v1.1.json").read_text())
    metadata = json.loads((root / "data/manifests/oh-0002-candidate.json").read_text())["metadata_sources"][0]
    repeat = json.loads((root / "research/analyses/OH-0002/replication/matrix-source.json").read_text())
    definitions = (
        ("metadata", "data/raw/OH-0002", metadata),
        ("original-counts", "data/raw/OH-0002", protocol["counts_source"]),
        ("annotation", "data/raw/OH-0002", protocol["annotation_source"]),
        ("repeat-supplied-values", "data/raw/OH-0002-replication", repeat),
    )
    sources = []
    for label, cache, source in definitions:
        filename = source["filename"]
        if not filename or Path(filename).name != filename or filename in (".", ".."):
            raise ValueError("Pinned source filename must be a plain basename")
        path = root / cache / filename
        sources.append({"id": label, "path": path.relative_to(root).as_posix(), "url": source["url"],
                        "expected_bytes": source["bytes"], "expected_sha256": source["sha256"],
                        "cached_at_start": path.exists()})
    return sources


def inspect_sources(root, sources):
    inspected = []
    for source in sources:
        path = root / source["path"]
        exists = path.is_file()
        actual_bytes = path.stat().st_size if exists else None
        actual_sha = digest(path) if exists else None
        inspected.append({**source, "actual_bytes": actual_bytes, "actual_sha256": actual_sha,
                          "verified": actual_bytes == source["expected_bytes"] and actual_sha == source["expected_sha256"]})
    return inspected


def validate_annotation_acquisition(acquisition, source):
    """Require an honest, internally consistent transport record for these pins."""
    if (not isinstance(acquisition, dict) or type(acquisition.get("schema_version")) is not int
            or acquisition.get("schema_version") != 1 or acquisition.get("status") != "verified"):
        raise ValueError("Annotation acquisition record is missing or unsuccessful")
    annotation = acquisition.get("annotation", {})
    if not isinstance(annotation, dict):
        raise ValueError("Annotation acquisition record must describe the source as an object")
    identity = {"filename": Path(source["path"]).name, "declared_url": source["url"],
                "expected_bytes": source["expected_bytes"], "expected_sha256": source["expected_sha256"],
                "cached_at_start": source["cached_at_start"]}
    expected = {"bytes": source["expected_bytes"], "sha256": source["expected_sha256"]}
    if (any(annotation.get(key) != value for key, value in identity.items()) or annotation.get("verified") is not True
            or annotation.get("cached_at_start") is not source["cached_at_start"]):
        raise ValueError("Annotation acquisition record differs from the pinned source or starting cache")
    if annotation.get("observed") != expected:
        raise ValueError("Annotation acquisition record has mismatched observed bytes or SHA-256")
    attempts = annotation.get("attempts")
    if source["cached_at_start"]:
        if annotation.get("mode") != "cached" or annotation.get("actual_url") is not None or attempts != []:
            raise ValueError("Cached annotation must not claim a newly observed download source")
        return
    allowed_urls = (source["url"], OFFICIAL_ANNOTATION_MIRROR)
    expected_order = [allowed_urls[0], allowed_urls[0], allowed_urls[1]]
    if annotation.get("mode") != "downloaded" or not isinstance(attempts, list) or not 1 <= len(attempts) <= 3:
        raise ValueError("Fresh annotation requires its bounded download-attempt record")
    for index, attempt in enumerate(attempts):
        if (not isinstance(attempt, dict) or type(attempt.get("number")) is not int
                or attempt.get("number") != index + 1 or attempt.get("requested_url") != expected_order[index]):
            raise ValueError("Annotation acquisition attempt order or endpoint is invalid")
        if index < len(attempts) - 1 and (attempt.get("status") != "failed" or attempt.get("retryable") is not True or not attempt.get("error")):
            raise ValueError("Annotation acquisition omitted a failed transient attempt")
    last = attempts[-1]
    if (last.get("status") != "verified" or last.get("actual_url") not in allowed_urls
            or annotation.get("actual_url") != last.get("actual_url") or last.get("http_status") != 200
            or last.get("observed") != expected or last.get("received_bytes") != source["expected_bytes"]):
        raise ValueError("Annotation acquisition has no matching successful official transfer")


def read_outcomes(root):
    outcomes = []
    for label, directory in ANALYSES:
        path = f"{directory}/results.json"
        result = json.loads((root / path).read_text())
        outcomes.append({"id": label, "path": path, "classification": result["classification"],
                         "samples": result["sample_count"],
                         "completed_sensitivity_fits": result["completed_sensitivity_fits"],
                         "measurement_provisional": result.get("measurement_provisional", False),
                         "confirmatory_evidence": result.get("confirmatory_evidence"),
                         "independent_raw_count_replication_gate": result.get("independent_raw_count_replication_gate"),
                         "evidence_role": result.get("evidence_role"),
                         "prior_outcomes_known": result.get("prior_outcomes_known"),
                         "new_independent_dataset": result.get("new_independent_dataset"),
                         "normalization_provenance_resolved": result.get("normalization_provenance_resolved"),
                         "raw_source_reextracted": result.get("raw_source_reextracted")})
    return outcomes


def run_command(root, phase, args):
    command = [sys.executable, *args]
    started = time.monotonic()
    completed = subprocess.run(command, cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    # Engine output is short; bound unexpected logs without uploading whole data.
    output = completed.stdout
    print(output, end="" if output.endswith("\n") else "\n", flush=True)
    return {"phase": phase, "command": command, "exit_code": completed.returncode,
            "elapsed_seconds": round(time.monotonic() - started, 3),
            "output_tail": output[-20000:], "output_truncated": len(output) > 20000}


def environment():
    versions = {}
    for package in ("numpy", "scipy"):
        try:
            versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            versions[package] = None
    return {"python": sys.version, "platform": platform.platform(), **versions}


def workflow_context():
    names = {"repository": "GITHUB_REPOSITORY", "run_id": "GITHUB_RUN_ID", "attempt": "GITHUB_RUN_ATTEMPT",
             "event": "GITHUB_EVENT_NAME", "ref": "GITHUB_REF", "sha": "GITHUB_SHA"}
    context = {name: os.environ[variable] for name, variable in names.items() if os.environ.get(variable)}
    if context.get("repository") and context.get("run_id"):
        context["run_url"] = f"https://github.com/{context['repository']}/actions/runs/{context['run_id']}"
    return context


def render_markdown(record):
    lines = ["# Published-data reproduction", "", f"**Execution status:** {record['status']}", "",
             f"Source commit: `{record.get('commit', 'unavailable')}`", "",
             "This records computational reproduction by project automation. It does not establish independent biological replication, human review or a stronger scientific result.", "",
             "| Preserved analysis or diagnostic | Classification | Animals | Sensitivity fits |", "| --- | --- | ---: | ---: |"]
    for outcome in record.get("analyses", []):
        qualifier = " (measurement provisional)" if outcome["measurement_provisional"] else ""
        if outcome["evidence_role"] == "post_outcome_exploratory_diagnostic":
            qualifier += " (post-outcome diagnostic; same cohort)"
        elif outcome["confirmatory_evidence"] is False:
            qualifier += " (exploratory)"
        lines.append(f"| {outcome['id']} | {outcome['classification']}{qualifier} | {outcome['samples']} | {outcome['completed_sensitivity_fits']} |")
    lines.extend(["", f"Fresh source cache required: `{record['require_empty_cache']}`.",
                  f"Sources absent before acquisition: `{record.get('source_cache_empty_at_start', 'not assessed')}`.",
                  f"Tracked files unchanged: `{record.get('tracked_files', {}).get('unchanged', 'not assessed')}`.", ""])
    annotation = record["annotation_acquisition"]["annotation"] if record.get("annotation_acquisition_validated") else {}
    if annotation:
        lines.extend(["## Annotation transport", "", f"Declared frozen source: `{annotation.get('declared_url')}`.", ""])
        if annotation.get("mode") == "cached":
            lines.extend(["Checksum-valid cached annotation; its earlier download source is unknown to this execution.", ""])
        elif annotation.get("actual_url"):
            lines.extend([f"Observed download source: `{annotation['actual_url']}`.", ""])
        lines.extend([f"Recorded download attempts: `{len(annotation.get('attempts', []))}`. The JSON retains the requested/final URLs and preceding failures.", ""])
    if record.get("error") or record.get("integrity_error"):
        lines.extend(["## Failure", "", "The execution did not pass. Inspect verification.json and the workflow log for the failed gate.", ""])
    lines.extend(["The JSON record contains exact source hashes, commands, exit codes, environment versions and preserved artifact hashes. Raw source matrices are excluded.", ""])
    return "\n".join(lines)


def reproduce(root, output_dir, require_empty_cache=False):
    root, output_dir = root.resolve(), output_dir.resolve()
    if output_dir == root or root in output_dir.parents:
        raise ValueError("Verification output must be outside the repository")
    output_dir.mkdir(parents=True, exist_ok=False)
    record = {"schema_version": 1, "status": "failed", "started_at_utc": utc_now(),
              "verification_scope": "project_automation_computational_reproduction",
              "independent_biological_replication": False, "human_editorial_review": False,
              "require_empty_cache": require_empty_cache, "commands": [], "sources": [],
              "environment": environment(), "workflow": workflow_context(), "freeze_commits": list(FREEZES)}
    before = None
    sources = []
    acquisition_path = output_dir / "annotation-acquisition.json"
    try:
        record["commit"] = git(root, "rev-parse", "HEAD")
        record["git_tree"] = git(root, "rev-parse", "HEAD^{tree}")
        if record["workflow"].get("sha") not in (None, record["commit"]):
            raise ValueError("Checked-out commit differs from the triggering workflow SHA")
        git(root, "diff", "--exit-code", "HEAD", "--")
        for freeze in FREEZES:
            git(root, "cat-file", "-e", f"{freeze}^{{commit}}")
        before = tracked_snapshot(root)
        if "tools/reproduce_release.py" not in before:
            raise ValueError("The verification runner must be part of the checked-out Git commit")
        for _, directory in ANALYSES:
            for name in ("results.json", "execution.json", "model-results.csv", "sample-derived.csv"):
                if not before.get(f"{directory}/{name}"):
                    raise ValueError("A published analysis artifact is missing or untracked")
        sources = input_sources(root)
        record["source_cache_empty_at_start"] = all(not item["cached_at_start"] for item in sources)
        if require_empty_cache and not record["source_cache_empty_at_start"]:
            raise ValueError("Fresh-source reproduction refuses an existing pinned input cache")
        for phase, args in COMMANDS:
            if phase == "acquire-pinned-inputs":
                args = (*args, "--record", str(acquisition_path))
            step = run_command(root, phase, args)
            record["commands"].append(step)
            if phase == "acquire-pinned-inputs" and acquisition_path.is_file():
                record["annotation_acquisition"] = json.loads(acquisition_path.read_text())
            if step["exit_code"] != 0:
                raise RuntimeError(f"{phase} failed with exit code {step['exit_code']}")
            if phase == "acquire-pinned-inputs":
                annotation_source = next(source for source in sources if source["id"] == "annotation")
                validate_annotation_acquisition(record.get("annotation_acquisition", {}), annotation_source)
                record["annotation_acquisition_validated"] = True
        record["sources"] = inspect_sources(root, sources)
        if not all(item["verified"] for item in record["sources"]):
            raise ValueError("A source file failed the final size/hash verification")
        record["analyses"] = read_outcomes(root)
        record["status"] = "verified"
    except Exception as error:
        record["error"] = f"{type(error).__name__}: {error}"
    finally:
        try:
            if sources and not record["sources"]:
                record["sources"] = inspect_sources(root, sources)
            if before is not None:
                after = tracked_snapshot(root)
                changed = {name for name in before.keys() | after.keys() if before.get(name) != after.get(name)}
                # Include index/mode differences as well as changed file bytes.
                changed.update(git(root, "diff", "--name-only", "HEAD", "--").splitlines())
                changed = sorted(changed)
                record["tracked_files"] = {"count": len(before), "unchanged": not changed,
                                           "before_snapshot_sha256": snapshot_digest(before),
                                           "after_snapshot_sha256": snapshot_digest(after), "changed_paths": changed}
                artifacts = [f"{directory}/{name}" for _, directory in ANALYSES
                             for name in ("results.json", "execution.json", "model-results.csv", "sample-derived.csv")]
                record["preserved_artifacts"] = [{"path": name, "before_sha256": before.get(name), "after_sha256": after.get(name)} for name in artifacts]
                if changed:
                    raise ValueError("Tracked repository files changed during reproduction")
                if git(root, "rev-parse", "HEAD") != record["commit"]:
                    raise ValueError("The checked-out commit changed during reproduction")
        except Exception as error:
            record["status"] = "failed"
            record["integrity_error"] = f"{type(error).__name__}: {error}"
        if record["status"] != "verified":
            # Never present outcome labels as verified after a later integrity stop.
            record.pop("analyses", None)
        record["completed_at_utc"] = utc_now()
        (output_dir / "verification.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        (output_dir / "verification.md").write_text(render_markdown(record))
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True, help="New directory outside the Git repository")
    parser.add_argument("--require-empty-cache", action="store_true", help="Fail if any of the four pinned inputs is already cached")
    args = parser.parse_args()
    try:
        record = reproduce(ROOT, args.output_dir, args.require_empty_cache)
    except (OSError, ValueError) as error:
        print(f"Cannot create verification record: {error}", file=sys.stderr)
        return 1
    print(f"Published-data reproduction: {record['status']}; record: {args.output_dir / 'verification.json'}")
    return 0 if record["status"] == "verified" else 1


if __name__ == "__main__":
    raise SystemExit(main())
