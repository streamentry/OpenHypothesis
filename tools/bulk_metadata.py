#!/usr/bin/env python3
"""Audit pinned GSE132040 metadata for the separate OH-0002 candidate.

Only public sample metadata is read. This program cannot download or open the
expression matrix, and sample identifiers are never treated as shared mouse
identifiers across organs. Fetching the pinned metadata is opt-in.
"""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import re
import sys

from tms_metadata import acquire_source


ROOT = Path(__file__).resolve().parents[1]
FILENAME = "GSE132040_MACA_Bulk_metadata.csv.gz"
URL = f"https://ftp.ncbi.nlm.nih.gov/geo/series/GSE132nnn/GSE132040/suppl/{FILENAME}"
EXPECTED_SHA256 = "d2cb023abc8399401e227da38d040a15ab4395cee10dca36a812fa59399b4430"
REQUIRED = {
    "Sample name", "source name", "characteristics: age", "characteristics: sex",
    "characteristics: developmental stage", "raw file", "BioSample",
}
IDENTIFIERS = ("Sample name", "source name", "raw file", "BioSample")
SAMPLE_PATTERN = re.compile(r"([A-P](?:[1-9]|1[0-9]|2[0-4]))_384Bulk_(Plate[1-3])_S([1-9][0-9]*)")


def validate_manifest(manifest):
    if manifest.get("schema_version") != 1 or manifest.get("hypothesis") != "OH-0002":
        raise ValueError("Expected schema_version 1 and hypothesis OH-0002")
    sources = manifest.get("metadata_sources")
    if not isinstance(sources, list) or len(sources) != 1:
        raise ValueError("Exactly one pinned bulk metadata source is required")
    source = sources[0]
    if (source.get("filename"), source.get("url"), source.get("bytes"), source.get("sha256")) != (
        FILENAME, URL, 17294, EXPECTED_SHA256
    ):
        raise ValueError("Unexpected metadata source; this audit accepts only the frozen GEO metadata")
    return source


