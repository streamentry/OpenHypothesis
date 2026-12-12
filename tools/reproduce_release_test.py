"""Failure-gate tests for the reproduction record, not biological analysis tests."""

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import reproduce_release as reproduction


class ReproductionRecordTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        self.output = self.base / "record"
        self.tracked = ["tools/reproduce_release.py"]
        self.write(self.tracked[0], "# Synthetic tracked runner fixture\n")
        profiles = (("analysis_infeasible", 35, 0), ("contradiction", 45, 94), ("inconclusive", 33, 78),
                    ("negative_relative_association", 45, 48))
        for (label, directory), (classification, samples, fits) in zip(reproduction.ANALYSES, profiles):
            result = {"classification": classification, "sample_count": samples, "completed_sensitivity_fits": fits}
            if label == "supplied-value-repeat":
                result.update(measurement_provisional=True, independent_raw_count_replication_gate="unresolved")
            if label == "post-QC-exploratory":
                result["confirmatory_evidence"] = False
            if label == "post-outcome-ratio-diagnostic":
                result.update(evidence_role="post_outcome_exploratory_diagnostic", prior_outcomes_known=True,
                              measurement_provisional=True, confirmatory_evidence=False, new_independent_dataset=False,
                              normalization_provenance_resolved=False, raw_source_reextracted=False,
                              independent_raw_count_replication_gate="unresolved")
            for name in ("results.json", "execution.json", "model-results.csv", "sample-derived.csv"):
                relative = f"{directory}/{name}"
                self.tracked.append(relative)
                self.write(relative, json.dumps(result) if name == "results.json" else "fixture\n")
        self.contents = {f"data/raw/source-{i}.txt": f"source-{i}".encode() for i in range(4)}
        self.executed = []
        self.fail_phase = None
        self.mutate_tracked = False
        self.corrupt_source = False
        self.use_mirror = False
        self.omit_acquisition_record = False
        self.tamper_acquisition_record = False
        self.baseline = self.snapshot(self.root)
        self.patches = (
            mock.patch.object(reproduction, "git", side_effect=self.git),
            mock.patch.object(reproduction, "tracked_snapshot", side_effect=self.snapshot),
            mock.patch.object(reproduction, "input_sources", side_effect=self.sources),
            mock.patch.object(reproduction, "run_command", side_effect=self.fake_command),
            mock.patch.object(reproduction, "environment", return_value={"fixture": True}),
            mock.patch.object(reproduction, "workflow_context", return_value={}),
        )
        for patch in self.patches:
            patch.start()

    def tearDown(self):
        for patch in reversed(self.patches):
            patch.stop()
        self.temporary.cleanup()

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode())

    def snapshot(self, root):
        return {name: reproduction.digest(root / name) if (root / name).is_file() else None for name in self.tracked}

    def git(self, root, *args):
        if args == ("rev-parse", "HEAD"):
            return "a" * 40
        if args == ("rev-parse", "HEAD^{tree}"):
            return "b" * 40
        if args == ("diff", "--name-only", "HEAD", "--"):
            now = self.snapshot(root)
            return "\n".join(name for name in self.baseline if now[name] != self.baseline[name])
        return ""

    def sources(self, root):
        labels = ("metadata", "original-counts", "annotation", "repeat-supplied-values")
        return [{"id": label, "path": name, "url": "https://example.invalid/synthetic",
                 "expected_bytes": len(data), "expected_sha256": hashlib.sha256(data).hexdigest(),
                 "cached_at_start": (root / name).exists()} for label, (name, data) in zip(labels, self.contents.items())]

    def fake_command(self, root, phase, args):
        self.executed.append(phase)
        if phase == "acquire-pinned-inputs":
            annotation_source = self.sources(root)[2]
            for name, data in self.contents.items():
                self.write(name, data)
            annotation = {"filename": Path(annotation_source["path"]).name, "declared_url": annotation_source["url"],
                          "expected_bytes": annotation_source["expected_bytes"], "expected_sha256": annotation_source["expected_sha256"],
                          "cached_at_start": annotation_source["cached_at_start"], "verified": True,
                          "observed": {"bytes": annotation_source["expected_bytes"], "sha256": annotation_source["expected_sha256"]}}
            if annotation_source["cached_at_start"]:
                annotation.update(mode="cached", actual_url=None, attempts=[])
            else:
                actual_url = reproduction.OFFICIAL_ANNOTATION_MIRROR if self.use_mirror else annotation_source["url"]
                attempts = []
                if self.use_mirror:
                    attempts = [{"number": index, "requested_url": annotation_source["url"], "actual_url": None,
                                 "status": "failed", "retryable": True, "error": "synthetic connection refusal"} for index in (1, 2)]
                attempts.append({"number": len(attempts) + 1, "requested_url": actual_url, "actual_url": actual_url,
                                 "http_status": 200, "status": "verified", "observed": annotation["observed"],
                                 "received_bytes": annotation_source["expected_bytes"]})
                annotation.update(mode="downloaded", actual_url=actual_url, attempts=attempts)
            if self.tamper_acquisition_record:
                annotation["declared_url"] = "https://example.invalid/tampered"
            if not self.omit_acquisition_record:
                Path(args[args.index("--record") + 1]).write_text(json.dumps({"schema_version": 1, "status": "verified", "annotation": annotation}))
        if self.mutate_tracked and phase == "verify-original":
            path = self.root / "research/analyses/OH-0002/results.json"
            path.write_text(path.read_text() + "\n")
        if self.corrupt_source and phase == "verify-post-QC-exploratory":
            self.write(next(iter(self.contents)), b"unexpected replacement")
        return {"phase": phase, "command": ["synthetic-fixture", *args], "exit_code": 42 if phase == self.fail_phase else 0,
                "elapsed_seconds": 0.0, "output_tail": "synthetic fixture\n", "output_truncated": False}

    def test_success_requires_all_commands_and_retains_evidence_limits(self):
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "verified")
        self.assertEqual(self.executed, [phase for phase, _ in reproduction.COMMANDS])
        self.assertTrue(record["tracked_files"]["unchanged"])
        self.assertTrue(all(source["verified"] for source in record["sources"]))
        self.assertEqual(len(record["preserved_artifacts"]), 16)
        self.assertTrue(all(item["before_sha256"] == item["after_sha256"] for item in record["preserved_artifacts"]))
        self.assertFalse(record["independent_biological_replication"])
        self.assertTrue(record["analyses"][1]["measurement_provisional"])
        self.assertFalse(record["analyses"][2]["confirmatory_evidence"])
        diagnostic = record["analyses"][3]
        self.assertEqual(diagnostic["evidence_role"], "post_outcome_exploratory_diagnostic")
        self.assertTrue(diagnostic["prior_outcomes_known"])
        self.assertTrue(diagnostic["measurement_provisional"])
        for field in ("confirmatory_evidence", "new_independent_dataset", "normalization_provenance_resolved", "raw_source_reextracted"):
            self.assertFalse(diagnostic[field])
        self.assertEqual(len(record["commands"]), 5)
        self.assertEqual(record["commands"][-1]["command"], ["synthetic-fixture", "tools/bulk_ratio_diagnostic.py", "--freeze-commit",
                                                           "b9ccd7e403fb959ef98b46ecda00e93aa4750de0", "--verify"])
        self.assertEqual(json.loads((self.output / "verification.json").read_text()), record)
        self.assertIn("measurement provisional", (self.output / "verification.md").read_text())
        self.assertIn("post-outcome diagnostic; same cohort", (self.output / "verification.md").read_text())

    def test_fresh_cache_gate_runs_no_commands_when_input_already_exists(self):
        name, data = next(iter(self.contents.items()))
        self.write(name, data)
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "failed")
        self.assertFalse(record["source_cache_empty_at_start"])
        self.assertEqual(self.executed, [])

    def test_failed_verifier_stops_and_cannot_claim_verified_analyses(self):
        self.fail_phase = "verify-supplied-value-repeat"
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "failed")
        self.assertEqual(self.executed[-1], self.fail_phase)
        self.assertNotIn("verify-post-QC-exploratory", self.executed)
        self.assertNotIn("analyses", record)
        self.assertTrue((self.output / "verification.json").is_file())

    def test_tracked_artifact_mutation_revokes_success(self):
        self.mutate_tracked = True
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "failed")
        self.assertFalse(record["tracked_files"]["unchanged"])
        self.assertIn("research/analyses/OH-0002/results.json", record["tracked_files"]["changed_paths"])
        self.assertNotIn("analyses", record)

    def test_fourth_diagnostic_failure_prevents_an_overall_verified_record(self):
        self.fail_phase = "verify-post-outcome-ratio-diagnostic"
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "failed")
        self.assertEqual(self.executed[-1], self.fail_phase)
        self.assertEqual(len(self.executed), 5)
        self.assertNotIn("analyses", record)
        self.assertEqual(len(record["preserved_artifacts"]), 16)

    def test_source_replacement_cannot_pass_even_if_child_exit_codes_succeed(self):
        self.corrupt_source = True
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "failed")
        self.assertTrue(all(command["exit_code"] == 0 for command in record["commands"]))
        self.assertFalse(all(source["verified"] for source in record["sources"]))

    def test_mirror_transfer_is_explicit_and_retains_failed_primary_attempts(self):
        self.use_mirror = True
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "verified")
        annotation = record["annotation_acquisition"]["annotation"]
        self.assertEqual(annotation["actual_url"], reproduction.OFFICIAL_ANNOTATION_MIRROR)
        self.assertEqual([attempt["status"] for attempt in annotation["attempts"]], ["failed", "failed", "verified"])
        self.assertIn(reproduction.OFFICIAL_ANNOTATION_MIRROR, (self.output / "verification.md").read_text())

    def test_cached_annotation_keeps_earlier_download_source_unknown(self):
        name, data = list(self.contents.items())[2]
        self.write(name, data)
        record = reproduction.reproduce(self.root, self.output)
        self.assertEqual(record["status"], "verified")
        annotation = record["annotation_acquisition"]["annotation"]
        self.assertEqual(annotation["mode"], "cached")
        self.assertIsNone(annotation["actual_url"])
        self.assertIn("earlier download source is unknown", (self.output / "verification.md").read_text())

    def test_missing_or_tampered_acquisition_record_blocks_all_analysis_commands(self):
        for flag in ("omit_acquisition_record", "tamper_acquisition_record"):
            with self.subTest(flag=flag):
                setattr(self, flag, True)
                for name in self.contents:
                    (self.root / name).unlink(missing_ok=True)
                self.executed.clear()
                record = reproduction.reproduce(self.root, self.output / flag, require_empty_cache=True)
                self.assertEqual(record["status"], "failed")
                self.assertEqual(self.executed, ["acquire-pinned-inputs"])
                self.assertNotIn("analyses", record)
                setattr(self, flag, False)

    def test_acquisition_record_cannot_change_hash_endpoint_or_attempt_history(self):
        self.use_mirror = True
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        original = record["annotation_acquisition"]
        source = record["sources"][2]
        alterations = (
            lambda annotation: annotation["observed"].update(sha256="0" * 64),
            lambda annotation: annotation.update(actual_url=source["url"]),
            lambda annotation: annotation["attempts"].pop(0),
            lambda annotation: annotation["attempts"][-1].update(actual_url="https://example.invalid/unapproved"),
        )
        for alter in alterations:
            tampered = copy.deepcopy(original)
            alter(tampered["annotation"])
            with self.assertRaises(ValueError):
                reproduction.validate_annotation_acquisition(tampered, source)

    def test_output_cannot_overwrite_repository_or_existing_record(self):
        with self.assertRaisesRegex(ValueError, "outside the repository"):
            reproduction.reproduce(self.root, self.root / "research/analyses/OH-0002")
        self.output.mkdir()
        with self.assertRaises(FileExistsError):
            reproduction.reproduce(self.root, self.output)


if __name__ == "__main__":
    unittest.main()
