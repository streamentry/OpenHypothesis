#!/usr/bin/env python3
"""Synthetic boundary tests; no public expression workbook is opened."""

import sys

sys.dont_write_bytecode = True

import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import zipfile

from git_env import isolate_git_env
import gse291420_measurement_audit as audit


SAMPLES = ["sample_A", "sample_B"]
GENES = ["gene_A", "gene_B"]
POLICY = {"absolute_tolerance": 1e-10, "relative_tolerance": 1e-12}
SOURCE = {"sheet_name": "Liver", "sheet_path": "xl/worksheets/sheet1.xml",
          "declared_range": "A1:C3", "gene_identifier_header": "Gene Symbol"}
MATRIX = {"gene_rows": 2, "sample_columns": 2, "cell_count": 4,
          "identifier_sequence_sha256": hashlib.sha256(b"gene_A\ngene_B\n").hexdigest()}


def make_xlsx(path, values, mutate=None, samples=SAMPLES, genes=GENES, date_style=False):
    namespace = audit.NS[1:-1]
    root = ET.Element(audit.NS + "worksheet")
    ET.SubElement(root, audit.NS + "dimension", ref=SOURCE["declared_range"])
    data = ET.SubElement(root, audit.NS + "sheetData")
    for row_number, row_values in enumerate([["Gene Symbol", *samples], *[[g, *v] for g, v in zip(genes, values)]], start=1):
        row = ET.SubElement(data, audit.NS + "row", r=str(row_number))
        for col, value in enumerate(row_values):
            cell = ET.SubElement(row, audit.NS + "c", r=f"{chr(65 + col)}{row_number}")
            if isinstance(value, str):
                cell.set("t", "inlineStr")
                ET.SubElement(ET.SubElement(cell, audit.NS + "is"), audit.NS + "t").text = value
            else:
                cell.set("t", "n")
                ET.SubElement(cell, audit.NS + "v").text = str(value)
    if mutate is not None:
        mutate(root)
    workbook = f'<workbook xmlns="{namespace}" xmlns:r="{audit.REL_NS[1:-1]}"><sheets><sheet name="Liver" sheetId="1" r:id="rId1"/></sheets></workbook>'
    rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet"/></Relationships>'
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", rels)
        archive.writestr("xl/worksheets/sheet1.xml", ET.tostring(root))
        if date_style:
            archive.writestr("xl/styles.xml", f'<styleSheet xmlns="{namespace}"><cellXfs count="2"><xf numFmtId="0"/><xf numFmtId="14"/></cellXfs></styleSheet>')


def target_cell(root, location="B2"):
    return next(cell for cell in root.iter(audit.NS + "c") if cell.attrib["r"] == location)


def rows(values, genes=GENES):
    return iter(zip(genes, values))


