"""Synthetic checks only: no real GSE314817 rows are read or downloaded."""

from copy import deepcopy
from collections import Counter
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gse314817_descriptive as descriptive
from bulk_analysis import AnalysisError


ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = json.loads((ROOT / "research/analyses/OH-0002/gse314817-descriptive/protocol.json").read_text())


def synthetic_records():
    records = []
    for age in descriptive.AGES:
        for _ in range(PROTOCOL["cohort"]["expected_age_counts"][str(age)]):
            index = len(records)
            records.append({"matrix_column": str(9000000 + index), "geo_accession": f"GSM{9000000 + index}",
                            "biosample": f"SAMN{8000000 + index}", "sra_experiment": f"SRX{7000000 + index}",
                            "animal_id": str(1000 + index), "age_months": age,
                            "sex": "male", "strain": "C57BL/6J", "tissue": "liver"})
    return records


def synthetic_counts(records, slope=0.65, reference_genes=1005):
    index = np.arange(len(records))
    age = np.array([(record["age_months"] - 6) / 12 for record in records])
    library_multiplier = 1 + index % 4
    adgre1 = 6.0 + 0.3 * np.sin(index * 1.37)
    csf1r = 6.5 + 0.35 * np.cos(index * 1.91)
    cd38 = 5.8 + slope * age + 0.10 * adgre1 + 0.08 * csf1r + 0.02 * np.sin(index * 2.3)
    targets = [np.rint((2**value - 1) * library_multiplier).astype(np.int64) for value in (cd38, adgre1, csf1r)]
    references = [(100 + j % 29) * library_multiplier for j in range(reference_genes)]
    return np.array([*targets, *references]), {gene: i for i, gene in enumerate(descriptive.GENES)}


def matrix_text(records, counts, extras=(), unselected=False):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
    columns = [record["matrix_column"] for record in records]
    writer.writerow(["GeneName", *columns, *(["99999999"] if unselected else [])])
    names = [*descriptive.GENES, *[f"GmSynthetic{i}" for i in range(len(counts) - 3)]]
    for name, row in zip(names, counts):
        writer.writerow([name, *row, *(["not_an_analysis_input"] if unselected else [])])
    for row in extras:
        writer.writerow(row)
    return buffer.getvalue()


def write_matrix(directory, text, protocol):
    header = text.splitlines(keepends=True)[0].encode()
    protocol["header"] = {"first_field": "GeneName", "library_columns": len(header.decode().rstrip("\n").split("\t")) - 1,
                          "bytes": len(header), "sha256": hashlib.sha256(header).hexdigest()}
    path = Path(directory) / "synthetic-matrix.txt.gz"
    path.write_bytes(gzip.compress(text.encode(), mtime=0))
    protocol["expected_matrix_bytes"] = path.stat().st_size
    return path


def write_samples(path, records, protocol):
    with Path(path).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=descriptive.SAMPLE_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    protocol["sample_map_sha256"] = descriptive.file_digest(path)["sha256"]


def all_fit_records(value=0.5):
    fits = []
    for omitted in (None, *descriptive.AGES):
        set_id = "full" if omitted is None else f"omit_age_{omitted}"
        for model in descriptive.MODELS:
            fits.append({"set_id": set_id, "model": model, "status": "estimable", "age_coefficient_per_12_months": value})
    return fits


