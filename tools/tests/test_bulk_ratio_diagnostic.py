"""Synthetic checks for the fixed post-outcome common-scale diagnostic.

These tests never read an expression matrix or the archived real target values.
Only the frozen model configuration is used; animal metadata and values below
are synthetic. The numerical reference uses two-column analytic OLS, not SVD.
"""

from collections import Counter
from copy import deepcopy
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.stats import t as student_t

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bulk_ratio_diagnostic as diagnostic
from bulk_analysis import AGE_TERM, AnalysisError, file_digest, json_text, table_csv


ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = json.loads((ROOT / "research/analyses/OH-0002/normalization-robustness/protocol.json").read_text())


def synthetic_records():
    records = []
    for age, count in PROTOCOL["expected_age_counts"].items():
        for _ in range(count):
            i, code = len(records), f"c{1000 + len(records)}"
            records.append({
                "matrix_column": f"Lv_{age}M_{code}", "geo_accession": f"GSM{900000 + i}",
                "source_title": f"GMC_BL6J_{age}M_ET{i % 7}_{code}_liver", "age_months": int(age),
                "sex": "male", "genotype": "WT", "biosample": f"SAMN{800000 + i}",
                "sra_experiment": f"SRX{700000 + i}", "library_name": f"Synthetic library {i}",
                "uninterpreted_et_code": str(i % 7), "uninterpreted_c_code": code, "explicit_b_alias": "false",
            })
    return records


def synthetic_values(records):
    i = np.arange(len(records))
    age = np.asarray([(record["age_months"] - 3) / 12 for record in records])
    adgre1 = 5 + 0.15 * age + 0.25 * np.sin(i * 1.3)
    csf1r = 6 + 0.1 * age + 0.22 * np.cos(i * 1.7)
    cd38 = 1 + 0.5 * adgre1 + 0.5 * csf1r - 0.8 * age + 0.09 * np.sin(i * 2.1)
    return {gene: np.exp2(logged) for gene, logged in zip(diagnostic.GENES, (cd38, adgre1, csf1r))}


def synthetic_parent(records, values):
    rows = []
    for i, record in enumerate(records):
        row = {**record, "measurement_provisional": True}
        for gene in diagnostic.GENES:
            row[f"{gene}_supplied_value"] = float(values[gene][i])
            row[f"{gene}_log2p1_supplied"] = float(np.log2(1 + values[gene][i]))
        rows.append(row)
    return {"sample_derived": rows}


def write_parent_csv(path, parent):
    rows = parent["sample_derived"]
    path.write_text(table_csv(rows, list(rows[0])))


def independent_ols(y, age):
    """Analytic two-column OLS and an explicit per-animal HC3 sum."""
    x = (np.asarray(age, dtype=float) - 3) / 12
    centered = x - x.mean()
    sxx = float(centered @ centered)
    slope = float(centered @ (y - y.mean()) / sxx)
    beta = np.asarray([float(y.mean() - slope * x.mean()), slope])
    design = np.column_stack([np.ones(len(y)), x])
    residual = y - design @ beta
    leverage = 1 / len(y) + centered**2 / sxx
    inverse = np.asarray([[1 / len(y) + x.mean()**2 / sxx, -x.mean() / sxx],
                          [-x.mean() / sxx, 1 / sxx]])
    meat = np.zeros((2, 2))
    for row, error, hat in zip(design, residual, leverage):
        meat += (error / (1 - hat))**2 * np.outer(row, row)
    covariance = inverse @ meat @ inverse
    return beta, covariance, residual, leverage


