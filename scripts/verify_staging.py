#!/usr/bin/env python3
"""Verify queued bytes and publish metadata separately from the verified corpus."""
import collections
import fcntl
import hashlib
import json
import sqlite3
import tarfile
from pathlib import Path

import collect
from stage_collection import sha_file


def verify_queue(*, output_dir=None):
    queue = collect.WORK / "staging"
    output_dir = output_dir or collect.CAT / "pending"
    with (queue / "collector.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        baseline = json.loads((queue / "baseline.json").read_text())
        status = json.loads((queue / "status.json").read_text())
        if sha_file(collect.STATE / "dedup.sqlite") != baseline["database_sha256"]:
            raise ValueError("Formal checkpoint has changed")
        packages = []
        members = {}
        for manifest_path in sorted((queue / "catalog/pending-packages").glob("*.json")):
            manifest = json.loads(manifest_path.read_text())
            name = manifest["archive"]
            if Path(name).name != name:
                raise ValueError("Invalid queued archive path")
            path = collect.WORK / name
            if path.stat().st_size != manifest["bytes"] or sha_file(path) != manifest["sha256"]:
                raise ValueError("Queued archive checksum mismatch: " + name)
            count = 0
            with tarfile.open(path, "r|") as archive:
                for member in archive:
                    if not member.isfile():
                        continue
                    with archive.extractfile(member) as payload:
                        digest = hashlib.file_digest(payload, "sha256").hexdigest()
                    if digest != Path(member.name).stem or (name, member.name) in members:
                        raise ValueError("Invalid or duplicate queued member: " + member.name)
                    members[(name, member.name)] = (digest, member.size)
                    count += 1
            if count != manifest["files"]:
                raise ValueError("Queued member count mismatch")
            packages.append(manifest)

        db = sqlite3.connect("file:" + str((queue / "state/dedup.sqlite").resolve()) + "?mode=ro", uri=True)
        try:
            db.execute("ATTACH DATABASE ? AS formal", ("file:" + str((collect.STATE / "dedup.sqlite").resolve()) + "?mode=ro",))
            if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise ValueError("Invalid queued SQLite checkpoint")
            new_assets = db.execute("SELECT a.sha,a.archive,a.member,a.bytes FROM assets a LEFT JOIN formal.assets f ON f.sha=a.sha WHERE f.sha IS NULL").fetchall()
            for sha, archive, member, size in new_assets:
                if members.get((archive, member)) != (sha, size):
                    raise ValueError("Queued asset reference mismatch: " + sha)
            image_properties = [(sha, json.loads(properties)) for sha, properties in db.execute(
                "SELECT a.sha,a.properties FROM assets a LEFT JOIN formal.assets f ON f.sha=a.sha WHERE f.sha IS NULL AND a.role='image'")]
            invalid_images = [sha for sha, properties in image_properties
                              if not (properties.get("width", 0) > 0 and properties.get("height", 0) > 0 and properties.get("pixel_sha"))]
            if invalid_images:
                raise ValueError("Queued images failed decode checks: " + str(len(invalid_images)))
            new_rows = db.execute("SELECT r.source,r.identity,r.data FROM records r LEFT JOIN formal.records f ON f.source=r.source AND f.identity=r.identity WHERE f.identity IS NULL ORDER BY r.rowid").fetchall()
            canonical = {sha: (archive, member, size) for sha, archive, member, size in db.execute("SELECT sha,archive,member,bytes FROM assets")}
            new_shas = {a[0] for a in new_assets}
            grouped = collections.defaultdict(list)
            new_ids = collections.defaultdict(set)
            for source, identity, data in new_rows:
                record = json.loads(data)
                if (record["source"], record["source_record_id"]) != (source, identity):
                    raise ValueError("Queued record identity mismatch")
                for asset in record["assets"]:
                    actual = (asset["archive"], asset["member"], asset["bytes"])
                    if canonical.get(asset["sha256"]) != actual:
                        raise ValueError("Queued record asset reference mismatch")
                    asset["material_storage"] = "cloud_staging" if asset["sha256"] in new_shas else "verified_github_corpus"
                record["catalog_state"] = "pending_material_upload"
                grouped[(source, record["category"])].append(record)
                new_ids[source].add(identity)
            if len(new_assets) != status["additional_unique_files"] or len(new_rows) != status["additional_records"]:
                raise ValueError("Queue status counts differ from the database")
            if sum(a[3] for a in new_assets) != status["additional_unique_bytes"]:
                raise ValueError("Queue byte count differs from the database")
            source_ids = {row[0] for row in new_rows}
            source_states = {source: json.loads(data) for source, data in db.execute("SELECT id,data FROM source_state")
                             if source in source_ids}
        finally:
            db.close()

        # Only export after every byte and cross-reference above has passed.
        source_totals = {}
        for (source, category), records in grouped.items():
            collect.write_jsonl(output_dir / category / (source + ".jsonl"),
                                (json.dumps(r, ensure_ascii=False) for r in records))
            source_totals[source] = len(records)
        derived_count = 0
        if new_ids["crello"]:
            if status.get("design_index_error"):
                raise ValueError(status["design_index_error"])
            derived = [r for r in collect.read_jsonl(queue / "catalog/derived/crello-designs.jsonl")
                       if r["design_id"] in new_ids["crello"]]
            if len(derived) != len(new_ids["crello"]):
                raise ValueError("Not all pending Crello designs have linked layout records")
            collect.write_jsonl(output_dir / "derived/crello-designs.jsonl",
                                (json.dumps({**r, "catalog_state": "pending_material_upload"}, ensure_ascii=False) for r in derived))
            derived_count = len(derived)
        for manifest in packages:
            collect.jwrite(output_dir / "packages" / (manifest["archive"] + ".json"), manifest)
        report = {
            "verified_at": collect.now(), "scope": "cloud_staging_only", "material_uploaded": False,
            "formal_checkpoint_unchanged": sha_file(collect.STATE / "dedup.sqlite") == baseline["database_sha256"],
            "formal_baseline": baseline, "additional_unique_files": len(new_assets),
            "additional_records": len(new_rows), "additional_unique_bytes": sum(a[3] for a in new_assets),
            "pending_packages": len(packages), "queued_package_bytes": sum(p["bytes"] for p in packages),
            "member_checksums_verified": len(members), "source_records": source_totals,
            "image_decode_properties_checked": len(image_properties), "image_decode_failures": len(invalid_images),
            "cloud_source_checkpoints": source_states,
            "linked_pending_crello_designs": derived_count, "errors": [],
            "note": "Only pending metadata is published to GitHub. These raw packages remain in this cloud environment; formal corpus counters and cursors are unchanged.",
            "human_visual_review": "not_performed", "model_training": "not_performed"}
        if not report["formal_checkpoint_unchanged"]:
            raise ValueError("Formal checkpoint changed during verification")
        collect.jwrite(output_dir / "summary.json", report)
        return report


if __name__ == "__main__":
    print(json.dumps(verify_queue(), ensure_ascii=False, indent=2))
