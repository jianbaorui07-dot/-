import json
import sys
import tempfile
import unittest
import io
import tarfile
import hashlib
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


if __name__ == "__main__":
    unittest.main()
