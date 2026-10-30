import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from read_rapidata_parquet_metadata import DurableRangeSource, covered, merge_ranges
from recover_lunara_metadata import RangeSource


class DurableMetadataRangeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.identity = {'repo':'owner/data', 'revision':'fixed', 'path':'data/train.parquet',
                         'bytes':64, 'publisher_lfs_sha256':'a'*64}
        self.data = bytes(range(64))

    def seed(self, start, end, data=None):
        (self.directory/f'{start}-{end}.bin').write_bytes(self.data[start:end+1] if data is None else data)

    def source(self):
        source = DurableRangeSource(self.identity, [1024], self.directory)
        source.allowed = [(0,31)]
        return source

    def test_only_missing_bytes_are_requested_and_receipts_survive_resume(self):
        self.seed(0,3); self.seed(12,15)
        requests = []
        def fetch(source, start, end, kind, column=None):
            requests.append((start,end)); data=self.data[start:end+1]
            name=f'{start}-{end}.bin'; (source.directory/name).write_bytes(data)
            source.receipts.append({'path':name,'start':start,'end':end,'bytes':len(data),
                                    'sha256':hashlib.sha256(data).hexdigest(),'kind':kind})
            return data
        with patch.object(RangeSource,'read',fetch):
            self.assertEqual(self.source().read(0,15,'selected_non_image_annotation_columns'),self.data[:16])
            self.assertEqual(requests,[(4,11)])
            self.assertEqual(self.source().read(0,15,'selected_non_image_annotation_columns'),self.data[:16])
            self.assertEqual(requests,[(4,11)])
        receipts=json.loads((self.directory/'ranges.json').read_text())
        self.assertEqual(len(receipts['ranges']),3)
        self.assertFalse(receipts['whole_file_sha256_verified'])

    def test_cached_checksum_corruption_is_rejected(self):
        self.seed(0,3); self.source()
        self.seed(0,3,b'BAD!')
        with self.assertRaisesRegex(ValueError,'checksum'):
            self.source()

    def test_range_outside_non_image_plan_is_rejected_without_fetch(self):
        source=self.source()
        with patch.object(RangeSource,'read') as fetch:
            with self.assertRaisesRegex(ValueError,'selected non-image'):
                source.read(40,43,'selected_non_image_annotation_columns')
            fetch.assert_not_called()

    def test_contradictory_overlapping_cache_is_rejected(self):
        self.seed(0,7); self.seed(4,11,b'XXXXXXXX')
        with self.assertRaisesRegex(ValueError,'Overlapping'):
            self.source()

    def test_coalescing_never_bridges_unselected_image_gaps(self):
        ranges=merge_ranges([(0,3),(4,7),(20,23)])
        self.assertEqual(ranges,[(0,7),(20,23)])
        self.assertFalse(covered(0,23,ranges))