class RatioInferenceTests(unittest.TestCase):
    def setUp(self):
        self.records = synthetic_records()
        self.values = synthetic_values(self.records)
        self.protocol = deepcopy(PROTOCOL)

    def test_common_animal_multiplier_cancels_every_declared_contrast(self):
        multipliers = np.exp2(np.linspace(-500, 500, len(self.records)))
        original = diagnostic.log_ratios(self.values, len(self.records))
        scaled = diagnostic.log_ratios({gene: values * multipliers for gene, values in self.values.items()}, len(self.records))
        for contrast in diagnostic.WEIGHTS:
            np.testing.assert_allclose(original[contrast], scaled[contrast], atol=2e-13, rtol=0)
        i = 11
        expected = np.log2(self.values["Cd38"][i] / np.sqrt(self.values["Adgre1"][i] * self.values["Csf1r"][i]))
        self.assertAlmostEqual(original["equal_markers"][i], expected, places=13)

    def test_fixed_gene_multipliers_shift_intercept_without_changing_age_inference(self):
        factors = {"Cd38": 0.03125, "Adgre1": 32, "Csf1r": 4}
        original = diagnostic.run_analysis(self.values, self.records, self.protocol)
        scaled = diagnostic.run_analysis({gene: vector * factors[gene] for gene, vector in self.values.items()}, self.records, self.protocol)
        for before, after in zip(original["primary_models"] + original["sensitivity_models"],
                                 scaled["primary_models"] + scaled["sensitivity_models"]):
            shift = sum(before["log2_weights"][gene] * np.log2(factors[gene]) for gene in diagnostic.GENES)
            self.assertAlmostEqual(after["coefficients"][0]["estimate"] - before["coefficients"][0]["estimate"], shift, places=12)
            for key in ("estimate", "standard_error_hc3", "interval_lower", "interval_upper"):
                self.assertAlmostEqual(before["age_coefficient"][key], after["age_coefficient"][key], places=12)
        self.assertEqual(original["classification"], scaled["classification"])

    def test_all_49_fits_match_an_independent_analytic_ols_hc3_reference(self):
        result = diagnostic.run_analysis(self.values, self.records, self.protocol)
        self.assertEqual(result["classification"], "negative_relative_association")
        self.assertEqual(result["completed_sensitivity_fits"], 48)
        self.assertEqual(result["estimable_sensitivity_fits"], 48)
        for model in result["primary_models"] + result["sensitivity_models"]:
            subset = model["sample_indices_in_full_cohort"]
            direct_log = {gene: np.log2(self.values[gene][subset]) for gene in diagnostic.GENES}
            if model["contrast"] == "equal_markers":
                y = direct_log["Cd38"] - (direct_log["Adgre1"] + direct_log["Csf1r"]) / 2
            else:
                marker = model["contrast"].split("_")[0]
                y = direct_log["Cd38"] - direct_log[marker]
            age = [self.records[i]["age_months"] for i in subset]
            beta, covariance, residual, leverage = independent_ols(y, age)
            np.testing.assert_allclose([coef["estimate"] for coef in model["coefficients"]], beta, atol=1e-12, rtol=1e-12)
            np.testing.assert_allclose(model["hc3_covariance"], covariance, atol=1e-12, rtol=1e-12)
            np.testing.assert_allclose(model["residuals_in_sample_order"], residual, atol=1e-12, rtol=1e-12)
            np.testing.assert_allclose(model["leverage_in_sample_order"], leverage, atol=1e-12, rtol=1e-12)
            critical = student_t.ppf(0.975, len(subset) - 2)
            np.testing.assert_allclose([model["age_coefficient"]["interval_lower"], model["age_coefficient"]["interval_upper"]],
                                       beta[1] + np.asarray([-1, 1]) * critical * np.sqrt(covariance[1, 1]), atol=1e-12, rtol=1e-12)

    def test_sensitivity_family_preserves_exact_membership_and_declared_weights(self):
        specs = diagnostic.make_specs(self.records, self.protocol)
        self.assertEqual(len(specs), 49)
        self.assertEqual(len({spec["fit_id"] for spec in specs}), 49)
        self.assertEqual(Counter(spec["family"] for spec in specs),
                         {"primary": 1, "S1_single_marker": 2, "S2_age_3_to_20": 1, "S3_leave_one_animal_out": 45})
        early = next(spec for spec in specs if spec["family"] == "S2_age_3_to_20")
        self.assertEqual(len(early["subset"]), 40)
        self.assertTrue(all(self.records[i]["age_months"] <= 20 for i in early["subset"]))
        omissions = []
        for spec in specs[4:]:
            self.assertEqual(len(spec["subset"]), 44)
            missing = set(range(45)) - set(spec["subset"])
            self.assertEqual(len(missing), 1)
            index = missing.pop()
            self.assertEqual(spec["omitted_sample"], self.records[index]["matrix_column"])
            omissions.append(index)
        self.assertEqual(sorted(omissions), list(range(45)))

    def test_nonpositive_or_nonfinite_target_stops_without_fits_drops_or_pseudocount(self):
        for bad in (0, -0.01, float("inf"), float("nan")):
            values = {gene: vector.copy() for gene, vector in self.values.items()}
            values["Adgre1"][12] = bad
            with self.subTest(bad=bad), patch.object(diagnostic, "fit_hc3", side_effect=AssertionError("No fit permitted")):
                result = diagnostic.run_analysis(values, self.records, self.protocol)
            self.assertEqual(result["classification"], "analysis_infeasible")
            self.assertEqual(result["global_gate_failure"]["code"], "positive_targets")
            self.assertEqual(result["sample_count"], 45)
            self.assertEqual(len(result["primary_models"] + result["sensitivity_models"]), 49)
            self.assertEqual(result["completed_sensitivity_fits"], 0)
            self.assertTrue(all(row["log2_ratio_equal_markers"] is None for row in result["sample_derived"]))
            self.assertTrue(all(not model["attempted"] for model in result["primary_models"] + result["sensitivity_models"]))
            json.loads(diagnostic.artifacts(result)["results.json"])

    def test_primary_failure_preserves_inventory_and_stops_subsequent_fits(self):
        with patch.object(diagnostic, "fit_hc3", side_effect=AnalysisError("rank", "Synthetic declared gate failure")) as fit:
            result = diagnostic.run_analysis(self.values, self.records, self.protocol)
        self.assertEqual(fit.call_count, 1)
        self.assertEqual(result["classification"], "analysis_infeasible")
        self.assertEqual(result["primary_models"][0]["status"], "failed")
        self.assertEqual(result["recorded_sensitivity_models"], 48)
        self.assertTrue(all(model["status"] == "not_executed" for model in result["sensitivity_models"]))

    def test_classification_requires_every_fixed_sensitivity_and_strict_interval_sign(self):
        result = diagnostic.run_analysis(self.values, self.records, self.protocol)
        primary, sensitivity = deepcopy(result["primary_models"][0]), deepcopy(result["sensitivity_models"])
        self.assertEqual(diagnostic.classify(primary, sensitivity, self.protocol)[0], "negative_relative_association")
        for altered in (sensitivity[:-1], [dict(sensitivity[0], status="failed"), *sensitivity[1:]]):
            self.assertEqual(diagnostic.classify(primary, altered, self.protocol)[0], "inconclusive")
        sensitivity[0]["age_coefficient"]["estimate"] = 0
        self.assertEqual(diagnostic.classify(primary, sensitivity, self.protocol)[0], "inconclusive")
        sensitivity = deepcopy(result["sensitivity_models"])
        primary["age_coefficient"]["interval_upper"] = 0
        self.assertEqual(diagnostic.classify(primary, sensitivity, self.protocol)[0], "inconclusive")
        primary["age_coefficient"].update(estimate=1, interval_lower=0.5, interval_upper=1.5)
        for model in sensitivity:
            model["age_coefficient"]["estimate"] = 1
        self.assertEqual(diagnostic.classify(primary, sensitivity, self.protocol)[0], "positive_relative_association")


