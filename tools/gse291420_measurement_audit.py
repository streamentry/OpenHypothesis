#!/usr/bin/env python3
"""Compare the frozen complete GSE291420 liver and Table S1 representations.

No biological models are fitted. --verify is offline and never writes files.
Public visibility of --freeze-commit must first be verified by the caller;
the program checks the historical plan, protocol and sample-map bytes.
"""

import sys

sys.dont_write_bytecode = True

import argparse
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import platform
import posixpath
import re
import subprocess
import tempfile
from urllib.request import urlopen
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "research/analyses/OH-0002/measurement-audit"
PLAN = ANALYSIS / "plan.md"
PROTOCOL = ANALYSIS / "protocol.json"
SAMPLES = ROOT / "research/analyses/OH-0002/replication/samples.csv"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
MAPPINGS = ("log2p1", "identity")
OUTPUTS = ("results.json", "per-column.csv", "execution.json")
NUMERIC = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")


class AuditError(ValueError):
    def __init__(self, code, message, details=None):
        self.code = code
        self.details = details
        super().__init__(message)


def digest(path):
    h = hashlib.sha256()
    size = 0
    with Path(path).open("rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            size += len(part)
            h.update(part)
    return {"bytes": size, "sha256": h.hexdigest()}


def json_text(value):
    return json.dumps(value, indent=2, allow_nan=False) + "\n"


def check_freeze(commit, paths=(PLAN, PROTOCOL, SAMPLES), root=ROOT):
    if re.fullmatch(r"[0-9a-f]{40}", commit or "") is None:
        raise AuditError("freeze_commit", "A full 40-character public freeze commit is required")
    try:
        kind = subprocess.check_output(["git", "cat-file", "-t", commit], cwd=root, stderr=subprocess.PIPE)
        if kind.strip() != b"commit":
            raise AuditError("freeze_commit", "The freeze identifier is not a Git commit")
        for path in paths:
            relative = Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
            frozen = subprocess.check_output(["git", "show", f"{commit}:{relative}"], cwd=root, stderr=subprocess.PIPE)
            if frozen != Path(path).read_bytes():
                raise AuditError("freeze_changed", f"Frozen document differs: {relative}")
    except (subprocess.CalledProcessError, OSError, ValueError) as error:
        if isinstance(error, AuditError):
            raise
        raise AuditError("freeze_commit", "Cannot recover the complete historical freeze") from error


def validate_protocol(protocol):
    required = {
        "schema_version": 1,
        "analysis_id": "OH-0002-GSE291420-measurement-audit",
        "protocol_version": 1,
        "post_outcome_source_audit": True,
        "prior_same_cohort_age_association_outcome_known": True,
        "independent_biological_replication": False,
        "public_freeze_required_before_numeric_comparison": True,
    }
    for key, value in required.items():
        if type(protocol.get(key)) is not type(value) or protocol[key] != value:
            raise AuditError("protocol", f"Unsupported setting: {key}")
    expected_matrix = {
        "gene_rows": 51810, "sample_columns": 45, "cell_count": 2331450,
        "identifier_sequence_sha256": "a70c46c2af0768a87a08f151227e57195ab88d6a33a13d3236fad2f60dfb8cd1",
        "exact_sample_and_gene_sequence_required": True,
        "unique_nonempty_identifiers_required": True,
        "reordering_allowed": False, "filtering_or_aggregation_allowed": False,
        "every_numeric_cell_explicit_required": True,
        "finite_nonnegative_values_required": True, "formulas_allowed": False,
        "text_numbers_booleans_dates_errors_allowed": False,
        "missing_value_imputation_allowed": False,
    }
    for key, value in expected_matrix.items():
        if type(protocol["matrix"].get(key)) is not type(value) or protocol["matrix"][key] != value:
            raise AuditError("protocol", f"Unsupported matrix setting: {key}")
    expected_comparisons = [
        {"id": "log2p1", "role": "primary_mapping_hypothesis", "formula": "S1 = log2(1 + GEO)",
         "implementation": "math.log2(1.0 + geo_value)"},
        {"id": "identity", "role": "caption_error_diagnostic", "formula": "S1 = GEO",
         "implementation": "geo_value"},
    ]
    if protocol.get("comparisons") != expected_comparisons:
        raise AuditError("protocol", "Exactly the two frozen mappings are required")
    policy = protocol["numeric_policy"]
    for key, value in {"arithmetic": "IEEE-754 binary64", "absolute_tolerance": 1e-10,
                       "relative_tolerance": 1e-12, "every_cell_must_pass": True,
                       "fitted_transformation_parameters_allowed": False,
                       "additional_transformations_allowed": False,
                       "tolerance_relaxation_allowed": False}.items():
        if type(policy.get(key)) is not type(value) or policy[key] != value:
            raise AuditError("protocol", f"Unsupported numerical setting: {key}")
    expected_sources = {
        "geo": (6336587, "ac51111d4573346d573c40209593b88915d88485079861478940b7087708f909",
                "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE291nnn/GSE291420/suppl/GSE291420_Ageing-mouse-liver_Normalized-Counts.txt.gz"),
        "table_s1": (143297541, "972f28d197282fb21f32090686433f808019dcb372139fae4752331d9ff4f507",
                     "https://ftp.ebi.ac.uk/pub/databases/biostudies/S-EPMC/705/S-EPMC12783705/Files/ACEL-25-e70357-s002.xlsx"),
    }
    for key, (size, sha, url) in expected_sources.items():
        source = protocol["sources"][key]
        if (source["bytes"], source["sha256"], source["url"]) != (size, sha, url):
            raise AuditError("protocol", f"Unexpected source identity: {key}")
        if source["filename"] != url.rsplit("/", 1)[1]:
            raise AuditError("protocol", f"Unexpected source filename: {key}")
    s1 = protocol["sources"]["table_s1"]
    if (s1["sheet_name"], s1["sheet_path"], s1["declared_range"], s1["gene_identifier_header"]) != (
            "Liver", "xl/worksheets/sheet1.xml", "A1:AT51811", "Gene Symbol"):
        raise AuditError("protocol", "Unexpected worksheet schema")
    if protocol["sources"]["geo"].get("header_has_gene_identifier_label") is not False:
        raise AuditError("protocol", "Unexpected GEO header schema")
    if protocol["sample_map"]["sha256"] != "62c69915276c119fcdee0f48f00d8ff0818b7d027c3718dd126f41704c33c0c6":
        raise AuditError("protocol", "Unexpected frozen sample map")
    if sys.float_info.mant_dig != 53 or sys.float_info.max_exp != 1024:
        raise AuditError("arithmetic", "The runtime does not provide binary64 Python floats")


def acquire(source, cache, download=False):
    path = Path(cache) / source["filename"]
    if not path.exists():
        if not download:
            raise AuditError("missing_input", f"Missing cached input: {source['filename']}")
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", suffix=".part", delete=False) as out:
                temporary = Path(out.name)
                with urlopen(source["url"], timeout=30) as response:
                    for chunk in iter(lambda: response.read(1024 * 1024), b""):
                        out.write(chunk)
            actual = digest(temporary)
            expected = {"bytes": source["bytes"], "sha256": source["sha256"]}
            if actual != expected:
                raise AuditError("input_hash", f"Downloaded source differs: {source['filename']}",
                                 {"filename": source["filename"], "url": source["url"],
                                  "expected": expected, "observed": actual})
            temporary.replace(path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    actual = digest(path)
    expected = {"bytes": source["bytes"], "sha256": source["sha256"]}
    if actual != expected:
        raise AuditError("input_hash", f"Cached source differs: {source['filename']}",
                         {"filename": source["filename"], "url": source["url"],
                          "expected": expected, "observed": actual})
    return path, {"filename": source["filename"], "url": source["url"], **actual}


def read_samples(path, protocol):
    if digest(path)["sha256"] != protocol["sample_map"]["sha256"]:
        raise AuditError("sample_map_hash", "The sample map differs from its frozen hash")
    with Path(path).open(encoding="utf-8", newline="") as handle:
        samples = [r[protocol["sample_map"]["column"]] for r in csv.DictReader(handle)]
    if len(samples) != protocol["matrix"]["sample_columns"] or len(set(samples)) != len(samples) or any(not s.strip() for s in samples):
        raise AuditError("sample_map", "The sample map must have the complete unique sample sequence")
    return samples


def numeric(text, location):
    # Explicit decimal syntax prevents silent conversion of NA, infinity,
    # underscores, blanks, or an empty spreadsheet cell into a number.
    if text is None or NUMERIC.fullmatch(text) is None:
        raise AuditError("numeric_value", f"Non-numeric or missing value at {location}")
    value = float(text)
    if not math.isfinite(value) or value < 0:
        raise AuditError("numeric_value", f"Nonfinite or negative value at {location}")
    return value


def geo_rows(path, samples):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle, delimiter="\t", strict=True)
        if next(reader, None) != samples:
            raise AuditError("geo_header", "GEO sample names or order differ from the frozen map")
        for row_number, row in enumerate(reader, start=2):
            if len(row) != len(samples) + 1:
                raise AuditError("geo_width", f"GEO row {row_number} is incomplete or has extra cells")
            yield row[0], [numeric(v, f"GEO row {row_number}, column {i + 2}") for i, v in enumerate(row[1:])]


def column_number(label):
    value = 0
    for letter in label:
        value = value * 26 + ord(letter) - ord("A") + 1
    return value - 1


def shared_strings(archive):
    strings = []
    if "xl/sharedStrings.xml" not in archive.namelist():
        return strings
    with archive.open("xl/sharedStrings.xml") as handle:
        for _, element in ET.iterparse(handle, events=("end",)):
            if element.tag == NS + "si":
                strings.append("".join(node.text or "" for node in element.iter(NS + "t")))
                element.clear()
    return strings


def numeric_styles(archive):
    """Accept literal number formats; reject dates, text and unknown formats.

    This is a bounded reader for the hash-pinned workbook, not an arbitrary
    Excel formatting engine. Its inspected styles use only General and Text.
    """
    if "xl/styles.xml" not in archive.namelist():
        return {0}
    root = ET.fromstring(archive.read("xl/styles.xml"))
    xfs = root.find(NS + "cellXfs")
    if xfs is None or len(xfs) == 0:
        raise AuditError("xlsx_styles", "Workbook has no defined cell styles")
    # OOXML built-in General and numeric display formats. Date/time, Text,
    # locale-dependent and unsupported custom formats fail closed.
    numeric_format_ids = set(range(0, 14)) | set(range(37, 45)) | {48}
    permitted = set()
    for index, style in enumerate(xfs):
        try:
            if int(style.attrib.get("numFmtId", "0")) in numeric_format_ids:
                permitted.add(index)
        except ValueError as error:
            raise AuditError("xlsx_styles", "Invalid number-format identifier") from error
    return permitted


def text_cell(cell, strings, location):
    if cell.find(NS + "f") is not None:
        raise AuditError("xlsx_formula", f"Formula cell at {location}")
    kind = cell.attrib.get("t")
    if kind == "s":
        values = cell.findall(NS + "v")
        if len(values) != 1 or re.fullmatch(r"[0-9]+", values[0].text or "") is None:
            raise AuditError("xlsx_text", f"Invalid shared string at {location}")
        index = int(values[0].text)
        if index >= len(strings):
            raise AuditError("xlsx_text", f"Unknown shared string at {location}")
        return strings[index]
    if kind == "inlineStr":
        inline = cell.find(NS + "is")
        if inline is not None:
            return "".join(t.text or "" for t in inline.iter(NS + "t"))
    if kind == "str":
        values = cell.findall(NS + "v")
        if len(values) == 1 and values[0].text is not None:
            return values[0].text
    raise AuditError("xlsx_text", f"Expected a literal text identifier at {location}")


def expression_cell(cell, styles, location):
    if cell.find(NS + "f") is not None:
        raise AuditError("xlsx_formula", f"Formula cell at {location}")
    if cell.attrib.get("t") not in (None, "n"):
        raise AuditError("xlsx_type", f"Expression cell is not literal numeric at {location}")
    style = cell.attrib.get("s", "0")
    if re.fullmatch(r"[0-9]+", style) is None or int(style) not in styles:
        raise AuditError("xlsx_type", f"Expression cell has date, text or unsupported formatting at {location}")
    values = cell.findall(NS + "v")
    if len(values) != 1 or cell.find(NS + "is") is not None:
        raise AuditError("xlsx_value", f"Expression cell lacks one literal numeric value at {location}")
    return numeric(values[0].text, f"Table S1 {location}")


def workbook_rows(path, samples, source):
    with zipfile.ZipFile(path) as archive:
        if len(set(archive.namelist())) != len(archive.namelist()):
            raise AuditError("xlsx_zip", "Duplicate ZIP member names")
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        sheets = [s for s in workbook.findall(NS + "sheets/" + NS + "sheet") if s.attrib.get("name") == source["sheet_name"]]
        if len(sheets) != 1:
            raise AuditError("xlsx_sheet", "Expected exactly one Liver worksheet")
        relationships = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        relation_id = sheets[0].attrib.get(REL_NS + "id")
        targets = [r for r in relationships if r.attrib.get("Id") == relation_id]
        if len(targets) != 1 or targets[0].attrib.get("TargetMode") == "External":
            raise AuditError("xlsx_sheet", "Worksheet relationship is missing, ambiguous or external")
        target = targets[0].attrib.get("Target", "")
        sheet_path = target.lstrip("/") if target.startswith("/") else posixpath.normpath("xl/" + target)
        if sheet_path != source["sheet_path"]:
            raise AuditError("xlsx_sheet", "Worksheet path differs from the frozen source")
        strings, styles = shared_strings(archive), numeric_styles(archive)
        dimension_count = 0
        row_number = 0
        with archive.open(sheet_path) as handle:
            for event, element in ET.iterparse(handle, events=("start", "end")):
                if event == "start" and element.tag == NS + "dimension":
                    dimension_count += 1
                    if element.attrib.get("ref") != source["declared_range"] or dimension_count != 1:
                        raise AuditError("xlsx_dimensions", "Worksheet dimensions differ from the frozen source")
                if event != "end" or element.tag != NS + "row":
                    continue
                row_number += 1
                if dimension_count != 1 or element.attrib.get("r") != str(row_number):
                    raise AuditError("xlsx_rows", "Worksheet rows are missing, duplicated or out of order")
                cells = {}
                for cell in element.findall(NS + "c"):
                    location = cell.attrib.get("r", "")
                    match = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)", location)
                    if match is None or int(match.group(2)) != row_number:
                        raise AuditError("xlsx_cells", "Cell reference disagrees with its row")
                    column = column_number(match.group(1))
                    if column in cells or column > len(samples):
                        raise AuditError("xlsx_cells", "Duplicate or unexpected worksheet cell")
                    cells[column] = cell
                if set(cells) != set(range(len(samples) + 1)):
                    raise AuditError("xlsx_cells", f"Missing worksheet cells in row {row_number}")
                if row_number == 1:
                    header = [text_cell(cells[c], strings, cells[c].attrib["r"]) for c in range(len(samples) + 1)]
                    if header != [source["gene_identifier_header"], *samples]:
                        raise AuditError("xlsx_header", "Workbook sample names or order differ from the frozen map")
                else:
                    identifier = text_cell(cells[0], strings, cells[0].attrib["r"])
                    values = [expression_cell(cells[c], styles, cells[c].attrib["r"]) for c in range(1, len(samples) + 1)]
                    yield identifier, values
                element.clear()
        if dimension_count != 1 or row_number == 0:
            raise AuditError("xlsx_dimensions", "Worksheet lacks a complete header and dimension")


