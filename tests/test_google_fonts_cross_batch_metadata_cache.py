import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import collect_source_font_metadata_cached as collector


def receipt(raw,path,revision=collector.PIN):
    return {'repo':'google/fonts','revision':revision,'path':path,'bytes':len(raw),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),'sha256':hashlib.sha256(raw).hexdigest()}


class CrossBatchFontMetadataCacheTests(unittest.TestCase):
    def test_distinct_source_paths_reuse_verified_content_without_a_blob_download(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);cache_root=root/'.collection-work/source-checks';old=cache_root/'font-metadata-001';old.mkdir(parents=True)
            contents=[b'name: "Shared"\n',b'Copyright Shared\n\nSIL Open Font License 1.1\n'];old_rows=[receipt(raw,'ofl/old/'+name) for raw,name in zip(contents,['METADATA.pb','OFL.txt'])]
            for raw,row in zip(contents,old_rows):(old/row['git_blob_sha']).write_bytes(raw)
            (old/'sources.json').write_text(json.dumps(old_rows))
            listing=[{'name':name,'type':'file','path':'ofl/new/'+name,'sha':row['git_blob_sha'],'size':row['bytes']} for row,name in zip(old_rows,['METADATA.pb','OFL.txt'])]
            def respond(command):
                self.assertIn('/contents/ofl/new?',command[-1]);self.assertNotIn('/git/blobs/',command[-1]);return json.dumps(listing).encode()
            target=cache_root/'font-metadata-002'
            with patch.object(collector,'ROOT',root),patch.object(collector.subprocess,'check_output',side_effect=respond) as network:
                collector.collect(target,['ofl/new'])
                self.assertEqual(network.call_count,1)
                network.reset_mock();collector.collect(target,['ofl/new']);self.assertEqual(network.call_count,0)
            current=json.loads((target/'sources.json').read_bytes());self.assertEqual([row['path'] for row in current],['ofl/new/METADATA.pb','ofl/new/OFL.txt'])
            self.assertEqual([row['sha256'] for row in current],[row['sha256'] for row in old_rows])
            proofs=json.loads((target/'cross-batch-cache-reuse.json').read_bytes());self.assertEqual(len(proofs),2);self.assertTrue(all(row['source_path_identity_equated'] is False for row in proofs))

    def test_corrupt_existing_checked_blob_is_rejected_without_fetch_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            cache_root=Path(directory);old=cache_root/'font-metadata-001';old.mkdir();row=receipt(b'Copyright exact\n','ofl/old/OFL.txt');(old/'sources.json').write_text(json.dumps([row]));(old/row['git_blob_sha']).write_bytes(b'changed')
            with self.assertRaises(ValueError):collector.existing_verified_blob(cache_root,row['git_blob_sha'],row['bytes'])

    def test_same_content_from_another_revision_preserves_that_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            cache_root=Path(directory);old=cache_root/'font-metadata-001';old.mkdir();raw=b'Exact same notice\n';row=receipt(raw,'ofl/old/OFL.txt','a'*40);(old/'sources.json').write_text(json.dumps([row]));(old/row['git_blob_sha']).write_bytes(raw)
            result=collector.existing_verified_blob(cache_root,row['git_blob_sha'],row['bytes']);self.assertEqual(result[0],raw);self.assertEqual(result[1]['cached_source_reference']['revision'],'a'*40)
            with self.assertRaises(ValueError):collector.existing_verified_blob(cache_root,'../escape',row['bytes'])


if __name__=='__main__':unittest.main()
