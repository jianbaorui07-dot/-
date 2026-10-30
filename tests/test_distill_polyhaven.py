import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_polyhaven import build_records


class PolyHavenTest(unittest.TestCase):
    def setUp(self):
        self.metadata = {'type': 2, 'authors': {'Artist': 'All'}, 'dimensions': [1.25, None, 0],
                         'attributes': None, 'name': '椅子'}
        data = json.dumps(self.metadata, ensure_ascii=False).encode()
        digest = hashlib.sha256(data).hexdigest()
        self.record = {'source': 'polyhaven', 'source_record_id': 'chair',
                       'source_url': 'https://polyhaven.com/', 'license': 'CC0 assets; API terms',
                       'metadata': self.metadata, 'assets': [
                           {'source_path': 'chair/metadata.json', 'sha256': digest,
                            'source_sha256': digest, 'bytes': len(data), 'source_bytes': len(data),
                            'archive': 'test.tar', 'member': 'files/' + digest + '.json'}]}
        self.packages = {'test.tar': {'archive': 'test.tar', 'storage': 'git_chunks'}}

    def test_preserves_values_and_material_scope(self):
        row = build_records([self.record], self.packages)[0]
        self.assertEqual(row['source_metadata'], self.metadata)
        self.assertEqual(row['materials'], self.record['assets'])
        self.assertFalse(row['native_asset_acquisition_verified'])
        self.assertFalse(row['eligible_for_training'])
        self.assertIsNone(row['human_preference_label'])

    def test_tampered_metadata_rejected(self):
        record = copy.deepcopy(self.record)
        record['metadata']['dimensions'][0] = 999
        with self.assertRaisesRegex(ValueError, 'checksum'):
            build_records([record], self.packages)

    def test_duplicate_identity_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate source'):
            build_records([self.record, self.record], self.packages)

    def test_pending_package_rejected(self):
        self.packages['test.tar']['uploaded'] = False
        with self.assertRaisesRegex(ValueError, 'formal package'):
            build_records([self.record], self.packages)

    def test_duplicate_material_path_rejected(self):
        self.record['assets'].append(copy.deepcopy(self.record['assets'][0]))
        with self.assertRaisesRegex(ValueError, 'Duplicate material'):
            build_records([self.record], self.packages)
