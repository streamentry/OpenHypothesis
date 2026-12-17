#!/usr/bin/env python3
"""Test a fixed count-scale representation of the GSE291420 liver deposit."""

import argparse
from array import array
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
from statistics import median
import sys

sys.dont_write_bytecode = True
import gse291420_measurement_audit as source

ROOT = source.ROOT
HERE = ROOT / "research/analyses/OH-0002/count-scale"
FREEZE = "e62601d5bdb6ce289aa16a90e2141f16371ebd71"
OUTPUTS = ("results.json", "execution.json")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inventory(samples, runs):
    """Join archives by literal identifiers. Never infer a run from column order."""
    by_column = {r["matrix_column"]: r for r in runs}
    require(len(samples) == len(by_column) == len(runs)
            and set(by_column) == {s["matrix_column"] for s in samples},
            "Missing, extra or duplicate sample")
    ordered = [by_column[s["matrix_column"]] for s in samples]
    require(len({r["run_accession"] for r in runs}) == len(runs), "Repeated run")
    for sample, run in zip(samples, ordered):
        require(all(sample[k] and sample[k] == run[k] for k in
                    ("geo_accession", "biosample", "sra_experiment", "source_title")),
                "Archive and sample identifiers disagree")
        require(run["library_layout"] == "SINGLE" and run["run_accession"]
                and type(run["total_spots"]) is int and run["total_spots"] > 0,
                "Invalid run layout or spot count")
    return ordered


def read_data(records, matrix):
    symbols = set()
    sequence = hashlib.sha256()
    rows = []
    for name, row in records:
        require(name.strip() and name not in symbols, "Empty or duplicate symbol")
        symbols.add(name)
        sequence.update((name + "\n").encode())
        require(len(row) == matrix["sample_columns"] and
                all(math.isfinite(x) and x >= 0 for x in row), "Invalid measurement")
        rows.append(array("d", row))
    require(len(rows) == matrix["gene_rows"] and
            sequence.hexdigest() == matrix["identifier_sequence_sha256"],
            "Unexpected symbol count or sequence")
    return rows


def compare(observed, expected, rule):
    diff = abs(observed - expected)
    limit = rule["absolute_tolerance"] + rule["relative_tolerance"] * abs(expected)
    return diff, diff / limit, diff <= limit


def size_factors(counts):
    """The default ratio estimator uses the median on the log scale."""
    n = len(counts[0])
    offsets = [[] for _ in range(n)]
    for row in counts:
        if 0 in row:
            continue
        logs = [math.log(value) for value in row]
        center = math.fsum(logs) / n
        for column, value in zip(offsets, logs):
            column.append(value - center)
    if not offsets[0]:
        return 0, []
    return len(offsets[0]), [math.exp(median(column)) for column in offsets]


