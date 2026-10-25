#!/usr/bin/env python3
"""Verify an orphaned release package and make its files reusable by collection."""
import argparse
import hashlib
import json
import tarfile
from pathlib import Path

from collect import Collector


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    collector = Collector()
    count = total = 0
    try:
        with tarfile.open(args.archive, "r|") as archive:
            for member in archive:
                if not member.isfile():
                    continue
                expected = Path(member.name).stem
                if len(expected) != 64 or member.name != "files/" + expected[:2] + "/" + Path(member.name).name:
                    raise ValueError("Unexpected content-addressed member: " + member.name)
                digest = hashlib.sha256()
                with archive.extractfile(member) as payload:
                    for block in iter(lambda: payload.read(1024 * 1024), b""):
                        digest.update(block)
                if digest.hexdigest() != expected:
                    raise ValueError("Checksum mismatch: " + member.name)
                collector.db.execute("INSERT OR IGNORE INTO recovered_assets VALUES(?,?,?,?)",
                                     (expected, args.archive.name, member.name, member.size))
                count += 1
                total += member.size
        collector.db.commit()
        print(json.dumps({"verified_archive": args.archive.name, "files": count, "bytes": total}))
    except BaseException:
        collector.db.rollback()
        raise
    finally:
        collector.db.close()


if __name__ == "__main__":
    main()
