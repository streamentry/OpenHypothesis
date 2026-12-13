"""Synthetic fractional-input checks; never inspect the real count matrix."""

from copy import deepcopy
from decimal import Decimal, localcontext
from fractions import Fraction
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gse314817_fractional_descriptive as fractional
import gse314817_descriptive as parent
from bulk_analysis import AnalysisError
from test_gse314817_descriptive import synthetic_records, synthetic_counts, matrix_text, write_matrix, write_samples


ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = json.loads((ROOT / "research/analyses/OH-0002/gse314817-fractional-descriptive/protocol.json").read_text())
PARENT_PROTOCOL = json.loads((parent.ANALYSIS_DIR / "protocol.json").read_text())


def parts(text):
    return fractional.parts_from_decimal(Decimal(str(text)))


def exact_for_integer_fixture(counts, indices):
    return {"targets": {gene: [parts(int(value)) for value in counts[index]] for gene, index in indices.items()},
            "library_totals": [parts(sum(int(row[i]) for row in counts)) for i in range(counts.shape[1])]}


def fractional_text(records, counts):
    values = np.asarray([[f"{int(value)}.125" for value in row] for row in counts], dtype=object)
    return matrix_text(records, values)


class DecimalTests(unittest.TestCase):
    def setUp(self):
        self.protocol = deepcopy(PROTOCOL)

    def parse(self, value):
        audit = fractional.conversion_audit(self.protocol["conversion_relative_tolerance"])
        result = fractional.parse_estimate(value, 2, "synthetic", self.protocol, audit)
        return result, fractional.conversion_summary(audit)

    def test_fractional_values_scientific_notation_and_inherited_integer_domain_are_distinct(self):
        for text in ("6530.978", "0.1", "1.25e2", "1e-12", "0", "9007199254740991"):
            result, _ = self.parse(text)
            self.assertEqual(Fraction(Decimal(fractional.exact_text(result))), Fraction(Decimal(text)))
        with self.assertRaises(AnalysisError):
            parent.parse_count("6530.978", 2, "synthetic")
        for text in ("", "nan", "Infinity", "-0.001", "9007199254740991.0000000001", "1_000", " 0.1"):
            with self.subTest(text=text), self.assertRaises(AnalysisError):
                self.parse(text)

    def test_exact_sum_is_independent_of_decimal_context_and_matches_fraction_oracle(self):
        texts = ["123.456789012345678901234567890123456789", "0.0000000000000000000000000000000000001", "12.3e-15", "987654.321098765432109876543210987654321"]
        expected = sum((Fraction(Decimal(text)) for text in texts), Fraction(0))
        with localcontext() as context:
            context.prec = 4
            total = fractional.ZERO
            for text in texts:
                total = fractional.add_exact(total, parts(text))
            actual_text = fractional.exact_text(total)
        self.assertEqual(Fraction(Decimal(actual_text)), expected)
        reversed_total = fractional.ZERO
        for text in reversed(texts):
            reversed_total = fractional.add_exact(reversed_total, parts(text))
        self.assertEqual(reversed_total, total)

    def test_relative_error_is_exact_and_reported_as_rational(self):
        _, summary = self.parse("0.1")
        actual = summary["source_cells"]["maximum_relative_error_exact"]
        actual = Fraction(int(actual["numerator"]), int(actual["denominator"]))
        expected = abs(Fraction.from_float(0.1) - Fraction(1, 10)) / Fraction(1, 10)
        self.assertEqual(actual, expected)
        self.assertEqual(summary["source_cells"]["checked_values"], 1)
        self.assertLessEqual(actual, Fraction(1, 10**12))

    def test_positive_underflow_and_nonzero_excessive_error_are_separate_checks(self):
        with self.assertRaises(AnalysisError) as raised:
            self.parse("1e-324")
        self.assertEqual(raised.exception.code, "float_conversion")
        with self.assertRaises(AnalysisError) as raised:
            self.parse("1e-320")
        self.assertEqual(raised.exception.code, "float_conversion_error")

    def test_rejected_conversion_is_retained_in_the_maximum_error_audit(self):
        for text, reason in (("1e-320", "relative_error_exceeds_tolerance"), ("1e-324", "positive_underflow")):
            audit = fractional.conversion_audit("1e-12")
            with self.subTest(text=text), self.assertRaises(AnalysisError):
                fractional.parse_estimate(text, 7, "synthetic", self.protocol, audit)
            report = fractional.conversion_summary(audit)["source_cells"]
            exact = report["maximum_relative_error_exact"]
            observed = Fraction(int(exact["numerator"]), int(exact["denominator"]))
            expected = abs(Fraction.from_float(float(text)) - Fraction(Decimal(text))) / Fraction(Decimal(text))
            self.assertEqual(observed, expected)
            self.assertGreater(observed, Fraction(1, 10**12))
            self.assertEqual(report["checked_values"], 1)
            self.assertEqual(report["positive_values"], 1)
            self.assertEqual(report["failed_conversion"]["reason"], reason)

    def test_long_exact_error_rationals_do_not_hit_integer_string_digit_limit(self):
        text = "1." + "0" * 5000 + "1"
        _, summary = self.parse(text)
        exact = summary["source_cells"]["maximum_relative_error_exact"]
        self.assertGreater(len(exact["denominator"]), 4300)
        observed = Fraction(Decimal(exact["numerator"])) / Fraction(Decimal(exact["denominator"]))
        expected = abs(Fraction(1) - Fraction(Decimal(text))) / Fraction(Decimal(text))
        self.assertEqual(observed, expected)

    def test_exact_relative_error_boundary_at_the_smallest_positive_float(self):
        # The smallest binary64 subnormal is an exact finite decimal too.
        # Nearby decimals yield errors just below/above 1e-12 respectively.
        base_coefficient = 5**1074
        exact_subnormal = (base_coefficient, -1074)
        _, summary = self.parse(fractional.exact_text(exact_subnormal))
        self.assertEqual(summary["source_cells"]["maximum_relative_error"], 0)
        inside = (base_coefficient * (10**12 + 1), -1086)
        outside = (base_coefficient * (10**12 - 1), -1086)
        self.parse(fractional.exact_text(inside))
        with self.assertRaises(AnalysisError) as raised:
            self.parse(fractional.exact_text(outside))
        self.assertEqual(raised.exception.code, "float_conversion_error")

    def test_exact_threshold_and_magnitude_do_not_follow_rounded_floats(self):
        below = parts("9.99999999999999999")
        self.assertEqual(float(fractional.decimal_from_parts(below)), 10.0)
        self.assertFalse(fractional.at_least_integer(below, 10))
        self.assertTrue(fractional.at_least_integer(parts("10.00000000000000001"), 10))
        maximum = self.protocol["max_count_estimate"]
        above = fractional.add_exact(parts(str(maximum) + ".0"), parts("0.0000000001"))
        self.assertEqual(float(fractional.decimal_from_parts(above)), float(maximum))
        self.assertTrue(fractional.greater_than_integer(above, maximum))


