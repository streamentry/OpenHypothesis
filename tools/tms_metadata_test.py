"""Synthetic regression tests for the metadata audit; no network needed."""

import copy
import hashlib
from pathlib import Path
import tempfile
import unittest

from tms_metadata import acquire_source, audit_rows, validate_manifest, verify_file


def cell(barcode="cell-1", mouse="3-M-1", age="3m", sex="male", label="Kupffer cell", **extra):
    return {"index": barcode, "mouse.id": mouse, "age": age, "sex": sex,
            "method": "droplet", "tissue": "Liver", "subtissue": "Hepatocytes",
            "cell_ontology_class": label, **extra}


def source_manifest():
    sources = []
    for assay, accession in (("droplet", "GSM4505404"), ("facs", "GSM4505405")):
        filename = f"{accession}_tabula-muris-senis-{assay}-official-raw-obj-metadata.csv.gz"
        sources.append({"assay": assay, "accession": accession, "filename": filename,
                        "url": f"https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM4505nnn/{accession}/suppl/{filename}",
                        "bytes": 100, "sha256": "1" * 64})
    return {"schema_version": 1, "hypothesis": "OH-0001", "metadata_sources": sources}


class MetadataAuditTests(unittest.TestCase):
    def test_manifest_empty_missing_and_duplicate_sources_rejected(self):
        original = source_manifest()
        for sources in ([], original["metadata_sources"][:1], [original["metadata_sources"][0]] * 2):
            manifest = copy.deepcopy(original)
            manifest["metadata_sources"] = sources
            with self.subTest(sources=sources), self.assertRaises(ValueError):
                validate_manifest(manifest)

    def test_manifest_wrong_source_identity_rejected(self):
        for field, value in (("assay", "other"), ("accession", "GSM4505405"),
                             ("filename", "other.csv.gz"), ("url", "https://example.com/metadata.csv.gz")):
            manifest = source_manifest()
            manifest["metadata_sources"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_manifest(manifest)

    def test_manifest_schema_and_hypothesis_rejected(self):
        for field, value in (("schema_version", 2), ("schema_version", True), ("hypothesis", "OH-0002")):
            manifest = source_manifest()
            manifest[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                validate_manifest(manifest)

    def test_manifest_integrity_fields_required(self):
        for field, value in (("bytes", 0), ("bytes", True), ("sha256", None), ("sha256", "invalid")):
            manifest = source_manifest()
            manifest["metadata_sources"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                validate_manifest(manifest)

    def test_valid_manifest_accepts_reversed_order(self):
        manifest = source_manifest()
        validate_manifest(manifest)
        manifest["metadata_sources"].reverse()
        validate_manifest(manifest)

    def test_duplicate_barcodes_rejected_even_across_tissues(self):
        with self.assertRaisesRegex(ValueError, "duplicate cell barcode"):
            audit_rows([cell(), cell(tissue="Lung")], "droplet")

    def test_conflicting_age_or_sex_for_mouse_rejected(self):
        for changed in ({"age": "24m"}, {"sex": "female"}):
            with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, "Conflicting"):
                audit_rows([cell(), cell("cell-2", **changed)], "droplet")

    def test_zero_macrophage_mouse_retained(self):
        result = audit_rows([cell(label="hepatocyte"), cell("cell-2", mouse="24-M-2", age="24m")], "droplet")
        self.assertEqual(result["mouse_records"][0]["macrophage_cells"], 0)
        self.assertEqual(result["cohorts"]["3m"]["below_20_macrophages"], ["3-M-1"])
        self.assertEqual(result["cohorts"]["3m"]["mouse_id_records"], 1)

    def test_exact_annotation_not_substring_or_myeloid(self):
        labels = ["Kupffer cell", "myeloid leukocyte", "Kupffer cell-like", "macrophage", "kupffer cell"]
        result = audit_rows([cell(str(i), label=label) for i, label in enumerate(labels)], "droplet")
        self.assertEqual(result["mouse_records"][0]["macrophage_cells"], 1)
        self.assertEqual(result["mouse_records"][0]["total_cells"], 5)

    def test_pooled_id_is_one_record_and_flagged(self):
        result = audit_rows([cell(mouse="3-M-8/9")], "droplet")
        self.assertEqual(result["cohorts"]["3m"]["mouse_id_records"], 1)
        self.assertEqual(result["cohorts"]["3m"]["ambiguous_or_pooled_ids"], ["3-M-8/9"])
        self.assertFalse(result["independence_verified"])

    def test_missing_batch_does_not_become_single_batch(self):
        result = audit_rows([cell()], "droplet")
        self.assertEqual(result["explicit_batch_columns"], [])
        self.assertIn("not established", result["batch_audit"])

    def test_sample_floor_does_not_imply_design_validity(self):
        rows = []
        for age in ("3m", "24m"):
            for mouse in range(4):
                rows.extend(cell(f"{age}-{mouse}-{i}", mouse=f"{age}-{mouse}", age=age) for i in range(20))
        result = audit_rows(rows, "droplet")
        self.assertEqual(result["eligibility"], "requires_design_review")
        self.assertFalse(result["independence_verified"])

    def test_missing_columns_wrong_assay_and_empty_rejected(self):
        row = cell()
        del row["mouse.id"]
        for rows in ([], [row], [cell(method="facs")]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                audit_rows(rows, "droplet")

    def test_tissue_filter_does_not_change_source_row_count(self):
        result = audit_rows([cell(), cell("cell-2", tissue="Lung")], "droplet")
        self.assertEqual(result["input_rows"], 2)
        self.assertEqual(result["tissue_rows"], 1)

    def test_checksum_rejects_mutation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "metadata.gz"
            path.write_bytes(b"metadata")
            source = {"bytes": 8, "sha256": hashlib.sha256(b"metadata").hexdigest()}
            verify_file(path, source)
            path.write_bytes(b"changed!")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                verify_file(path, source)

    def test_download_is_opt_in(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(FileNotFoundError, "--download"):
                acquire_source({"filename": "metadata.gz"}, directory)


if __name__ == "__main__":
    unittest.main()
