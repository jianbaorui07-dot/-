import json
import sys
import tempfile
import unittest
import io
import tarfile
import hashlib
import threading
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import collect


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.patches = [patch.object(collect, name, root / sub) for name, sub in
                        (("ROOT", ""), ("WORK", "work"), ("STATE", "state"), ("CAT", "catalog"))]
        self.patches.append(patch.object(collect, "RECOVERY_INDEX", None))
        for p in self.patches:
            p.start()
        for directory in (collect.WORK, collect.STATE, collect.CAT):
            directory.mkdir(parents=True, exist_ok=True)
        self.source = {"id": "fixture", "category": "test", "license": "CC0", "source_url": "https://example.com"}
        self.collector = collect.Collector()

    def tearDown(self):
        self.collector.db.close()
        for p in reversed(self.patches):
            p.stop()
        self.temp.cleanup()

    @staticmethod
    def items(source, cursor):
        for i in range(int(cursor or 0), 2):
            yield collect.file_item(str(i), str(i) + ".txt", b"identical bytes", cursor=i + 1)
        yield {"complete": True}

    def state(self):
        return json.loads((collect.STATE / "fixture.json").read_text())

    def test_failed_upload_does_not_advance_or_publish_and_retry_is_lossless(self):
        def fail_upload(package):
            package.seal()
            raise RuntimeError("network interruption")

        with patch.object(collect, "source_items", self.items), patch.object(collect.Package, "upload", fail_upload):
            self.collector.collect(self.source, 30)
        self.assertIsNone(self.state()["cursor"])
        self.assertEqual(self.state()["records"], 0)
        self.assertEqual(self.collector.db.execute("SELECT COUNT(*) FROM assets").fetchone()[0], 0)
        self.assertEqual((collect.CAT / "test/fixture.jsonl").read_text(), "")
        with patch.object(collect, "source_items", self.items), patch.object(collect.Package, "upload", lambda p: p.seal()):
            self.collector.collect(self.source, 30)
        self.assertEqual(self.state()["records"], 2)
        self.assertEqual(self.state()["unique_files"], 1)
        self.assertEqual(self.state()["duplicate_references"], 1)
        self.assertEqual(self.state()["status"], "complete")

    def test_source_failure_keeps_uploaded_partial_batch_and_database_repairs_exports(self):
        def interrupted(source, cursor):
            yield collect.file_item("0", "0.txt", b"identical bytes", cursor=1)
            raise RuntimeError("upstream disconnected")

        with patch.object(collect, "source_items", interrupted), patch.object(collect.Package, "upload", lambda p: p.seal()):
            self.collector.collect(self.source, 30)
        self.assertEqual(self.state()["cursor"], 1)
        self.assertEqual(self.state()["records"], 1)
        (collect.STATE / "fixture.json").unlink()
        (collect.CAT / "test/fixture.jsonl").write_text("stale export\n")
        with patch.object(collect, "source_items", self.items), patch.object(collect.Package, "upload", lambda p: p.seal()):
            self.collector.collect(self.source, 30)
        rows = [json.loads(line) for line in (collect.CAT / "test/fixture.jsonl").read_text().splitlines()]
        self.assertEqual([r["source_record_id"] for r in rows], ["0", "1"])
        self.assertEqual(self.state()["records"], 2)
        self.assertNotIn("last_error", self.state())

    def test_recovery_cache_is_available_while_main_transaction_holds_database_lock(self):
        data = b"recovered payload"
        sha = hashlib.sha256(data).hexdigest()
        path = collect.WORK / "recovery.tar"
        member = "files/" + sha[:2] + "/" + sha + ".txt"
        with tarfile.open(path, "w") as archive:
            entry = tarfile.TarInfo(member)
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))
        self.collector.db.execute("INSERT INTO recovered_assets(sha,archive,member,bytes,local_path) VALUES(?,?,?,?,?)",
                                  (sha, path.name, member, len(data), str(path)))
        self.collector.db.commit()
        self.assertEqual(collect.recovered_bytes(sha=sha), data)
        self.collector.db.execute("PRAGMA cache_size=1")
        self.collector.db.execute("INSERT INTO source_state VALUES(?,?)", ("large", "x" * 100000))
        self.assertEqual(collect.recovered_bytes(sha=sha), data)
        self.collector.db.rollback()

    def test_parallel_fetch_preserves_cursor_order_and_reuses_prefetched_bytes(self):
        source = {"id": "parallel", "hf_repo": "fixture/images", "include": r"\.png$", "download_workers": 3}
        paths = ["images/0.png", "images/1.png", "images/2.png"]
        payloads = {path: (path + " payload").encode() for path in paths}
        metadata = {path: {"lfs": {"sha256": hashlib.sha256(data).hexdigest()}} for path, data in payloads.items()}
        calls = []
        later_started = threading.Event()

        def fetch(url):
            path = next(path for path in paths if url.endswith(path))
            calls.append(path)
            if path == paths[0]:
                self.assertTrue(later_started.wait(2))
            else:
                later_started.set()
            return payloads[path]

        with patch.dict(collect.HF_FILE_INFO, {source["hf_repo"]: metadata}), patch.object(collect, "hf_files", return_value=paths), patch.object(collect, "get_bytes", side_effect=fetch):
            first_run = collect.hf_asset_items(source, None)
            first = next(first_run)
            first_run.close()
            self.assertEqual(first["id"], paths[0])
            resumed = [item for item in collect.hf_asset_items(source, first["cursor"]) if "id" in item]
        self.assertEqual([item["id"] for item in resumed], paths[1:])
        self.assertEqual([item["assets"][0]["data"] for item in resumed], [payloads[p] for p in paths[1:]])
        self.assertEqual(sorted(calls), paths)

    def test_partitioned_catalog_round_trip_preserves_every_source_record(self):
        import catalog_io
        with patch.object(catalog_io, "PART_BYTES", 200), patch.object(collect, "source_items", self.items), patch.object(collect.Package, "upload", lambda p: p.seal()):
            self.collector.collect(self.source, 30)
        base = collect.CAT / "test/fixture.jsonl"
        self.assertFalse(base.exists())
        self.assertEqual([r["source_record_id"] for r in collect.read_jsonl(base)], ["0", "1"])
        index = json.loads(base.with_suffix(".index.json").read_text())
        self.assertEqual(index["records"], 2)
        self.assertEqual(len(index["parts"]), 2)

    def test_publish_preserves_homepage_and_updates_collection_status(self):
        import catalog_io

        homepage = collect.ROOT / "README.md"
        homepage.write_text("# Repository navigation\n", encoding="utf-8")
        intake = collect.ROOT / "intake"
        intake.mkdir()
        (intake / "sources.json").write_text(json.dumps([{**self.source, "name": "Fixture"}]))

        with (
            patch.object(catalog_io, "PART_BYTES", 200),
            patch.object(collect, "source_items", self.items),
            patch.object(collect.Package, "upload", lambda package: package.seal()),
            patch.object(collect, "command") as git,
        ):
            git.return_value.returncode = 0
            self.collector.collect(self.source, 30)
            collect.publish()

        self.assertEqual(homepage.read_text(encoding="utf-8"), "# Repository navigation\n")
        report = (collect.CAT / "collection-status.md").read_text(encoding="utf-8")
        self.assertIn("| 去重后的文件 | 1 |", report)
        self.assertIn("| test | [Fixture](test/fixture.index.json) | complete | 0 | 0 | 2 |", report)
        git.assert_any_call(["git", "add", "catalog", "state"])

    def test_release_retry_reuses_completed_upload_and_retains_pending_bytes(self):
        import release_store
        from types import SimpleNamespace
        paths = [collect.WORK / "first.tar", collect.WORK / "second.tar"]
        for index, path in enumerate(paths):
            path.write_bytes(("source payload " + str(index)).encode())
        package = collect.Package(self.source)
        package.pending = paths.copy()
        uploaded, attempts = {}, []
        fail_second = True
        def metadata(repository, tag, name, asset_id=None, *, missing_ok=False):
            if name in uploaded:
                return uploaded[name]
            if missing_ok:
                return None
            raise ValueError("asset not present")
        def command(arguments, **kwargs):
            nonlocal fail_second
            if arguments[:3] == ["gh", "release", "upload"]:
                path = Path(arguments[4])
                attempts.append(path.name)
                if path == paths[1] and fail_second:
                    fail_second = False
                    raise RuntimeError("connection interrupted")
                uploaded[path.name] = {"id": len(uploaded) + 1, "name": path.name, "state": "uploaded",
                                       "size": path.stat().st_size, "digest": "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()}
            return SimpleNamespace(returncode=0)
        with patch.object(collect, "command", side_effect=command), patch.object(release_store, "release_asset", side_effect=metadata):
            with self.assertRaises(RuntimeError):
                package.upload()
            self.assertTrue(all(path.exists() for path in paths))
            package.upload()
        self.assertEqual(attempts.count("first.tar"), 1)
        self.assertEqual(attempts.count("second.tar"), 2)
        self.assertFalse(any(path.exists() for path in paths))
        self.assertEqual(package.pending, [])

    def test_pending_release_review_stops_before_collecting_or_uploading(self):
        import sys
        (collect.ROOT / "intake").mkdir()
        (collect.ROOT / "intake/storage.json").write_text(json.dumps({"mode": "releases", "release_upload_enabled": False}))
        with patch.object(sys, "argv", ["collect.py"]), patch.object(collect, "source_items") as reads, patch.object(collect.Package, "upload") as uploads:
            with self.assertRaisesRegex(RuntimeError, "no collection was started"):
                collect.main()
        reads.assert_not_called()
        uploads.assert_not_called()


if __name__ == "__main__":
    unittest.main()
