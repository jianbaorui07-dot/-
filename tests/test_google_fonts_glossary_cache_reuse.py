import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import collect_google_fonts_glossary_sources as collector


class GlossaryCacheReuseTests(unittest.TestCase):
    def test_existing_reused_module_receipt_without_repo_resolves_checked_original_locator(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);cache_root=root/'.collection-work/source-checks';original=cache_root/'verified-original';original.mkdir(parents=True);cache=cache_root/'google-fonts-knowledge-006';cache.mkdir()
            raw=b'Original module text\n';blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();(original/blob).write_bytes(raw)
            row={'bytes':len(raw),'git_blob_sha':blob,'sha256':hashlib.sha256(raw).hexdigest(),'cache':str(original.relative_to(root)),'already_verified_source_reused':True}
            (cache/'source-files.json').write_text(json.dumps({'cc-by-sa/knowledge/modules/original/module.textproto':row}))
            with patch.object(collector,'ROOT',root):self.assertEqual(collector.existing_text(blob,len(raw)),raw)

    def test_corrupt_original_locator_and_locator_outside_source_cache_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);cache=root/'.collection-work/source-checks/google-fonts-knowledge-006';cache.mkdir(parents=True);raw=b'Original source\n';blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
            row={'bytes':len(raw),'git_blob_sha':blob,'sha256':hashlib.sha256(raw).hexdigest(),'cache':'outside/'+blob}
            receipt=cache/'source-files.json';receipt.write_text(json.dumps({'cc-by-sa/knowledge/README.md':row}))
            with patch.object(collector,'ROOT',root):
                with self.assertRaises(ValueError):collector.existing_text(blob,len(raw))
                (cache/blob).write_bytes(b'changed')
                with self.assertRaises(ValueError):collector.existing_text(blob,len(raw))


if __name__=='__main__':unittest.main()
