"""Synthetic wrapper failure gates; no matrix parsing, network or real verifier."""

import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

from git_env import isolate_git_env
import reproduce_gse314817 as reproduction
from reproduce_release import git as real_git, tracked_snapshot as real_tracked_snapshot


class ReproductionTests(unittest.TestCase):
    def setUp(self):
        isolate_git_env(self)
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root, self.output = self.base / "repo", self.base / "external-record"
        self.root.mkdir()
        self.source_bytes = b"synthetic pinned source; never passed to an expression parser"
        self.source = dict(reproduction.SOURCE, bytes=len(self.source_bytes), sha256=hashlib.sha256(self.source_bytes).hexdigest())
        self.tracked = [reproduction.RUNNER, "tools/reproduce_release.py", "README.md", *(args[0] for _, args in reproduction.COMMANDS)]
        for path in self.tracked:
            self.write(path, "synthetic tracked fixture\n")
        for index, (_, directory) in enumerate(reproduction.ANALYSES):
            outcome = {"classification": "descriptive_check_infeasible" if index == 0 else "mixed_or_numerically_zero_descriptive_direction",
                       "sample_count": 51, "completed_model_fits": 0 if index == 0 else 14,
                       "measurement": "synthetic integer" if index == 0 else "synthetic fractional",
                       "strict_cohort_screen_passed": False, "inferential_intervals_or_p_values": False,
                       "confirmatory_evidence": False, "is_new_cohort_relative_to_parent": False}
            for name in reproduction.ARTIFACT_NAMES:
                relative = f"{directory}/{name}"
                self.tracked.append(relative)
                if name == "results.json":
                    content = json.dumps(outcome)
                elif name == "counts-source.json":
                    content = json.dumps({"identity": self.source, "upstream_matrix_redistributed": False})
                else:
                    content = "synthetic recorded artifact\n"
                self.write(relative, content)
        self.executed = []
        self.fail_phase = None
        self.mutate_path = None
        self.corrupt_source = False
        self.change_commit = False
        self.initial_dirty = False
        self.baseline = self.snapshot(self.root)
        self.patches = (
            mock.patch.object(reproduction, "SOURCE", self.source),
            mock.patch.object(reproduction, "git", side_effect=self.git),
            mock.patch.object(reproduction, "tracked_snapshot", side_effect=self.snapshot),
            mock.patch.object(reproduction, "run_command", side_effect=self.fake_command),
            mock.patch.object(reproduction, "environment", return_value={"python": "3.12.16 synthetic", "numpy": "2.3.5", "scipy": "1.17.0"}),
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
        return {path: reproduction.digest(root / path) if (root / path).is_file() else None for path in self.tracked}

    def git(self, root, *args):
        if args == ("rev-parse", "HEAD"):
            return "c" * 40 if self.change_commit and self.executed else "a" * 40
        if args == ("rev-parse", "HEAD^{tree}"):
            return "b" * 40
        if args == ("diff", "--exit-code", "HEAD", "--") and self.initial_dirty:
            raise subprocess.CalledProcessError(1, ["git", "diff", "--exit-code"])
        if args == ("diff", "--name-only", "HEAD", "--"):
            now = self.snapshot(root)
            return "\n".join(path for path in self.baseline if now.get(path) != self.baseline[path])
        return ""

    def fake_command(self, root, phase, args):
        self.executed.append(phase)
        if phase == reproduction.COMMANDS[0][0]:
            self.write(reproduction.SOURCE_PATH, self.source_bytes)
            if self.mutate_path:
                path = self.root / self.mutate_path
                path.write_bytes(path.read_bytes() + b"\n")
        if self.corrupt_source and phase == reproduction.COMMANDS[-1][0]:
            self.write(reproduction.SOURCE_PATH, b"unexpected source replacement")
        return {"phase": phase, "command": ["synthetic-verifier", *args],
                "exit_code": 42 if phase == self.fail_phase else 0,
                "elapsed_seconds": 0.0, "output_tail": "synthetic fixture only\n", "output_truncated": False}

    def test_success_requires_both_read_only_verifiers_one_source_and_all_twelve_hashes(self):
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "verified")
        self.assertEqual(self.executed, [phase for phase, _ in reproduction.COMMANDS])
        self.assertTrue(record["source"]["verified"])
        self.assertTrue(record["source_cache_empty_at_start"])
        self.assertEqual(record["source"]["expected"], self.source)
        self.assertEqual(record["freeze_commits"], reproduction.FREEZES)
        self.assertEqual([step["exit_code"] for step in record["commands"]], [0, 0])
        first, second = record["commands"]
        self.assertIn("--verify", first["command"])
        self.assertIn("--download", first["command"])
        self.assertIn("--verify", second["command"])
        self.assertNotIn("--download", second["command"])
        self.assertEqual(len(record["scientific_records"]), 12)
        self.assertTrue(record["scientific_records_unchanged"])
        for item in record["scientific_records"]:
            self.assertEqual(item["before"], item["after"])
            self.assertTrue(item["before"]["tracked"])
            self.assertRegex(item["before"]["sha256"], r"^[0-9a-f]{64}$")
        self.assertTrue(record["tracked_files"]["unchanged"])
        self.assertEqual(record["analyses"][0]["classification"], "descriptive_check_infeasible")
        self.assertEqual(record["analyses"][0]["completed_model_fits"], 0)
        self.assertFalse(record["independent_biological_replication"])
        self.assertFalse(record["confirmatory_evidence"])
        self.assertEqual(json.loads((self.output / "verification.json").read_text()), record)
        self.assertEqual({path.name for path in self.output.iterdir()}, {"verification.json", "verification.md"})
        self.assertIn("same animals", (self.output / "verification.md").read_text())

    def test_untracked_scientific_file_is_rejected_even_if_its_bytes_exist(self):
        relative = reproduction.SCIENTIFIC_PATHS[-1]
        self.tracked.remove(relative)
        record = reproduction.reproduce(self.root, self.output)
        self.assertEqual(record["status"], "failed")
        self.assertIn("missing or untracked", record["error"])
        self.assertEqual(self.executed, [])
        self.assertNotIn("analyses", record)
        evidence = next(item for item in record["scientific_records"] if item["path"] == relative)
        self.assertTrue(evidence["before"]["exists"])
        self.assertFalse(evidence["before"]["tracked"])
        self.assertEqual(len(record["scientific_records"]), 12)

    def test_missing_scientific_file_is_rejected_and_null_hashes_are_preserved(self):
        relative = reproduction.SCIENTIFIC_PATHS[1]
        (self.root / relative).unlink()
        record = reproduction.reproduce(self.root, self.output)
        self.assertEqual(record["status"], "failed")
        self.assertEqual(self.executed, [])
        evidence = next(item for item in record["scientific_records"] if item["path"] == relative)
        self.assertTrue(evidence["before"]["tracked"])
        self.assertFalse(evidence["before"]["exists"])
        self.assertIsNone(evidence["before"]["sha256"])
        self.assertIn("Verification failure", (self.output / "verification.md").read_text())

    def test_failed_child_stops_remaining_command_and_cannot_claim_verified_outcomes(self):
        self.fail_phase = reproduction.COMMANDS[0][0]
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "failed")
        self.assertEqual(self.executed, [self.fail_phase])
        self.assertEqual(record["commands"][0]["exit_code"], 42)
        self.assertEqual(record["commands"][0]["status"], "failed")
        self.assertIsNone(record["commands"][1]["exit_code"])
        self.assertEqual(record["commands"][1]["status"], "not_run")
        self.assertNotIn("analyses", record)
        self.assertTrue(record["scientific_records_unchanged"])

    def test_scientific_hash_mutation_revokes_success_even_after_zero_exit_codes(self):
        self.mutate_path = reproduction.SCIENTIFIC_PATHS[0]
        record = reproduction.reproduce(self.root, self.output)
        self.assertEqual([step["exit_code"] for step in record["commands"]], [0, 0])
        self.assertEqual(record["status"], "failed")
        self.assertFalse(record["scientific_records_unchanged"])
        self.assertFalse(record["tracked_files"]["unchanged"])
        self.assertIn(self.mutate_path, record["tracked_files"]["changed_paths"])
        self.assertNotIn("analyses", record)

    def test_other_tracked_file_and_head_integrity_are_enforced(self):
        self.mutate_path = "README.md"
        record = reproduction.reproduce(self.root, self.output)
        self.assertEqual(record["status"], "failed")
        self.assertTrue(record["scientific_records_unchanged"])
        self.assertFalse(record["tracked_files"]["unchanged"])
        self.assertNotIn("analyses", record)
        self.mutate_path = None
        self.change_commit = True
        self.executed.clear()
        second = reproduction.reproduce(self.root, self.base / "other-external-record")
        self.assertEqual(second["status"], "failed")
        self.assertNotEqual(second["commit"], second["tracked_files"]["commit_after"])

    def test_staged_only_mutation_is_rejected_with_unchanged_working_bytes(self):
        # A real, isolated Git fixture demonstrates the specific index gap:
        # stage changed bytes, then restore the working file to HEAD.
        subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "--quiet"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "--", *self.tracked], cwd=self.root, check=True)
        subprocess.run(["git", "-c", "user.name=Synthetic fixture", "-c", "user.email=fixture@example.invalid",
                        "commit", "--quiet", "-m", "Synthetic index-integrity fixture"], cwd=self.root, check=True)
        commit = real_git(self.root, "rev-parse", "HEAD")

        def stage_then_restore(root, phase, arguments):
            step = self.fake_command(root, phase, arguments)
            if phase == reproduction.COMMANDS[0][0]:
                path = root / "README.md"
                original = path.read_bytes()
                path.write_bytes(original + b"staged-only change\n")
                subprocess.run(["git", "add", "--", "README.md"], cwd=root, check=True)
                path.write_bytes(original)
            return step

        with mock.patch.object(reproduction, "git", side_effect=real_git), \
             mock.patch.object(reproduction, "tracked_snapshot", side_effect=real_tracked_snapshot), \
             mock.patch.object(reproduction, "FREEZES", {name: commit for name in reproduction.FREEZES}), \
             mock.patch.object(reproduction, "run_command", side_effect=stage_then_restore):
            record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
            self.assertEqual(record["status"], "failed")
            self.assertTrue(record["scientific_records_unchanged"])
            self.assertEqual(record["tracked_files"]["before_snapshot_sha256"], record["tracked_files"]["after_snapshot_sha256"])
            self.assertTrue(record["index_matches_head_before"])
            self.assertFalse(record["index_matches_head_after"])
            self.assertEqual(record["tracked_files"]["index_changed_paths"], ["README.md"])
            self.assertFalse(record["tracked_files"]["unchanged"])
            self.assertNotIn("analyses", record)
            # The same staged-only difference also blocks a later invocation
            # before either verifier can run.
            self.executed.clear()
            second = reproduction.reproduce(self.root, self.base / "preflight-index-failure")
            self.assertEqual(second["status"], "failed")
            self.assertFalse(second["index_matches_head_before"])
            self.assertFalse(second["index_matches_head_after"])
            self.assertEqual(self.executed, [])

    def test_wrong_final_source_checksum_fails_despite_successful_child_statuses(self):
        self.corrupt_source = True
        record = reproduction.reproduce(self.root, self.output)
        self.assertEqual(record["status"], "failed")
        self.assertFalse(record["source"]["verified"])
        self.assertNotEqual(record["source"]["observed"]["sha256"], self.source["sha256"])
        self.assertNotIn("analyses", record)

    def test_fresh_cache_and_runtime_gates_run_no_verifier(self):
        self.write(reproduction.SOURCE_PATH, self.source_bytes)
        record = reproduction.reproduce(self.root, self.output, require_empty_cache=True)
        self.assertEqual(record["status"], "failed")
        self.assertFalse(record["source_cache_empty_at_start"])
        self.assertEqual(self.executed, [])
        with mock.patch.object(reproduction, "environment", return_value={"python": "3.12.15", "numpy": "2.3.5", "scipy": "1.17.0"}):
            other = reproduction.reproduce(self.root, self.base / "runtime-failure")
        self.assertEqual(other["status"], "failed")
        self.assertIn("exact frozen", other["error"])
        self.assertEqual(self.executed, [])

    def test_manifest_mismatch_and_evidence_upgrade_are_rejected(self):
        relative = f"{reproduction.ANALYSES[1][1]}/counts-source.json"
        self.write(relative, json.dumps({"identity": dict(self.source, sha256="0" * 64), "upstream_matrix_redistributed": False}))
        record = reproduction.reproduce(self.root, self.output)
        self.assertEqual(record["status"], "failed")
        self.assertEqual(self.executed, [])
        self.write(relative, json.dumps({"identity": self.source, "upstream_matrix_redistributed": False}))
        outcome_path = f"{reproduction.ANALYSES[1][1]}/results.json"
        result = json.loads((self.root / outcome_path).read_text())
        result["confirmatory_evidence"] = True
        self.write(outcome_path, json.dumps(result))
        self.baseline = self.snapshot(self.root)
        other = reproduction.reproduce(self.root, self.base / "false-interpretation")
        self.assertEqual(other["status"], "failed")
        self.assertIn("evidence limit", other["error"])
        self.assertNotIn("analyses", other)

    def test_output_directory_is_external_new_and_never_overwritten(self):
        inside = self.root / "verification"
        with self.assertRaisesRegex(ValueError, "outside"):
            reproduction.reproduce(self.root, inside)
        self.assertFalse(inside.exists())
        self.output.mkdir()
        sentinel = self.output / "verification.json"
        sentinel.write_text("preserve this previous record")
        before = sentinel.read_bytes(), sentinel.stat().st_mtime_ns
        with self.assertRaises(FileExistsError):
            reproduction.reproduce(self.root, self.output)
        self.assertEqual(before, (sentinel.read_bytes(), sentinel.stat().st_mtime_ns))
        self.assertEqual(self.executed, [])

    def test_dirty_checkout_or_wrong_workflow_revision_cannot_be_certified(self):
        self.initial_dirty = True
        record = reproduction.reproduce(self.root, self.output)
        self.assertEqual(record["status"], "failed")
        self.assertEqual(self.executed, [])
        self.initial_dirty = False
        with mock.patch.object(reproduction, "workflow_context", return_value={"sha": "f" * 40}):
            other = reproduction.reproduce(self.root, self.base / "wrong-revision")
        self.assertEqual(other["status"], "failed")
        self.assertIn("triggering workflow", other["error"])
        self.assertEqual(self.executed, [])

    def test_cli_returns_nonzero_for_failed_verification_record(self):
        with mock.patch.object(reproduction, "reproduce", return_value={"status": "failed"}), mock.patch("builtins.print"):
            self.assertEqual(reproduction.main(["--output-dir", str(self.output)]), 1)
        with mock.patch.object(reproduction, "reproduce", return_value={"status": "verified"}), mock.patch("builtins.print"):
            self.assertEqual(reproduction.main(["--output-dir", str(self.output)]), 0)


if __name__ == "__main__":
    unittest.main()
