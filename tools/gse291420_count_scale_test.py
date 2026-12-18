"""Synthetic separation of the spacing, forward prediction and read-budget checks."""
import hashlib
import math
import unittest

import gse291420_count_scale as audit

RULE = {"id": "synthetic", "absolute_tolerance": 1e-10,
        "relative_tolerance": 1e-12, "maximum_candidate_integer": 2147483647}
RUNS = [{"matrix_column": col, "run_accession": f"R{i}", "total_spots": 20}
        for i, col in enumerate(("A", "B"))]


class ScaleTests(unittest.TestCase):
    def test_exact_normalized_counts_and_fingerprint(self):
        # All-positive rows have raw ratios 4 and 1. The median log ratio
        # implies factors sqrt(2), 1/sqrt(2), not the median of raw ratios.
        s = math.sqrt(2)
        data = [[1/s, 0], [4/s, s], [0, s], [2/s, 2*s]]
        r = audit.analyze(data, RUNS, RULE)
        self.assertEqual(r["classification"], "full_ratio_compatible")
        self.assertEqual(r["summary"]["reference_rows"], 2)
        self.assertAlmostEqual(r["columns"][0]["predicted_factor"], s)
        self.assertEqual(r["summary"]["candidate_sha256"],
                         hashlib.sha256(b"1\t0\n4\t1\n0\t1\n2\t2\n").hexdigest())

    def test_withheld_smaller_unit_must_not_recalibrate(self):
        r = audit.analyze([[2, 1], [1, 1], [2, 3]], RUNS, RULE)
        self.assertEqual(r["classification"], "spacing_rejected")
        self.assertEqual(r["summary"]["even_failures"], 1)
        self.assertEqual(r["summary"]["odd_failures"], 0)
        self.assertIsNone(r["summary"]["reference_rows"])
        self.assertIsNone(r["summary"]["conditional_spot_budget"])

    def test_integer_grid_alone_cannot_pass(self):
        r = audit.analyze([[2, 2], [4, 4]], RUNS, RULE)
        self.assertEqual(r["classification"], "spacing_only")
        self.assertEqual(r["summary"]["factor_failures"], 2)
        self.assertEqual(r["summary"]["forward_failures"], 4)

    def test_int_range_zero_and_tiny_positive(self):
        r = audit.analyze([[1, 1], [1e-13, 0], [1, 2147483648]], RUNS, RULE)
        self.assertEqual((r["summary"]["odd_failures"], r["summary"]["even_failures"]), (1, 1))

    def test_all_positive_reference_gate(self):
        r = audit.analyze([[1, 0], [2, 0], [0, 1]], RUNS, RULE)
        self.assertEqual(r["classification"], "no_reference_rows")
        self.assertIsNone(r["summary"]["forward_failures"])

    def test_missing_calibration_anchor(self):
        with self.assertRaisesRegex(ValueError, "calibration"):
            audit.analyze([[1, 0], [1, 2]], RUNS, RULE)

    def test_budget_is_conditional(self):
        r = audit.analyze([[1, 1], [20, 20]], RUNS, RULE)
        self.assertEqual(r["classification"], "full_ratio_compatible")
        self.assertEqual(r["summary"]["conditional_spot_budget"]["exceeds"], 2)
        r = audit.analyze([[1, 1], [10, 9]], RUNS, RULE)
        self.assertEqual([c["multiplier_ceiling"] for c in r["columns"]], [1, 2])

    def test_row_identity_and_measurement(self):
        spec = {"sample_columns": 2, "gene_rows": 2,
                "identifier_sequence_sha256": hashlib.sha256(b"X\nY\n").hexdigest()}
        for records in [[("X", [1, 2]), ("X", [1, 2])], [("Y", [1, 2]), ("X", [1, 2])],
                        [("X", [1, 2]), ("Y", [1, math.inf])], [("X", [1, 2])]]:
            with self.assertRaises(ValueError):
                audit.read_data(records, spec)

    def test_sample_join_is_literal_and_one_to_one(self):
        samples = [{**run, "biosample": run["matrix_column"], "geo_accession": "G",
                    "sra_experiment": "E", "source_title": "L", "library_layout": "SINGLE"}
                   for run in RUNS]
        self.assertEqual(audit.inventory(samples, samples[::-1]), samples)
        for key, bad in (("biosample", "other"), ("library_layout", "PAIRED"),
                         ("total_spots", 0), ("run_accession", "R0")):
            with self.assertRaises(ValueError):
                audit.inventory(samples, [samples[0], {**samples[1], key: bad}])
