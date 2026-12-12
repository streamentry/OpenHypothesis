#!/usr/bin/env python3
"""Acquire checksum-pinned inputs without overwriting any published result.

Run before the offline --verify commands. Re-executing the original analysis
without --verify would replace its timestamped execution record, which is
deliberately pinned by the exploratory follow-up. This command only fills the
ignored raw-data caches and validates exact bytes; it does not inspect values.
"""

import argparse
from datetime import datetime, timezone
import errno
import json
from pathlib import Path
import ssl
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, build_opener

from bulk_analysis import AnalysisError, acquire_annotation, file_digest
from tms_metadata import acquire_source

ROOT = Path(__file__).resolve().parents[1]
ANNOTATION_URLS = (
    "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_mouse/release_M19/gencode.vM19.annotation.gtf.gz",
    "https://g-a8b222.dd271.03c0.data.globus.org/pub/databases/gencode/Gencode_mouse/release_M19/gencode.vM19.annotation.gtf.gz",
)
ANNOTATION_ATTEMPTS = (ANNOTATION_URLS[0], ANNOTATION_URLS[0], ANNOTATION_URLS[1])


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


class AnnotationRedirectHandler(HTTPRedirectHandler):
    """Keep annotation transfers on the two documented, exact HTTPS URLs."""

    def redirect_request(self, request, response, code, message, headers, newurl):
        if newurl not in ANNOTATION_URLS:
            raise AnalysisError("annotation_redirect", "Annotation redirect is not an allowed official HTTPS URL")
        return super().redirect_request(request, response, code, message, headers, newurl)


def open_annotation(url):
    return build_opener(AnnotationRedirectHandler()).open(url, timeout=30)


def transient_transport_error(error):
    """Do not retry certificate, authorization, source-integrity or schema errors."""
    if isinstance(error, HTTPError):
        return error.code in {408, 500, 502, 503, 504}
    if isinstance(error, URLError):
        error = error.reason
    if isinstance(error, ssl.SSLError):
        return False
    if isinstance(error, (TimeoutError, ConnectionError)):
        return True
    return isinstance(error, OSError) and error.errno in {
        errno.ECONNREFUSED, errno.ECONNRESET, errno.ECONNABORTED,
        errno.ETIMEDOUT, errno.ENETUNREACH, errno.EHOSTUNREACH,
    }


def acquire_annotation_with_fallback(source, cache, download, record):
    """Acquire identical bytes through official transports; retain the frozen verifier."""
    cache = Path(cache)
    record.update({"filename": source["filename"], "declared_url": source["url"],
                   "expected_bytes": source["bytes"], "expected_sha256": source["sha256"],
                   "cached_at_start": (cache / source["filename"]).exists(), "mode": None,
                   "actual_url": None, "attempts": [], "verified": False})
    # This unchanged function validates the declared URL and filename before
    # either validating an existing cache or reporting that it is absent.
    try:
        path = acquire_annotation(source, cache, download=False)
    except AnalysisError as error:
        if error.code != "missing_annotation" or not download:
            raise
    else:
        record.update({"mode": "cached", "verified": True, "observed": file_digest(path)})
        # A valid cache proves bytes, not where an earlier process obtained them.
        return path

    path = cache / source["filename"]
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".part")
    expected = {key: source[key] for key in ("bytes", "sha256")}
    for number, url in enumerate(ANNOTATION_ATTEMPTS, start=1):
        attempt = {"number": number, "requested_url": url, "actual_url": None,
                   "started_at_utc": utc_now(), "status": "failed", "received_bytes": 0}
        record["attempts"].append(attempt)
        started = time.monotonic()
        try:
            with open_annotation(url) as response, temporary.open("wb") as output:
                attempt.update(actual_url=response.geturl(), http_status=response.status)
                if attempt["actual_url"] not in ANNOTATION_URLS or response.status != 200:
                    raise AnalysisError("annotation_response", "Unexpected annotation response URL or status")
                for chunk in iter(lambda: response.read(1024 * 1024), b""):
                    attempt["received_bytes"] += len(chunk)
                    if attempt["received_bytes"] > source["bytes"]:
                        raise AnalysisError("annotation_size", "Annotation exceeds its pinned byte count")
                    output.write(chunk)
            attempt["observed"] = file_digest(temporary)
            if attempt["observed"] != expected:
                raise AnalysisError("annotation_hash", "Downloaded annotation does not match its pinned source")
            temporary.replace(path)
            # The original engine still makes the final source-integrity decision.
            path = acquire_annotation(source, cache, download=False)
            attempt["status"] = "verified"
            record.update({"mode": "downloaded", "actual_url": attempt["actual_url"],
                           "verified": True, "observed": file_digest(path)})
            print(f"Annotation acquired from {attempt['actual_url']} (declared source: {source['url']})", flush=True)
            return path
        except Exception as error:
            attempt.update(error=f"{type(error).__name__}: {error}", retryable=transient_transport_error(error))
            if not attempt["retryable"] or number == len(ANNOTATION_ATTEMPTS):
                raise
            print(f"Annotation attempt {number} failed at {url}: {attempt['error']}; retrying after 2 seconds", flush=True)
            time.sleep(2)
        finally:
            attempt["elapsed_seconds"] = round(time.monotonic() - started, 3)
            temporary.unlink(missing_ok=True)


def acquire_inputs(root, download, record):
    protocol = json.loads((root / "research/analyses/OH-0002/protocol-v1.1.json").read_text())
    metadata = json.loads((root / "data/manifests/oh-0002-candidate.json").read_text())["metadata_sources"][0]
    repeat = json.loads((root / "research/analyses/OH-0002/replication/matrix-source.json").read_text())
    cache = root / "data/raw/OH-0002"
    for source in (metadata, protocol["counts_source"]):
        path = acquire_source(source, cache, download=download)
        print(f"Verified {path.name}: {source['sha256']}")
    path = acquire_annotation_with_fallback(protocol["annotation_source"], cache, download, record["annotation"])
    print(f"Verified {path.name}: {protocol['annotation_source']['sha256']}")
    path = acquire_source(repeat, root / "data/raw/OH-0002-replication", download=download)
    print(f"Verified {path.name}: {repeat['sha256']}")
    print("All four inputs verified; published outputs and execution records were not rewritten.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Fetch missing pinned public files (about 73 MB total)")
    parser.add_argument("--record", type=Path, help="New annotation transport record outside the repository")
    args = parser.parse_args()
    stream = None
    if args.record:
        record_path = args.record.resolve()
        if record_path == ROOT or ROOT in record_path.parents:
            parser.error("Acquisition record must be outside the repository")
        stream = record_path.open("x", encoding="utf-8")
    record = {"schema_version": 1, "status": "failed", "started_at_utc": utc_now(), "annotation": {}}
    try:
        acquire_inputs(ROOT, args.download, record)
        record["status"] = "verified"
    except Exception as error:
        record["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        record["completed_at_utc"] = utc_now()
        if stream:
            with stream:
                stream.write(json.dumps(record, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
