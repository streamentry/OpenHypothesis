"""Protect biological-unit handling and outcome-free metadata selection."""

from copy import deepcopy
import unittest

from bulk_metadata import audit_rows


def row(sample="A1_384Bulk_Plate1_S1", source="Liver_1", age="3", sex="m", sra="SRR1", bio="SAMN1"):
    return {
        "Sample name": sample, "source name": source,
        "characteristics: age": age, "characteristics: sex": sex,
        "characteristics: developmental stage": "months postnatal",
        "raw file": sra, "BioSample": bio,
    }


class BulkMetadataTests(unittest.TestCase):
    def test_reused_run_or_specimen_never_becomes_an_independent_replicate(self):
        first = row()
        second = row("A2_384Bulk_Plate2_S2", "Liver_2", "24", "m", "SRR2", "SAMN2")
        for key in ("Sample name", "source name", "raw file", "BioSample"):
            with self.subTest(key=key):
                duplicate = deepcopy(second)
                duplicate[key] = first[key]
                with self.assertRaisesRegex(ValueError, "duplicate"):
                    audit_rows([first, duplicate])

    def test_tissue_suffix_does_not_pair_animals(self):
        result = audit_rows([
            row(), row("A2_384Bulk_Plate2_S2", "Brain_1", "18", "f", "SRR2", "SAMN2")
        ])
        self.assertFalse(result["identity_audit"]["cross_organ_suffix_is_mouse_id"])
        self.assertEqual(result["identity_audit"]["suffixes_with_conflicting_age_or_sex_across_organs"], ["1"])
        self.assertEqual(result["liver_source_records"], 1)

    def test_developmental_female_and_unassigned_records_do_not_enter_adult_males(self):
        result = audit_rows([
            row(),
            row("A2_384Bulk_Plate2_S2", "Liver_2", "1", "m", "SRR2", "SAMN2"),
            row("A3_384Bulk_Plate3_S3", "Liver_3", "18", "f", "SRR3", "SAMN3"),
            row("A4_384Bulk_Plate3_S4", "NA1", "NA1", "missing", "SRR4", "SAMN4"),
        ])
        self.assertEqual(result["input_rows"], 4)
        self.assertEqual(result["liver_source_records"], 3)
        self.assertEqual(result["adult_male_3_to_27_months"]["source_records_before_expression_qc"], 1)
        self.assertEqual(result["unassigned_source_names"], ["NA1"])
        self.assertEqual(result["batch_audit"]["explicit_batch_columns"], [])
        self.assertFalse(result["expression_accessed_by_this_audit"])

    def test_invalid_age_and_missing_schema_fail_closed(self):
        for update in ({"characteristics: age": "unknown"}, {"characteristics: sex": "unknown"}):
            with self.subTest(update=update), self.assertRaises(ValueError):
                audit_rows([row() | update])
        missing = row()
        del missing["BioSample"]
        with self.assertRaisesRegex(ValueError, "Missing metadata columns"):
            audit_rows([missing])


if __name__ == "__main__":
    unittest.main()
