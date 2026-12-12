"""Synthetic tests for the frozen supplied-value GSE291420 directional repeat.

No real expression matrix is downloaded or read by these tests.
"""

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
import bulk_replication as repeat
from bulk_analysis import AnalysisError


ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = json.loads((ROOT / "research/analyses/OH-0002/replication/protocol.json").read_text())


def synthetic_records(protocol):
    records = []
    ages = [age for age in protocol["cohort"]["ages_months"]
            for _ in range(protocol["cohort"]["expected_age_counts"][str(age)])]
    aliases = {7, 8, 16, 24, 35}
    for i, age in enumerate(ages):
        code, et = f"c{1000 + i}", str(i % 7)
        column = f"Lv_{age}M_{code}" + ("b" if i in aliases else "")
        records.append({"matrix_column": column, "geo_accession": f"GSM{900000 + i}",
                        "source_title": f"GMC_BL6J_{age}M_ET{et}_{code}_liver",
                        "age_months": age, "sex": "male", "genotype": "WT",
                        "biosample": f"SAMN{800000 + i}", "sra_experiment": f"SRX{700000 + i}",
                        "library_name": f"Library name: Synthetic {i}",
                        "uninterpreted_et_code": et, "uninterpreted_c_code": code,
                        "explicit_b_alias": str(i in aliases).lower()})
    return records


def synthetic_values(records):
    index = np.arange(len(records))
    age = np.asarray([(r["age_months"] - 3) / 12 for r in records])
    adgre1 = 6 + 0.08 * age + 0.4 * np.sin(index * 1.37)
    csf1r = 7 + 0.06 * age + 0.35 * np.cos(index * 1.91)
    cd38 = 3 + 0.7 * age + 0.12 * adgre1 + 0.09 * csf1r + 0.025 * np.sin(index * 2.3)
    return {gene: 2**value - 1 for gene, value in zip(repeat.GENES, (cd38, adgre1, csf1r))}


def matrix_text(records, values, protocol, scheme="ensembl", extras=None):
    stream = io.StringIO(newline="")
    header = csv.writer(stream, delimiter="\t", quoting=csv.QUOTE_ALL, lineterminator="\n")
    header.writerow([r["matrix_column"] for r in records])
    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
    for gene in repeat.GENES:
        identifier = protocol["genes"][gene] + ".1" if scheme == "ensembl" else gene
        writer.writerow([identifier, *[repr(float(v)) for v in values[gene]]])
    for row in extras or []:
        writer.writerow(row)
    return stream.getvalue()


def write_matrix(directory, records, values, protocol, text=None):
    text = matrix_text(records, values, protocol) if text is None else text
    header = text.splitlines(keepends=True)[0].encode()
    protocol["matrix_header_sha256"] = hashlib.sha256(header).hexdigest()
    path = Path(directory) / "matrix.txt.gz"
    path.write_bytes(gzip.compress(text.encode(), mtime=0))
    return path


