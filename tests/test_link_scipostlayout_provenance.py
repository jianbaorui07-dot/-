import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from link_scipostlayout_provenance import associate

class ProvenanceTests(unittest.TestCase):
    def fixture(self):
        sample={'source_file_name':'12.png','record_id':'layout-a','source_split':'dev'}
        posters={12:{'idx':12,'url':'https://example.org/poster/12','title':'Example','license':'declared'}}
        refs={'poster':{'member_sha256':'a'*64},'paper':{},'poster_positions':{12:0},'paper_positions':{}}
        return sample,posters,refs

    def test_publisher_declaration_does_not_promote_media_or_training(self):
        sample,posters,refs=self.fixture();row=associate(sample,posters,{},refs)
        self.assertEqual(row['source_poster_idx'],12)
        self.assertEqual(row['publisher_poster_license_declaration'],'declared')
        self.assertFalse(row['eligible_for_training'])
        self.assertFalse(row['publisher_declarations_independently_verified_at_origin'])
        self.assertFalse(row['coco_numeric_license_id_resolved'])
        self.assertIsNone(row['paper_link'])

    def test_ambiguous_filename_and_conflicting_paper_metadata_rejected(self):
        sample,posters,refs=self.fixture();sample['source_file_name']='012.png'
        with self.assertRaises(ValueError):associate(sample,posters,{},refs)
        sample['source_file_name']='12.png'
        papers={12:dict(posters[12],license='different')}
        with self.assertRaises(ValueError):associate(sample,posters,papers,refs)
