"""Synthetic complete-family checks; no actual GSE314817 rows are accessed."""

from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
import tempfile
import unittest

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import independent_check as check
from exact_fraction import canonical_decimal_text, checked_binary64

PROTOCOL = json.loads((Path(__file__).resolve().parent.parent / "protocol.json").read_text())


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
        for name, value in zip(check.GENES, (response, marker1, marker2)):
            groups[name].append(Fraction(Decimal(f"{(2**value - 1) * multipliers[i]:.6f}")))
    for k in range(1001):
        groups[f"reference{k}"] = [Fraction(100 + k, 8) * value for value in multipliers]
    float_groups = {name: [float(value) for value in row] for name, row in groups.items()}
    totals = [sum(column) for column in zip(*groups.values())]
    return records, groups, float_groups, multipliers, totals


def write_fixture(directory, records, rows, protocol):
    header = "\t".join(["GeneName", *[row["matrix_column"] for row in records], "999999"]) + "\n"
    protocol["header"] = {"first_field": "GeneName", "library_columns": 52,
                          "bytes": len(header.encode()), "sha256": hashlib.sha256(header.encode()).hexdigest()}
    contents = header + "".join("\t".join([name, *[canonical_decimal_text(value) for value in row], "outside_scope"]) + "\n" for name, row in rows)
    path = Path(directory) / "synthetic.gz"
    path.write_bytes(gzip.compress(contents.encode(), mtime=0))
    return path


