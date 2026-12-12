"""Synthetic checks for the explicitly separate post-QC runner."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bulk_analysis import AnalysisError, run_analysis
from bulk_qc_followup import PARENT, followup_artifacts, protect_output_directory, select_fixed_subset, validate_followup_config, verify_exploratory_role
from test_bulk_analysis import ROOT, synthetic_counts, synthetic_records


ORIGINAL = json.loads((ROOT / "research/analyses/OH-0002/protocol-v1.1.json").read_text())


class ExploratoryFollowupTests(unittest.TestCase):
    def make_case(self):
        records = synthetic_records()
        counts, indices = synthetic_counts(records)
        counts[:, :2] = 0
        counts[3, 0] = 22
        counts[3, 1] = 1130282
        config = deepcopy(ORIGINAL)
        config.update({"protocol_version": "1.1-qc-exploratory", "confirmatory_evidence": False,
                       "followup_assigned_count_threshold": ORIGINAL["high_depth_sensitivity_assigned_counts"],
                       "retained_sample_names_in_metadata_order": [r["sample_name"] for r in records[2:]],
                       "excluded_source_records": [{"sample_name": r["sample_name"], "source_name": r["source_name"],
                                                   "age_months": r["age_months"], "gene_assigned_count_total": total}
                                                  for r, total in zip(records[:2], [22, 1130282])]})
        config["cohort"]["expected_samples"] = 33
        config["cohort"]["expected_age_counts"] = {str(age): sum(r["age_months"] == age for r in records[2:])
                                                     for age in config["cohort"]["ages_months"]}
        return counts, records, indices, config

    def test_fixed_selection_runs_only_the_declared_33_sample_family(self):
        counts, records, indices, config = self.make_case()
        validate_followup_config(config, ORIGINAL)
        selected, kept, excluded = select_fixed_subset(counts, records, config)
        self.assertEqual(len(kept), 33)
        self.assertEqual(len(excluded), 2)
        result = run_analysis(selected, kept, indices, config)
        self.assertEqual(result["expected_sensitivity_fits"], 78)
        self.assertEqual(result["completed_sensitivity_fits"], 78)
        self.assertEqual(result["estimable_sensitivity_fits"], 78)
        self.assertEqual(len(result["primary_models"]), 2)

    def test_further_exclusion_or_changed_count_threshold_is_rejected(self):
        counts, records, _, config = self.make_case()
        config["followup_assigned_count_threshold"] += 1
        with self.assertRaisesRegex(AnalysisError, "threshold"):
            validate_followup_config(config, ORIGINAL)
        config["followup_assigned_count_threshold"] -= 1
        counts[:, 2] = 0
        counts[3, 2] = 30
        with self.assertRaisesRegex(AnalysisError, "frozen specimen list"):
            select_fixed_subset(counts, records, config)

    def test_scientific_setting_or_confirmatory_label_cannot_silently_change(self):
        _, _, _, config = self.make_case()
        config["minimum_reference_genes"] = 10
        with self.assertRaisesRegex(AnalysisError, "settings"):
            validate_followup_config(config, ORIGINAL)
        config["minimum_reference_genes"] = ORIGINAL["minimum_reference_genes"]
        config["confirmatory_evidence"] = True
        with self.assertRaisesRegex(AnalysisError, "exploratory"):
            validate_followup_config(config, ORIGINAL)

    def test_other_canonical_results_are_protected(self):
        for path in (PARENT, PARENT / "format-check-v1", PARENT / "replication"):
            with self.subTest(path=path), self.assertRaisesRegex(AnalysisError, "cannot overwrite"):
                protect_output_directory(path)

    def test_export_and_sidecar_preserve_exploratory_role(self):
        result = {"analysis_role": "post-QC exploratory", "confirmatory_evidence": False,
                  "sample_derived": [{"sample_name": "synthetic"}], "primary_models": [], "sensitivity_models": []}
        generated = followup_artifacts(result)
        self.assertIn("analysis_role,confirmatory_evidence", generated["sample-derived.csv"].splitlines()[0])
        self.assertIn("post-QC exploratory,False,synthetic", generated["sample-derived.csv"])
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            execution = {"analysis_role": result["analysis_role"], "confirmatory_evidence": False}
            (output / "execution.json").write_text(json.dumps(execution))
            verify_exploratory_role(output, result)
            execution["confirmatory_evidence"] = True
            (output / "execution.json").write_text(json.dumps(execution))
            with self.assertRaisesRegex(AnalysisError, "nonconfirmatory"):
                verify_exploratory_role(output, result)


if __name__ == "__main__":
    unittest.main()
