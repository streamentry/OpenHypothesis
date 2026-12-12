#!/usr/bin/env python3
"""Acquire checksum-pinned inputs without overwriting any published result.

Run before the offline --verify commands. Re-executing the original analysis
without --verify would replace its timestamped execution record, which is
deliberately pinned by the exploratory follow-up. This command only fills the
ignored raw-data caches and validates exact bytes; it does not inspect values.
"""

import argparse
import json
from pathlib import Path

from bulk_analysis import acquire_annotation
from tms_metadata import acquire_source

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Fetch missing pinned public files (about 73 MB total)")
    args = parser.parse_args()
    protocol = json.loads((ROOT / "research/analyses/OH-0002/protocol-v1.1.json").read_text())
    metadata = json.loads((ROOT / "data/manifests/oh-0002-candidate.json").read_text())["metadata_sources"][0]
    repeat = json.loads((ROOT / "research/analyses/OH-0002/replication/matrix-source.json").read_text())
    cache = ROOT / "data/raw/OH-0002"
    for source in (metadata, protocol["counts_source"]):
        path = acquire_source(source, cache, download=args.download)
        print(f"Verified {path.name}: {source['sha256']}")
    path = acquire_annotation(protocol["annotation_source"], cache, download=args.download)
    print(f"Verified {path.name}: {protocol['annotation_source']['sha256']}")
    path = acquire_source(repeat, ROOT / "data/raw/OH-0002-replication", download=args.download)
    print(f"Verified {path.name}: {repeat['sha256']}")
    print("All four inputs verified; published outputs and execution records were not rewritten.")


if __name__ == "__main__":
    main()
