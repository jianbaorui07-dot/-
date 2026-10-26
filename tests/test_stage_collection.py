import io
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import collect
import stage_collection
import verify_staging


class CloudQueueTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.patches = [patch.object(collect, key, self.root / path) for key, path in
                        (("ROOT", ""), ("STATE", "state"), ("CAT", "catalog"), ("WORK", "work"))]
        self.patches += [patch.object(collect, "RECOVERY_INDEX", None),
                         patch.object(collect, "request", side_effect=AssertionError("Unexpected network access")),
                         patch.object(collect, "command", side_effect=AssertionError("Unexpected upload or Git command"))]
        for active in self.patches:
            active.start()
        for path in (collect.STATE, collect.CAT, collect.WORK):
            path.mkdir(parents=True)
        self.source = {"id": "fixture", "category": "test", "license": "CC0", "source_url": "https://example.com"}
        collector = collect.Collector()
        collector.db.close()
        (collect.CAT / "sentinel.json").write_text('{"formal":true}\n')
        self.formal_sha = stage_collection.sha_file(collect.STATE / "dedup.sqlite")
        self.payloads = []
        for color in ("red", "blue"):
            output = io.BytesIO()
            Image.new("RGB", (16, 16), color).save(output, format="PNG")
            self.payloads.append(output.getvalue())

    def tearDown(self):
        for active in reversed(self.patches):
            active.stop()
        self.directory.cleanup()

    def items(self, source, cursor):
        for index in range(int(cursor or 0), 3):
            yield collect.file_item(index, str(index) + ".png", self.payloads[index % 2], cursor=index + 1)
        yield {"complete": True}

    def run_queue(self, limit):
        return stage_collection.stage_sources([self.source], minutes=1, max_staged_mib=limit,
                                               min_free_mib=0, build_design_index=False)

    def assert_formal_untouched(self):
        self.assertEqual(stage_collection.sha_file(collect.STATE / "dedup.sqlite"), self.formal_sha)
        self.assertEqual([p.name for p in collect.CAT.iterdir()], ["sentinel.json"])
        self.assertFalse((self.root / "previews").exists())

    def test_bounded_resume_keeps_packages_and_formal_data_isolated(self):
        with patch.object(collect, "source_items", self.items):
            first = self.run_queue(0.015)
            self.assertEqual(first["additional_records"], 1)
            self.assertEqual(first["stop_reason"], "queue_limit")
            self.assertEqual(first["sources"]["fixture"]["cursor"], 1)
            self.assertNotEqual(first["sources"]["fixture"]["status"], "complete")
            first_package = first["pending_packages"][0]
            first_path = Path(first_package["workspace_path"])
            self.assertEqual(stage_collection.sha_file(first_path), first_package["sha256"])
            second = self.run_queue(0.1)
        self.assertEqual(second["additional_records"], 3)
        self.assertEqual(second["additional_unique_files"], 2)
        self.assertEqual(second["sources"]["fixture"]["status"], "complete")
        self.assertEqual(len(second["pending_packages"]), 2)
        self.assertEqual(len({p["archive"] for p in second["pending_packages"]}), 2)
        self.assertEqual(stage_collection.sha_file(first_path), first_package["sha256"])
        self.assertLessEqual(second["queued_archive_bytes"], second["max_staged_bytes"])
        self.assertFalse(second["uploaded"])
        self.assertTrue(list((collect.WORK / "staging/previews").rglob("*.jpg")))
        self.assert_formal_untouched()

    def test_zero_budget_and_disk_reserve_stop_before_source_reads(self):
        with patch.object(collect, "source_items") as reads:
            full = self.run_queue(0)
            self.assertEqual(full["stop_reason"], "queue_limit")
            with patch.object(stage_collection.shutil, "disk_usage", return_value=SimpleNamespace(free=0)):
                disk = self.run_queue(1)
            self.assertEqual(disk["stop_reason"], "disk_reserve")
            reads.assert_not_called()
        self.assert_formal_untouched()

    def test_corrupted_queue_stops_before_resuming_or_skipping_records(self):
        with patch.object(collect, "source_items", self.items):
            first = self.run_queue(0.015)
        Path(first["pending_packages"][0]["workspace_path"]).write_bytes(b"truncated queue archive")
        with patch.object(collect, "source_items") as reads:
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                self.run_queue(1)
            reads.assert_not_called()
        self.assert_formal_untouched()

    def test_orphan_archive_counts_toward_capacity(self):
        (collect.WORK / "fixture-staged-interrupted.tar").write_bytes(b"unfinished bytes" * 2048)
        with patch.object(collect, "source_items") as reads:
            status = self.run_queue(0.015)
            reads.assert_not_called()
        self.assertEqual(status["additional_records"], 0)
        self.assert_formal_untouched()

    def test_source_listing_and_download_use_the_same_pinned_revision(self):
        revision = "a" * 40
        with patch.object(collect, "get_json", return_value={"siblings": [{"rfilename": "data/a.parquet"}]}) as metadata:
            self.assertEqual(collect.hf_files("example/data", revision), ["data/a.parquet"])
        self.assertIn("/revision/" + revision + "?", metadata.call_args.args[0])
        self.assertIn("/resolve/" + revision + "/data/a.parquet", collect.hf_url("example/data", "data/a.parquet", revision))

    def test_review_export_checks_references_and_excludes_formal_inventory(self):
        with patch.object(collect, "source_items", self.items):
            self.run_queue(0.1)
        output = self.root / "review"
        report = verify_staging.verify_queue(output_dir=output)
        self.assertEqual(report["additional_records"], 3)
        self.assertEqual(report["additional_unique_files"], 2)
        self.assertEqual(report["member_checksums_verified"], 2)
        self.assertFalse(report["material_uploaded"])
        exported = output / "test/fixture.jsonl"
        previous = exported.read_bytes()
        self.assertTrue(all(row["catalog_state"] == "pending_material_upload" for row in collect.read_jsonl(exported)))
        with sqlite3.connect(collect.WORK / "staging/state/dedup.sqlite") as db:
            (data,) = db.execute("SELECT data FROM records WHERE identity='0'").fetchone()
            row = json.loads(data)
            row["assets"][0]["member"] = "missing/member.png"
            db.execute("UPDATE records SET data=? WHERE identity='0'", (json.dumps(row),))
        with self.assertRaisesRegex(ValueError, "record asset reference mismatch"):
            verify_staging.verify_queue(output_dir=output)
        self.assertEqual(exported.read_bytes(), previous)
        self.assert_formal_untouched()

    def test_preference_tables_do_not_advance_image_cursor_or_count_twice(self):
        self.source.update(id="imagereward", adapter="hf_assets", hf_repo="example/preferences")
        with patch.object(collect, "hf_files", return_value=["images/test.zip", "metadata-test.parquet"]), \
             patch.object(collect, "hf_asset_bytes", return_value=b"preference table") as downloads, \
             patch.object(collect, "source_items", self.items) as images:
            first = stage_collection.stage_sources([self.source], minutes=1, min_free_mib=0,
                                                    build_design_index=False, annotations_only=True)
            self.assertIsNone(first["sources"]["imagereward"]["cursor"])
            self.assertNotEqual(first["sources"]["imagereward"]["status"], "complete")
            self.assertEqual(first["additional_records"], 1)
            second = self.run_queue(0.1)
            self.assertEqual(second["additional_records"], 4)
            self.assertEqual(second["additional_unique_files"], 3)
            self.assertEqual(downloads.call_count, 1)
        self.assert_formal_untouched()


if __name__ == "__main__":
    unittest.main()