class InputTests(unittest.TestCase):
    def setUp(self):
        self.protocol = deepcopy(PROTOCOL)
        self.records = synthetic_records()
        self.counts, self.indices = synthetic_counts(self.records)

    def parse(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = write_matrix(directory, text, self.protocol)
            return descriptive.read_matrix(path, self.records, self.protocol)

    def test_protocol_matches_frozen_choices_and_rejects_scope_changes(self):
        descriptive.validate_protocol(PROTOCOL)
        for key, value in (("gene_aggregation", "drop_duplicates"), ("minimum_reference_genes", 10),
                           ("age_scale_months", 1), ("confirmatory_evidence", True),
                           ("residual_rmse", "sqrt(SSE/df)")):
            changed = deepcopy(PROTOCOL)
            changed[key] = value
            with self.subTest(key=key), self.assertRaisesRegex(AnalysisError, key):
                descriptive.validate_protocol(changed)

    def test_exact_decimal_parsing_prevents_float_rounding_and_nonfinite_counts(self):
        for text, expected in (("0", 0), ("1.0", 1), ("10e2", 1000),
                               ("9007199254740991", 9007199254740991), ("9007199254740991.0", 9007199254740991)):
            self.assertEqual(descriptive.parse_count(text, 2, "synthetic"), expected)
        for text in ("", "nan", "NaN", "sNaN", "Infinity", "-1", "0.01", "1e-100",
                     "9007199254740992", "9007199254740991.1", "1e100000", "1_000", " 10", "10 "):
            with self.subTest(text=text), self.assertRaises(AnalysisError):
                descriptive.parse_count(text, 2, "synthetic")

    def test_every_source_row_is_summed_by_exact_symbol_and_totals_are_preserved(self):
        small = self.counts[:4]
        extras = [["Cd38", *small[0]], ["GmSynthetic0", *small[3]], ["GmSynthetic0", *small[3]], ["cd38", *([2] * 51)]]
        counts, indices, audit = self.parse(matrix_text(self.records, small, extras))
        np.testing.assert_array_equal(counts[indices["Cd38"]], 2 * small[0])
        np.testing.assert_array_equal(counts[3], 3 * small[3])
        self.assertEqual(audit["source_gene_rows"], 8)
        self.assertEqual(audit["unique_gene_name_count"], 5)
        self.assertEqual(audit["target_source_row_multiplicities"], {"Cd38": 2, "Adgre1": 1, "Csf1r": 1})
        self.assertEqual(audit["gene_group_multiplicities"]["GmSynthetic0"], 3)
        self.assertEqual(audit["gene_group_multiplicities"]["cd38"], 1)
        self.assertEqual(sum(audit["gene_group_multiplicities"].values()), 8)
        np.testing.assert_array_equal(counts.sum(axis=0), audit["source_library_totals_in_sample_order"])
        self.assertEqual(audit["source_library_totals_in_sample_order"], audit["aggregated_library_totals_in_sample_order"])

    def test_all_selected_nontarget_cells_are_validated_but_other_libraries_are_outside_scope(self):
        self.parse(matrix_text(self.records, self.counts[:4], unselected=True))
        for invalid in ("nan", "-1", "1.5", "", "9007199254740992"):
            text = matrix_text(self.records, self.counts[:3], [["GmInvalid", invalid, *([1] * 50)]])
            with self.subTest(invalid=invalid), self.assertRaises(AnalysisError):
                self.parse(text)
        with self.assertRaisesRegex(AnalysisError, "field count"):
            self.parse(matrix_text(self.records, self.counts[:3], [["GmBadWidth", 1]]))

    def test_missing_and_ambiguous_gene_names_summary_spike_and_missing_target_stop(self):
        for symbol in ("", "NA", "N/A", "NaN", "nan", "null", "None", " Cd38", "Cd38 ", "__no_feature", "ERCC-00001"):
            with self.subTest(symbol=symbol), self.assertRaises(AnalysisError):
                self.parse(matrix_text(self.records, self.counts[:3], [[symbol, *([1] * 51)]]))
        text = matrix_text(self.records, self.counts[:3]).replace("Cd38\t", "cd38\t")
        with self.assertRaisesRegex(AnalysisError, "Missing exact target"):
            self.parse(text)

    def test_aggregate_library_overflows_and_zero_library_are_distinct_stops(self):
        matrix = np.zeros((3, 51), dtype=np.int64)
        matrix[0] = descriptive.MAX_EXACT_INTEGER
        with self.assertRaisesRegex(AnalysisError, "aggregate exceeds"):
            self.parse(matrix_text(self.records, matrix, [["Cd38", *([1] * 51)]]))
        matrix[1] = 1
        with self.assertRaisesRegex(AnalysisError, "library total exceeds"):
            self.parse(matrix_text(self.records, matrix))
        matrix = self.counts[:3].copy()
        matrix[:, 0] = 0
        with self.assertRaisesRegex(AnalysisError, "zero total"):
            self.parse(matrix_text(self.records, matrix))

    def test_complete_header_identity_uniqueness_and_sample_membership_are_required(self):
        text = matrix_text(self.records, self.counts[:3])
        with tempfile.TemporaryDirectory() as directory:
            path = write_matrix(directory, text, self.protocol)
            self.protocol["header"]["sha256"] = "0" * 64
            with self.assertRaisesRegex(AnalysisError, "byte snapshot"):
                descriptive.read_matrix(path, self.records, self.protocol)
        first, second = self.records[0]["matrix_column"], self.records[1]["matrix_column"]
        for changed in (text.replace(first, second, 1), text.replace(first, "lib" + first, 1), text.replace(first, "123456789", 1)):
            with self.subTest(changed=changed[:40]), self.assertRaises(AnalysisError):
                self.parse(changed)

    def test_sample_identity_age_counts_and_exact_sample_map_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "samples.csv"
            write_samples(path, self.records, self.protocol)
            parsed = descriptive.read_samples(path, self.protocol)
            self.assertEqual(parsed, self.records)
            for key, value in (("animal_id", self.records[1]["animal_id"]), ("matrix_column", self.records[1]["matrix_column"]),
                               ("biosample", self.records[1]["biosample"]), ("age_months", 9), ("sex", "female")):
                changed = deepcopy(self.records)
                changed[0][key] = value
                write_samples(path, changed, self.protocol)
                with self.subTest(key=key), self.assertRaises(AnalysisError):
                    descriptive.read_samples(path, self.protocol)
            write_samples(path, self.records, self.protocol)
            path.write_text(path.read_text() + "\n")
            with self.assertRaisesRegex(AnalysisError, "checksum"):
                descriptive.read_samples(path, self.protocol)


class NumericalTests(unittest.TestCase):
    def setUp(self):
        self.protocol = deepcopy(PROTOCOL)
        self.records = synthetic_records()
        self.counts, self.indices = synthetic_counts(self.records)

    def test_point_ols_matches_independent_lstsq_coefficients_rmse_and_scaled_condition(self):
        index = np.arange(51)
        ages = np.array([record["age_months"] for record in self.records])
        age = (ages - 6) / 12
        design = np.column_stack((np.ones(51), age, 6 + np.sin(index), 7 + np.cos(index * 1.4)))
        y = design @ np.array([2, 0.8, 0.4, -0.1]) + 0.1 * np.sin(index * 2.3)
        terms = ["intercept", descriptive.AGE_TERM, "log2_Adgre1", "log2_Csf1r"]
        fit = descriptive.fit_point_ols(y, design, terms, ages, self.protocol)
        expected, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
        np.testing.assert_allclose([term["estimate"] for term in fit["coefficients"]], expected, atol=1e-11, rtol=1e-11)
        self.assertEqual(fit["rank"], rank)
        self.assertEqual(fit["residual_df"], 47)
        self.assertAlmostEqual(fit["residual_rmse"], np.sqrt(np.mean((y - design @ expected) ** 2)), places=12)
        scales = np.std(design, axis=0)
        scales[0] = 1
        self.assertAlmostEqual(fit["condition_number"], np.linalg.cond(design / scales), places=10)
        independent_hat = np.diag(design @ np.linalg.pinv(design))
        self.assertAlmostEqual(fit["leverage_maximum"], independent_hat.max(), places=12)

    def test_positive_and_negative_complete_families_have_exactly_fourteen_fits_and_no_inference(self):
        for slope, expected in ((0.65, "positive"), (-0.65, "negative")):
            counts, indices = synthetic_counts(self.records, slope=slope)
            with patch.object(descriptive.bulk_analysis, "fit_hc3", side_effect=AssertionError("Inferential fit forbidden")):
                result = descriptive.run_analysis(counts, self.records, indices, self.protocol)
            self.assertEqual(result["classification"], f"uniformly_{expected}_descriptive_direction")
            self.assertEqual(result["completed_model_fits"], 14)
            self.assertEqual(len(result["model_records"]), 14)
            self.assertEqual(len({fit["fit_id"] for fit in result["model_records"]}), 14)
            self.assertEqual(len(result["sample_derived"]), 306)
            self.assertEqual([item["sample_count"] for item in result["cohort_summaries"]], [8, 8, 8, 7, 10, 10])
            self.assertFalse(result["strict_cohort_screen_passed"])
            self.assertFalse(result["confirmatory_evidence"])
            text = descriptive.artifacts(result)["model-results.csv"]
            for forbidden in ("standard_error", "p_value", "confidence", "interval_lower", "interval_upper"):
                self.assertNotIn(forbidden, text)
            for model in descriptive.MODELS:
                summary = result["model_specific_summaries"][model]
                self.assertEqual(summary["complete_family_direction"], expected)
                self.assertLessEqual(summary["deletion_age_coefficient_minimum"], summary["deletion_age_coefficient_maximum"])

    def test_normalization_reference_set_and_factors_are_reestimated_after_each_whole_age_deletion(self):
        ages = np.array([record["age_months"] for record in self.records])
        added_reference = np.where(ages == 6, 0, np.arange(51) + 10)
        counts = np.vstack((self.counts, added_reference))
        original = descriptive.median_ratio_size_factors
        with patch.object(descriptive, "median_ratio_size_factors", wraps=original) as normalizer:
            result = descriptive.run_analysis(counts, self.records, self.indices, self.protocol)
        self.assertEqual([call.args[0].shape[1] for call in normalizer.call_args_list], [51, 43, 43, 43, 44, 41, 41])
        normalization = {item["set_id"]: item for item in result["normalization_sets"]}
        self.assertEqual(normalization["omit_age_6"]["all_positive_reference_genes"], normalization["full"]["all_positive_reference_genes"] + 1)
        for set_id, omitted, subset in descriptive.fit_specifications(self.records, self.protocol):
            factors, _ = original(counts[:, subset], 1000)
            rows = [row for row in result["sample_derived"] if row["set_id"] == set_id]
            np.testing.assert_allclose([row["median_ratio_size_factor"] for row in rows], factors, atol=1e-13, rtol=1e-13)
            self.assertTrue(all(row["age_months"] != omitted for row in rows))
            self.assertAlmostEqual(float(np.exp(np.mean(np.log(factors)))), 1.0, places=12)

    def test_even_reference_count_uses_arithmetic_middle_ratio_not_middle_log_ratio(self):
        # Exactly 500 copies of each pattern leave two unequal central ratios.
        # An exponentiated median log ratio gives a measurably different answer.
        first = np.array([20, 40, 160, 30, 60, 80])
        second = np.array([50, 150, 50, 75, 25, 100])
        counts = np.vstack((np.tile(first, (500, 1)), np.tile(second, (500, 1))))
        _, actual, report = descriptive.normalize_set(counts, self.indices, self.protocol)
        geometric_means = np.exp(np.log(counts).mean(axis=1))
        ratios = counts / geometric_means[:, None]
        ordered = np.sort(ratios, axis=0)
        expected = (ordered[499] + ordered[500]) / 2
        expected /= np.exp(np.log(expected).mean())
        wrong_log_median = np.exp(np.median(np.log(ratios), axis=0))
        wrong_log_median /= np.exp(np.log(wrong_log_median).mean())
        self.assertEqual(report["all_positive_reference_genes"], 1000)
        self.assertGreater(float(np.max(np.abs(expected - wrong_log_median))), 0.05)
        np.testing.assert_allclose(actual, expected, atol=1e-13, rtol=1e-13)

    def test_full_gate_failure_blocks_deletions_and_retains_all_required_failures(self):
        counts = self.counts.copy()
        counts[0] = 1
        result = descriptive.run_analysis(counts, self.records, self.indices, self.protocol)
        self.assertEqual(result["classification"], "descriptive_check_infeasible")
        self.assertEqual(result["completed_model_fits"], 0)
        self.assertEqual(len(result["model_records"]), 14)
        self.assertEqual(result["model_records"][0]["failure_code"], "target_availability")
        self.assertEqual(result["model_records"][-1]["failure_code"], "full_cohort_gate_failed")
        # An estimable unadjusted fit cannot rescue a failed full adjusted fit.
        counts = self.counts.copy()
        counts[2] = counts[1]
        result = descriptive.run_analysis(counts, self.records, self.indices, self.protocol)
        self.assertEqual(result["completed_model_fits"], 1)
        self.assertEqual(result["classification"], "descriptive_check_infeasible")
        self.assertEqual(result["model_records"][1]["failure_code"], "rank_deficient")

    def test_deletion_target_gate_failure_is_incomplete_not_stable_direction(self):
        counts = self.counts.copy()
        counts[0] = 0
        counts[0, :16] = 100
        counts[0, -10:] = 200
        result = descriptive.run_analysis(counts, self.records, self.indices, self.protocol)
        self.assertTrue(all(fit["status"] == "estimable" for fit in result["model_records"][:2]))
        self.assertEqual(result["classification"], "descriptive_sensitivity_family_incomplete")
        failures = [fit for fit in result["model_records"] if fit["set_id"] == "omit_age_27"]
        self.assertEqual([fit["failure_code"] for fit in failures], ["target_availability", "target_availability"])
        for model in descriptive.MODELS:
            self.assertEqual(result["model_specific_summaries"][model]["sensitivity_family_status"], "incomplete")

    def test_reference_threshold_nonconstant_target_and_nonfinite_gates(self):
        counts, indices = synthetic_counts(self.records, reference_genes=997)
        descriptive.normalize_set(counts, indices, self.protocol)
        with self.assertRaisesRegex(AnalysisError, "999 all-positive"):
            descriptive.normalize_set(counts[:-1], indices, self.protocol)
        constant = np.full((1003, 51), 100)
        with self.assertRaisesRegex(AnalysisError, "Constant transformed"):
            descriptive.normalize_set(constant, self.indices, self.protocol)
        invalid = self.counts.astype(float)
        invalid[-1, 0] = np.nan
        result = descriptive.run_analysis(invalid, self.records, self.indices, self.protocol)
        self.assertEqual(result["classification"], "descriptive_check_infeasible")
        json.loads(descriptive.artifacts(result)["results.json"])

    def test_fit_size_df_rank_condition_leverage_and_nonfinite_stops(self):
        age = np.repeat([6, 12, 18, 24], 5)
        design = np.column_stack((np.ones(20), (age - 6) / 12))
        y = np.sin(np.arange(20)) + age / 12
        terms = ["intercept", descriptive.AGE_TERM]
        for response, matrix, ages, names, code in (
            (y[:-1], design[:-1], age[:-1], terms, "fit_sample_size"),
            (y, design, np.repeat([6, 12], 10), terms, "fit_sample_size"),
            (y, np.column_stack((design, design[:, 1])), age, [*terms, "duplicate"], "rank_deficient"),
            (y, np.column_stack((design, design[:, 1] + 1e-10 * np.sin(np.arange(20)))), age, [*terms, "near_duplicate"], "condition_number"),
            (y, np.column_stack((design, np.arange(20) == 0)), age, [*terms, "singleton"], "leverage"),
            (np.array([np.nan, *y[1:]]), design, age, terms, "nonfinite_fit"),
        ):
            with self.subTest(code=code), self.assertRaises(AnalysisError) as raised:
                descriptive.fit_point_ols(response, matrix, names, ages, self.protocol)
            self.assertEqual(raised.exception.code, code)
        rng = np.random.default_rng(1603)
        wide = np.column_stack((design, rng.normal(size=(20, 10))))
        with self.assertRaises(AnalysisError) as raised:
            descriptive.fit_point_ols(y, wide, [*terms, *[f"x{i}" for i in range(10)]], age, self.protocol)
        self.assertEqual(raised.exception.code, "residual_df")

    def test_classifier_zero_boundaries_cross_model_disagreement_and_failure_precedence(self):
        for value, suffix in ((1e-10, "mixed_or_numerically_zero_descriptive_direction"),
                              (-1e-10, "mixed_or_numerically_zero_descriptive_direction"),
                              (0, "mixed_or_numerically_zero_descriptive_direction"),
                              (1.0001e-10, "uniformly_positive_descriptive_direction"),
                              (-1.0001e-10, "uniformly_negative_descriptive_direction")):
            self.assertEqual(descriptive.classify(all_fit_records(value), self.protocol)[0], suffix)
        fits = all_fit_records()
        fits[1]["age_coefficient_per_12_months"] = -0.5
        self.assertEqual(descriptive.classify(fits, self.protocol)[0], "mixed_or_numerically_zero_descriptive_direction")
        fits[-1]["status"] = "unavailable"
        self.assertEqual(descriptive.classify(fits, self.protocol)[0], "descriptive_sensitivity_family_incomplete")
        fits[1]["status"] = "unavailable"
        self.assertEqual(descriptive.classify(fits, self.protocol)[0], "descriptive_check_infeasible")

    def test_classifier_requires_each_unique_fixed_model_and_deletion_not_only_counts(self):
        fits = all_fit_records()
        fits[-1] = deepcopy(fits[-2])
        self.assertEqual(len(fits), 14)
        self.assertEqual(descriptive.classify(fits, self.protocol)[0], "descriptive_sensitivity_family_incomplete")
        fits = all_fit_records()
        fits[-1]["set_id"] = "omit_age_999"
        self.assertEqual(descriptive.classify(fits, self.protocol)[0], "descriptive_sensitivity_family_incomplete")
        summaries = descriptive.model_summaries(fits, self.protocol)
        self.assertEqual(summaries["age_plus_both_markers"]["sensitivity_family_status"], "incomplete")
        fits = all_fit_records()
        fits[1] = deepcopy(fits[0])
        self.assertEqual(descriptive.classify(fits, self.protocol)[0], "descriptive_check_infeasible")


class ExecutionTests(unittest.TestCase):
    def test_all_three_frozen_documents_are_checked_before_acquisition(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = [root / name for name in ("protocol.json", "plan.md", "samples.csv")]
            for path in paths:
                path.write_text(path.name)
            def frozen(arguments, **kwargs):
                return (root / arguments[-1].split(":", 1)[1]).read_bytes()
            with patch.object(descriptive.subprocess, "check_output", side_effect=frozen) as git:
                descriptive.check_freeze("a" * 40, *paths, root=root)
                self.assertEqual(git.call_count, 3)
            for index in range(3):
                frozen_bytes = [path.read_bytes() for path in paths]
                frozen_bytes[index] = b"changed"
                with patch.object(descriptive.subprocess, "check_output", side_effect=frozen_bytes):
                    with self.assertRaisesRegex(AnalysisError, "differs"):
                        descriptive.check_freeze("a" * 40, *paths, root=root)
            with self.assertRaisesRegex(AnalysisError, "40-character"):
                descriptive.check_freeze("a" * 7, *paths, root=root)
        with patch.object(descriptive, "check_freeze", side_effect=AnalysisError("freeze_commit", "not frozen")), \
             patch.object(descriptive, "acquire_matrix", side_effect=AssertionError("acquisition before freeze")) as acquire:
            with self.assertRaisesRegex(AnalysisError, "not frozen"):
                descriptive.main(["--freeze-commit", "a" * 40, "--download"])
            acquire.assert_not_called()

    def make_fixture(self, directory, corrupt_count=False):
        root = Path(directory)
        protocol = deepcopy(PROTOCOL)
        records = synthetic_records()
        counts, _ = synthetic_counts(records)
        text = matrix_text(records, counts)
        if corrupt_count:
            text += "GmBroken\tnan\t" + "\t".join(["1"] * 50) + "\n"
        matrix = write_matrix(root, text, protocol)
        samples, plan, config = root / "samples.csv", root / "plan.md", root / "protocol.json"
        write_samples(samples, records, protocol)
        plan.write_text("Synthetic protocol, not a real-source execution.\n")
        config.write_text(descriptive.json_text(protocol))
        output = root / "outputs"
        arguments = ["--freeze-commit", "a" * 40, "--protocol", str(config), "--plan", str(plan),
                     "--samples", str(samples), "--matrix", str(matrix), "--output-dir", str(output)]
        return matrix, output, arguments

    def run_fixture(self, arguments, downloaded_bytes=None):
        # Source dimensions/digest are synthetic; the actual pipeline is otherwise exercised.
        request = {"side_effect": AssertionError("network forbidden")} if downloaded_bytes is None else {"return_value": io.BytesIO(downloaded_bytes)}
        with patch.object(descriptive, "check_freeze"), patch.object(descriptive, "validate_protocol"), \
             patch.object(descriptive, "urlopen", **request):
            return descriptive.main(arguments)

    def test_end_to_end_replay_is_offline_read_only_and_original_outputs_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            matrix, output, arguments = self.make_fixture(directory)
            self.assertEqual(self.run_fixture(arguments), 0)
            self.assertEqual({path.name for path in output.iterdir()}, set(descriptive.OUTPUT_NAMES))
            execution = json.loads((output / "execution.json").read_text())
            self.assertEqual(execution["provenance"]["numerical_runtime"], PROTOCOL["runtime"])
            self.assertEqual(set(execution["provenance"]["project_dependencies"]), {f"tools/{name}" for name in descriptive.PROJECT_DEPENDENCIES})
            before = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in [*output.iterdir(), matrix]}
            self.assertEqual(self.run_fixture([*arguments, "--verify"]), 0)
            after = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in before}
            self.assertEqual(before, after)
            with self.assertRaisesRegex(AnalysisError, "immutable"):
                self.run_fixture(arguments)
            self.assertEqual(before, {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in before})

    def test_explicit_verification_download_restores_only_the_checksum_pinned_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            matrix, output, arguments = self.make_fixture(directory)
            self.run_fixture(arguments)
            original_matrix = matrix.read_bytes()
            matrix.unlink()
            before = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in output.iterdir()}
            with self.assertRaisesRegex(AnalysisError, "Cached source is missing"):
                self.run_fixture([*arguments, "--verify"])
            self.assertFalse(matrix.exists())
            self.assertEqual(self.run_fixture([*arguments, "--verify", "--download"], original_matrix), 0)
            self.assertEqual(matrix.read_bytes(), original_matrix)
            self.assertEqual(before, {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in before})
            # An already cached mismatch is never replaced or downloaded over.
            matrix.write_bytes(original_matrix[:-1] + bytes([original_matrix[-1] ^ 1]))
            with self.assertRaisesRegex(AnalysisError, "compressed source bytes"):
                self.run_fixture([*arguments, "--verify", "--download"])
            self.assertEqual(before, {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in before})

    def test_bad_verification_download_is_rejected_before_parsing_or_cache_promotion(self):
        with tempfile.TemporaryDirectory() as directory:
            matrix, output, arguments = self.make_fixture(directory)
            self.run_fixture(arguments)
            original_matrix = matrix.read_bytes()
            matrix.unlink()
            before = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in output.iterdir()}
            corrupt = original_matrix[:-1] + bytes([original_matrix[-1] ^ 1])
            with patch.object(descriptive, "read_matrix", side_effect=AssertionError("bad download reached parser")):
                with self.assertRaisesRegex(AnalysisError, "Downloaded compressed source bytes"):
                    self.run_fixture([*arguments, "--verify", "--download"], corrupt)
            self.assertFalse(matrix.exists())
            self.assertFalse(matrix.with_name(matrix.name + ".part").exists())
            self.assertEqual(before, {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in before})

    def test_verifier_requires_exact_source_hash_code_identity_and_recorded_output_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            matrix, output, arguments = self.make_fixture(directory)
            self.run_fixture(arguments)
            original = matrix.read_bytes()
            matrix.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
            with self.assertRaisesRegex(AnalysisError, "compressed source bytes"):
                self.run_fixture([*arguments, "--verify"])
            matrix.write_bytes(original)
            execution_path = output / "execution.json"
            original_execution = execution_path.read_bytes()
            execution = json.loads(original_execution)
            execution["provenance"]["engine"]["sha256"] = "f" * 64
            execution_path.write_text(descriptive.json_text(execution))
            with self.assertRaisesRegex(AnalysisError, "provenance changed"):
                self.run_fixture([*arguments, "--verify"])
            execution_path.write_bytes(original_execution)
            target = output / "sample-derived.csv"
            target.write_text(target.read_text() + "\n")
            with self.assertRaisesRegex(AnalysisError, "output checksum"):
                self.run_fixture([*arguments, "--verify"])

    def test_execution_flags_and_original_freeze_command_are_verified_in_both_cli_forms(self):
        with tempfile.TemporaryDirectory() as directory:
            _, output, arguments = self.make_fixture(directory)
            combined = ["--freeze-commit=" + arguments[1], *arguments[2:]]
            self.run_fixture(combined)
            self.run_fixture([*arguments, "--verify"])
            path = output / "execution.json"
            original = path.read_bytes()
            for flag in ("strict_cohort_screen_passed", "inferential_intervals_or_p_values", "confirmatory_evidence", "upstream_matrix_redistributed"):
                execution = json.loads(original)
                execution[flag] = True
                path.write_text(descriptive.json_text(execution))
                with self.subTest(flag=flag), self.assertRaisesRegex(AnalysisError, "interpretation invariant"):
                    self.run_fixture([*arguments, "--verify"])
            execution = json.loads(original)
            execution["command"][2] = "--freeze-commit=" + "b" * 40
            path.write_text(descriptive.json_text(execution))
            with self.assertRaisesRegex(AnalysisError, "wrong freeze"):
                self.run_fixture([*arguments, "--verify"])
            path.write_bytes(original)
            self.run_fixture([*arguments, "--verify"])

    def test_technical_nonruns_do_not_create_immutable_scientific_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            matrix, output, arguments = self.make_fixture(directory)
            with patch.object(descriptive, "numerical_runtime", return_value={"python": "wrong"}):
                with self.assertRaisesRegex(AnalysisError, "Runtime differs"):
                    self.run_fixture(arguments)
            self.assertFalse(output.exists())
            matrix.unlink()
            with self.assertRaisesRegex(AnalysisError, "Cached source is missing"):
                self.run_fixture(arguments)
            self.assertFalse(output.exists())
            with patch.object(descriptive, "check_freeze"), patch.object(descriptive, "validate_protocol"), \
                 patch.object(descriptive, "urlopen", side_effect=OSError("synthetic transport failure")):
                with self.assertRaisesRegex(OSError, "synthetic transport failure"):
                    descriptive.main([*arguments, "--download"])
            self.assertFalse(output.exists())
            self.assertFalse(matrix.exists())
            self.assertFalse(matrix.with_name(matrix.name + ".part").exists())

    def test_invalid_selected_count_is_a_durable_infeasible_result_with_no_nan(self):
        with tempfile.TemporaryDirectory() as directory:
            _, output, arguments = self.make_fixture(directory, corrupt_count=True)
            self.run_fixture(arguments)
            result = json.loads((output / "results.json").read_text())
            self.assertEqual(result["classification"], "descriptive_check_infeasible")
            self.assertEqual(result["failure_code"], "invalid_count")
            self.assertEqual(len(result["model_records"]), 14)
            self.assertFalse(result["source_schema"]["validation_complete"])
            self.assertEqual(result["completed_model_fits"], 0)
            self.run_fixture([*arguments, "--verify"])


if __name__ == "__main__":
    unittest.main()
