import contextlib
import hashlib
import io
import json
import sqlite3
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import collect
import release_store
import restore_archive
import verify_collection


class ReleaseRestoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.patches = [patch.object(collect, name, root / sub) for name, sub in
                        (("ROOT", ""), ("WORK", "work"), ("STATE", "state"), ("CAT", "catalog"))]
        for item in self.patches:
            item.start()
        for directory in (collect.WORK, collect.STATE, collect.CAT / "packages", root / "intake"):
            directory.mkdir(parents=True, exist_ok=True)
        self.source = {"id": "fixture", "category": "test"}
        (root / "intake/sources.json").write_text(json.dumps([self.source]))
        self.payload = b"actual indexed source bytes"
        self.payload_sha = hashlib.sha256(self.payload).hexdigest()
        self.member = "files/" + self.payload_sha[:2] + "/" + self.payload_sha + ".txt"
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w") as archive:
            member = tarfile.TarInfo(self.member)
            member.size = len(self.payload)
            archive.addfile(member, io.BytesIO(self.payload))
        self.tar_bytes = buffer.getvalue()
        self.archive_sha = hashlib.sha256(self.tar_bytes).hexdigest()
        self.name = "fixture-real-data.tar"
        self.asset = {"id": 41, "name": self.name, "state": "uploaded", "size": len(self.tar_bytes),
                      "digest": "sha256:" + self.archive_sha}
        self.manifest = {"archive": self.name, "repository": collect.REPO, "storage": "github_release",
                         "release_tag": collect.TAG, "asset_id": 41, "bytes": len(self.tar_bytes), "sha256": self.archive_sha}
        (collect.CAT / "packages" / (self.name + ".json")).write_text(json.dumps(self.manifest))

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def metadata(self, repository, path, *args, **kwargs):
        self.assertEqual(repository, collect.REPO)
        self.assertEqual(path, "releases/assets/41")
        return self.asset

    def binary(self, command, *, stdout, stderr):
        self.assertIn("repos/" + collect.REPO + "/releases/assets/41", command)
        stdout.write(self.tar_bytes)
        return SimpleNamespace(returncode=0, stderr=b"")

    def test_release_only_catalog_can_be_fully_verified_without_a_git_data_branch(self):
        collector = collect.Collector()
        record = {"source": "fixture", "source_record_id": "first", "assets": [{
            "source_path": "first.txt", "sha256": self.payload_sha, "archive": self.name,
            "member": self.member, "bytes": len(self.payload), "role": "annotation", "dedup": "new"}]}
        collector.db.execute("INSERT INTO assets VALUES(?,?,?,?,?,?,?)", (self.payload_sha, None, self.name,
                             self.member, len(self.payload), "annotation", "{}"))
        collector.db.execute("INSERT INTO records(source,identity,data) VALUES(?,?,?)", ("fixture", "first", json.dumps(record)))
        collector.db.commit()
        collector.export(self.source, {"id": "fixture", "records": 1, "status": "complete", "cursor": 1})
        collector.db.close()
        with patch.object(release_store, "github_api", side_effect=self.metadata), patch.object(release_store.subprocess, "run", side_effect=self.binary) as downloads, patch.object(sys, "argv", ["verify_collection.py", "--verify-bytes"]), contextlib.redirect_stdout(io.StringIO()):
            verify_collection.main()
        report = json.loads((collect.CAT / "verification.json").read_text())
        self.assertEqual(report["file_checksums_verified"], 1)
        self.assertEqual(report["errors"], [])
        self.assertEqual(downloads.call_count, 1)
        self.assertEqual((collect.WORK / "recovery" / self.name).read_bytes(), self.tar_bytes)

    def test_corrupt_download_does_not_replace_existing_local_archive(self):
        destination = collect.WORK / "restored"
        destination.mkdir()
        existing = destination / self.name
        existing.write_bytes(b"keep the existing file")
        corrupted = bytearray(self.tar_bytes)
        corrupted[1024] ^= 1
        def bad_download(command, *, stdout, stderr):
            stdout.write(corrupted)
            return SimpleNamespace(returncode=0, stderr=b"")
        with patch.object(release_store, "github_api", side_effect=self.metadata), patch.object(release_store.subprocess, "run", side_effect=bad_download):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                restore_archive.restore_archive(self.name, destination)
        self.assertEqual(existing.read_bytes(), b"keep the existing file")

    def test_verified_cached_archive_is_not_downloaded_again(self):
        destination = collect.WORK / "restored"
        with patch.object(release_store, "github_api", side_effect=self.metadata), patch.object(release_store.subprocess, "run", side_effect=self.binary) as downloads:
            first = restore_archive.restore_archive(self.name, destination)
            second = restore_archive.restore_archive(self.name, destination)
        self.assertEqual(first, second)
        self.assertEqual(downloads.call_count, 1)


if __name__ == "__main__":
    unittest.main()
