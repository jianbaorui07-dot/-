import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uicrit import transform,literal_list,bbox

class UICritTests(unittest.TestCase):
    def row(self):
        return {'rico_id':'7','task':'original task','aesthetics_rating':'6','learnability':'','efficency':'3',
                'usability_rating':'5','design_quality_rating':'6','comments_source':"['human','llm']",
                'comments':repr(['original one Bounding Box: [0, 0, 1, 1]','original two Bounding Box: [-0.1, 0, 1.1, 1]'])}
    def test_misalignment_never_guesses_which_comment_is_human(self):
        row=self.row();row['comments_source']="['human']"
        sample,comments=transform(row,4)
        self.assertEqual(sample['comments_source_original'],['human'])
        self.assertTrue(all(c['source_label'] is None and not c['human_only_attribution'] for c in comments))
        self.assertEqual(len(comments),2)
    def test_null_original_efficiency_key_and_unclipped_bbox(self):
        sample,comments=transform(self.row(),1)
        self.assertIsNone(sample['ratings']['learnability']['value'])
        self.assertEqual(sample['ratings']['efficency']['raw'],'3')
        self.assertEqual(comments[1]['bbox_original_normalized'],[-0.1,0,1.1,1])
        self.assertIn('bbox_outside_normalized_canvas',comments[1]['flags'])
        self.assertEqual(comments[1]['source_label'],'llm')
        self.assertFalse(comments[1]['training_eligible'])
    def test_source_text_cannot_execute_or_turn_into_non_string_list(self):
        for text in ["__import__('os').system('false')",'[1]','[x for x in []]']:
            with self.assertRaises((ValueError,SyntaxError)):literal_list(text)
    def test_same_screen_rows_keep_separate_observation_ids(self):
        a,_=transform(self.row(),0);b,_=transform(self.row(),1)
        self.assertEqual(a['rico_id'],b['rico_id']);self.assertNotEqual(a['sample_id'],b['sample_id'])
        self.assertFalse(a['annotator_identity_available'])