class ComparisonTests(unittest.TestCase):
    def compare(self, geo, supplement, matrix=MATRIX, genes=GENES):
        return audit.compare_rows(rows(geo, genes), rows(supplement, genes), SAMPLES, matrix, POLICY)

    def test_full_log2p1_equivalence_and_identity_failure(self):
        result, columns = self.compare([[1.0, 3.0], [7.0, 15.0]], [[1.0, 2.0], [3.0, 4.0]])
        self.assertEqual(result["decision"], "equivalent_log2p1")
        self.assertEqual(result["cell_count"], 4)
        self.assertEqual([r["cells_tested"] for r in result["comparisons"]], [4, 4])
        self.assertEqual([r["cells_outside_tolerance"] for r in result["comparisons"]], [0, 3])
        self.assertEqual(len(columns), 4)
        self.assertEqual([r["cells_tested"] for r in columns], [2, 2, 2, 2])

    def test_identity_and_ambiguous_cases_are_distinct(self):
        result, _ = self.compare([[2.0, 4.0], [6.0, 8.0]], [[2.0, 4.0], [6.0, 8.0]])
        self.assertEqual(result["decision"], "equivalent_identity_caption_conflict")
        result, _ = self.compare([[0.0, 0.0], [0.0, 0.0]], [[0.0, 0.0], [0.0, 0.0]])
        self.assertEqual(result["decision"], "ambiguous_both_mappings")

    def test_one_late_bad_cell_prevents_full_equivalence(self):
        result, columns = self.compare([[1.0, 3.0], [7.0, 15.0]], [[1.0, 2.0], [3.0, 4.000001]])
        self.assertEqual(result["decision"], "no_equivalence")
        self.assertEqual(result["comparisons"][0]["cells_outside_tolerance"], 1)
        self.assertEqual(columns[1]["cells_outside_tolerance"], 1)
        self.assertAlmostEqual(result["comparisons"][0]["max_absolute_error"], 1e-6, places=12)

    def test_tolerance_is_small_fixed_and_not_learned(self):
        near, _ = self.compare([[1.0, 3.0], [7.0, 15.0]], [[1.0, 2.0], [3.0, 4.0 + 1e-12]])
        far, _ = self.compare([[1.0, 3.0], [7.0, 15.0]], [[1.0, 2.0], [3.0, 4.0 + 1e-8]])
        self.assertEqual(near["decision"], "equivalent_log2p1")
        self.assertEqual(far["decision"], "no_equivalence")

    def test_truncation_duplicate_and_wrong_shared_gene_list_fail(self):
        with self.assertRaises(audit.AuditError):
            audit.compare_rows(rows([[1.0, 3.0]]), rows([[1.0, 2.0]]), SAMPLES, MATRIX, POLICY)
        for genes in (["gene_A", "gene_A"], ["wrong_A", "wrong_B"], ["", "gene_B"]):
            with self.subTest(genes=genes), self.assertRaises(audit.AuditError):
                self.compare([[1.0, 3.0], [7.0, 15.0]], [[1.0, 2.0], [3.0, 4.0]], genes=genes)

    def test_reordered_genes_fail_even_if_values_are_matched(self):
        with self.assertRaises(audit.AuditError):
            audit.compare_rows(rows([[1.0, 3.0], [7.0, 15.0]]),
                               rows([[3.0, 4.0], [1.0, 2.0]], list(reversed(GENES))), SAMPLES, MATRIX, POLICY)

    def test_overflow_summary_is_explicit_finite_json(self):
        result, columns = self.compare([[0.0, 0.0], [0.0, 0.0]], [[1e308, 1e308], [1e308, 1e308]])
        self.assertEqual(result["decision"], "no_equivalence")
        self.assertEqual(result["comparisons"][0]["max_error_over_tolerance"], "overflow")
        parsed = json.loads(audit.comparison_artifacts(result, columns)["results.json"])
        self.assertEqual(parsed["comparisons"][0]["cells_outside_tolerance"], 4)


class ParserTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.path = Path(self.temporary.name) / "fixture.xlsx"

    def tearDown(self):
        self.temporary.cleanup()

    def test_complete_workbook_and_geo_are_read_in_order(self):
        make_xlsx(self.path, [[1.0, 2.0], [3.0, 4.0]])
        self.assertEqual(list(audit.workbook_rows(self.path, SAMPLES, SOURCE)),
                         [("gene_A", [1.0, 2.0]), ("gene_B", [3.0, 4.0])])
        path = self.path.with_suffix(".tsv.gz")
        with gzip.open(path, "wt", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t")
            writer.writerow(SAMPLES)
            writer.writerows([["gene_A", 1, 3], ["gene_B", 7, 15]])
        result, _ = audit.compare_rows(audit.geo_rows(path, SAMPLES),
                                      audit.workbook_rows(self.path, SAMPLES, SOURCE), SAMPLES, MATRIX, POLICY)
        self.assertEqual(result["decision"], "equivalent_log2p1")

    def test_formulas_with_cached_numbers_are_rejected(self):
        def mutate(root):
            ET.SubElement(target_cell(root), audit.NS + "f").text = "1+0"
        make_xlsx(self.path, [[1.0, 2.0], [3.0, 4.0]], mutate)
        with self.assertRaisesRegex(audit.AuditError, "Formula"):
            list(audit.workbook_rows(self.path, SAMPLES, SOURCE))

    def test_missing_duplicate_extra_and_wrong_row_cells_are_rejected(self):
        def remove(root):
            row = root.find(audit.NS + "sheetData")[1]
            row.remove(target_cell(root))
        def duplicate(root):
            row = root.find(audit.NS + "sheetData")[1]
            row.append(ET.fromstring(ET.tostring(target_cell(root))))
        def extra(root):
            target_cell(root).set("r", "D2")
        def wrong_row(root):
            target_cell(root).set("r", "B3")
        for mutate in (remove, duplicate, extra, wrong_row):
            with self.subTest(mutation=mutate.__name__):
                make_xlsx(self.path, [[1.0, 2.0], [3.0, 4.0]], mutate)
                with self.assertRaises(audit.AuditError):
                    list(audit.workbook_rows(self.path, SAMPLES, SOURCE))

    def test_non_numeric_types_empty_and_invalid_values_are_rejected(self):
        for kind in ("b", "e", "d", "str", "s"):
            def mutate(root, kind=kind):
                target_cell(root).set("t", kind)
            make_xlsx(self.path, [[1.0, 2.0], [3.0, 4.0]], mutate)
            with self.subTest(kind=kind), self.assertRaises(audit.AuditError):
                list(audit.workbook_rows(self.path, SAMPLES, SOURCE))
        for value in ("", "NaN", "inf", "-1", "1e999", "1_000", " 1 "):
            def mutate(root, value=value):
                target_cell(root).find(audit.NS + "v").text = value
            make_xlsx(self.path, [[1.0, 2.0], [3.0, 4.0]], mutate)
            with self.subTest(value=value), self.assertRaises(audit.AuditError):
                list(audit.workbook_rows(self.path, SAMPLES, SOURCE))

    def test_numeric_date_style_is_rejected(self):
        def mutate(root):
            target_cell(root).set("s", "1")
        make_xlsx(self.path, [[1.0, 2.0], [3.0, 4.0]], mutate, date_style=True)
        with self.assertRaisesRegex(audit.AuditError, "date, text or unsupported"):
            list(audit.workbook_rows(self.path, SAMPLES, SOURCE))

    def test_wrong_sample_order_and_dimension_fail(self):
        make_xlsx(self.path, [[1.0, 2.0], [3.0, 4.0]], samples=list(reversed(SAMPLES)))
        with self.assertRaisesRegex(audit.AuditError, "sample names or order"):
            list(audit.workbook_rows(self.path, SAMPLES, SOURCE))
        def mutate(root):
            root.find(audit.NS + "dimension").set("ref", "A1:C2")
        make_xlsx(self.path, [[1.0, 2.0], [3.0, 4.0]], mutate)
        with self.assertRaisesRegex(audit.AuditError, "dimensions"):
            list(audit.workbook_rows(self.path, SAMPLES, SOURCE))

    def test_geo_missing_cell_and_nonfinite_value_fail(self):
        path = self.path.with_suffix(".tsv.gz")
        for values in (["gene_A", "1"], ["gene_A", "1", "NaN"]):
            with gzip.open(path, "wt", newline="") as handle:
                writer = csv.writer(handle, delimiter="\t")
                writer.writerow(SAMPLES)
                writer.writerow(values)
            with self.subTest(values=values), self.assertRaises(audit.AuditError):
                list(audit.geo_rows(path, SAMPLES))


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        isolate_git_env(self)

    def test_modified_frozen_document_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            files = [root / name for name in ("plan.md", "protocol.json", "samples.csv")]
            for path in files:
                path.write_text("synthetic freeze fixture\n")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "-c", "user.name=Synthetic Test", "-c", "user.email=fixture@example.invalid",
                            "commit", "-qm", "Synthetic freeze"], cwd=root, check=True)
            commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
            audit.check_freeze(commit, files, root)
            files[0].write_text("changed after freeze\n")
            with self.assertRaisesRegex(audit.AuditError, "differs"):
                audit.check_freeze(commit, files, root)

    def test_wrong_cached_checksum_fails_before_parsing(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "source.bin").write_bytes(b"wrong")
            source = {"filename": "source.bin", "bytes": 5, "sha256": "0" * 64, "url": "https://example.invalid"}
            with self.assertRaisesRegex(audit.AuditError, "Cached source differs"):
                audit.acquire(source, root)

    def test_existing_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "execution.json"
            path.write_text("keep original\n")
            with self.assertRaisesRegex(audit.AuditError, "Recorded outputs exist"):
                audit.main(["--freeze-commit", "0" * 40, "--output-dir", temporary])
            self.assertEqual(path.read_text(), "keep original\n")

    def test_bad_freeze_precedes_expression_access(self):
        with tempfile.TemporaryDirectory() as temporary:
            with patch.object(audit, "geo_rows", side_effect=AssertionError("expression accessed")):
                with self.assertRaisesRegex(audit.AuditError, "40-character"):
                    audit.main(["--freeze-commit", "invalid", "--output-dir", temporary])

    def test_verification_preserves_execution_and_detects_output_edit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            generated = {"results.json": '{"decision":"fixture"}\n', "per-column.csv": "fixture\n"}
            for name, text in generated.items():
                (root / name).write_text(text)
            provenance = {"fixture": True}
            execution = {"provenance": provenance, "decision": "fixture",
                         "output_hashes": {name: audit.digest(root / name) for name in generated}}
            path = root / "execution.json"
            path.write_text(audit.json_text(execution))
            before = path.read_bytes()
            audit.verify_outputs(root, generated, provenance)
            self.assertEqual(path.read_bytes(), before)
            (root / "per-column.csv").write_text("changed\n")
            with self.assertRaisesRegex(audit.AuditError, "artifact differs"):
                audit.verify_outputs(root, generated, provenance)
            self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
