"""Test helper: keep fixture Git commands away from the repository a Git hook points at."""

import os
from unittest import mock


def isolate_git_env(test_case):
    """Drop inherited GIT_* variables for the duration of one test."""
    clean = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    patcher = mock.patch.dict(os.environ, clean, clear=True)
    patcher.start()
    test_case.addCleanup(patcher.stop)