def audit_rows(rows):
    """Check identity before counting; do not silently deduplicate specimens."""
    seen = {name: set() for name in IDENTIFIERS}
    tissues = Counter()
    liver = []
    unassigned = []
    suffix_metadata = defaultdict(set)
    suffix_examples = defaultdict(list)
    original_columns = None
    input_rows = 0
    for line, row in enumerate(rows, start=2):
        if original_columns is None:
            original_columns = list(row)
            missing = REQUIRED - set(row)
            if missing:
                raise ValueError(f"Missing metadata columns: {', '.join(sorted(missing))}")
        if None in row or any(row.get(key) is None for key in REQUIRED):
            raise ValueError(f"Malformed CSV row {line}")
        for name in IDENTIFIERS:
            value = row[name]
            if not value or value in seen[name]:
                raise ValueError(f"Missing or duplicate {name} at row {line}: {value!r}")
            seen[name].add(value)
        match = SAMPLE_PATTERN.fullmatch(row["Sample name"])
        if not match:
            raise ValueError(f"Unrecognized sample-name layout at row {line}")
        input_rows += 1
        source = row["source name"]
        if re.fullmatch(r"NA[1-9][0-9]*", source):
            unassigned.append(source)
            continue
        try:
            tissue, suffix = source.rsplit("_", 1)
        except ValueError as error:
            raise ValueError(f"Unrecognized tissue source name at row {line}") from error
        if not suffix.isdigit() or not row["characteristics: age"].isdigit():
            raise ValueError(f"Invalid source suffix or age at row {line}")
        sex = row["characteristics: sex"]
        if sex not in {"m", "f"} or row["characteristics: developmental stage"] != "months postnatal":
            raise ValueError(f"Invalid sex or age unit at row {line}")
        age = int(row["characteristics: age"])
        if age <= 0:
            raise ValueError(f"Non-positive age at row {line}")
        tissues[tissue] += 1
        suffix_metadata[suffix].add((age, sex))
        suffix_examples[suffix].append({"source_name": source, "age_months": age, "sex": sex})
        if tissue == "Liver":
            liver.append({
                "sample_name": row["Sample name"], "source_name": source,
                "age_months": age, "sex": sex, "sample_name_plate_label": match[2],
                "sra_run": row["raw file"], "biosample": row["BioSample"],
                "adult_male_candidate": sex == "m" and 3 <= age <= 27,
            })
    if not input_rows or not liver:
        raise ValueError("No rows or no liver samples found")
    liver.sort(key=lambda record: (record["age_months"], record["sex"], record["source_name"]))
    age_sex = Counter((r["age_months"], r["sex"]) for r in liver)
    age_sex_plate = Counter((r["age_months"], r["sex"], r["sample_name_plate_label"]) for r in liver)
    conflicting = sorted((s for s, metadata in suffix_metadata.items() if len(metadata) > 1), key=int)
    adult = [r for r in liver if r["adult_male_candidate"]]
    batch_fields = sorted(set(original_columns) & {"batch", "batch.id", "sequencing_batch", "library_batch"})
    return {
        "schema_version": 1,
        "hypothesis": "OH-0002",
        "audit_type": "metadata-only feasibility",
        "expression_accessed_by_this_audit": False,
        "input_rows": input_rows,
        "metadata_columns": original_columns,
        "unique_identifier_counts": {name: len(values) for name, values in seen.items()},
        "tissue_counts": dict(sorted(tissues.items())),
        "unassigned_source_names": sorted(unassigned, key=lambda name: int(name[2:])),
        "unassigned_note": "NA source labels are not assumed to identify a tissue or a known experimental control.",
        "liver_source_records": len(liver),
        "liver_age_sex_counts": [
            {"age_months": age, "sex": sex, "source_records": count}
            for (age, sex), count in sorted(age_sex.items())
        ],
        "liver_age_sex_plate_counts": [
            {"age_months": age, "sex": sex, "sample_name_plate_label": plate, "source_records": count}
            for (age, sex, plate), count in sorted(age_sex_plate.items())
        ],
        "adult_male_3_to_27_months": {
            "source_records_before_expression_qc": len(adult),
            "age_counts": dict(sorted(Counter(r["age_months"] for r in adult).items())),
            "sample_name_plate_counts": dict(sorted(Counter(r["sample_name_plate_label"] for r in adult).items())),
            "young_3_to_6_months_source_records": sum(3 <= r["age_months"] <= 6 for r in adult),
            "old_24_to_27_months_source_records": sum(24 <= r["age_months"] <= 27 for r in adult),
        },
        "identity_audit": {
            "duplicate_identifiers_detected": False,
            "global_mouse_id_column": None,
            "cross_organ_suffix_is_mouse_id": False,
            "suffixes_with_conflicting_age_or_sex_across_organs": conflicting,
            "first_conflicting_suffix_example": suffix_examples[conflicting[0]] if conflicting else [],
            "independence_note": "Unique source records alone do not prove independence. See feasibility.md for the primary paper's independent-animal design and its limitations. No cross-organ matching is allowed from numeric suffixes.",
        },
        "batch_audit": {
            "explicit_batch_columns": batch_fields,
            "plate_label_origin": "Parsed literally from the Sample name field; not a complete verified batch identifier.",
        },
        "status": "metadata_supports_conditional_bulk_analysis",
        "liver_records": liver,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "data/manifests/oh-0002-candidate.json")
    parser.add_argument("--cache", type=Path, default=ROOT / "data/raw/OH-0002")
    parser.add_argument("--output", type=Path, default=ROOT / "research/analyses/OH-0002/metadata-audit.json")
    parser.add_argument("--cohort-output", type=Path, default=ROOT / "research/analyses/OH-0002/candidate-samples.csv")
    parser.add_argument("--download", action="store_true", help="Fetch missing, pinned sample metadata only")
    args = parser.parse_args(argv)
    source = validate_manifest(json.loads(args.manifest.read_text()))
    path = acquire_source(source, args.cache, args.download)
    with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
        result = audit_rows(csv.DictReader(handle))
    result["source"] = {key: source[key] for key in ("series", "url", "bytes", "sha256")}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    args.cohort_output.parent.mkdir(parents=True, exist_ok=True)
    columns = ("sample_name", "source_name", "age_months", "sex", "sample_name_plate_label", "sra_run", "biosample")
    with args.cohort_output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(record for record in result["liver_records"] if record["adult_male_candidate"])
    count = result["adult_male_3_to_27_months"]["source_records_before_expression_qc"]
    print(f"OH-0002 metadata audit: {result['input_rows']} rows, {result['liver_source_records']} liver records")
    print(f"Adult males 3–27 months: {count} source records before expression QC; no expression opened")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Bulk metadata audit failed: {error}", file=sys.stderr)
        sys.exit(1)
