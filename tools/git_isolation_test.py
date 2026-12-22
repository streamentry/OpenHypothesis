#!/usr/bin/env python3
"""Tests that build fixture repositories must ignore an inherited GIT_DIR (as set by Git hooks)."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parent
GIT_WRITING_TESTS = (
    "gse291420_measurement_audit_test.ProvenanceTests.test_modified_frozen_document_is_rejected",
    "reproduce_gse314817_test.ReproductionTests.test_staged_only_mutation_is_rejected_with_unchanged_working_bytes",
)


class GitIsolationTests(unittest.TestCase):
    def test_fixture_repositories_never_touch_an_inherited_git_dir(self):
        clean = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
        with tempfile.TemporaryDirectory() as temporary:
            decoy = Path(temporary) / "decoy"
            subprocess.run(["git", "init", "--quiet", str(decoy)], env=clean, check=True)
            git_dir = decoy / ".git"

            def state():
                refs = subprocess.check_output(["git", "for-each-ref"], cwd=decoy, env=clean, text=True)
                index = git_dir / "index"
                return (git_dir / "config").read_text(), refs, index.read_bytes() if index.exists() else None

            before = state()
            hooked = dict(clean, GIT_DIR=str(git_dir), GIT_WORK_TREE=str(decoy),
                          GIT_INDEX_FILE=str(git_dir / "index"))
            run = subprocess.run([sys.executable, "-m", "unittest", *GIT_WRITING_TESTS],
                                 cwd=TOOLS, env=hooked, capture_output=True, text=True)
            self.assertEqual(state(), before, "a fixture test wrote into the inherited repository")
            self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main()
