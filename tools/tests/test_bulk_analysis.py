"""Synthetic OH-0002 checks; requires the pinned analysis dependencies.

Run: python3 -m unittest discover -s tools/tests -p 'test_bulk_analysis.py'
No real expression download or count values are used.
"""

from copy import deepcopy
import gzip
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from scipy.stats import t as student_t

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bulk_analysis import (
    AGE_TERM, AnalysisError, acquire_counts, artifacts, check_freeze,
    classify, compare_results, file_digest, fit_hc3, make_specs, median_ratio_size_factors,
    parse_count, read_count_matrix, run_analysis, verify_artifacts, verify_execution,
)


ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = json.loads((ROOT / "research/analyses/OH-0002/protocol.json").read_text())


def synthetic_records():
    ages = [age for age in (3, 6, 9, 12, 15, 18, 21, 24, 27) for _ in range(3 if age == 24 else 4)]
    return [{"sample_name": f"synthetic-{i}", "source_name": f"Liver_{i}",
             "age_months": age, "sex": "m", "sample_name_plate_label": f"Plate{1 + i % 3}",
             "sra_run": f"SRR-synthetic-{i}", "biosample": f"SAMN-synthetic-{i}"}
            for i, age in enumerate(ages)]


def synthetic_counts(records):
    # Constant reference rows anchor the intended normalization exactly. The
    # target rows are not constant and do not determine the median factors.
    n = len(records)
    counts = np.full((1203, n), 4000.0)
    age = np.asarray([(r["age_months"] - 3) / 12 for r in records])
    index = np.arange(n)
    adgre1 = 10 + 0.08 * age + 0.3 * np.sin(index * 1.37)
    csf1r = 10 + 0.05 * age + 0.25 * np.cos(index * 1.91)
    cd38 = 7 + 0.7 * age + 0.1 * adgre1 + 0.1 * csf1r + 0.04 * np.sin(index * 2.3)
    for i, values in enumerate((cd38, adgre1, csf1r)):
        counts[i] = np.rint(2**values - 1)
    return counts, {"Cd38": 0, "Adgre1": 1, "Csf1r": 2}


class NormalizationTests(unittest.TestCase):
    def test_known_size_factors_and_zero_gene_exclusion(self):
        factors, used = median_ratio_size_factors(np.array([[10, 20, 40], [20, 40, 80], [0, 1, 1]]), 2)
        np.testing.assert_allclose(factors, [0.5, 1, 2], rtol=1e-14)
        self.assertEqual(used, 2)
        with self.assertRaisesRegex(AnalysisError, "reference genes"):
            median_ratio_size_factors(np.array([[10, 20], [0, 1]]), 2)

    def test_subset_reference_set_and_normalization_are_reestimated(self):
        counts = np.array([[10, 20, 30], [20, 40, 60], [0, 1000, 10], [0, 1000, 10]])
        full, used_full = median_ratio_size_factors(counts, 2)
        subset, used_subset = median_ratio_size_factors(counts[:, [1, 2]], 2)
        inherited = full[[1, 2]] / np.exp(np.mean(np.log(full[[1, 2]])))
        self.assertEqual((used_full, used_subset), (2, 4))
        self.assertFalse(np.allclose(subset, inherited))


