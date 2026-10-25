#!/usr/bin/env python3
"""Draft, not run or behavior-tested: bounded cloud-only collection queue.

Collection was paused by the user on 2026-10-25. Validate queue limits,
checkpoint isolation and resume behavior before using this draft.
"""
import argparse
import fcntl
import hashlib
import json
import shutil
import sqlite3
import subprocess
import tarfile
import time
from pathlib import Path

import collect

BasePackage = collect.Package


def sha_file(path):
    with path.open("rb") as payload:
        return hashlib.file_digest(payload, "sha256").hexdigest()


class CloudQueuePackage(BasePackage):
    def upload(self):
        # Seal and verify locally. This method never contacts an upload service.
        self.seal()
        for path in self.pending:
            files = 0
            with tarfile.open(path, "r|") as archive:
                for member in archive:
                    if not member.isfile():
                        continue
                    with archive.extractfile(member) as payload:
                        actual = hashlib.file_digest(payload, "sha256").hexdigest()
                    if actual != Path(member.name).stem:
                        raise ValueError("Staged member checksum mismatch: " + member.name)
                    files += 1
            collect.jwrite(collect.CAT / "pending-packages" / (path.name + ".json"), {
                "archive": path.name, "storage": "cloud_staging", "uploaded": False,
                "workspace_path": str(path), "bytes": path.stat().st_size,
                "sha256": sha_file(path), "files": files})
        self.pending.clear()


def stage_sources(sources, *, minutes=8, max_staged_mib=2048, build_design_index=True):
    original = {key: getattr(collect, key) for key in ("STATE", "CAT", "Package", "source_items")}
    formal_db = original["STATE"] / "dedup.sqlite"
    queue = collect.WORK / "staging"
    queue.mkdir(parents=True, exist_ok=True)
    with (queue / "collector.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        baseline_file = queue / "baseline.json"
        if baseline_file.exists():
            baseline = json.loads(baseline_file.read_text())
            if sha_file(formal_db) != baseline["database_sha256"]:
                raise RuntimeError("Formal checkpoint changed; reconcile the cloud queue before continuing")
        else:
            (queue / "state").mkdir(exist_ok=True)
            source = sqlite3.connect("file:" + str(formal_db) + "?mode=ro", uri=True)
            target = sqlite3.connect(queue / "state/dedup.sqlite")
            try:
                source.backup(target)
                baseline = {"database_sha256": sha_file(formal_db),
                            "assets": source.execute("SELECT COUNT(*) FROM assets").fetchone()[0],
                            "records": source.execute("SELECT COUNT(*) FROM records").fetchone()[0],
                            "asset_bytes": source.execute("SELECT COALESCE(SUM(bytes),0) FROM assets").fetchone()[0]}
            finally:
                target.close()
                source.close()
            shutil.copytree(original["CAT"], queue / "catalog", dirs_exist_ok=True)
            collect.jwrite(baseline_file, baseline)
        collect.STATE, collect.CAT = queue / "state", queue / "catalog"
        collect.Package = CloudQueuePackage
        collector = None
        try:
            pending_dir = collect.CAT / "pending-packages"
            existing_bytes = sum(json.loads(p.read_text())["bytes"] for p in pending_dir.glob("*.json"))
            allowance = max(0, int(max_staged_mib * 1024 ** 2) - existing_bytes)
            consumed = 0
            deadline = time.monotonic() + minutes * 60

            def bounded_items(source, cursor):
                nonlocal consumed
                iterator = original["source_items"](source, cursor)
                try:
                    for item in iterator:
                        if "assets" in item:
                            cost = sum(len(a["data"]) + 1024 for a in item["assets"]) + 10240
                            if consumed + cost > allowance or time.monotonic() >= deadline:
                                return
                            consumed += cost
                        yield item
                finally:
                    iterator.close()

            collect.source_items = bounded_items
            collector = collect.Collector()
            for source in sources:
                if allowance <= consumed or time.monotonic() >= deadline:
                    break
                collector.collect(source, max(0, deadline - time.monotonic()))
            source_states = {sid: json.loads(data) for sid, data in collector.db.execute("SELECT id,data FROM source_state")}
            status = {
                "updated_at": collect.now(), "scope": "cloud_staging_only", "uploaded": False,
                "formal_baseline": baseline, "additional_unique_files": collector.db.execute("SELECT COUNT(*) FROM assets").fetchone()[0] - baseline["assets"],
                "additional_records": collector.db.execute("SELECT COUNT(*) FROM records").fetchone()[0] - baseline["records"],
                "additional_unique_bytes": collector.db.execute("SELECT COALESCE(SUM(bytes),0) FROM assets").fetchone()[0] - baseline["asset_bytes"],
                "sources": {s["id"]: source_states.get(s["id"]) for s in sources},
                "pending_packages": [json.loads(p.read_text()) for p in sorted(pending_dir.glob("*.json"))],
                "note": "These files exist only in this cloud queue. Formal GitHub counters and cursors have not advanced."}
            if build_design_index and any(s["id"] == "crello" for s in sources):
                import link_crello
                saved_argv = link_crello.sys.argv if hasattr(link_crello, "sys") else None
                # Use the existing linker with this isolated catalog and local tar files.
                import sys
                argv = sys.argv
                try:
                    sys.argv = ["link_crello.py", "--output", str(collect.CAT / "derived")]
                    link_crello.main()
                finally:
                    sys.argv = argv
                status["design_index"] = json.loads((collect.CAT / "derived/crello-summary.json").read_text())
            collect.jwrite(queue / "status.json", status)
        finally:
            if collector:
                collector.db.close()
            for key, value in original.items():
                setattr(collect, key, value)
        if sha_file(formal_db) != baseline["database_sha256"]:
            raise RuntimeError("Formal checkpoint changed during cloud staging")
        print(json.dumps({"scope": status["scope"], "uploaded": False,
                          "new_records": status["additional_records"], "new_unique_files": status["additional_unique_files"],
                          "pending_packages": len(status["pending_packages"]), "new_bytes": status["additional_unique_bytes"]}), flush=True)
        return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", default="crello")
    parser.add_argument("--minutes", type=float, default=8)
    parser.add_argument("--max-staged-mib", type=float, default=2048)
    args = parser.parse_args()
    requested = set(args.sources.split(","))
    sources = [s for s in json.loads((collect.ROOT / "intake/sources.json").read_text())
               if s["id"] in requested and s.get("adapter") and s.get("status") not in ("application_required", "license_review", "reference_only")]
    if {s["id"] for s in sources} != requested:
        parser.error("A requested source is unknown or not eligible for direct collection")
    print("CLOUD STAGING ONLY: no material upload and no formal checkpoint update", flush=True)
    stage_sources(sources, minutes=args.minutes, max_staged_mib=args.max_staged_mib)


if __name__ == "__main__":
    main()
