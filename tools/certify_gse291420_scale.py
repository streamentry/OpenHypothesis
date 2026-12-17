#!/usr/bin/env python3
"""Independent exact certificate for the specific, successful OH-0002 scale construction.

Read the deposited decimal tokens as rationals. No primary reader, floating point,
logarithm, root approximation, normalization library or supplied factor is used.
"""
import argparse
import csv
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction as F
import gzip
import hashlib
import json
from math import prod
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "research/analyses/OH-0002/count-scale"
SOURCE = ROOT / "data/raw/gse291420-provenance/GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz"
N = 45
CAP = 2**31 - 1
SCALE = 10**12
A = F(100, SCALE)
R = F(1, SCALE)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def data(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
        for row in csv.reader(stream, delimiter="\t", strict=True):
            yield row


def calibrate(path, names):
    lines = data(path)
    check(next(lines) == names and len(set(names)) == N, "Column identity differs")
    units = [Decimal("Infinity")] * N
    genes = hashlib.sha256()
    seen = set()
    for i, row in enumerate(lines, start=1):
        check(len(row) == N + 1 and row[0] and row[0] not in seen, "Invalid gene or width")
        seen.add(row[0])
        genes.update((row[0] + "\n").encode())
        if i % 2:
            for j, token in enumerate(row[1:]):
                x = Decimal(token)
                if 0 < x < units[j]:
                    units[j] = x
    check(len(seen) == 51810 and genes.hexdigest() ==
          "a70c46c2af0768a87a08f151227e57195ab88d6a33a13d3236fad2f60dfb8cd1",
          "Gene order differs")
    check(all(x.is_finite() for x in units), "Missing odd-row anchor")
    return [x.as_integer_ratio() for x in units]


def nearest(p, q):
    """Exact nonnegative integer rounding and the frozen error criterion."""
    k, remainder = divmod(p, q)
    if 2 * remainder > q or (2 * remainder == q and k % 2):
        k += 1
    check(0 <= k <= CAP and (k == 0) == (p == 0) and
          abs(p - k * q) * SCALE <= (100 + k) * q, "Exact spacing check failed")
    return k


def median_power(terms, n):
    """Return s**(2*n) as a rational for odd and even numbers of references."""
    powers = sorted(F(value**n, row_product) for value, row_product in terms)
    check(powers, "No reference genes")
    return powers[(len(powers) - 1) // 2] * powers[len(powers) // 2]


def unique_bound(min_unit, min_max, n, cap):
    """See the post-outcome argument in uniqueness.md. All bounds are rational."""
    check(min_unit >= F(39, 100) and min_max >= 10, "Outside proved bounds")
    b = A / min_unit
    h = (b + R) / (1 - R)
    # q <= a + (1+r)K. The error bound divided by m is c0 + c1*K.
    c0 = ((b + R * A) / (1 - R) + A) / (1 - h)
    c1 = (R * (1 + R) / (1 - R) + R + h) / (1 - h)
    c = F(4, 10**10)
    check(max(c0, c1) < c, "Within-column residual bound failed")
    relative = c * (1 + F(1, min_max))
    check(relative < 1 and cap * relative / (1 - relative) < 1,
          "Cannot force exact integer multiples")
    check(h < 1 and ((1 + h) / (1 - h))**n < 2,
          "Cannot exclude a second normalization-equivalent matrix")


def certify(path):
    check(path.stat().st_size == 6336587 and digest(path) ==
          "ac51111d4573346d573c40209593b88915d88485079861478940b7087708f909",
          "Wrong GEO object")
    sample_map = RECORD.parent / "replication/samples.csv"
    runs_file = ROOT / "data/manifests/2026-12-13-gse291420-raw-source-feasibility.json"
    check(digest(sample_map) == "62c69915276c119fcdee0f48f00d8ff0818b7d027c3718dd126f41704c33c0c6"
          and digest(runs_file) == "6f3b93b87c813040f9f2cc17863578b3dcf9228ad0cf52d69b259e00fdc56a5f",
          "Metadata hash mismatch")
    with sample_map.open() as handle:
        samples = list(csv.DictReader(handle))
    names = [s["matrix_column"] for s in samples]
    unit_pairs = calibrate(path, names)
    units = [F(*pair) for pair in unit_pairs]
    upper = [None] * N
    lower = [(0, 1)] * N
    totals, largest, ones, positives = ([0] * N for _ in range(4))
    references = []
    fingerprint = hashlib.sha256()
    lines = data(path)
    check(next(lines) == names, "Header changed")
    for row in lines:
        ks = []
        for j, token in enumerate(row[1:]):
            num, den = Decimal(token).as_integer_ratio()
            check(num >= 0, "Negative input")
            un, ud = unit_pairs[j]
            k = nearest(num * ud, den * un)
            ks.append(k)
            if k == 0:
                continue
            totals[j] += k
            largest[j] = max(largest[j], k)
            ones[j] += int(k == 1)
            positives[j] += 1
            # |x - k/s| <= a + r*k/s iff s is in the following interval.
            # Intersect by cross multiplication, avoiding millions of roots.
            lo = (k * (SCALE - 1) * den, num * SCALE + 100 * den)
            hi = (k * (SCALE + 1) * den, num * SCALE - 100 * den)
            if lo[0] * lower[j][1] > lo[1] * lower[j][0]:
                lower[j] = lo
            if hi[1] > 0 and (upper[j] is None or hi[0] * upper[j][1] < hi[1] * upper[j][0]):
                upper[j] = hi
        fingerprint.update(("\t".join(str(k) for k in ks) + "\n").encode())
        if min(ks) > 0:
            references.append((ks, prod(ks)))
    for j, u in enumerate(units):
        power = median_power(((ks[j], product) for ks, product in references), N)
        check(upper[j] is not None and F(*lower[j])**(2*N) <= power <= F(*upper[j])**(2*N),
              f"Column {j+1} does not reproduce")
        check(max(F(0), (1 - R) / u - A)**(2*N) <= power <= ((1 + R) / u + A)**(2*N),
              f"Factor {j+1} inconsistent with inverse unit")
    unique_bound(min(units), min(largest), N, CAP)

    # Consult the first implementation's results only after computing the certificate.
    primary_path = RECORD / "results.json"
    primary = json.loads(primary_path.read_text())
    summary = primary["summary"]
    check(primary["classification"] == "full_ratio_compatible" and len(primary["columns"]) == N
          and summary["candidate_sha256"] == fingerprint.hexdigest()
          and summary["reference_rows"] == len(references), "Different candidate or verdict")
    records = json.loads(runs_file.read_text())["raw_runs"]
    lookup = {run["sra_experiment"]: run for run in records}
    check(len(lookup) == N == len({run["run_accession"] for run in records}), "Run multiplicity")
    for j, col in enumerate(primary["columns"]):
        sample = samples[j]
        run = lookup[sample["sra_experiment"]]
        check(all(run[key] == sample[key] for key in
                  ("matrix_column", "geo_accession", "biosample", "source_title"))
              and run["library_layout"] == "SINGLE", "Archive identity mismatch")
        check((names[j], totals[j], positives[j], ones[j], run["run_accession"],
               run["total_spots"], run["total_spots"] // totals[j]) ==
              tuple(col[key] for key in ("sample", "candidate_total", "positive_cells",
                                         "unit_cells", "run", "spots", "multiplier_ceiling")),
              "Column summary mismatch")
    return {
        "analysis_id": primary["analysis_id"], "role": "post_outcome_exact_check",
        "source_sha256": digest(path), "primary_results_sha256": digest(primary_path),
        "checker_sha256": digest(Path(__file__)), "candidate_sha256": fingerprint.hexdigest(),
        "exact_spacing_cells_passed": 51810 * N, "exact_forward_cells_passed": 51810 * N,
        "references": len(references), "factor_checks_passed": N,
        "minimum_unit_fraction": str(min(units)),
        "minimum_column_maximum_integer": min(largest),
        "per_sample_counts_and_run_budgets_agree": True,
        "conditional_uniqueness_within_declared_model": True,
        "integer_upper_bound": CAP, "author_pipeline_verified": False,
        "independent_biological_replication": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    target = RECORD / "exact-check.json"
    if args.record:
        check(not target.exists(), "Refusing to overwrite the original exact check")
    started = datetime.now(timezone.utc).isoformat()
    result = certify(args.source)
    if args.record:
        info = {"started_at_utc": started, "completed_at_utc": datetime.now(timezone.utc).isoformat(),
                "command": ["python3", *sys.argv], "python": platform.python_version(),
                "platform": platform.platform(), "result": result}
        with target.open("x", encoding="utf-8") as handle:
            json.dump(info, handle, indent=2)
            handle.write("\n")
    else:
        check(result == json.loads(target.read_text())["result"], "Exact certificate changed")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
