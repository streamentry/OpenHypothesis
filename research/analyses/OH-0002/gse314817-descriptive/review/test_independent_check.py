"""Synthetic tests of the independent reviewer; no real expression access."""

from copy import deepcopy
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import statistics
import sys
import tempfile
import unittest

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("independent_check", HERE / "independent_check.py")
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)
PROTOCOL = json.loads((HERE.parent / "protocol.json").read_text())


def fixture():
    records = []
    for age, count in PROTOCOL["cohort"]["expected_age_counts"].items():
        for _ in range(count):
            i = len(records)
            records.append({"matrix_column": str(1000 + i), "geo_accession": f"GSM{2000 + i}",
                            "biosample": f"SAMN{3000 + i}", "sra_experiment": f"SRX{4000 + i}",
                            "animal_id": str(5000 + i), "age_months": int(age),
                            "sex": "male", "strain": "C57BL/6J", "tissue": "liver"})
    groups = {name: [] for name in check.GENES}
    multipliers = [1 + i % 4 for i in range(len(records))]
    for i, row in enumerate(records):
        marker1, marker2 = 5 + 0.4 * math.sin(i * 1.1), 6 + 0.3 * math.cos(i * 1.7)
        response = 5 + 0.7 * (row["age_months"] - 6) / 12 + 0.1 * marker1 + 0.15 * marker2
        for gene, value in zip(check.GENES, (response, marker1, marker2)):
            groups[gene].append(round((2**value - 1) * multipliers[i]))
    for k in range(1001):
        groups[f"reference{k}"] = [(100 + k) * value for value in multipliers]
    audit = {"source_library_totals_in_sample_order": [sum(column) for column in zip(*groups.values())]}
    return records, groups, multipliers, audit