class IndependentFamilyTests(unittest.TestCase):
    def test_parser_aggregates_all_fractional_rows_and_audits_each_conversion_class(self):
        records, groups, _, _, _ = fixture()
        rows = [(name, groups[name]) for name in check.GENES]
        reference = [Fraction(5, 8)] * 51
        rows += [("reference", reference), ("reference", reference), ("Cd38", groups["Cd38"])]
        protocol = deepcopy(PROTOCOL)
        with tempfile.TemporaryDirectory() as directory:
            path = write_fixture(directory, records, rows, protocol)
            exact, floating, totals, audit = check.aggregate_source(path, records, protocol)
        self.assertEqual(exact["reference"], [Fraction(5, 4)] * 51)
        self.assertEqual(exact["Cd38"], [2 * value for value in groups["Cd38"]])
        self.assertEqual(totals, [sum(column) for column in zip(*exact.values())])
        self.assertEqual(audit["source_gene_rows"], 6)
        self.assertEqual(audit["unique_gene_name_count"], 4)
        self.assertEqual(audit["binary64_conversion"]["source_cells"]["checked_values"], 306)
        self.assertEqual(audit["binary64_conversion"]["symbol_aggregates"]["checked_values"], 204)
        self.assertEqual(audit["binary64_conversion"]["library_totals"]["checked_values"], 51)
        self.assertEqual(audit["source_library_totals_exact_in_sample_order"], audit["aggregated_library_totals_exact_in_sample_order"])
        self.assertTrue(audit["binary64_reference_positivity_matches_exact"])
        self.assertEqual(floating["reference"], [1.25] * 51)

    def test_conversion_tracker_preserves_exact_maximum_rational_error(self):
        tracker = check.ConversionTracker("1e-12")
        values = [Fraction(0), Fraction(1, 10), Fraction(7, 10), Fraction(1, 8)]
        errors = []
        for value in values:
            tracker.convert(value, "source_cells")
            errors.append(checked_binary64(value, Fraction(1, 10**12))[1])
        actual = tracker.summary()["source_cells"]
        self.assertEqual(actual["checked_values"], 4)
        self.assertEqual(actual["positive_values"], 3)
        self.assertEqual(Fraction(int(actual["maximum_relative_error_exact"]["numerator"]),
                                  int(actual["maximum_relative_error_exact"]["denominator"])), max(errors))

    def test_analytic_factors_and_whole_cohort_reference_reestimation(self):
        records, groups, floating, multipliers, _ = fixture()
        factors, _, references, _ = check.independent_normalization(groups, floating, list(range(51)), PROTOCOL)
        scale = math.exp(statistics.mean(map(math.log, multipliers)))
        np.testing.assert_allclose(factors, np.array(multipliers) / scale, atol=1e-13, rtol=1e-13)
        groups["eligible_after_deletion"] = [Fraction(0) if row["age_months"] == 6 else Fraction(10 + i, 4) for i, row in enumerate(records)]
        floating["eligible_after_deletion"] = [float(value) for value in groups["eligible_after_deletion"]]
        subset = [i for i, row in enumerate(records) if row["age_months"] != 6]
        _, _, new_references, _ = check.independent_normalization(groups, floating, subset, PROTOCOL)
        self.assertEqual(new_references, references + 1)

    def test_even_reference_median_remains_arithmetic_on_ratios(self):
        protocol = deepcopy(PROTOCOL)
        protocol.update(minimum_reference_genes=4, minimum_gene_count=1)
        groups = {"Cd38": list(map(Fraction, [1, 1, 1])), "Adgre1": list(map(Fraction, [1, 4, 1])),
                  "Csf1r": list(map(Fraction, [1, 9, 1])), "reference": list(map(Fraction, [1, 100, 1]))}
        floating = {name: list(map(float, row)) for name, row in groups.items()}
        factors, _, _, _ = check.independent_normalization(groups, floating, [0, 1, 2], protocol)
        left = (4 ** (-1 / 3) + 9 ** (-1 / 3)) / 2
        middle = (4 ** (2 / 3) + 9 ** (2 / 3)) / 2
        scale = (left * middle * left) ** (1 / 3)
        np.testing.assert_allclose(factors, [left / scale, middle / scale, left / scale], atol=1e-14, rtol=1e-14)

    def test_complete_fractional_family_and_exact_threshold_failure(self):
        records, groups, floating, _, totals = fixture()
        result = check.reconstruct(groups, floating, totals, records, PROTOCOL)
        self.assertEqual(result["classification"], "uniformly_positive_descriptive_direction")
        self.assertEqual(result["completed_model_fits"], 14)
        self.assertEqual(len(result["sample_derived"]), 306)
        self.assertEqual([row["sample_count"] for row in result["normalization_sets"]], [51, 43, 43, 43, 44, 41, 41])
        for gene in check.GENES:
            self.assertEqual(Fraction(Decimal(result["sample_derived"][0][f"{gene}_count_estimate_exact"])), groups[gene][0])
        groups["Cd38"] = [Fraction(Decimal("9.99999999999999999"))] * 51
        floating["Cd38"] = [10.0] * 51
        failed = check.reconstruct(groups, floating, totals, records, PROTOCOL)
        self.assertEqual(failed["classification"], "descriptive_check_infeasible")
        self.assertEqual(failed["completed_model_fits"], 0)
        self.assertEqual(failed["normalization_sets"][0]["target_count_depth"]["Cd38"]["passing_samples"], 0)

    def test_independent_qr_recovers_known_point_coefficients(self):
        records, _, _, _, _ = fixture()
        age = np.array([row["age_months"] for row in records])
        index = np.arange(51)
        design = np.column_stack((np.ones(51), (age - 6) / 12, 5 + np.sin(index), 7 + np.cos(index * 1.7)))
        coefficients = np.array([1.3, -0.27, 0.42, 0.11])
        terms = ["intercept", check.AGE_TERM, "log2_Adgre1", "log2_Csf1r"]
        fit = check.independent_fit(design @ coefficients, design, terms, age, PROTOCOL)
        np.testing.assert_allclose([term["estimate"] for term in fit["coefficients"]], coefficients, atol=2e-13, rtol=1e-13)
        self.assertLess(fit["residual_rmse"], 1e-13)
        self.assertEqual(fit["residual_df"], 47)
        self.assertFalse({"standard_error", "p_value", "interval_lower", "interval_upper"}.intersection(fit))


if __name__ == "__main__":
    unittest.main()
