#!/usr/bin/env python3
"""Collect into an isolated, bounded cloud queue without uploading materials."""
import argparse
import fcntl
import hashlib
import json
import math
import re
import shutil
import signal
import sqlite3
import tarfile
import time
import uuid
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


def stage_sources(sources, *, minutes=8, source_minutes=2, max_staged_mib=2048,
                  min_free_mib=6144, build_design_index=True, annotations_only=False):
    for value in (minutes, source_minutes, max_staged_mib, min_free_mib):
        if not math.isfinite(value) or value < 0:
            raise ValueError("Queue limits must be finite nonnegative numbers")
    original = {key: getattr(collect, key) for key in
                ("STATE", "CAT", "Package", "source_items", "RUN", "RECOVERY_INDEX", "request")}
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
        pending_dir = queue / "catalog/pending-packages"
        manifests = [json.loads(p.read_text()) for p in pending_dir.glob("*.json")]
        for manifest in manifests:
            path = collect.WORK / manifest["archive"]
            if path.name != manifest["archive"] or not path.exists():
                raise RuntimeError("A queued archive is missing; do not skip its source records")
            if path.stat().st_size != manifest["bytes"] or sha_file(path) != manifest["sha256"]:
                raise ValueError("Queued archive checksum mismatch: " + path.name)
        archive_paths = {collect.WORK / m["archive"] for m in manifests}
        # Interrupted, uncommitted archives still occupy the queue budget.
        archive_paths.update(collect.WORK.glob("*-staged-*.tar"))
        existing_bytes = sum(p.stat().st_size for p in archive_paths)
        collect.STATE, collect.CAT = queue / "state", queue / "catalog"
        collect.Package = CloudQueuePackage
        collect.RUN = "staged-" + time.strftime("%Y%m%d%H%M%S", time.gmtime()) + "-" + uuid.uuid4().hex[:8]
        collect.RECOVERY_INDEX = None
        collector = None
        stopped = False
        stop_reason = None
        old_handlers = {}

        def request_stop(signum, frame):
            nonlocal stopped, stop_reason
            stopped, stop_reason = True, "stop_requested"

        for signum in (signal.SIGINT, signal.SIGTERM):
            old_handlers[signum] = signal.signal(signum, request_stop)
        try:
            allowance = max(0, int(max_staged_mib * 1024 ** 2) - existing_bytes)
            reserve = int(min_free_mib * 1024 ** 2)
            consumed = 0
            deadline = time.monotonic() + minutes * 60

            def can_continue():
                nonlocal stop_reason
                if stopped:
                    return False
                if allowance - consumed < 10240:
                    stop_reason = "queue_limit"
                    return False
                if time.monotonic() >= deadline:
                    stop_reason = "time_limit"
                    return False
                if shutil.disk_usage(collect.WORK).free < reserve + 10240:
                    stop_reason = "disk_reserve"
                    return False
                return True

            def guarded_request(url, **kwargs):
                if shutil.disk_usage(collect.WORK).free < reserve + 10240:
                    raise RuntimeError("Cloud disk reserve reached")
                response = original["request"](url, **kwargs)
                if kwargs.get("stream"):
                    if int(response.headers.get("Content-Length") or 0) > shutil.disk_usage(collect.WORK).free - reserve:
                        response.close()
                        raise RuntimeError("Source download would consume the cloud disk reserve")
                    blocks = response.iter_content

                    def guarded_blocks(*args, **options):
                        for block in blocks(*args, **options):
                            if len(block) > shutil.disk_usage(collect.WORK).free - reserve:
                                raise RuntimeError("Cloud disk reserve reached during download")
                            yield block
                    response.iter_content = guarded_blocks
                return response

            def prioritized_items(source, cursor):
                # Preference tables are small and useful before all image ZIPs finish.
                # They keep the primary image cursor unchanged and use the same IDs
                # as normal collection, so later traversal cannot count them twice.
                if source["id"] == "imagereward" and source.get("adapter") == "hf_assets":
                    for path in collect.hf_files(source["hf_repo"], source.get("revision")):
                        if not re.match(r"^metadata-.*\.parquet$", path):
                            continue
                        if collector.db.execute("SELECT 1 FROM records WHERE source=? AND identity=?", (source["id"], path)).fetchone():
                            continue
                        yield collect.file_item(path, path, collect.hf_asset_bytes(source, path),
                                                {"url": collect.hf_url(source["hf_repo"], path, source.get("revision"))}, cursor)
                    if annotations_only:
                        return
                yield from original["source_items"](source, cursor)

            def bounded_items(source, cursor):
                nonlocal consumed, stop_reason
                iterator = prioritized_items(source, cursor)
                try:
                    while can_continue():
                        try:
                            item = next(iterator)
                        except StopIteration:
                            return
                        if "assets" in item:
                            cost = sum(len(a["data"]) + 1024 for a in item["assets"]) + 10240
                            if consumed + cost > allowance:
                                stop_reason = "queue_limit"
                                return
                            if time.monotonic() >= deadline or stopped:
                                stop_reason = "stop_requested" if stopped else "time_limit"
                                return
                            if cost > shutil.disk_usage(collect.WORK).free - reserve:
                                stop_reason = "disk_reserve"
                                return
                            consumed += cost
                            if source.get("revision"):
                                item["metadata"] = {**item.get("metadata", {}), "source_revision": source["revision"]}
                        yield item
                finally:
                    iterator.close()

            collect.source_items = bounded_items
            collect.request = guarded_request
            collector = collect.Collector(preview_root=queue / "previews")
            for source in sources:
                if not can_continue():
                    break
                collector.collect(source, min(source_minutes * 60, max(0, deadline - time.monotonic())))
                if stop_reason in ("queue_limit", "disk_reserve", "stop_requested"):
                    break
            source_states = {sid: json.loads(data) for sid, data in collector.db.execute("SELECT id,data FROM source_state")}
            status = {
                "updated_at": collect.now(), "scope": "cloud_staging_only", "uploaded": False,
                "stop_reason": stop_reason or "source_pass_finished", "max_staged_bytes": int(max_staged_mib * 1024 ** 2),
                "min_free_bytes": reserve, "disk_free_bytes": shutil.disk_usage(collect.WORK).free,
                "formal_baseline": baseline, "additional_unique_files": collector.db.execute("SELECT COUNT(*) FROM assets").fetchone()[0] - baseline["assets"],
                "additional_records": collector.db.execute("SELECT COUNT(*) FROM records").fetchone()[0] - baseline["records"],
                "additional_unique_bytes": collector.db.execute("SELECT COALESCE(SUM(bytes),0) FROM assets").fetchone()[0] - baseline["asset_bytes"],
                "sources": {s["id"]: source_states.get(s["id"]) for s in sources},
                "pending_packages": [json.loads(p.read_text()) for p in sorted(pending_dir.glob("*.json"))],
                "note": "These files exist only in this cloud queue. Formal GitHub counters and cursors have not advanced."}
            if build_design_index and any(s["id"] == "crello" for s in sources):
                import link_crello
                # Use the existing linker with this isolated catalog and local tar files.
                import sys
                argv = sys.argv
                try:
                    sys.argv = ["link_crello.py", "--output", str(collect.CAT / "derived")]
                    link_crello.main()
                except Exception as error:
                    status["design_index_error"] = type(error).__name__ + ": " + str(error)[:500]
                finally:
                    sys.argv = argv
                if "design_index_error" not in status:
                    status["design_index"] = json.loads((collect.CAT / "derived/crello-summary.json").read_text())
            status["queued_archive_bytes"] = sum(p.stat().st_size for p in collect.WORK.glob("*-staged-*.tar"))
            if status["queued_archive_bytes"] > max(existing_bytes, status["max_staged_bytes"]):
                raise RuntimeError("Cloud queue exceeded its archive budget")
            status["formal_checkpoint_unchanged"] = sha_file(formal_db) == baseline["database_sha256"]
            if not status["formal_checkpoint_unchanged"]:
                raise RuntimeError("Formal checkpoint changed during cloud staging")
            collect.jwrite(queue / "status.json", status)
        finally:
            if collector:
                collector.db.close()
            for key, value in original.items():
                setattr(collect, key, value)
            for signum, handler in old_handlers.items():
                signal.signal(signum, handler)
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
    parser.add_argument("--source-minutes", type=float, default=2)
    parser.add_argument("--max-staged-mib", type=float, default=2048)
    parser.add_argument("--min-free-mib", type=float, default=6144)
    parser.add_argument("--skip-design-index", action="store_true")
    parser.add_argument("--annotations-only", action="store_true", help="Read ImageReward preference tables without reading more image ZIPs")
    args = parser.parse_args()
    requested = list(dict.fromkeys(args.sources.split(",")))
    available = {s["id"]: s for s in json.loads((collect.ROOT / "intake/sources.json").read_text())
                 if s.get("adapter") and s.get("status") not in ("application_required", "license_review", "reference_only")}
    if any(sid not in available for sid in requested):
        parser.error("A requested source is unknown or not eligible for direct collection")
    sources = [available[sid] for sid in requested]
    print("CLOUD STAGING ONLY: no material upload and no formal checkpoint update", flush=True)
    stage_sources(sources, minutes=args.minutes, source_minutes=args.source_minutes,
                  max_staged_mib=args.max_staged_mib, min_free_mib=args.min_free_mib,
                  build_design_index=not args.skip_design_index, annotations_only=args.annotations_only)


if __name__ == "__main__":
    main()