class ArchiveAndVerificationTests(unittest.TestCase):
    def setUp(self):
        self.records = synthetic_records()
        self.values = synthetic_values(self.records)
        self.protocol = deepcopy(PROTOCOL)

    def test_protocol_rejects_post_outcome_scope_changes(self):
        diagnostic.validate_protocol(self.protocol)
        for field, value in (("pseudocount", 1), ("marginal_confidence", 0.975), ("confirmatory_evidence", True),
                             ("measurement_provisional", False), ("expected_sensitivity_fits", 49),
                             ("primary_log2_weights", {"Cd38": 1, "Adgre1": -0.9, "Csf1r": -0.1})):
            changed = deepcopy(self.protocol)
            changed[field] = value
            with self.subTest(field=field), self.assertRaises(AnalysisError):
                diagnostic.validate_protocol(changed)

    def test_archive_requires_exact_metadata_order_value_and_provisional_identity(self):
        parent = synthetic_parent(self.records, self.values)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample-derived.csv"
            write_parent_csv(path, parent)
            parsed = diagnostic.read_archived_values(path, self.records, parent)
            for gene in diagnostic.GENES:
                np.testing.assert_array_equal(parsed[gene], self.values[gene])
            changes = [
                ("age_months", 26), ("sex", "female"), ("genotype", "KO"),
                ("explicit_b_alias", "true"), ("measurement_provisional", False),
                ("Cd38_supplied_value", parent["sample_derived"][0]["Cd38_supplied_value"] + 0.5),
            ]
            for field, value in changes:
                changed = deepcopy(parent)
                changed["sample_derived"][0][field] = value
                write_parent_csv(path, changed)
                with self.subTest(field=field), self.assertRaises(AnalysisError):
                    diagnostic.read_archived_values(path, self.records, parent)
            changed = deepcopy(parent)
            changed["sample_derived"][0], changed["sample_derived"][1] = changed["sample_derived"][1], changed["sample_derived"][0]
            write_parent_csv(path, changed)
            with self.assertRaisesRegex(AnalysisError, "identity/order"):
                diagnostic.read_archived_values(path, self.records, parent)

    def test_archived_hash_gate_fails_before_git_or_target_parsing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            expected = self.protocol["inputs"]["sample-derived.csv"]
            path = root / expected["path"]
            path.parent.mkdir(parents=True)
            path.write_text("changed archived derivative")
            with patch.object(diagnostic, "git_bytes", side_effect=AssertionError("Hash must be checked first")):
                with self.assertRaisesRegex(AnalysisError, "frozen hash"):
                    diagnostic.verify_archived_inputs(self.protocol, root=root)

    def test_published_parent_bytes_must_match_even_if_a_local_hash_is_replaced(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            expected = self.protocol["inputs"]["sample-derived.csv"]
            path = root / expected["path"]
            path.parent.mkdir(parents=True)
            path.write_text("synthetic derivative")
            expected.update(file_digest(path))
            with patch.object(diagnostic, "git_bytes", return_value=b"different published bytes"):
                with self.assertRaisesRegex(AnalysisError, "published parent release"):
                    diagnostic.verify_archived_inputs(self.protocol, root=root)

    def test_output_protection_covers_parent_folders_symlinks_and_hardlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            canonical = root / "research/analyses/OH-0002/normalization-robustness"
            canonical.mkdir(parents=True)
            self.assertEqual(diagnostic.protect_output_dir(canonical, root=root), canonical)
            for path in (root, root / "research/analyses/OH-0002", root / diagnostic.PARENT_DIR, root / "docs"):
                with self.subTest(path=path), self.assertRaises(AnalysisError):
                    diagnostic.protect_output_dir(path, root=root)
            original = root / "results.json"
            original.write_text("immutable")
            target = canonical / "results.json"
            target.symlink_to(original)
            with self.assertRaises(AnalysisError):
                diagnostic.protect_output_dir(canonical, root=root)
            target.unlink()
            target.hardlink_to(original)
            with self.assertRaises(AnalysisError):
                diagnostic.protect_output_dir(canonical, root=root)
            self.assertEqual(original.read_text(), "immutable")

    def test_read_only_verification_and_detection_of_result_or_sidecar_tampering(self):
        result = diagnostic.run_analysis(self.values, self.records, self.protocol)
        result["provenance"] = {"public_freeze_commit": "a" * 40, **diagnostic.ROLE}
        generated = diagnostic.artifacts(result)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            for name, content in generated.items():
                (path / name).write_text(content)
            execution = {
                **diagnostic.ROLE, "classification": result["classification"], "provenance": result["provenance"],
                "command": ["python3", "tools/bulk_ratio_diagnostic.py", "--freeze-commit", "a" * 40],
                "output_hashes": {name: file_digest(path / name) for name in generated},
            }
            execution_path = path / "execution.json"
            execution_path.write_text(json_text(execution))
            before = {file.name: (file.read_bytes(), file.stat().st_mtime_ns) for file in path.iterdir()}
            with patch.object(Path, "write_text", side_effect=AssertionError("Verification must not write")), \
                    patch.object(Path, "mkdir", side_effect=AssertionError("Verification must not create directories")):
                diagnostic.verify_execution(path, result, generated)
            after = {file.name: (file.read_bytes(), file.stat().st_mtime_ns) for file in path.iterdir()}
            self.assertEqual(before, after)
            for key, value in (("measurement_provisional", False), ("confirmatory_evidence", True),
                               ("evidence_role", "confirmatory"), ("classification", "positive_relative_association")):
                changed = deepcopy(execution)
                changed[key] = value
                execution_path.write_text(json_text(changed))
                with self.subTest(key=key), self.assertRaises(AnalysisError):
                    diagnostic.verify_execution(path, result, generated)
            changed = deepcopy(execution)
            changed["command"][-1] = "b" * 40
            execution_path.write_text(json_text(changed))
            with self.assertRaisesRegex(AnalysisError, "public freeze"):
                diagnostic.verify_execution(path, result, generated)
            execution_path.write_text(json_text(execution))
            samples = list(csv.DictReader(io.StringIO(generated["sample-derived.csv"])))
            samples[0]["log2_ratio_equal_markers"] = "12345"
            (path / "sample-derived.csv").write_text(table_csv(samples, list(samples[0])))
            with self.assertRaises(AnalysisError):
                diagnostic.verify_execution(path, result, generated)

    def test_every_output_retains_post_outcome_and_measurement_flags(self):
        result = diagnostic.run_analysis(self.values, self.records, self.protocol)
        generated = diagnostic.artifacts(result)
        for key, value in diagnostic.ROLE.items():
            self.assertEqual(result[key], value)
            self.assertTrue(all(model[key] == value for model in result["primary_models"] + result["sensitivity_models"]))
            for name in ("sample-derived.csv", "model-results.csv"):
                rows = list(csv.DictReader(io.StringIO(generated[name])))
                self.assertTrue(all(row[key] == str(value) for row in rows))
        self.assertEqual(len(list(csv.DictReader(io.StringIO(generated["model-results.csv"])))), 98)


if __name__ == "__main__":
    unittest.main()
