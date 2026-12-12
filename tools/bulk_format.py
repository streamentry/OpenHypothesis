#!/usr/bin/env python3
"""Audit GSE132040 identifiers against GENCODE M19 without parsing counts.

This reads the count-file header and the first CSV field of each later line.
It does not inspect, convert, summarize or report numeric expression fields.
"""

from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data/raw/OH-0002"
DIRECTORY = ROOT / "research/analyses/OH-0002"
ANNOTATION_URL = "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_mouse/release_M19/gencode.vM19.annotation.gtf.gz"
SUFFIX = ".gencode.vM19"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return {"bytes": path.stat().st_size, "sha256": h.hexdigest()}


def read_annotation(path):
    by_id, by_symbol = defaultdict(set), defaultdict(set)
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 9 or fields[2] != "gene":
                continue
            identifier = re.search(r'gene_id "([^"]+)"', fields[8])
            symbol = re.search(r'gene_name "([^"]+)"', fields[8])
            if identifier is None or symbol is None:
                raise ValueError("Gene record lacks gene_id or gene_name")
            stable_id = re.sub(r"\.[0-9]+$", "", identifier[1])
            by_id[stable_id].add(symbol[1])
            by_symbol[symbol[1]].add(stable_id)
    if not by_id:
        raise ValueError("Annotation contains no genes")
    return by_id, by_symbol


def main():
    protocol = json.loads((DIRECTORY / "protocol.json").read_text())
    source = json.loads((DIRECTORY / "counts-source.json").read_text())
    counts_path = CACHE / source["filename"]
    if digest(counts_path) != {key: source[key] for key in ("bytes", "sha256")}:
        raise ValueError("Count-file hash changed before schema audit")
    annotation = CACHE / "gencode.vM19.annotation.gtf.gz"
    by_id, by_symbol = read_annotation(annotation)
    with gzip.open(CACHE / "GSE132040_MACA_Bulk_metadata.csv.gz", "rt", newline="") as handle:
        metadata = list(csv.DictReader(handle))
    metadata_names = [row["Sample name"] for row in metadata]
    with gzip.open(counts_path, "rt", encoding="utf-8-sig", newline="") as handle:
        header = next(csv.reader([next(handle)]))
        raw_names = header[1:]
        if not all(name.endswith(SUFFIX) for name in raw_names):
            raise ValueError("Not every sample has the exact documented suffix")
        stripped_names = [name[:-len(SUFFIX)] for name in raw_names]
        if len(set(stripped_names)) != len(stripped_names) or set(stripped_names) != set(metadata_names):
            raise ValueError("Annotation suffix removal does not produce a bijection to every metadata sample")
        row_names = []
        for line in handle:
            # Only the identifier is decoded; expression fields are discarded.
            identifier = next(csv.reader([line.partition(",")[0]]))[0]
            row_names.append(identifier)
    row_counts = Counter(row_names)
    duplicate_rows = {identifier: n for identifier, n in row_counts.items() if n > 1}
    excluded = {"htseq_summary": [], "ercc_spike_in": []}
    mouse, unknown = [], []
    for identifier in row_names:
        if identifier.startswith("__"):
            excluded["htseq_summary"].append(identifier)
        elif re.fullmatch(r"ERCC-[0-9]{5}", identifier):
            excluded["ercc_spike_in"].append(identifier)
        elif identifier in by_symbol:
            mouse.append(identifier)
        else:
            unknown.append(identifier)
    mapping = {}
    for symbol, stable_id in protocol["genes"].items():
        mapping[symbol] = {
            "fixed_ensembl_id": stable_id,
            "annotation_symbols_for_id": sorted(by_id.get(stable_id, [])),
            "annotation_ids_for_symbol": sorted(by_symbol.get(symbol, [])),
            "matrix_identifier_occurrences": row_counts[symbol],
            "exact_one_to_one": by_id.get(stable_id) == {symbol} and by_symbol.get(symbol) == {stable_id} and row_counts[symbol] == 1,
        }
    report = {
        "hypothesis": "OH-0002", "audit_type": "format metadata only; no numeric expression fields parsed",
        "target_expression_values_inspected": False, "counts_source": source,
        "annotation_source": {"url": ANNOTATION_URL, "filename": annotation.name, **digest(annotation)},
        "annotation_release": "GENCODE M19, GRCm38.p6", "annotation_gene_ids": len(by_id),
        "annotation_distinct_symbols": len(by_symbol),
        "header": {"identifier_field": header[0], "sample_columns": len(raw_names),
                   "literal_suffix_removed": SUFFIX, "all_947_metadata_names_match_exactly_once": len(raw_names) == 947 and len(metadata_names) == 947,
                   "example_original": raw_names[0], "example_metadata_key": stripped_names[0]},
        "row_count": len(row_names), "recognized_mouse_symbol_rows": len(mouse),
        "recognized_symbols_with_multiple_annotation_gene_ids": {symbol: sorted(by_symbol[symbol]) for symbol in mouse if len(by_symbol[symbol]) > 1},
        "excluded_identifiers": excluded, "unknown_identifiers": unknown, "duplicate_row_identifiers": duplicate_rows,
        "fixed_target_mapping": mapping,
        "format_is_supported_without_numeric_inspection": not unknown and not duplicate_rows and all(value["exact_one_to_one"] for value in mapping.values()),
    }
    (DIRECTORY / "format-metadata-audit.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("annotation_source", "header", "row_count", "recognized_mouse_symbol_rows", "unknown_identifiers", "duplicate_row_identifiers", "fixed_target_mapping", "format_is_supported_without_numeric_inspection")}, indent=2))


if __name__ == "__main__":
    main()
