import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_scipostlayout import project

class PosterLayoutTests(unittest.TestCase):
    def source(self):
        return {'images':[{'id':7,'file_name':'a.png','width':100,'height':200,'license':0}],
                'categories':[{'id':9,'name':'Unknown'}],
                'annotations':[{'id':1,'image_id':7,'category_id':9,'bbox':[-1,0,102,20],'segmentation':None}]}

    def test_original_geometry_retained_without_clipping_or_category_guess(self):
        rows=project(self.source(),{'repo':'a/b','revision':'fixed','path':'data.zip'},
                     {'path':'poster/dev.json','sha256':'a'*64})
        region=rows[0]['regions'][0]
        self.assertEqual(region['bbox_xywh'],[-1,0,102,20])
        self.assertEqual(region['normalized_bbox_xywh'],[-.01,0,1.02,.1])
        self.assertEqual(region['review_flags'],['region_outside_declared_canvas'])
        self.assertEqual(region['category_name'],'Unknown')
        self.assertFalse(rows[0]['eligible_for_training'])
        self.assertEqual(rows[0]['source_split'],'dev')
        self.assertEqual(rows[0]['source_image_license_value'],0)

    def test_duplicate_source_annotations_rejected(self):
        d=self.source();d['annotations']*=2
        with self.assertRaises(ValueError):project(d,{}, {'path':'dev.json'})

    def test_split_identity_is_preserved(self):
        source={'repo':'a/b','revision':'fixed','path':'data.zip'}
        first=project(self.source(),source,{'path':'dev.json','sha256':'a'*64})
        second=project(self.source(),source,{'path':'test.json','sha256':'a'*64})
        self.assertNotEqual(first[0]['record_id'],second[0]['record_id'])
