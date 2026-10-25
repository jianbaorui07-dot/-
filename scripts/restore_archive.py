#!/usr/bin/env python3
"""Restore one logical archive from the corpus data branch and verify every byte."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import collect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--output-dir", type=Path, default=collect.WORK / "restored")
    args = parser.parse_args()
    if Path(args.archive).name != args.archive:
        parser.error("archive must be a filename")
    manifest_path = collect.CAT / "packages" / (args.archive + ".json")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    destination = args.output_dir / args.archive
    if not manifest_path.exists():
        subprocess.run(["gh", "release", "download", collect.TAG, "--repo", collect.REPO,
                        "--pattern", args.archive, "--dir", str(args.output_dir)], check=True)
        print(destination)
        return
    manifest = json.loads(manifest_path.read_text())
    full = hashlib.sha256()
    with tempfile.TemporaryFile() as chunk, destination.with_suffix(".tar.tmp").open("wb") as out:
        for part in manifest["chunks"]:
            chunk.seek(0)
            chunk.truncate()
            local = subprocess.run(["git", "cat-file", "blob", part["git_blob"]],
                                   cwd=collect.ROOT, stdout=chunk, stderr=subprocess.DEVNULL)
            if local.returncode:
                chunk.seek(0)
                chunk.truncate()
                subprocess.run(["gh", "api", "repos/" + collect.REPO + "/git/blobs/" + part["git_blob"],
                                "-H", "Accept: application/vnd.github.raw+json"], stdout=chunk, check=True)
            chunk.seek(0)
            digest, size = hashlib.sha256(), 0
            for data in iter(lambda: chunk.read(1024 * 1024), b""):
                digest.update(data)
                full.update(data)
                size += len(data)
                out.write(data)
            if size != part["bytes"] or digest.hexdigest() != part["sha256"]:
                raise RuntimeError("Part checksum mismatch: " + part["path"])
        if out.tell() != manifest["bytes"] or full.hexdigest() != manifest["sha256"]:
            raise RuntimeError("Archive checksum mismatch")
    destination.with_suffix(".tar.tmp").replace(destination)
    print(destination)


if __name__ == "__main__":
    main()