def analyze(rows, runs, rule):
    n = len(runs)
    units = [min((row[j] for row in rows[::2] if row[j] > 0), default=None)
             for j in range(n)]
    require(None not in units, "No positive calibration entry in a sample")
    columns = [{
        "sample": run["matrix_column"], "run": run["run_accession"],
        "unit": unit, "positive_cells": 0, "unit_cells": 0,
        "odd_failures": 0, "even_failures": 0, "max_spacing_error": 0.,
        "max_spacing_error_over_limit": 0.,
    } for run, unit in zip(runs, units)]
    candidate = []
    fingerprint = hashlib.sha256()
    for index, row in enumerate(rows):
        key = "odd_failures" if index % 2 == 0 else "even_failures"
        integers = []
        for x, unit, col in zip(row, units, columns):
            q = x / unit
            require(math.isfinite(q), "Nonfinite scaled value")
            k = round(q)
            error, ratio, ok = compare(q, k, rule)
            ok = ok and 0 <= k <= rule["maximum_candidate_integer"] and (k == 0) == (x == 0)
            col["positive_cells"] += int(x > 0)
            col["unit_cells"] += int(k == 1 and ok)
            col[key] += int(not ok)
            col["max_spacing_error"] = max(col["max_spacing_error"], error)
            col["max_spacing_error_over_limit"] = max(col["max_spacing_error_over_limit"], ratio)
            integers.append(k)
        fingerprint.update(("\t".join(map(str, integers)) + "\n").encode("ascii"))
        candidate.append(integers)

    summary = {
        "rows": len(rows), "samples": n, "cells": len(rows) * n,
        "odd_cells": ((len(rows) + 1) // 2) * n, "even_cells": (len(rows) // 2) * n,
        **{key: sum(c[key] for c in columns) for key in
           ("odd_failures", "even_failures", "positive_cells", "unit_cells")},
        "max_spacing_error": max(c["max_spacing_error"] for c in columns),
        "max_spacing_error_over_limit": max(c["max_spacing_error_over_limit"] for c in columns),
        "candidate_sha256": None, "reference_rows": None, "factor_failures": None,
        "forward_failures": None, "conditional_spot_budget": None,
    }
    result = {"analysis_id": rule["id"], "classification": "spacing_rejected",
              "measurement_provisional": True, "author_pipeline_verified": False,
              "independent_replication": False, "summary": summary, "columns": columns}
    if summary["odd_failures"] or summary["even_failures"]:
        return result
    summary["candidate_sha256"] = fingerprint.hexdigest()
    for j, (col, run) in enumerate(zip(columns, runs)):
        total = sum(row[j] for row in candidate)
        spots = run["total_spots"]
        col.update(candidate_total=total, spots=spots, multiplier_ceiling=spots // total)
    summary["conditional_spot_budget"] = {
        "candidate_total": sum(c["candidate_total"] for c in columns),
        "spots": sum(c["spots"] for c in columns),
        "exceeds": sum(c["multiplier_ceiling"] == 0 for c in columns),
        "one_only": sum(c["multiplier_ceiling"] == 1 for c in columns),
        "two_or_more": sum(c["multiplier_ceiling"] >= 2 for c in columns),
    }
    references, factors = size_factors(candidate)
    summary["reference_rows"] = references
    if not references:
        result["classification"] = "no_reference_rows"
        return result
    for j, (col, factor) in enumerate(zip(columns, factors)):
        reciprocal = 1 / col["unit"]
        diff, ratio, ok = compare(factor, reciprocal, rule)
        col.update(inverse_unit=reciprocal, predicted_factor=factor,
                   factor_error=diff, factor_error_over_limit=ratio, factor_passed=ok,
                   forward_failures=0, max_forward_error=0., max_forward_error_over_limit=0.)
        for row, integers in zip(rows, candidate):
            error, scaled, within = compare(row[j], integers[j] / factor, rule)
            col["forward_failures"] += int(not within)
            col["max_forward_error"] = max(col["max_forward_error"], error)
            col["max_forward_error_over_limit"] = max(col["max_forward_error_over_limit"], scaled)
    summary.update(factor_failures=sum(not c["factor_passed"] for c in columns),
                   forward_failures=sum(c["forward_failures"] for c in columns),
                   max_factor_error=max(c["factor_error"] for c in columns),
                   max_factor_error_over_limit=max(c["factor_error_over_limit"] for c in columns),
                   max_forward_error=max(c["max_forward_error"] for c in columns),
                   max_forward_error_over_limit=max(c["max_forward_error_over_limit"] for c in columns))
    result["classification"] = ("spacing_only" if summary["factor_failures"]
                                or summary["forward_failures"] else "full_ratio_compatible")
    return result


def now():
    return datetime.now(timezone.utc).isoformat()


def run(args):
    targets = [HERE / name for name in OUTPUTS]
    if args.record and any(p.exists() or p.is_symlink() for p in targets):
        raise ValueError("Original output already exists. Use --verify.")
    plan, protocol = HERE / "plan.md", HERE / "protocol.json"
    started = now()
    source.check_freeze(FREEZE, paths=[plan, protocol])
    rule = json.loads(protocol.read_text())
    for path, expected in rule["pinned_sha256"].items():
        require(source.digest(ROOT / path)["sha256"] == expected, f"Changed input {path}")
    spec = json.loads((ROOT / rule["source_protocol"]).read_text())
    samples = ROOT / rule["sample_map"]
    names = source.read_samples(samples, spec)
    with samples.open(encoding="utf-8", newline="") as handle:
        runs = inventory(list(csv.DictReader(handle)),
                         json.loads((ROOT / rule["run_inventory"]).read_text())["raw_runs"])
    matrix = spec["matrix"]
    require((matrix["gene_rows"], matrix["sample_columns"], matrix["cell_count"]) ==
            (rule["rows"], rule["samples"], rule["cells"]), "Frozen dimensions disagree")
    path, identity = source.acquire(spec["sources"]["geo"], args.cache, args.download)
    inputs = {"freeze_commit": FREEZE, "plan": source.digest(plan),
              "protocol": source.digest(protocol), "source": identity,
              "pinned_files": rule["pinned_sha256"], "engine": source.digest(__file__)}
    if args.verify:
        record = json.loads(targets[1].read_text())
        require(record["inputs"] == inputs and source.digest(targets[0]) == record["results"],
                "Recorded provenance or results changed")
    rows = read_data(source.geo_rows(path, names), matrix)
    result = analyze(rows, runs, rule)
    require(source.digest(path)["sha256"] == identity["sha256"], "Source changed during calculation")
    if args.record:
        with targets[0].open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(source.json_text(result))
        record = {"analysis_id": rule["id"], "started_at_utc": started, "completed_at_utc": now(),
                  "command": ["python3", *sys.argv], "python": platform.python_version(),
                  "platform": platform.platform(), "inputs": inputs,
                  "results": source.digest(targets[0]), "classification": result["classification"],
                  "cache": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else path.name,
                  "status": "draft", "prior_same_cohort_outcomes_known": True}
        with targets[1].open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(source.json_text(record))
    else:
        require(record["analysis_id"] == result["analysis_id"] and
                record["classification"] == result["classification"], "Decision mismatch")
        require(json.loads(targets[0].read_text()) == result,
                "Exact numerical replay differs. Check the recorded runtime and math library.")
    print(source.json_text({"classification": result["classification"], **result["summary"]}), end="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--record", action="store_true", help="Write original results once")
    mode.add_argument("--verify", action="store_true", help="Compare with archived results read-only")
    parser.add_argument("--cache", type=Path, default=ROOT / "data/raw/gse291420-provenance")
    parser.add_argument("--download", action="store_true", help="Acquire a missing pinned file")
    try:
        run(parser.parse_args())
        return 0
    except (ValueError, OSError, EOFError, KeyError, csv.Error, ArithmeticError) as error:
        print(f"input_gate_failed or replay failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
