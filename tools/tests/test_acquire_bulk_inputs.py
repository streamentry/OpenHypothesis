"""Transport gates using the frozen verifier and its pinned numerical dependencies.

Run with the numerical suite; synthetic bytes do not test biological results.
"""

import hashlib
import io
import json
from pathlib import Path
import ssl
import sys
import tempfile
import unittest
from unittest import mock
from urllib.error import HTTPError, URLError
from urllib.request import Request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import acquire_bulk_inputs as acquisition


class Response(io.BytesIO):
    status = 200

    def __init__(self, data, url):
        super().__init__(data)
        self.url = url

    def geturl(self):
        return self.url


class PartialResponse(Response):
    def read(self, size=-1):
        if self.tell():
            raise ConnectionResetError("synthetic interrupted transfer")
        return super().read(3)


class AnnotationAcquisitionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.cache = Path(self.directory.name)
        self.data = b"synthetic checksum-pinned annotation\n"
        self.source = {"filename": "gencode.vM19.annotation.gtf.gz", "url": acquisition.ANNOTATION_URLS[0],
                       "bytes": len(self.data), "sha256": hashlib.sha256(self.data).hexdigest()}
        self.path = self.cache / self.source["filename"]
        self.partial = self.path.with_suffix(self.path.suffix + ".part")
        self.record = {}
        self.sleep = mock.patch.object(acquisition.time, "sleep")
        self.sleep.start()

    def tearDown(self):
        self.sleep.stop()
        self.directory.cleanup()

    def acquire(self, download=True):
        return acquisition.acquire_annotation_with_fallback(self.source, self.cache, download, self.record)

    def test_two_primary_connection_failures_use_verified_official_mirror(self):
        error = URLError(ConnectionRefusedError("synthetic refusal"))
        with mock.patch.object(acquisition, "open_annotation", side_effect=[error, error, Response(self.data, acquisition.ANNOTATION_URLS[1])]) as fetch:
            self.assertEqual(self.acquire(), self.path)
        self.assertEqual([call.args[0] for call in fetch.call_args_list], list(acquisition.ANNOTATION_ATTEMPTS[:3]))
        self.assertEqual(self.path.read_bytes(), self.data)
        self.assertEqual(self.record["declared_url"], self.source["url"])
        self.assertEqual(self.record["actual_url"], acquisition.ANNOTATION_URLS[1])
        self.assertEqual([attempt["status"] for attempt in self.record["attempts"]], ["failed", "failed", "verified"])
        self.assertTrue(all(attempt["retryable"] for attempt in self.record["attempts"][:2]))
        self.assertFalse(self.partial.exists())

    def test_all_connection_failures_stop_after_three_recorded_attempts(self):
        with mock.patch.object(acquisition, "open_annotation", side_effect=TimeoutError("synthetic timeout")) as fetch:
            with self.assertRaises(TimeoutError):
                self.acquire()
        self.assertEqual(fetch.call_count, 3)
        self.assertEqual(len(self.record["attempts"]), 3)
        self.assertFalse(self.record["verified"])
        self.assertIsNone(self.record["actual_url"])
        self.assertFalse(self.path.exists())
        self.assertFalse(self.partial.exists())

    def test_tls_authorization_and_missing_source_errors_never_retry_or_fallback(self):
        failures = [URLError(ssl.SSLCertVerificationError("synthetic certificate failure"))]
        failures.extend(HTTPError(self.source["url"], code, "synthetic HTTP failure", {}, None) for code in (401, 403, 404, 429))
        for failure in failures:
            with self.subTest(error=failure), mock.patch.object(acquisition, "open_annotation", side_effect=failure) as fetch:
                with self.assertRaises(type(failure)):
                    self.acquire()
                self.assertEqual(fetch.call_count, 1)
                self.assertFalse(self.record["attempts"][0]["retryable"])
                self.assertFalse(self.path.exists())
                self.assertFalse(self.partial.exists())

    def test_mismatched_hash_and_excess_size_never_retry_or_cache(self):
        for contents in (b"x" * len(self.data), self.data + b"extra"):
            with self.subTest(contents=contents), mock.patch.object(acquisition, "open_annotation", return_value=Response(contents, self.source["url"])) as fetch:
                with self.assertRaises(acquisition.AnalysisError):
                    self.acquire()
                self.assertEqual(fetch.call_count, 1)
                self.assertFalse(self.record["verified"])
                self.assertFalse(self.path.exists())
                self.assertFalse(self.partial.exists())

    def test_interrupted_transfer_is_removed_before_retry(self):
        calls = []

        def fetch(url):
            self.assertFalse(self.partial.exists())
            calls.append(url)
            if len(calls) == 1:
                return PartialResponse(self.data, url)
            return Response(self.data, url)

        with mock.patch.object(acquisition, "open_annotation", side_effect=fetch):
            self.acquire()
        self.assertEqual(len(calls), 2)
        self.assertEqual(self.record["attempts"][0]["received_bytes"], 3)
        self.assertEqual(self.path.read_bytes(), self.data)
        self.assertFalse(self.partial.exists())

    def test_valid_cache_reports_unknown_download_origin_without_network(self):
        self.path.write_bytes(self.data)
        with mock.patch.object(acquisition, "open_annotation") as fetch:
            self.acquire()
        fetch.assert_not_called()
        self.assertEqual(self.record["mode"], "cached")
        self.assertTrue(self.record["cached_at_start"])
        self.assertTrue(self.record["verified"])
        self.assertIsNone(self.record["actual_url"])
        self.assertEqual(self.record["attempts"], [])

    def test_invalid_cache_and_changed_source_schema_never_download(self):
        self.path.write_bytes(b"wrong cache")
        with mock.patch.object(acquisition, "open_annotation") as fetch:
            with self.assertRaises(acquisition.AnalysisError):
                self.acquire()
            self.path.unlink()
            self.source["url"] = "https://example.invalid/unapproved"
            with self.assertRaises(acquisition.AnalysisError):
                self.acquire()
        fetch.assert_not_called()

    def test_missing_cache_without_download_never_requests_a_source(self):
        with mock.patch.object(acquisition, "open_annotation") as fetch:
            with self.assertRaises(acquisition.AnalysisError):
                self.acquire(download=False)
        fetch.assert_not_called()

    def test_failed_command_preserves_its_transport_record(self):
        output = self.cache / "annotation-acquisition.json"

        def fail(root, download, record):
            record["annotation"]["attempts"] = [{"requested_url": self.source["url"], "status": "failed"}]
            raise TimeoutError("synthetic exhausted transfer")

        with mock.patch("sys.argv", ["acquire_bulk_inputs.py", "--download", "--record", str(output)]), mock.patch.object(acquisition, "acquire_inputs", side_effect=fail):
            with self.assertRaises(TimeoutError):
                acquisition.main()
        record = json.loads(output.read_text())
        self.assertEqual(record["status"], "failed")
        self.assertEqual(len(record["annotation"]["attempts"]), 1)
        self.assertIn("TimeoutError", record["error"])
        self.assertIn("completed_at_utc", record)

    def test_redirect_cannot_downgrade_tls_or_leave_allowlist(self):
        handler = acquisition.AnnotationRedirectHandler()
        for url in (self.source["url"].replace("https:", "http:"), "https://example.invalid/annotation"):
            with self.subTest(url=url), self.assertRaises(acquisition.AnalysisError):
                handler.redirect_request(Request(self.source["url"]), None, 302, "redirect", {}, url)


if __name__ == "__main__":
    unittest.main()
