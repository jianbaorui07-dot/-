import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import archive_store


class ArchiveTransportTest(unittest.TestCase):
    def test_chunk_transport_preserves_bytes_and_does_not_change_worktree(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root, remote = base / "checkout", base / "origin.git"
            subprocess.run(["git", "init", "--quiet", "--bare", str(remote)], check=True)
            subprocess.run(["git", "init", "--quiet", str(root)], check=True)
            subprocess.run(["git", "remote", "add", "origin", str(remote)], cwd=root, check=True)
            (root / "user-file.txt").write_text("untouched user work\n")
            before = subprocess.check_output(["git", "status", "--porcelain"], cwd=root)
            work, catalog = root / ".work", root / "catalog"
            work.mkdir()
            archive = work / "actual-fixture.tar"
            data = bytes(range(256)) * 3 + b"tail"
            archive.write_bytes(data)
            with patch.object(archive_store, "CHUNK_BYTES", 100):
                manifest = archive_store.publish_git_package(archive, root, work, catalog)
            restored = b"".join(subprocess.check_output(["git", "--git-dir", str(remote), "cat-file", "blob", part["git_blob"]])
                                for part in manifest["chunks"])
            self.assertEqual(restored, data)
            self.assertEqual(hashlib.sha256(restored).hexdigest(), manifest["sha256"])
            self.assertEqual((root / "user-file.txt").read_text(), "untouched user work\n")
            self.assertEqual(subprocess.check_output(["git", "diff", "--cached"], cwd=root), b"")
            stored = json.loads((catalog / "packages/actual-fixture.tar.json").read_text())
            self.assertEqual(stored, manifest)
            self.assertIn(b"refs/heads/corpus-data", subprocess.check_output(["git", "ls-remote", "origin"], cwd=root))


if __name__ == "__main__":
    unittest.main()