def empty_statistics():
    return {"cells_tested": 0, "cells_outside_tolerance": 0, "max_absolute_error": 0.0, "max_error_over_tolerance": 0.0}


def accumulate(stats, observed, expected, absolute, relative):
    error = abs(observed - expected)
    tolerance = absolute + relative * abs(expected)
    ratio = error / tolerance
    stats["cells_tested"] += 1
    stats["cells_outside_tolerance"] += int(error > tolerance)
    stats["max_absolute_error"] = max(stats["max_absolute_error"], error)
    stats["max_error_over_tolerance"] = max(stats["max_error_over_tolerance"], ratio)


def finite_statistics(stats):
    return {k: (v if not isinstance(v, float) or math.isfinite(v) else "overflow") for k, v in stats.items()}


def compare_rows(geo, supplement, samples, matrix, policy):
    """Consume both full streams; never retain an expression matrix or subset."""
    stats = {mapping: [empty_statistics() for _ in samples] for mapping in MAPPINGS}
    identifiers = set()
    identifier_hash = hashlib.sha256()
    rows = 0
    sentinel = object()
    try:
        for left, right in itertools.zip_longest(geo, supplement, fillvalue=sentinel):
            rows += 1
            if left is sentinel or right is sentinel or rows > matrix["gene_rows"]:
                raise AuditError("row_count", "Input gene-row counts differ or exceed the frozen count")
            gene, gvalues = left
            sgene, svalues = right
            if not gene or not gene.strip() or gene != sgene or gene in identifiers:
                raise AuditError("gene_identity", "Gene identifiers are empty, duplicated or differently ordered")
            if len(gvalues) != len(samples) or len(svalues) != len(samples):
                raise AuditError("row_width", "An expression row is incomplete")
            if any(not math.isfinite(v) or v < 0 for v in (*gvalues, *svalues)):
                raise AuditError("numeric_value", "An expression row contains negative or nonfinite values")
            identifiers.add(gene)
            identifier_hash.update((gene + "\n").encode("utf-8"))
            for column, (gvalue, svalue) in enumerate(zip(gvalues, svalues)):
                for mapping, expected in (("log2p1", math.log2(1.0 + gvalue)), ("identity", gvalue)):
                    accumulate(stats[mapping][column], svalue, expected,
                               policy["absolute_tolerance"], policy["relative_tolerance"])
        if rows != matrix["gene_rows"] or rows * len(samples) != matrix["cell_count"]:
            raise AuditError("row_count", "Input matrices do not have the complete frozen dimensions")
        if identifier_hash.hexdigest() != matrix["identifier_sequence_sha256"]:
            raise AuditError("gene_hash", "Gene sequence differs from the frozen identifier hash")
    finally:
        for stream in (geo, supplement):
            close = getattr(stream, "close", None)
            if close is not None:
                close()
    comparisons, columns = [], []
    for mapping in MAPPINGS:
        aggregate = {
            "cells_tested": sum(s["cells_tested"] for s in stats[mapping]),
            "cells_outside_tolerance": sum(s["cells_outside_tolerance"] for s in stats[mapping]),
            "max_absolute_error": max(s["max_absolute_error"] for s in stats[mapping]),
            "max_error_over_tolerance": max(s["max_error_over_tolerance"] for s in stats[mapping]),
        }
        comparisons.append({"mapping": mapping, "every_cell_passes": aggregate["cells_outside_tolerance"] == 0,
                            **finite_statistics(aggregate)})
        for sample, statistic in zip(samples, stats[mapping]):
            columns.append({"mapping": mapping, "sample": sample, **finite_statistics(statistic)})
    primary, identity = (item["every_cell_passes"] for item in comparisons)
    decision = ("ambiguous_both_mappings" if primary and identity else "equivalent_log2p1" if primary
                else "equivalent_identity_caption_conflict" if identity else "no_equivalence")
    return {"decision": decision, "all_input_gates_passed": True, "gene_rows": rows,
            "sample_columns": len(samples), "cell_count": rows * len(samples),
            "identifier_sequence_sha256": identifier_hash.hexdigest(), "comparisons": comparisons}, columns