class IndependentCheckerTests(unittest.TestCase):
    def test_exact_decimal_integrality_and_safe_bound(self):
        maximum = 2**53 - 1
        for token, expected in (("0", 0), ("1e3", 1000), ("42.000", 42), (str(maximum), maximum)):
            self.assertEqual(check.exact_count(token, maximum), expected)
        for token in ("nan", "1.1", "-1", "1e-100", str(maximum + 1), "9007199254740991.1", "1_000", " 1"):
            with self.subTest(token=token), self.assertRaises(check.GateFailure):
                check.exact_count(token, maximum)

    def test_exact_aggregation_includes_identical_duplicate_reference_vectors(self):
        records, _, _, _ = fixture()
        protocol = deepcopy(PROTOCOL)
        header = "\t".join(["GeneName", *[row["matrix_column"] for row in records], "999999"]) + "\n"
        protocol["header"] = {"first_field": "GeneName", "library_columns": 52, "bytes": len(header.encode()),
                              "sha256": hashlib.sha256(header.encode()).hexdigest()}
        names = ["Cd38", "Adgre1", "Csf1r", "reference", "reference", "Cd38"]
        content = header + "".join("\t".join([name, *[str(10 + i) for i in range(51)], "outside_selected_scope"]) + "\n" for name in names)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.gz"
            path.write_bytes(gzip.compress(content.encode(), mtime=0))
            groups, audit = check.aggregate_source(path, records, protocol)
        self.assertEqual(groups["reference"], [2 * (10 + i) for i in range(51)])
        self.assertEqual(groups["Cd38"], groups["reference"])
        self.assertEqual(audit["source_gene_rows"], 6)
        self.assertEqual(audit["gene_group_multiplicities"], {"Cd38": 2, "Adgre1": 1, "Csf1r": 1, "reference": 2})
        self.assertEqual(audit["source_library_totals_in_sample_order"], [6 * (10 + i) for i in range(51)])
        self.assertEqual(audit["source_library_totals_in_sample_order"], audit["aggregated_library_totals_in_sample_order"])

    def test_bounded_failure_review_records_fraction_and_never_reaches_later_rows(self):
        records, _, _, _ = fixture()
        protocol = deepcopy(PROTOCOL)
        header = "\t".join(["GeneName", *[row["matrix_column"] for row in records]]) + "\n"
        protocol["header"] = {"first_field": "GeneName", "library_columns": 51, "bytes": len(header.encode()),
                              "sha256": hashlib.sha256(header.encode()).hexdigest()}
        rows = ["\t".join([f"Synthetic{i}", *(["10"] * 51)]) + "\n" for i in range(5)]
        rows.append("\t".join(["SyntheticFraction", "100.25", *(["10"] * 50)]) + "\n")
        rows.append("This later row is outside the authorized parse and deliberately malformed\n")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.gz"
            path.write_bytes(gzip.compress((header + "".join(rows)).encode(), mtime=0))
            with self.assertRaises(check.GateFailure) as caught:
                check.aggregate_source(path, records, protocol, stop_after_source_line=7)
            self.assertEqual(caught.exception.code, "invalid_count")
            evidence = caught.exception.detail
            self.assertEqual(evidence["source_line"], 7)
            self.assertEqual(evidence["validated_source_rows"], 5)
            self.assertEqual(evidence["matrix_column"], "1000")
            self.assertEqual(evidence["raw_numeric_token"], "100.25")
            self.assertEqual(evidence["rejection_reason"], "fractional_noninteger")
            self.assertFalse(evidence["source_gene_is_one_of_three_targets"])
            with self.assertRaisesRegex(AssertionError, "no later rows inspected"):
                check.aggregate_source(path, records, protocol, stop_after_source_line=6)
        result = check.input_failure_result(records, protocol, "invalid_count")
        self.assertEqual(len(result["model_records"]), 14)
        self.assertEqual(result["completed_model_fits"], 0)
        self.assertEqual(result["sample_derived"], [])
        self.assertEqual(result["normalization_sets"], [])
        self.assertTrue(all(row["failure_code"] == "invalid_count" for row in result["model_records"]))

    def test_even_reference_median_is_arithmetic_on_ratios(self):
        protocol = deepcopy(PROTOCOL)
        protocol.update(minimum_reference_genes=4, minimum_gene_count=1)
        groups = {"Cd38": [1, 1, 1], "Adgre1": [1, 4, 1], "Csf1r": [1, 9, 1], "reference": [1, 100, 1]}
        factors, _, references, _ = check.independent_normalization(groups, [0, 1, 2], protocol)
        left = (4 ** (-1 / 3) + 9 ** (-1 / 3)) / 2
        middle = (4 ** (2 / 3) + 9 ** (2 / 3)) / 2
        scale = (left * middle * left) ** (1 / 3)
        np.testing.assert_allclose(factors, [left / scale, middle / scale, left / scale], atol=1e-14, rtol=1e-14)
        wrong = [math.exp(statistics.median([math.log(row[i]) - statistics.mean(map(math.log, row)) for row in groups.values()])) for i in range(3)]
        wrong_scale = math.exp(statistics.mean(map(math.log, wrong)))
        self.assertGreater(max(abs(a - b / wrong_scale) for a, b in zip(factors, wrong)), 1e-3)
        self.assertEqual(references, 4)

    def test_analytic_library_factors_and_subset_reference_reestimation(self):
        records, groups, multipliers, _ = fixture()
        whole = list(range(51))
        factors, _, references, _ = check.independent_normalization(groups, whole, PROTOCOL)
        scale = math.exp(statistics.mean(map(math.log, multipliers)))
        np.testing.assert_allclose(factors, np.array(multipliers) / scale, atol=1e-13, rtol=1e-13)
        groups["new_reference_after_deletion"] = [0 if row["age_months"] == 6 else 10 + i for i, row in enumerate(records)]
        subset = [i for i, row in enumerate(records) if row["age_months"] != 6]
        removed_factors, _, removed_references, _ = check.independent_normalization(groups, subset, PROTOCOL)
        self.assertEqual(removed_references, references + 1)
        self.assertAlmostEqual(math.prod(removed_factors) ** (1 / len(subset)), 1, places=12)
        self.assertGreater(max(abs(factors[i] - factor) for i, factor in zip(subset, removed_factors)), 1e-4)

    def test_qr_recovers_exact_coefficients_and_known_rmse(self):
        records, _, _, _ = fixture()
        age = np.array([row["age_months"] for row in records])
        i = np.arange(len(records))
        x = np.column_stack((np.ones(51), (age - 6) / 12, 5 + np.sin(i), 7 + np.cos(1.7 * i)))
        beta = np.array([1.3, -0.27, 0.42, 0.11])
        terms = ["intercept", check.AGE_TERM, "log2_Adgre1", "log2_Csf1r"]
        fitted = check.independent_fit(x @ beta, x, terms, age, PROTOCOL)
        np.testing.assert_allclose([item["estimate"] for item in fitted["coefficients"]], beta, atol=2e-13, rtol=1e-13)
        self.assertLess(fitted["residual_rmse"], 1e-13)
        self.assertEqual(fitted["rank"], 4)
        self.assertEqual(fitted["residual_df"], 47)
        scale = np.std(x, axis=0)
        scale[0] = 1
        self.assertAlmostEqual(fitted["condition_number"], np.linalg.cond(x / scale), places=10)
        expected_leverage = np.diag(x @ np.linalg.pinv(x))
        self.assertAlmostEqual(fitted["leverage_maximum"], expected_leverage.max(), places=12)

    def test_complete_family_and_failed_full_or_deleted_target_gates(self):
        records, groups, _, audit = fixture()
        result = check.reconstruct(groups, audit, records, PROTOCOL)
        self.assertEqual(result["classification"], "uniformly_positive_descriptive_direction")
        self.assertEqual(result["completed_model_fits"], 14)
        self.assertEqual(len(result["sample_derived"]), 306)
        self.assertEqual([item["sample_count"] for item in result["normalization_sets"]], [51, 43, 43, 43, 44, 41, 41])
        changed = deepcopy(groups)
        changed["Adgre1"] = [0] * 51
        result = check.reconstruct(changed, audit, records, PROTOCOL)
        self.assertEqual(result["classification"], "descriptive_check_infeasible")
        self.assertEqual(result["completed_model_fits"], 0)
        self.assertTrue(all(row["failure_code"] == "full_cohort_gate_failed" for row in result["model_records"][2:]))
        changed = deepcopy(groups)
        changed["Cd38"] = [100 + i if i < 16 or i >= 41 else 0 for i in range(51)]
        result = check.reconstruct(changed, audit, records, PROTOCOL)
        self.assertEqual(result["classification"], "descriptive_sensitivity_family_incomplete")
        self.assertEqual(result["model_records"][-1]["failure_code"], "target_availability")

    def test_direction_band_and_comparison_reject_wrong_counts(self):
        self.assertEqual(check.sign_family([1e-10], 1e-10), "mixed_or_numerically_zero")
        self.assertEqual(check.sign_family([-1e-10], 1e-10), "mixed_or_numerically_zero")
        self.assertEqual(check.sign_family([2e-10, 1], 1e-10), "positive")
        compare = check.Comparison(1e-10, 1e-9)
        compare.check({"factor": 1.0, "count": 100}, {"factor": 1 + 1e-12, "count": 100}, "test")
        with self.assertRaises(AssertionError):
            compare.check({"count": 100}, {"count": 101}, "test")
        with self.assertRaises(AssertionError):
            compare.check({"factor": 1.0}, {"factor": 1.001}, "test")


if __name__ == "__main__":
    unittest.main()