class MatrixTests(unittest.TestCase):
    def setUp(self):
        self.protocol = deepcopy(PROTOCOL)
        self.records = synthetic_records()
        self.counts, self.indices = synthetic_counts(self.records)

    def parse(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = write_matrix(directory, text, self.protocol)
            return fractional.read_matrix(path, self.records, self.protocol)

    def test_every_duplicate_row_and_long_decimal_is_preserved_exactly(self):
        long_value = "123.456789012345678901234567890123456789"
        rows = np.asarray([[long_value] * 51, ["0.1"] * 51, ["0.2"] * 51, ["10.25"] * 51], dtype=object)
        extras = [["Cd38", *([long_value] * 51)], ["GmSynthetic0", *(["10.25"] * 51)]]
        with localcontext() as context:
            context.prec = 5
            counts, indices, exact, audit = self.parse(matrix_text(self.records, rows, extras))
        target = Fraction(Decimal(long_value)) * 2
        expected_total = target + Fraction(1, 10) + Fraction(1, 5) + Fraction(41, 2)
        self.assertEqual(Fraction(Decimal(fractional.exact_text(exact["targets"]["Cd38"][0]))), target)
        self.assertEqual(Fraction(Decimal(audit["source_library_totals_exact_in_sample_order"][0])), expected_total)
        self.assertEqual(audit["source_library_totals_exact_in_sample_order"], audit["aggregated_library_totals_exact_in_sample_order"])
        self.assertEqual(audit["gene_group_multiplicities"], {"Cd38": 2, "Adgre1": 1, "Csf1r": 1, "GmSynthetic0": 2})
        self.assertEqual(audit["target_source_row_multiplicities"]["Cd38"], 2)
        self.assertEqual(counts[indices["Cd38"], 0], float(target))
        self.assertEqual(audit["source_gene_rows"], 6)
        self.assertEqual(audit["binary64_conversion"]["source_cells"]["checked_values"], 6 * 51)
        self.assertEqual(audit["binary64_conversion"]["symbol_aggregates"]["checked_values"], 4 * 51)
        self.assertEqual(audit["binary64_conversion"]["library_totals"]["checked_values"], 51)

    def test_exact_aggregate_and_library_bounds_fail_before_float_can_hide_overflow(self):
        maximum = self.protocol["max_count_estimate"]
        almost = str(maximum - 1) + ".9"
        rows = np.asarray([[almost] * 51, ["0"] * 51, ["0"] * 51], dtype=object)
        with self.assertRaises(AnalysisError) as raised:
            self.parse(matrix_text(self.records, rows, [["Cd38", *(["0.2"] * 51)]]))
        self.assertEqual(raised.exception.code, "aggregate_overflow")
        with self.assertRaises(AnalysisError) as raised:
            self.parse(matrix_text(self.records, rows, [["GmExtra", *(["0.2"] * 51)]]))
        self.assertEqual(raised.exception.code, "library_total_overflow")

    def test_selected_nontarget_validation_name_header_shape_and_positive_reference_identity(self):
        text = fractional_text(self.records, self.counts[:4])
        for invalid in ("NaN", "-0.1", "1e-324", "1e-320"):
            with self.subTest(invalid=invalid), self.assertRaises(AnalysisError):
                self.parse(text + "GmBad\t" + "\t".join([invalid] * 51) + "\n")
        for symbol in ("", "NA", " Cd38", "Cd38 ", "__summary", "ERCC-00001"):
            with self.subTest(symbol=symbol), self.assertRaises(AnalysisError):
                self.parse(text + symbol + "\t" + "\t".join(["1.5"] * 51) + "\n")
        with self.assertRaisesRegex(AnalysisError, "field count"):
            self.parse(text + "GmWrong\t1.5\n")
        with self.assertRaisesRegex(AnalysisError, "Missing exact target"):
            self.parse(text.replace("Cd38\t", "cd38\t"))
        first, second = self.records[0]["matrix_column"], self.records[1]["matrix_column"]
        with self.assertRaises(AnalysisError):
            self.parse(text.replace(first, second, 1))
        # Zero and positive fractions preserve exactly the reference membership.
        extra = ["GmZeros", "0.000", *(["0.125"] * 50)]
        counts, _, _, audit = self.parse(matrix_text(self.records, self.counts[:3], [extra]))
        self.assertEqual(counts[-1, 0], 0)
        self.assertTrue(np.all(counts[-1, 1:] > 0))
        self.assertTrue(audit["binary64_reference_positivity_matches_exact"])

    def test_full_header_snapshot_is_checked_and_failure_retains_conversion_access_depth(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_matrix(directory, fractional_text(self.records, self.counts[:3]), self.protocol)
            self.protocol["header"]["sha256"] = "0" * 64
            with self.assertRaisesRegex(AnalysisError, "byte snapshot"):
                fractional.read_matrix(path, self.records, self.protocol)
        text = matrix_text(self.records, self.counts[:3]) + "GmBad\t" + "\t".join(["nan"] * 51) + "\n"
        with self.assertRaises(AnalysisError) as raised:
            self.parse(text)
        self.assertEqual(raised.exception.matrix_audit["validated_source_rows"], 3)
        self.assertFalse(raised.exception.matrix_audit["validation_complete"])
        self.assertEqual(raised.exception.matrix_audit["binary64_conversion"]["source_cells"]["checked_values"], 3 * 51)


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.protocol = deepcopy(PROTOCOL)
        self.records = synthetic_records()
        self.counts, self.indices = synthetic_counts(self.records)

    def test_integer_fixture_has_identical_all_fourteen_point_fits_to_immutable_parent(self):
        for slope in (0.65, -0.65):
            counts, indices = synthetic_counts(self.records, slope=slope)
            expected = parent.run_analysis(counts, self.records, indices, PARENT_PROTOCOL)
            exact = exact_for_integer_fixture(counts, indices)
            with patch.object(parent.bulk_analysis, "fit_hc3", side_effect=AssertionError("inference forbidden")):
                actual = fractional.run_analysis(counts.astype(float), self.records, indices, exact, self.protocol)
            self.assertEqual(actual["classification"], expected["classification"])
            parent.compare_results(expected["model_records"], actual["model_records"])
            parent.compare_results(expected["cohort_summaries"], actual["cohort_summaries"])
            parent.compare_results(expected["model_specific_summaries"], actual["model_specific_summaries"])
            self.assertEqual(actual["completed_model_fits"], 14)
            self.assertEqual(len(actual["sample_derived"]), 306)
            self.assertFalse(actual["is_new_cohort_relative_to_parent"])
            for old, new in zip(expected["sample_derived"], actual["sample_derived"]):
                for gene in parent.GENES:
                    self.assertEqual(Decimal(new[f"{gene}_count_estimate_exact"]), old[f"{gene}_raw_count"])
                self.assertEqual(new["median_ratio_size_factor"], old["median_ratio_size_factor"])

    def test_fractional_matrix_uses_all_seven_normalizations_and_preserves_derived_decimals(self):
        with tempfile.TemporaryDirectory() as directory:
            text = fractional_text(self.records, self.counts)
            extra = ["GmNewReference", *["0" if record["age_months"] == 6 else "0.125" for record in self.records]]
            text += "\t".join(extra) + "\n"
            path = write_matrix(directory, text, self.protocol)
            counts, indices, exact, audit = fractional.read_matrix(path, self.records, self.protocol)
        with patch.object(parent, "median_ratio_size_factors", wraps=parent.median_ratio_size_factors) as normalizer:
            result = fractional.run_analysis(counts, self.records, indices, exact, self.protocol)
        self.assertEqual([call.args[0].shape[1] for call in normalizer.call_args_list], [51, 43, 43, 43, 44, 41, 41])
        self.assertEqual(result["completed_model_fits"], 14)
        self.assertEqual(result["normalization_sets"][1]["all_positive_reference_genes"], result["normalization_sets"][0]["all_positive_reference_genes"] + 1)
        first = result["sample_derived"][0]
        self.assertEqual(Decimal(first["Cd38_count_estimate_exact"]), Decimal(int(self.counts[0, 0])) + Decimal("0.125"))
        self.assertEqual(first["library_total_count_estimate_exact"], audit["source_library_totals_exact_in_sample_order"][0])
        rendered = fractional.artifacts(result)
        self.assertIn("Cd38_count_estimate_exact", rendered["sample-derived.csv"])
        self.assertNotIn("Cd38_raw_count", rendered["sample-derived.csv"])
        self.assertNotIn("standard_error", rendered["model-results.csv"])

    def test_exact_target_availability_cannot_be_promoted_by_rounding_to_ten(self):
        counts = self.counts.astype(float)
        counts[0] = 10.0
        exact_targets = exact_for_integer_fixture(self.counts, self.indices)["targets"]
        exact_targets["Cd38"] = [parts("10")] * 25 + [parts("9.99999999999999999")] * 26
        self.assertTrue(np.all(counts[0] >= 10))
        with patch.object(parent, "normalize_set", side_effect=AssertionError("rounded target gate reached parent")):
            with self.assertRaises(AnalysisError) as raised:
                fractional.normalize_set(counts, self.indices, exact_targets, self.protocol)
        self.assertEqual(raised.exception.code, "target_availability")
        self.assertEqual(raised.exception.count_depth["Cd38"]["passing_samples"], 25)
        exact_targets["Cd38"][25] = parts("10")
        _, _, report = fractional.normalize_set(counts, self.indices, exact_targets, self.protocol)
        self.assertEqual(report["target_count_depth"]["Cd38"]["passing_samples"], 26)

    def test_low_depth_and_deletion_failures_keep_inherited_precedence(self):
        counts = self.counts.copy()
        counts[0] = 0
        counts[0, :16] = 100
        counts[0, -10:] = 200
        exact = exact_for_integer_fixture(counts, self.indices)
        result = fractional.run_analysis(counts, self.records, self.indices, exact, self.protocol)
        self.assertEqual(result["classification"], "descriptive_sensitivity_family_incomplete")
        self.assertEqual(len(result["model_records"]), 14)
        counts[0] = 1
        result = fractional.run_analysis(counts, self.records, self.indices, exact_for_integer_fixture(counts, self.indices), self.protocol)
        self.assertEqual(result["classification"], "descriptive_check_infeasible")
        self.assertEqual(result["completed_model_fits"], 0)
        self.assertEqual(result["model_records"][-1]["failure_code"], "full_cohort_gate_failed")

    def test_no_new_downstream_underflow_exception_policy_is_introduced(self):
        exact = exact_for_integer_fixture(self.counts, self.indices)
        # Parent numerical settings are inherited; only conversion has new gates.
        observed = []
        original = parent.normalize_set
        def checking(*args):
            observed.append(np.geterr()["under"])
            return original(*args)
        with np.errstate(under="ignore"), patch.object(parent, "normalize_set", side_effect=checking):
            fractional.normalize_set(self.counts, self.indices, exact["targets"], self.protocol)
        self.assertEqual(observed, ["ignore"])


class ProvenanceTests(unittest.TestCase):
    def test_protocol_limits_changes_to_numeric_domain_and_pins_parent_inventory(self):
        fractional.validate_protocol(PROTOCOL)
        for key, value in (("minimum_gene_count", 9), ("expected_fits", 12), ("age_center_months", 3),
                           ("conversion_relative_tolerance", "1e-3"), ("reference_positivity_comparison", "binary64_only"),
                           ("upstream_assignment_parameters_verified", True)):
            changed = deepcopy(PROTOCOL)
            changed[key] = value
            with self.subTest(key=key), self.assertRaises(AnalysisError):
                fractional.validate_protocol(changed)
        changed = deepcopy(PROTOCOL)
        changed["parent"]["recorded_outputs"] = changed["parent"]["recorded_outputs"][:-1]
        with self.assertRaisesRegex(AnalysisError, "six-file"):
            fractional.validate_protocol(changed)
        changed = deepcopy(PROTOCOL)
        changed["parent"]["samples"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(AnalysisError, "Parent samples"):
            fractional.validate_protocol(changed)

    def test_new_old_freezes_and_every_parent_artifact_are_checked_before_acquisition(self):
        def frozen(arguments, **kwargs):
            return (ROOT / arguments[-1].split(":", 1)[1]).read_bytes()
        with patch.object(parent, "check_freeze") as freeze, patch.object(fractional.subprocess, "check_output", side_effect=frozen) as git:
            fractional.check_freezes("a" * 40, Path("protocol.json"), Path("plan.md"), Path("samples.csv"), PROTOCOL)
        self.assertEqual(freeze.call_count, 2)
        self.assertEqual(git.call_count, 10)
        changed = deepcopy(PROTOCOL)
        changed["parent"]["recorded_outputs"][1]["sha256"] = "0" * 64
        with patch.object(parent, "check_freeze"), patch.object(fractional.subprocess, "check_output", side_effect=frozen):
            with self.assertRaisesRegex(AnalysisError, "Immutable parent"):
                fractional.check_freezes("a" * 40, Path("protocol.json"), Path("plan.md"), Path("samples.csv"), changed)
        with patch.object(fractional, "check_freezes", side_effect=AnalysisError("freeze", "not published")), \
             patch.object(parent, "acquire_matrix", side_effect=AssertionError("source before freeze")) as acquire:
            with self.assertRaisesRegex(AnalysisError, "not published"):
                fractional.main(["--freeze-commit", "a" * 40, "--download"])
        acquire.assert_not_called()

    def fixture(self, directory, bad_count=False):
        root = Path(directory)
        protocol = deepcopy(PROTOCOL)
        records = synthetic_records()
        counts, _ = synthetic_counts(records)
        text = fractional_text(records, counts)
        if bad_count:
            text += "GmBad\t" + "\t".join(["NaN"] * 51) + "\n"
        matrix = write_matrix(root, text, protocol)
        protocol["expected_matrix_sha256"] = parent.file_digest(matrix)["sha256"]
        samples, plan, config = root / "samples.csv", root / "plan.md", root / "protocol.json"
        write_samples(samples, records, protocol)
        plan.write_text("Synthetic decimal protocol only.\n")
        config.write_text(parent.json_text(protocol))
        output = root / "outputs"
        arguments = ["--freeze-commit", "a" * 40, "--protocol", str(config), "--plan", str(plan),
                     "--samples", str(samples), "--matrix", str(matrix), "--output-dir", str(output)]
        return matrix, output, arguments

    def run_fixture(self, arguments, downloaded=None):
        response = {"side_effect": AssertionError("network forbidden")} if downloaded is None else {"return_value": io.BytesIO(downloaded)}
        with patch.object(fractional, "check_freezes"), patch.object(fractional, "validate_protocol"), patch.object(parent, "urlopen", **response):
            return fractional.main(arguments)

    def test_fractional_execution_replay_and_source_restore_preserve_both_analysis_records(self):
        protected = [ROOT / item["path"] for item in [PROTOCOL["parent"]["engine"], *PROTOCOL["parent"]["recorded_outputs"]]]
        parent_before = {path: (parent.file_digest(path), path.stat().st_mtime_ns) for path in protected}
        with tempfile.TemporaryDirectory() as directory:
            matrix, output, arguments = self.fixture(directory)
            self.run_fixture(arguments)
            before = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in output.iterdir()}
            self.run_fixture([*arguments, "--verify"])
            self.assertEqual(before, {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in before})
            saved = matrix.read_bytes()
            matrix.unlink()
            with self.assertRaisesRegex(AnalysisError, "Cached source is missing"):
                self.run_fixture([*arguments, "--verify"])
            self.run_fixture([*arguments, "--verify", "--download"], saved)
            self.assertEqual(before, {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in before})
            self.assertEqual(matrix.read_bytes(), saved)
            with self.assertRaisesRegex(AnalysisError, "immutable"):
                self.run_fixture(arguments)
        self.assertEqual(parent_before, {path: (parent.file_digest(path), path.stat().st_mtime_ns) for path in protected})

    def test_source_checksum_bad_download_and_changed_output_stop_before_parsing_or_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            matrix, output, arguments = self.fixture(directory)
            self.run_fixture(arguments)
            before = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in output.iterdir()}
            saved = matrix.read_bytes()
            wrong = saved[:-1] + bytes([saved[-1] ^ 1])
            matrix.write_bytes(wrong)
            with patch.object(fractional, "read_matrix", side_effect=AssertionError("wrong source parsed")):
                with self.assertRaisesRegex(AnalysisError, "compressed source bytes"):
                    self.run_fixture([*arguments, "--verify", "--download"])
            matrix.unlink()
            with self.assertRaisesRegex(AnalysisError, "Downloaded compressed source bytes"):
                self.run_fixture([*arguments, "--verify", "--download"], wrong)
            self.assertFalse(matrix.exists())
            self.assertFalse(matrix.with_name(matrix.name + ".part").exists())
            self.assertEqual(before, {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in before})
            matrix.write_bytes(saved)
            table = output / "sample-derived.csv"
            table.write_text(table.read_text() + "\n")
            with self.assertRaisesRegex(AnalysisError, "output checksum"):
                self.run_fixture([*arguments, "--verify"])

    def test_original_cli_forms_interpretation_flags_parent_provenance_and_nonruns(self):
        with tempfile.TemporaryDirectory() as directory:
            _, output, arguments = self.fixture(directory)
            combined = ["--freeze-commit=" + arguments[1], *arguments[2:]]
            self.run_fixture(combined)
            self.run_fixture([*arguments, "--verify"])
            record = output / "execution.json"
            original = record.read_bytes()
            for flag in ("strict_cohort_screen_passed", "inferential_intervals_or_p_values", "confirmatory_evidence", "upstream_matrix_redistributed"):
                changed = json.loads(original)
                changed[flag] = True
                record.write_text(parent.json_text(changed))
                with self.subTest(flag=flag), self.assertRaisesRegex(AnalysisError, "interpretation invariant"):
                    self.run_fixture([*arguments, "--verify"])
            changed = json.loads(original)
            changed["command"][2] = "--freeze-commit=" + "b" * 40
            record.write_text(parent.json_text(changed))
            with self.assertRaisesRegex(AnalysisError, "wrong freeze"):
                self.run_fixture([*arguments, "--verify"])
            changed = json.loads(original)
            changed["provenance"]["parent"]["stop_commit"] = "f" * 40
            record.write_text(parent.json_text(changed))
            with self.assertRaisesRegex(AnalysisError, "provenance changed"):
                self.run_fixture([*arguments, "--verify"])
        with tempfile.TemporaryDirectory() as directory:
            matrix, output, arguments = self.fixture(directory)
            with patch.object(parent, "numerical_runtime", return_value={"python": "wrong"}):
                with self.assertRaisesRegex(AnalysisError, "Runtime differs"):
                    self.run_fixture(arguments)
            self.assertFalse(output.exists())
            matrix.unlink()
            with self.assertRaisesRegex(AnalysisError, "Cached source is missing"):
                self.run_fixture(arguments)
            self.assertFalse(output.exists())

    def test_bad_acquired_decimal_is_recorded_as_a_durable_failure_without_float_nan(self):
        with tempfile.TemporaryDirectory() as directory:
            _, output, arguments = self.fixture(directory, bad_count=True)
            self.run_fixture(arguments)
            result = json.loads((output / "results.json").read_text())
            self.assertEqual(result["classification"], "descriptive_check_infeasible")
            self.assertEqual(result["failure_code"], "invalid_count_estimate")
            self.assertEqual(result["completed_model_fits"], 0)
            self.assertEqual(len(result["model_records"]), 14)
            self.assertEqual(result["measurement"], "symbol_aggregated_supplied_count_estimates")
            self.run_fixture([*arguments, "--verify"])


if __name__ == "__main__":
    unittest.main()
