#!/usr/bin/env python3
"""Audit OH-0001 eligibility from pinned GEO cell metadata; never read expression.

Python standard library only. Fetching is opt-in. The output is a feasibility
audit, not a Cd38 analysis, and unique mouse IDs do not prove independence.
"""

import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"index", "age", "cell_ontology_class", "method", "mouse.id", "sex", "subtissue", "tissue"}
MACROPHAGE_LABELS = ("Kupffer cell",)
TARGET_AGES = ("3m", "24m")
MISSING = {"", "nan", "NA", "None"}
EXPECTED_ACCESSIONS = {"droplet": "GSM4505404", "facs": "GSM4505405"}


def validate_manifest(manifest):
    """Require this audit's two known assay sources before producing a result."""
    if not isinstance(manifest, dict) or type(manifest.get("schema_version")) is not int or manifest["schema_version"] != 1:
        raise ValueError("Manifest must use schema_version 1")
    if manifest.get("hypothesis") != "OH-0001":
        raise ValueError("Manifest must identify hypothesis OH-0001")
    sources = manifest.get("metadata_sources")
    if not isinstance(sources, list) or len(sources) != 2:
        raise ValueError("Manifest requires exactly two metadata sources: droplet and facs")
    seen = set()
    for source in sources:
        if not isinstance(source, dict):
            raise ValueError("Each metadata source must be an object")
        assay = source.get("assay")
        if not isinstance(assay, str) or assay not in EXPECTED_ACCESSIONS or assay in seen:
            raise ValueError("Metadata sources must contain each expected assay exactly once")
        seen.add(assay)
        accession = EXPECTED_ACCESSIONS[assay]
        filename = f"{accession}_tabula-muris-senis-{assay}-official-raw-obj-metadata.csv.gz"
        expected_url = f"https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM4505nnn/{accession}/suppl/{filename}"
        if source.get("accession") != accession or source.get("filename") != filename or source.get("url") != expected_url:
            raise ValueError(f"Unexpected accession, filename, or metadata URL for {assay}")
        if type(source.get("bytes")) is not int or source["bytes"] <= 0:
            raise ValueError(f"A positive pinned byte count is required for {assay}")
        if not isinstance(source.get("sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", source["sha256"]):
            raise ValueError(f"A lowercase SHA-256 checksum is required for {assay}")


def verify_file(path, source):
    """Reject changed or incomplete source files before parsing."""
    digest = hashlib.sha256()
    size = 0
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    if size != source["bytes"] or digest.hexdigest() != source["sha256"]:
        raise ValueError(f"Source size/SHA256 mismatch: {path}")


def acquire_source(source, cache, download=False):
    filename = source["filename"]
    if Path(filename).name != filename:
        raise ValueError("Manifest filename must be a basename")
    path = Path(cache) / filename
    if not path.exists():
        if not download:
            raise FileNotFoundError(f"Missing {path}; use --download to fetch pinned metadata")
        if not source["url"].startswith("https://ftp.ncbi.nlm.nih.gov/geo/"):
            raise ValueError("Metadata download URL must be an HTTPS GEO file")
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".part")
        try:
            with urlopen(source["url"], timeout=30) as response, temporary.open("wb") as output:
                received = 0
                while chunk := response.read(1024 * 1024):
                    received += len(chunk)
                    if received > source["bytes"]:
                        raise ValueError("Downloaded file exceeds pinned size")
                    output.write(chunk)
            verify_file(temporary, source)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    verify_file(path, source)
    return path


