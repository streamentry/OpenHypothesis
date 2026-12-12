#!/usr/bin/env python3
"""Check the one intentional portability exception, without reading real data."""

import sys

sys.dont_write_bytecode = True

import copy
import unittest

import gse291420_measurement_audit as audit
import verify_gse291420_measurement_audit as replay


class RuntimeIdentityTests(unittest.TestCase):
    def setUp(self):
        self.original = {
            "python": "3.12.1",
            "public_freeze_commit": "a" * 40,
            "engine_sha256": "b" * 64,
            "sources": {"geo": {"sha256": "c" * 64}, "table_s1": {"sha256": "d" * 64}},
            "arithmetic": "IEEE-754 binary64",
        }

    def test_changed_python_version_is_the_only_waived_field(self):
        current = copy.deepcopy(self.original)
        current["python"] = "3.12.9"
        replay.require_identity_except_python(current, self.original)
        self.assertEqual(self.original["python"], "3.12.1")

    def test_changed_input_engine_or_freeze_is_rejected(self):
        for key in ("engine_sha256", "public_freeze_commit", "arithmetic"):
            current = copy.deepcopy(self.original)
            current["python"] = "3.12.9"
            current[key] = "changed"
            with self.subTest(key=key), self.assertRaises(audit.AuditError):
                replay.require_identity_except_python(current, self.original)
        current = copy.deepcopy(self.original)
        current["sources"]["geo"]["sha256"] = "0" * 64
        with self.assertRaises(audit.AuditError):
            replay.require_identity_except_python(current, self.original)

    def test_missing_or_extra_provenance_is_rejected(self):
        for key in ("python", "engine_sha256"):
            current = copy.deepcopy(self.original)
            del current[key]
            with self.subTest(key=key), self.assertRaises(audit.AuditError):
                replay.require_identity_except_python(current, self.original)
        current = copy.deepcopy(self.original)
        current["unrecorded_normalization"] = True
        with self.assertRaises(audit.AuditError):
            replay.require_identity_except_python(current, self.original)


if __name__ == "__main__":
    unittest.main()
