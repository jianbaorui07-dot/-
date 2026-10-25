#!/usr/bin/env python3
"""Restore one logical archive from the corpus data branch and verify every byte."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import collect


def restore_archive(name, output_dir, *, root=None, catalog=None, repository=None):
    root, catalog, repository = root or collect.ROOT, catalog or collect.CAT, repository or collect.REPO
    if Path(name).name != name:
        raise ValueError("archive must be a filename")
    manifest_path = catalog / "packages" / (name + ".json")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / name
    if not manifest_path.exists():
        from release_store import restore_release
        return restore_release(name, output_dir, repository, collect.TAG)
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("repository", repository) != repository:
        raise ValueError("Archive manifest points to another repository")
    if manifest.get("storage") == "github_release":
        from release_store import restore_release
        return restore_release(name, output_dir, repository, manifest["release_tag"],
                               expected_bytes=manifest["bytes"], expected_sha256=manifest["sha256"],
                               asset_id=manifest.get("asset_id"))
    if manifest.get("storage") != "git_chunks":
        raise ValueError("Unsupported archive storage")
    full = hashlib.sha256()
    temporary = destination.with_name(destination.name + ".tmp")
    with tempfile.TemporaryFile() as chunk, temporary.open("wb") as out:
        for part in manifest["chunks"]:
            chunk.seek(0)
            chunk.truncate()
            local = subprocess.run(["git", "cat-file", "blob", part["git_blob"]],
                                   cwd=root, stdout=chunk, stderr=subprocess.DEVNULL)
            if local.returncode:
                chunk.seek(0)
                chunk.truncate()
                subprocess.run(["gh", "api", "repos/" + repository + "/git/blobs/" + part["git_blob"],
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
    temporary.replace(destination)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    parser.add_argument("--output-dir", type=Path, default=collect.WORK / "restored")
    args = parser.parse_args()
    print(restore_archive(args.archive, args.output_dir))


if __name__ == "__main__":
    main()