class InferenceTests(unittest.TestCase):
    def test_hc3_matches_independent_matrix_calculation(self):
        n = 35
        x = np.linspace(-1, 1, n)
        z = np.sin(np.arange(n) * 1.3)
        design = np.column_stack([np.ones(n), x, z])
        noise = 0.03 * np.cos(np.arange(n) * 2.1) * (1 + x)
        y = design @ np.array([4.0, 1.4, -0.6]) + noise
        ages = np.linspace(3, 27, n)
        fit = fit_hc3(y, design, ["intercept", AGE_TERM, "marker"], ages, PROTOCOL)
        inverse = np.linalg.inv(design.T @ design)
        beta = inverse @ design.T @ y
        residual = y - design @ beta
        hat = np.diag(design @ inverse @ design.T)
        middle = np.diag(residual**2 / (1 - hat)**2)
        covariance = inverse @ design.T @ middle @ design @ inverse
        np.testing.assert_allclose([c["estimate"] for c in fit["coefficients"]], beta, rtol=1e-12, atol=1e-12)
        np.testing.assert_allclose(fit["hc3_covariance"], covariance, rtol=1e-10, atol=1e-12)
        self.assertAlmostEqual(fit["age_coefficient"]["estimate"], 1.4, delta=0.02)
        critical = student_t.ppf(0.9875, n - 3)
        self.assertAlmostEqual(fit["age_coefficient"]["interval_lower"], beta[1] - critical * np.sqrt(covariance[1, 1]), places=12)

    def test_rank_and_singleton_leverage_fail(self):
        n = 35
        age = np.linspace(3, 27, n)
        y = np.sin(age)
        x = np.column_stack([np.ones(n), age, age])
        with self.assertRaisesRegex(AnalysisError, "rank"):
            fit_hc3(y, x, ["intercept", AGE_TERM, "duplicate"], age, PROTOCOL)
        singleton = np.zeros(n)
        singleton[0] = 1
        x = np.column_stack([np.ones(n), age, singleton])
        with self.assertRaisesRegex(AnalysisError, "leverage"):
            fit_hc3(y, x, ["intercept", AGE_TERM, "singleton_plate"], age, PROTOCOL)

    def test_residual_df_and_condition_number_gates(self):
        age = np.linspace(3, 27, 20)
        columns = [np.ones(20), age] + [np.sin(age * frequency) for frequency in range(1, 10)]
        with self.assertRaisesRegex(AnalysisError, "degrees of freedom"):
            fit_hc3(np.cos(age), np.column_stack(columns), ["intercept", AGE_TERM] + [str(i) for i in range(9)], age, PROTOCOL)
        age = np.linspace(3, 27, 35)
        almost_same = age + 1e-8 * np.sin(np.arange(35))
        with self.assertRaisesRegex(AnalysisError, "condition number"):
            fit_hc3(np.cos(age), np.column_stack([np.ones(35), age, almost_same]), ["intercept", AGE_TERM, "near_duplicate"], age, PROTOCOL)