def comparison_artifacts(result, columns):
    buffer = io.StringIO(newline="")
    names = ["mapping", "sample", "cells_tested", "cells_outside_tolerance", "max_absolute_error", "max_error_over_tolerance"]
    writer = csv.DictWriter(buffer, fieldnames=names, lineterminator="\n")
    writer.writeheader()
    writer.writerows(columns)
    return {"results.json": json_text(result), "per-column.csv": buffer.getvalue()}


def verify_outputs(output_dir, generated, provenance):
    output_dir = Path(output_dir)
    execution = json.loads((output_dir / "execution.json").read_text())
    if execution.get("provenance") != provenance:
        raise AuditError("verification", "Recorded execution provenance differs")
    if set(execution.get("output_hashes", {})) != set(generated):
        raise AuditError("verification", "Recorded output inventory differs")
    for name, content in generated.items():
        path = output_dir / name
        if path.read_bytes() != content.encode("utf-8") or digest(path) != execution["output_hashes"][name]:
            raise AuditError("verification", f"Recorded artifact differs: {name}")
    result = json.loads(generated["results.json"])
    if execution.get("decision") != result["decision"]:
        raise AuditError("verification", "Execution decision differs from the reproduced result")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-commit", required=True)
    parser.add_argument("--cache", type=Path, default=ROOT / "data/raw/gse291420-provenance")
    parser.add_argument("--output-dir", type=Path, default=ANALYSIS)
    parser.add_argument("--download", action="store_true", help="Acquire only missing checksum-pinned inputs")
    parser.add_argument("--verify", action="store_true", help="Offline replay; no downloads or writes")
    args = parser.parse_args(argv)
    if args.verify and args.download:
        parser.error("--verify cannot download or write")
    if not args.verify and any((args.output_dir / name).exists() for name in OUTPUTS):
        raise AuditError("existing_outputs", "Recorded outputs exist; use --verify or a separate output directory")
    # Freeze checks precede expression access, even when the files are cached.
    check_freeze(args.freeze_commit)
    protocol = json.loads(PROTOCOL.read_text())
    validate_protocol(protocol)
    started = datetime.now(timezone.utc).isoformat()
    provenance = {
        "public_freeze_commit": args.freeze_commit,
        "public_freeze_url": f"https://github.com/streamentry/OpenHypothesis/commit/{args.freeze_commit}",
        "public_visibility_attested_by_caller": True,
        "plan_sha256": digest(PLAN)["sha256"], "protocol_sha256": digest(PROTOCOL)["sha256"],
        "sample_map_sha256": digest(SAMPLES)["sha256"],
        "engine_sha256": digest(__file__)["sha256"],
        "python": platform.python_version(), "arithmetic": "IEEE-754 binary64", "sources": {},
    }
    result = {"schema_version": 1, "analysis_id": protocol["analysis_id"], "protocol_version": 1,
              "post_outcome_source_audit": True, "independent_biological_replication": False,
              "age_models_fitted": 0, "ratio_outcomes_computed": False,
              "numeric_policy": protocol["numeric_policy"]}
    columns, paths = [], {}
    try:
        samples = read_samples(SAMPLES, protocol)
        for key in ("geo", "table_s1"):
            path, source = acquire(protocol["sources"][key], args.cache, args.download)
            paths[key] = path
            provenance["sources"][key] = source
        comparison, columns = compare_rows(geo_rows(paths["geo"], samples),
                                           workbook_rows(paths["table_s1"], samples, protocol["sources"]["table_s1"]),
                                           samples, protocol["matrix"], protocol["numeric_policy"])
        result.update(comparison)
    except (AuditError, OSError, ValueError, KeyError, csv.Error, ET.ParseError, zipfile.BadZipFile) as error:
        result.update({"decision": "input_gate_failed", "all_input_gates_passed": False,
                       "failure_code": getattr(error, "code", "input_parse"), "failure_reason": str(error),
                       "comparisons": [], "partial_comparison_discarded": True})
        if getattr(error, "details", None) is not None:
            result["failure_details"] = error.details
        columns = []
    result["provenance"] = provenance
    generated = comparison_artifacts(result, columns)
    if args.verify:
        verify_outputs(args.output_dir, generated, provenance)
        print(f"GSE291420 representation audit verified: {result['decision']}")
    else:
        args.output_dir.mkdir(parents=True, exist_ok=True)
        # Exclusive creation protects existing scientific records even if a
        # concurrent process creates one after the initial existence check.
        for name, content in generated.items():
            with (args.output_dir / name).open("x", encoding="utf-8", newline="") as handle:
                handle.write(content)
        execution = {
            "started_at_utc": started, "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "command": ["python3", "tools/gse291420_measurement_audit.py", *(sys.argv[1:] if argv is None else argv)],
            "platform": platform.platform(), "input_paths": {key: str(path) for key, path in paths.items()},
            "provenance": provenance, "decision": result["decision"],
            "output_hashes": {name: digest(args.output_dir / name) for name in generated},
            "raw_expression_redistributed": False, "earlier_numerical_records_modified": False,
        }
        with (args.output_dir / "execution.json").open("x", encoding="utf-8") as handle:
            handle.write(json_text(execution))
        print(f"GSE291420 representation audit completed: {result['decision']}")
    return 0 if result["decision"] != "input_gate_failed" else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (AuditError, OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"GSE291420 representation audit failed: {error}", file=sys.stderr)
        sys.exit(1)