def write_samples(path, records, protocol):
    with Path(path).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    protocol["sample_map_sha256"] = repeat.file_digest(path)["sha256"]
    protocol["explicit_b_alias_columns"] = sorted(r["matrix_column"] for r in records if r["explicit_b_alias"] == "true")


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.protocol = deepcopy(PROTOCOL)
        self.records = synthetic_records(self.protocol)
        self.values = synthetic_values(self.records)

    def parse(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = write_matrix(directory, self.records, self.values, self.protocol, text)
            return repeat.read_matrix(path, self.records, self.protocol)

    def test_decimals_preserved_without_integer_conversion_or_normalization(self):
        found, schema = self.parse(matrix_text(self.records, self.values, self.protocol))
        for gene in repeat.GENES:
            np.testing.assert_array_equal(found[gene], self.values[gene])
        self.assertEqual(schema["source_gene_rows"], 3)
        self.assertFalse(schema["renormalization_performed"])
        self.assertTrue(schema["measurement_provisional"])
        found, schema = self.parse(matrix_text(self.records, self.values, self.protocol, scheme="symbol"))
        self.assertEqual(schema["target_identifier_scheme"], "exact_official_gene_symbol")
        np.testing.assert_array_equal(found["Cd38"], self.values["Cd38"])

    def test_non_target_invalid_values_zero_samples_and_bad_width_fail(self):
        for invalid in ("nan", "inf", "-0.5", "", "text"):
            with self.subTest(invalid=invalid), self.assertRaises(AnalysisError):
                self.parse(matrix_text(self.records, self.values, self.protocol,
                                       extras=[["GmSynthetic", invalid, *([1] * 44)]]))
        values = {gene: data.copy() for gene, data in self.values.items()}
        for gene in repeat.GENES:
            values[gene][0] = 0
        with self.assertRaisesRegex(AnalysisError, "All-zero"):
            self.parse(matrix_text(self.records, values, self.protocol))
        with self.assertRaisesRegex(AnalysisError, "field count"):
            self.parse(matrix_text(self.records, self.values, self.protocol, extras=[["GmSynthetic", 1]]))

    def test_single_zero_values_are_valid_but_identifier_mistakes_fail(self):
        values = {gene: data.copy() for gene, data in self.values.items()}
        values["Cd38"][0] = 0
        found, _ = self.parse(matrix_text(self.records, values, self.protocol))
        self.assertEqual(found["Cd38"][0], 0)
        duplicate = self.protocol["genes"]["Cd38"] + ".2"
        with self.assertRaisesRegex(AnalysisError, "Duplicate canonical"):
            self.parse(matrix_text(self.records, self.values, self.protocol, extras=[[duplicate, *([1] * 45)]]))
        text = matrix_text(self.records, self.values, self.protocol)
        with self.assertRaisesRegex(AnalysisError, "inconsistent identifier"):
            self.parse(text.replace(self.protocol["genes"]["Cd38"] + ".1", "Cd38"))
        with self.assertRaisesRegex(AnalysisError, "identifier scheme"):
            self.parse(text.replace(self.protocol["genes"]["Cd38"] + ".1", "12494"))
        with self.assertRaisesRegex(AnalysisError, "Multiple source rows"):
            self.parse(matrix_text(self.records, self.values, self.protocol, extras=[["Cd38", *([1] * 45)]]))
        with self.assertRaisesRegex(AnalysisError, "Missing fixed genes"):
            self.parse(text.replace(self.protocol["genes"]["Cd38"] + ".1", "UnknownGene"))

    def test_exact_header_identity_order_and_snapshot_are_required(self):
        text = matrix_text(self.records, self.values, self.protocol)
        first, second = self.records[0]["matrix_column"], self.records[1]["matrix_column"]
        changed = text.replace(first, "temporary").replace(second, first).replace("temporary", second)
        with self.assertRaisesRegex(AnalysisError, "Header order"):
            self.parse(changed)
        with tempfile.TemporaryDirectory() as directory:
            path = write_matrix(directory, self.records, self.values, self.protocol)
            self.protocol["matrix_header_sha256"] = "0" * 64
            with self.assertRaisesRegex(AnalysisError, "pre-outcome snapshot"):
                repeat.read_matrix(path, self.records, self.protocol)

    def test_map_validates_aliases_source_age_and_distinct_identities(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "samples.csv"
            write_samples(path, self.records, self.protocol)
            parsed = repeat.read_samples(path, self.protocol)
            self.assertEqual(len(parsed), 45)
            self.assertEqual(parsed[7]["explicit_b_alias"], "true")
            for key, value in (("biosample", self.records[1]["biosample"]), ("age_months", 26),
                               ("uninterpreted_c_code", "c9999")):
                changed = deepcopy(self.records)
                changed[0][key] = value
                write_samples(path, changed, self.protocol)
                with self.subTest(key=key), self.assertRaises(AnalysisError):
                    repeat.read_samples(path, self.protocol)
            write_samples(path, self.records, self.protocol)
            self.protocol["explicit_b_alias_columns"] = []
            with self.assertRaisesRegex(AnalysisError, "b suffix"):
                repeat.read_samples(path, self.protocol)

    def test_source_checksum_change_rejected_and_verify_never_creates_source_record(self):
        with tempfile.TemporaryDirectory() as directory:
            path, source = Path(directory) / "matrix.gz", Path(directory) / "source.json"
            path.write_bytes(b"synthetic")
            with patch.object(repeat, "urlopen", side_effect=AssertionError("network forbidden")):
                with self.assertRaisesRegex(AnalysisError, "requires a recorded"):
                    repeat.acquire_matrix(repeat.SOURCE_URL, path, source, 9, verify=True)
                self.assertFalse(source.exists())
                repeat.acquire_matrix(repeat.SOURCE_URL, path, source, 9)
                path.write_bytes(b"different")
                with self.assertRaisesRegex(AnalysisError, "checksum"):
                    repeat.acquire_matrix(repeat.SOURCE_URL, path, source, 9, verify=True)

    def test_freeze_checks_plan_config_and_sample_mapping(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = [root / name for name in ("protocol.json", "plan.md", "samples.csv")]
            for path in paths:
                path.write_text(path.name)
            def frozen(args, **kwargs):
                return (root / args[-1].split(":", 1)[1]).read_bytes()
            with patch.object(repeat.subprocess, "check_output", side_effect=frozen) as git:
                repeat.check_freeze("a" * 40, *paths, root=root)
                self.assertEqual(git.call_count, 3)
            with patch.object(repeat.subprocess, "check_output", side_effect=[paths[0].read_bytes(), paths[1].read_bytes(), b"changed"]):
                with self.assertRaisesRegex(AnalysisError, "samples.csv differs"):
                    repeat.check_freeze("a" * 40, *paths, root=root)
            with self.assertRaisesRegex(AnalysisError, "freeze commit"):
                repeat.check_freeze("", *paths, root=root)


class InferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = deepcopy(PROTOCOL)
        cls.records = synthetic_records(cls.protocol)
        cls.values = synthetic_values(cls.records)
        cls.result = repeat.run_analysis(cls.values, cls.records, cls.protocol)

    def test_full_family_estimates_known_slope_and_preserves_provisional_label(self):
        self.assertEqual(self.result["classification"], "provisional_directional_support")
        self.assertTrue(self.result["measurement_provisional"])
        self.assertEqual(self.result["independent_raw_count_replication_gate"], "unresolved")
        self.assertEqual(self.result["completed_sensitivity_fits"], 94)
        self.assertEqual(self.result["estimable_sensitivity_fits"], 94)
        families = Counter(f["family"] for f in self.result["sensitivity_models"])
        self.assertEqual(families, {"R1_single_markers": 2, "R2_age_3_to_20": 2, "R3_leave_one_animal_out": 90})
        endpoints = [f for f in self.result["sensitivity_models"] if f["family"] == "R2_age_3_to_20"]
        self.assertTrue(all(f["sample_count"] == 40 for f in endpoints))
        self.assertAlmostEqual(self.result["primary_models"][1]["age_coefficient"]["estimate"], 0.7, delta=0.01)
        self.assertFalse(self.result["spearman_age_Cd38"]["classification_gate"])

    def test_supplied_values_transformation_and_hc3_match_independent_calculation(self):
        age = np.array([(r["age_months"] - 3) / 12 for r in self.records])
        logs = {gene: np.log2(1 + values) for gene, values in self.values.items()}
        x = np.column_stack([np.ones(45), age, logs["Adgre1"], logs["Csf1r"]])
        inverse = np.linalg.inv(x.T @ x)
        beta = inverse @ x.T @ logs["Cd38"]
        residuals = logs["Cd38"] - x @ beta
        leverage = np.diag(x @ inverse @ x.T)
        covariance = inverse @ x.T @ np.diag((residuals / (1 - leverage))**2) @ x @ inverse
        fit = self.result["primary_models"][1]
        np.testing.assert_allclose([c["estimate"] for c in fit["coefficients"]], beta, rtol=1e-10, atol=1e-10)
        np.testing.assert_allclose(fit["hc3_covariance"], covariance, rtol=1e-8, atol=1e-11)
        for gene in repeat.GENES:
            self.assertEqual(self.result["sample_derived"][0][f"{gene}_supplied_value"], self.values[gene][0])
            self.assertAlmostEqual(self.result["sample_derived"][0][f"{gene}_log2p1_supplied"], logs[gene][0])

    def test_primary_all_three_gene_availability_and_variation_gates(self):
        for failed_values in (np.zeros(45), np.ones(45)):
            values = deepcopy(self.values)
            values["Csf1r"] = failed_values
            result = repeat.run_analysis(values, self.records, self.protocol)
            self.assertEqual(result["classification"], "analysis_infeasible")
            self.assertEqual(result["completed_sensitivity_fits"], 0)
            self.assertTrue(all(f["status"] == "failed" for f in result["primary_models"]))
        values = deepcopy(self.values)
        values["Csf1r"][:23] = 0  # Only 22 of 45 remain positive; ceil(45/2)=23.
        result = repeat.run_analysis(values, self.records, self.protocol)
        self.assertEqual(result["classification"], "analysis_infeasible")

    def test_failed_endpoint_subset_is_retained_and_prevents_support(self):
        values = deepcopy(self.values)
        values["Csf1r"][:22] = 0  # Full cohort has 23 positives, but endpoint subset only 18.
        result = repeat.run_analysis(values, self.records, self.protocol)
        endpoints = [f for f in result["sensitivity_models"] if f["family"] == "R2_age_3_to_20"]
        self.assertEqual(len(endpoints), 2)
        self.assertTrue(all(f["failure_code"] == "gene_availability" for f in endpoints))
        self.assertEqual(result["classification"], "inconclusive")

    def test_decision_priority_missing_fit_and_reversal(self):
        primary, sensitivity = deepcopy(self.result["primary_models"]), deepcopy(self.result["sensitivity_models"])
        self.assertEqual(repeat.classify(primary, sensitivity[:-1], 94)[0], "inconclusive")
        sensitivity[0]["age_coefficient"]["estimate"] = 0
        self.assertEqual(repeat.classify(primary, sensitivity, 94)[0], "inconclusive")
        primary[0]["age_coefficient"]["interval_upper"] = 0
        self.assertEqual(repeat.classify(primary, sensitivity, 94)[0], "contradiction")
        primary[1]["status"] = "failed"
        self.assertEqual(repeat.classify(primary, sensitivity, 94)[0], "analysis_infeasible")


class ExecutionTests(unittest.TestCase):
    def fixture(self, root):
        protocol = deepcopy(PROTOCOL)
        records = synthetic_records(protocol)
        values = synthetic_values(records)
        sample_path = root / "samples.csv"
        write_samples(sample_path, records, protocol)
        matrix = write_matrix(root, records, values, protocol)
        cache = root / "cache"
        cache.mkdir()
        matrix.rename(cache / repeat.SOURCE_URL.rsplit("/", 1)[1])
        protocol["expected_compressed_bytes"] = next(cache.iterdir()).stat().st_size
        protocol_path, plan_path = root / "protocol.json", root / "plan.md"
        protocol_path.write_text(repeat.json_text(protocol))
        plan_path.write_text("Synthetic prospective plan; no real data.\n")
        output = root / "output"
        args = ["--protocol", str(protocol_path), "--plan", str(plan_path), "--samples", str(sample_path),
                "--cache", str(cache), "--output-dir", str(output), "--freeze-commit", "a" * 40]
        return args, output

    def test_complete_cli_verification_is_offline_read_only_and_checks_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            args, output = self.fixture(root)
            with patch.object(repeat, "check_freeze"), patch.object(repeat, "urlopen", side_effect=AssertionError("No network")):
                self.assertEqual(repeat.main(args), 0)
                def snapshot():
                    return {str(p.relative_to(root)): (p.stat().st_mtime_ns, repeat.file_digest(p))
                            for p in root.rglob("*") if p.is_file()}
                before = snapshot()
                with patch.object(Path, "write_text", side_effect=AssertionError("No writes in --verify")):
                    self.assertEqual(repeat.main([*args, "--verify"]), 0)
                self.assertEqual(before, snapshot())
                execution = json.loads((output / "execution.json").read_text())
                self.assertIn("shared_engine", execution["provenance"])
                self.assertEqual(execution["provenance"]["shared_engine"]["sha256"], repeat.file_digest(Path(repeat.bulk_analysis.__file__))["sha256"])
                execution["provenance"]["engine_sha256"] = "0" * 64
                (output / "execution.json").write_text(repeat.json_text(execution))
                with self.assertRaisesRegex(AnalysisError, "Mismatch"):
                    repeat.main([*args, "--verify"])

    def test_verify_rejects_artifact_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            args, output = self.fixture(Path(directory))
            with patch.object(repeat, "check_freeze"), patch.object(repeat, "urlopen", side_effect=AssertionError("No network")):
                repeat.main(args)
                with (output / "model-results.csv").open("a") as handle:
                    handle.write("tampered\n")
                with self.assertRaisesRegex(AnalysisError, "checksum differs"):
                    repeat.main([*args, "--verify"])


if __name__ == "__main__":
    unittest.main()