class SourceTests(unittest.TestCase):
    def parse(self, text, records=None):
        records = records or [{"sample_name": "A"}, {"sample_name": "B"}]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "counts.csv.gz"
            with gzip.open(path, "wt") as handle:
                handle.write(text)
            return read_count_matrix(path, records, PROTOCOL)

    def matrix(self, extras="", header="gene,B,A"):
        rows = [header]
        rows.extend(f"{identifier}.1,20,10" for identifier in PROTOCOL["genes"].values())
        return "\n".join(rows) + "\n" + extras

    def test_exact_column_order_and_nongene_exclusions(self):
        counts, indices, schema = self.parse(self.matrix("__no_feature,999,888\nERCC-00002,77,66\n"))
        np.testing.assert_array_equal(counts, [[10, 20]] * 3)
        self.assertEqual(indices, {"Cd38": 0, "Adgre1": 1, "Csf1r": 2})
        self.assertEqual(schema["excluded_row_counts"], {"htseq_summary": 1, "ercc_spike_in": 1})
        self.assertEqual(schema["mouse_gene_rows"], 3)

    def test_invalid_counts_identifiers_and_duplicate_versions_fail(self):
        for value in ("-1", "0.5", "nan", "inf", "1.0000000000000000001", "9007199254740992"):
            with self.subTest(value=value), self.assertRaises(AnalysisError):
                parse_count(value, 2, "A")
        self.assertEqual(parse_count("1e2", 2, "A"), 100)
        duplicate = next(iter(PROTOCOL["genes"].values()))
        with self.assertRaisesRegex(AnalysisError, "Duplicate"):
            self.parse(self.matrix(f"{duplicate}.2,1,1\n"))
        with self.assertRaisesRegex(AnalysisError, "Unexpected"):
            self.parse(self.matrix("Cd38,1,1\n"))
        with self.assertRaisesRegex(AnalysisError, "missing"):
            self.parse(self.matrix(header="gene,B,C"))
        with self.assertRaisesRegex(AnalysisError, "duplicate sample"):
            self.parse(self.matrix(header="gene,A,A"))

    def test_source_hash_change_is_rejected_and_verify_does_not_create_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            path, manifest = Path(directory) / "counts.gz", Path(directory) / "source.json"
            path.write_bytes(b"synthetic")
            with self.assertRaisesRegex(AnalysisError, "requires a recorded"):
                acquire_counts("https://example.test/data", path, manifest, verify=True)
            self.assertFalse(manifest.exists())
            acquire_counts("https://example.test/data", path, manifest)
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(AnalysisError, "differ"):
                acquire_counts("https://example.test/data", path, manifest)

    def test_freeze_is_required_before_acquisition(self):
        with self.assertRaisesRegex(AnalysisError, "freeze commit"):
            check_freeze("", ROOT / "research/analyses/OH-0002/protocol.json", ROOT / "research/analyses/OH-0002/plan.md")

    def test_amended_format_requires_complete_bijection_and_exact_gene_mapping(self):
        protocol = deepcopy(PROTOCOL)
        protocol.update({"gene_identifier_format": "GENCODE_M19_gene_name_exact",
                         "sample_column_literal_suffix": ".gencode.vM19",
                         "all_source_metadata_samples_must_join": 2,
                         "fixed_gene_symbol_mapping": dict(PROTOCOL["genes"])})
        by_id = {identifier: {symbol} for symbol, identifier in PROTOCOL["genes"].items()}
        by_symbol = {symbol: {identifier} for symbol, identifier in PROTOCOL["genes"].items()}
        text = "gene,B.gencode.vM19,A.gencode.vM19\n" + "".join(f"{symbol},20,10\n" for symbol in PROTOCOL["genes"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "counts.csv"
            path.write_text(text)
            records = [{"sample_name": "A"}, {"sample_name": "B"}]
            counts, _, schema = read_count_matrix(path, records, protocol, (by_id, by_symbol), ["A", "B"])
            np.testing.assert_array_equal(counts, [[10, 20]] * 3)
            self.assertTrue(schema["all_source_metadata_samples_biject"])
            with self.assertRaisesRegex(AnalysisError, "biject"):
                read_count_matrix(path, records, protocol, (by_id, by_symbol), ["A", "C"])
            wrong = deepcopy(by_symbol)
            wrong["Cd38"].add("ENSMUSG00000000001")
            with self.assertRaisesRegex(AnalysisError, "one-to-one"):
                read_count_matrix(path, records, protocol, (by_id, wrong), ["A", "B"])
            path.write_text(text + "UnrecognizedSymbol,1,1\n")
            with self.assertRaisesRegex(AnalysisError, "Unexpected"):
                read_count_matrix(path, records, protocol, (by_id, by_symbol), ["A", "B"])

    def test_amended_pinned_source_blocks_fresh_output_substitution(self):
        with tempfile.TemporaryDirectory() as directory:
            path, manifest = Path(directory) / "counts.gz", Path(directory) / "source.json"
            path.write_bytes(b"substituted")
            expected = {"filename": "counts.gz", "url": "https://example.test/data", "bytes": 10, "sha256": "0" * 64}
            with self.assertRaisesRegex(AnalysisError, "public amendment"):
                acquire_counts(expected["url"], path, manifest, expected_source=expected)
            self.assertFalse(manifest.exists())


class FullFamilyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = synthetic_records()
        cls.counts, cls.indices = synthetic_counts(cls.records)
        cls.result = run_analysis(cls.counts, cls.records, cls.indices, PROTOCOL)

    def test_complete_prespecified_family_and_sample_provenance(self):
        self.assertEqual(len(self.result["primary_models"]), 2)
        self.assertEqual(self.result["expected_sensitivity_fits"], 82)
        self.assertEqual(self.result["completed_sensitivity_fits"], 82)
        self.assertEqual(self.result["estimable_sensitivity_fits"], 82)
        self.assertEqual(self.result["classification"], "conditional_support")
        self.assertEqual(len(self.result["sample_derived"]), 35)
        self.assertEqual(sum(fit["family"] == "S7_leave_one_animal_out" for fit in self.result["sensitivity_models"]), 70)

    def test_actual_subset_normalization_and_all_three_gene_gate(self):
        counts = self.counts.copy()
        # These genes only enter the normalization reference set if sample0 is
        # omitted. Confirm actual family execution re-estimates the reference.
        counts[100:120, 0] = 0
        result = run_analysis(counts, self.records, self.indices, PROTOCOL)
        full = result["primary_models"][0]["normalization"]["all_positive_reference_genes"]
        dropped = next(fit for fit in result["sensitivity_models"] if fit["fit_id"] == "S7_leave_one_animal_out:omit=synthetic-0:age")
        self.assertEqual(dropped["normalization"]["all_positive_reference_genes"], full + 20)
        counts = self.counts.copy()
        counts[2] = 9
        failed = run_analysis(counts, self.records, self.indices, PROTOCOL)
        self.assertEqual(failed["classification"], "analysis_infeasible")
        self.assertEqual(failed["completed_sensitivity_fits"], 0)
        self.assertTrue(all(fit["failure_code"] == "count_depth" for fit in failed["primary_models"]))

    def test_failed_subset_is_preserved_and_prevents_support(self):
        protocol = deepcopy(PROTOCOL)
        protocol["high_depth_sensitivity_assigned_counts"] = 10**12
        result = run_analysis(self.counts, self.records, self.indices, protocol)
        failures = [fit for fit in result["sensitivity_models"] if fit["status"] == "failed"]
        self.assertEqual(len(failures), 2)
        self.assertTrue(all(fit["family"] == "S5_high_assigned_depth" for fit in failures))
        self.assertEqual(result["classification"], "inconclusive")

    def test_nonzero_sparse_library_stops_primary_without_sensitivity_rescue(self):
        counts = self.counts.copy()
        counts[:, 0] = 0
        counts[10:20, 0] = 2
        result = run_analysis(counts, self.records, self.indices, PROTOCOL)
        self.assertEqual(result["classification"], "analysis_infeasible")
        self.assertEqual(result["completed_sensitivity_fits"], 0)
        self.assertEqual(result["sample_count"], 35)
        self.assertTrue(all(fit["failure_code"] == "reference_genes" for fit in result["primary_models"]))
        self.assertTrue(all(value["passes"] for value in result["count_depth_primary_cohort"].values()))
        self.assertEqual(result["sample_derived"][0]["gene_assigned_count_total"], 20)

    def test_decision_rule_priority_and_missing_or_reversed_sensitivity(self):
        primary, sensitivities = deepcopy(self.result["primary_models"]), deepcopy(self.result["sensitivity_models"])
        self.assertEqual(classify(primary, sensitivities[:-1], 82)[0], "inconclusive")
        sensitivities[0]["age_coefficient"]["estimate"] = 0
        self.assertEqual(classify(primary, sensitivities, 82)[0], "inconclusive")
        primary[0]["age_coefficient"]["interval_upper"] = 0
        self.assertEqual(classify(primary, sensitivities, 82)[0], "contradiction")
        primary[1]["status"] = "failed"
        self.assertEqual(classify(primary, sensitivities, 82)[0], "analysis_infeasible")

    def test_deterministic_artifact_verification_detects_changes(self):
        generated = artifacts(self.result)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            for name, text in generated.items():
                (output / name).write_text(text)
            verify_artifacts(output, artifacts(run_analysis(self.counts, self.records, self.indices, PROTOCOL)))
            changed = deepcopy(self.result)
            changed["sample_derived"][0]["Cd38_raw_count"] += 1
            with self.assertRaisesRegex(AnalysisError, "mismatch"):
                verify_artifacts(output, artifacts(changed))
        compare_results({"x": 1.0}, {"x": 1.0 + 1e-11})
        with self.assertRaises(AnalysisError):
            compare_results({"x": 1.0}, {"x": 1.01})

    def test_execution_provenance_and_actual_artifact_hashes_are_verified(self):
        result = deepcopy(self.result)
        result["provenance"] = {"public_freeze_commit": "synthetic"}
        generated = artifacts(result)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            for name, text in generated.items():
                (output / name).write_text(text)
            execution = {"provenance": deepcopy(result["provenance"]), "classification": result["classification"],
                         "command": ["python3", "tools/bulk_analysis.py", "--freeze-commit", "synthetic"],
                         "output_hashes": {name: file_digest(output / name) for name in generated}}
            (output / "execution.json").write_text(json.dumps(execution))
            verify_execution(output, result, generated)
            (output / "results.json").write_text(generated["results.json"] + "\n")
            verify_artifacts(output, generated)
            with self.assertRaisesRegex(AnalysisError, "checksum"):
                verify_execution(output, result, generated)
            (output / "results.json").write_text(generated["results.json"])
            execution["provenance"]["public_freeze_commit"] = "changed"
            (output / "execution.json").write_text(json.dumps(execution))
            with self.assertRaisesRegex(AnalysisError, "Mismatch"):
                verify_execution(output, result, generated)


if __name__ == "__main__":
    unittest.main()
