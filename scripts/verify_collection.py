#!/usr/bin/env python3
"""Validate catalog/checkpoint consistency and optionally every archived byte."""
import argparse
import collections
import hashlib
import json
import sqlite3
import subprocess
import tarfile
import tempfile
from pathlib import Path

import collect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-bytes", action="store_true")
    args = parser.parse_args()
    db = collect.Collector().db
    assets = {r[0]: r[1:] for r in db.execute("SELECT sha,archive,member,bytes,role,properties FROM assets")}
    wanted = collections.defaultdict(dict)
    for sha, (archive, member, size, role, properties) in assets.items():
        wanted[archive][member] = (sha, size)
        if role == "image" and not json.loads(properties).get("width"):
            raise ValueError("Bitmap did not decode: " + sha)
    records = refs = duplicates = 0
    source_counts = collections.Counter()
    source_rows = collections.defaultdict(dict)
    for source, identity, data in db.execute("SELECT source,identity,data FROM records"):
        record = json.loads(data)
        source_rows[source][identity] = record
        source_counts[source] += 1
        records += 1
        for asset in record["assets"]:
            canonical = assets[asset["sha256"]]
            if (asset["archive"], asset["member"], asset["bytes"]) != canonical[:3]:
                raise ValueError("Inconsistent asset reference: " + source + "/" + identity)
            refs += 1
            duplicates += asset["dedup"] in ("exact", "same_pixels")
    sources = {s["id"]: s for s in json.loads((collect.ROOT / "intake/sources.json").read_text())}
    for source, count in source_counts.items():
        state = json.loads((collect.STATE / (source + ".json")).read_text())
        path = collect.CAT / sources[source]["category"] / (source + ".jsonl")
        rows = list(collect.read_jsonl(path))
        exported = {r["source_record_id"]: r for r in rows}
        if state["records"] != count or len(rows) != count or exported != source_rows[source]:
            raise ValueError("Checkpoint/export mismatch: " + source)
    manifests = {archive: json.loads((collect.CAT / "packages" / (archive + ".json")).read_text())
                 if (collect.CAT / "packages" / (archive + ".json")).exists() else None for archive in wanted}
    needs_git_tree = any(m and m.get("storage") == "git_chunks" for m in manifests.values())
    config_path = collect.ROOT / "intake/storage.json"
    config = json.loads(config_path.read_text()) if config_path.exists() else {}
    if not needs_git_tree:
        remote_blobs = {}
    elif config.get("transport") == "github_git_api":
        from archive_store import github_api
        head = github_api(collect.REPO, "git/ref/heads/corpus-data")["object"]["sha"]
        tree_sha = github_api(collect.REPO, "git/commits/" + head)["tree"]["sha"]
        tree = github_api(collect.REPO, "git/trees/" + tree_sha + "?recursive=1")
        if tree.get("truncated"):
            raise ValueError("Data tree verification response is truncated")
        remote_blobs = {entry["path"]: entry["sha"] for entry in tree["tree"] if entry["type"] == "blob"}
    else:
        remote_tree = subprocess.check_output(["git", "ls-tree", "-r", "refs/remotes/origin/corpus-data"], cwd=collect.ROOT, text=True)
        remote_blobs = {line.partition("\t")[2]: line.partition("\t")[0].split()[2] for line in remote_tree.splitlines()}
    verified = 0
    for archive, members in wanted.items():
        manifest = manifests[archive]
        is_git = manifest is not None and manifest.get("storage") == "git_chunks"
        release_path = None
        if is_git:
            for part in manifest["chunks"]:
                if remote_blobs.get(part["path"]) != part["git_blob"]:
                    raise ValueError("Package part missing from data branch: " + part["path"])
        else:
            from release_store import release_asset, check_release_metadata
            if manifest and manifest.get("storage") != "github_release":
                raise ValueError("Unsupported archive storage: " + archive)
            if manifest and manifest.get("repository", collect.REPO) != collect.REPO:
                raise ValueError("Release manifest repository differs")
            tag = manifest["release_tag"] if manifest else collect.TAG
            asset = release_asset(collect.REPO, tag, archive, manifest.get("asset_id") if manifest else None)
            check_release_metadata(asset, archive, manifest.get("bytes") if manifest else None,
                                   manifest.get("sha256") if manifest else None)
            if args.verify_bytes:
                from restore_archive import restore_archive
                release_path = restore_archive(archive, collect.WORK / "recovery")
        if not args.verify_bytes:
            continue
        with tempfile.TemporaryFile() as assembled:
            if is_git:
                full, total = hashlib.sha256(), 0
                for part in manifest["chunks"]:
                    with tempfile.TemporaryFile() as chunk:
                        local = subprocess.run(["git", "cat-file", "blob", part["git_blob"]], cwd=collect.ROOT, stdout=chunk, stderr=subprocess.DEVNULL)
                        if local.returncode:
                            chunk.seek(0)
                            chunk.truncate()
                            subprocess.run(["gh", "api", "repos/" + collect.REPO + "/git/blobs/" + part["git_blob"],
                                            "-H", "Accept: application/vnd.github.raw+json"], stdout=chunk, check=True)
                        chunk.seek(0)
                        digest, size = hashlib.sha256(), 0
                        for block in iter(lambda: chunk.read(1024 * 1024), b""):
                            digest.update(block)
                            full.update(block)
                            size += len(block)
                            assembled.write(block)
                        if digest.hexdigest() != part["sha256"] or size != part["bytes"]:
                            raise ValueError("Part checksum mismatch: " + part["path"])
                        total += size
                if full.hexdigest() != manifest["sha256"] or total != manifest["bytes"]:
                    raise ValueError("Archive checksum mismatch: " + archive)
                assembled.seek(0)
                handle = tarfile.open(fileobj=assembled, mode="r|")
            else:
                handle = tarfile.open(release_path, mode="r|")
            found = set()
            with handle:
                for member in handle:
                    if member.name not in members:
                        continue
                    expected, size = members[member.name]
                    digest = hashlib.sha256()
                    with handle.extractfile(member) as payload:
                        for block in iter(lambda: payload.read(1024 * 1024), b""):
                            digest.update(block)
                    if digest.hexdigest() != expected or member.size != size:
                        raise ValueError("File checksum mismatch: " + member.name)
                    found.add(member.name)
                    verified += 1
            if found != set(members):
                raise ValueError("Archive lacks indexed members: " + archive)
    result = {"verified_at": collect.now(), "sources": len(source_counts), "source_records": records,
              "unique_files": len(assets), "asset_references": refs, "duplicate_references": duplicates,
              "referenced_packages": len(wanted), "file_checksums_verified": verified,
              "source_record_counts": dict(source_counts), "full_byte_verification": args.verify_bytes, "errors": []}
    collect.jwrite(collect.CAT / "verification.json", result)
    print(json.dumps(result))
    db.close()


if __name__ == "__main__":
    main()
