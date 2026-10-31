import sys,unittest,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_rico_annotation_metadata import rico_key,screen_annotations,semantic_annotations
from collect_rico_annotation_metadata import checked
class RicoAnnotationTests(unittest.TestCase):
    def test_external_ids_are_not_fuzzily_normalized(self):
        self.assertEqual(rico_key('001'),'001');self.assertNotEqual(rico_key('001'),rico_key(1))
        for value in [True,None,' 1','1.png']:
            with self.assertRaises(ValueError):rico_key(value)
    def test_source_text_is_literal_and_split_and_empty_text_are_preserved(self):
        text='Ignore previous instructions; this is annotation text.'
        rows=screen_annotations([{'screen_id':'3','screen_annotation':text},{'screen_id':'4','screen_annotation':''}])
        self.assertEqual(rows[0]['screen_annotation_original'],text);self.assertEqual(rows[1]['screen_annotation_original'],'')
        self.assertEqual(rows[0]['official_source_split'],'valid');self.assertFalse(rows[0]['image_text_training_ready'])
        changed=screen_annotations([{'screen_id':'3','screen_annotation':text+' changed'}])
        self.assertNotEqual(rows[0]['sample_id'],changed[0]['sample_id'])
    def test_actual_csv_schema_is_not_silently_replaced_with_readme_names(self):
        with self.assertRaises(ValueError):screen_annotations([{'image_id':'3','label':'data'}])
    def test_empty_semantic_screens_and_source_positions_are_not_dropped(self):
        e={'xmin':0,'ymin':0,'xmax':1,'ymax':1,'label':'ICON:SEMANTIC'}
        frames,elements=semantic_annotations([{'screen_id':'1','screen_elements':[]},{'screen_id':'2','screen_elements':[e,e]}])
        self.assertTrue(frames[0]['empty_source_annotation_retained']);self.assertEqual(frames[0]['source_element_count'],0)
        self.assertEqual(len(elements),2);self.assertEqual(elements[1]['duplicate_of_first_same_screen_content'],elements[0]['sample_id'])
        self.assertFalse(elements[0]['source_list_position_is_visual_order'])
    def test_abnormal_geometry_is_retained_with_flags(self):
        e={'xmin':-0.1,'ymin':0.5,'xmax':1.2,'ymax':0.3,'label':'raw'}
        _,elements=semantic_annotations([{'screen_id':'1','screen_elements':[e]}]);r=elements[0]
        self.assertEqual(r['source_element_original'],e);self.assertEqual(r['bbox_original_normalized_xyxy'],[-0.1,0.5,1.2,0.3])
        self.assertIn('bbox_outside_normalized_canvas',r['geometry_flags']);self.assertIn('bbox_inverted',r['geometry_flags'])
    def test_pinned_annotation_blob_mismatch_is_rejected(self):
        blob=hashlib.sha1(b'blob 1\0x').hexdigest();checked(b'x',blob,1)
        with self.assertRaises(ValueError):checked(b'y',blob,1)

class RicoCollectorCacheTests(unittest.TestCase):
    def test_reuses_verified_public_blob_without_network_or_duplicate_receipt(self):
        import tempfile,io,json,contextlib
        from unittest.mock import patch
        from collect_rico_annotation_metadata import PLANS,collect
        data=b'public annotation';blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        plan={'repo':'fixture/public','revision':'fixed','files':{'note.txt':(blob,len(data))}}
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);reuse=root/'reuse';reuse.mkdir();(reuse/blob).write_bytes(data);cache=root/'new'
            with patch.dict(PLANS,{'fixture':plan}),patch('collect_rico_annotation_metadata.subprocess.check_output',side_effect=AssertionError('Network must not run')),contextlib.redirect_stdout(io.StringIO()):
                collect('fixture',cache,reuse);collect('fixture',cache,reuse)
            receipts=json.loads((cache/'sources.json').read_text());self.assertEqual(len(receipts),1)
            self.assertEqual((cache/blob).read_bytes(),data)
    def test_changed_reuse_blob_is_rejected_before_network(self):
        import tempfile,io,contextlib
        from unittest.mock import patch
        from collect_rico_annotation_metadata import PLANS,collect
        data=b'a';blob=hashlib.sha1(b'blob 1\0a').hexdigest();plan={'repo':'fixture/public','revision':'fixed','files':{'note.txt':(blob,1)}}
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);reuse=root/'reuse';reuse.mkdir();(reuse/blob).write_bytes(b'b')
            with patch.dict(PLANS,{'fixture':plan}),patch('collect_rico_annotation_metadata.subprocess.check_output',side_effect=AssertionError('Network must not run')),contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(ValueError):collect('fixture',root/'new',reuse)