def audit_rows(rows, assay, tissue="Liver", macrophage_labels=MACROPHAGE_LABELS):
    """Keep every target-tissue mouse record, including zero macrophages.

    Labels match exactly. Unspecified myeloid leukocytes are not silently
    counted as macrophages. Batch is reported only if an explicit field exists.
    """
    seen = set()
    mouse_metadata = {}
    grouped = {}
    columns = None
    target_cells = 0
    all_rows = 0
    for row_number, row in enumerate(rows, start=2):
        if columns is None:
            columns = set(row)
            missing = REQUIRED - columns
            if missing:
                raise ValueError(f"Missing metadata columns: {', '.join(sorted(missing))}")
        if None in row or any(row.get(key) is None for key in REQUIRED):
            raise ValueError(f"Malformed CSV row {row_number}")
        barcode = row["index"]
        if barcode in MISSING or barcode in seen:
            raise ValueError(f"Missing or duplicate cell barcode at row {row_number}: {barcode}")
        seen.add(barcode)
        if row["method"] != assay:
            raise ValueError(f"Unexpected assay at row {row_number}: {row['method']}")
        all_rows += 1
        if row["tissue"] != tissue:
            continue
        target_cells += 1
        mouse = row["mouse.id"]
        if mouse in MISSING or not re.fullmatch(r"\d+m", row["age"]) or row["sex"] not in {"male", "female"}:
            raise ValueError(f"Missing/invalid mouse, age, or sex at row {row_number}")
        metadata = (row["age"], row["sex"])
        if mouse in mouse_metadata and mouse_metadata[mouse] != metadata:
            raise ValueError(f"Conflicting age/sex metadata for mouse ID {mouse}")
        mouse_metadata[mouse] = metadata
        record = grouped.setdefault(mouse, {
            "mouse_id": mouse, "age": row["age"], "sex": row["sex"],
            "total_cells": 0, "macrophage_cells": 0,
            "annotation_counts": Counter(), "subtissue_counts": Counter(),
            "ambiguous_or_pooled_id": bool(re.search(r"[/+,]", mouse)),
        })
        record["total_cells"] += 1
        record["macrophage_cells"] += int(row["cell_ontology_class"] in macrophage_labels)
        record["annotation_counts"][row["cell_ontology_class"]] += 1
        record["subtissue_counts"][row["subtissue"]] += 1
    if not all_rows:
        raise ValueError("Empty metadata file")
    if not target_cells:
        raise ValueError(f"No cells for tissue {tissue}")

    records = []
    for mouse in sorted(grouped, key=lambda mid: (int(grouped[mid]["age"][:-1]), mid)):
        record = grouped[mouse]
        record["annotation_counts"] = dict(sorted(record["annotation_counts"].items()))
        record["subtissue_counts"] = dict(sorted(record["subtissue_counts"].items()))
        records.append(record)

    blockers = []
    cohorts = {}
    for age in TARGET_AGES:
        cohort = [r for r in records if r["age"] == age]
        cohorts[age] = {
            "mouse_id_records": len(cohort),
            "sex_by_mouse_id": dict(sorted(Counter(r["sex"] for r in cohort).items())),
            "total_cells": sum(r["total_cells"] for r in cohort),
            "macrophage_cells": sum(r["macrophage_cells"] for r in cohort),
            "below_20_macrophages": [r["mouse_id"] for r in cohort if r["macrophage_cells"] < 20],
            "ambiguous_or_pooled_ids": [r["mouse_id"] for r in cohort if r["ambiguous_or_pooled_id"]],
        }
        if len(cohort) < 4:
            blockers.append(f"{age}: {len(cohort)} mouse-ID records; fewer than four independent mouse observations are available")
        if cohorts[age]["below_20_macrophages"]:
            blockers.append(f"{age}: one or more retained mouse records have fewer than 20 exactly annotated macrophages")
        if cohorts[age]["ambiguous_or_pooled_ids"]:
            blockers.append(f"{age}: pooled/ambiguous mouse ID must not be split into independent replicates")

    batch_columns = sorted((columns or set()) & {"batch", "batch.id", "sequencing_batch", "library_batch"})
    return {
        "assay": assay, "tissue": tissue,
        "input_rows": all_rows, "tissue_rows": target_cells,
        "metadata_columns": sorted(columns or []),
        "macrophage_labels_exact": list(macrophage_labels),
        "independence_verified": False,
        "independence_note": "Mouse-ID counts are metadata records, not proof of biological independence. Assays are never pooled.",
        "explicit_batch_columns": batch_columns,
        "batch_audit": "not established; absence of a batch field is not evidence of one batch",
        "cohorts": cohorts, "mouse_records": records,
        "eligibility": "infeasible" if blockers else "requires_design_review",
        "blockers": blockers,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "data/manifests/oh-0001.json")
    parser.add_argument("--cache", type=Path, default=ROOT / "data/raw/OH-0001")
    parser.add_argument("--output", type=Path, default=ROOT / "research/analyses/OH-0001/metadata-audit.json")
    parser.add_argument("--download", action="store_true", help="Fetch missing, checksum-pinned GEO metadata")
    args = parser.parse_args(argv)
    manifest = json.loads(args.manifest.read_text())
    validate_manifest(manifest)
    audits = []
    for source in manifest["metadata_sources"]:
        path = acquire_source(source, args.cache, args.download)
        with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
            result = audit_rows(csv.DictReader(handle), source["assay"])
        result["source"] = {key: source[key] for key in ("accession", "url", "bytes", "sha256")}
        audits.append(result)
    output = {
        "schema_version": 1,
        "hypothesis": "OH-0001", "plan_version": "0.1",
        "audit_type": "metadata-only feasibility", "expression_accessed": False,
        "minimum_mice_per_age_arm": 4, "minimum_macrophages_per_mouse": 20,
        "age_contrast": list(TARGET_AGES),
        "status": "infeasible" if all(a["eligibility"] == "infeasible" for a in audits) else "requires_design_review",
        "assays": audits,
        "interpretation": "Failure of dataset eligibility does not support or refute the biological hypothesis. Do not run the primary effect or relax the original criteria after this audit.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(f"OH-0001 metadata audit: {output['status']}; no expression matrix accessed")
    for audit in audits:
        counts = ", ".join(f"{age}={audit['cohorts'][age]['mouse_id_records']} mouse-ID records" for age in TARGET_AGES)
        print(f"{audit['assay']}: {counts}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as error:
        print(f"Metadata audit failed: {error}", file=sys.stderr)
        sys.exit(1)
