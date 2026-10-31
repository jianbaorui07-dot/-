import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_uicrit_attribution import review
class AttributionReviewTests(unittest.TestCase):
    def row(self,label='human',text='LLM Comment 1\nsource text'):
        return {'sample_id':'c','source_row':0,'comment_index':0,'comment_sha256':'hash','source_label':label,'comment_original':text}
    def test_prefix_conflict_is_filtered_without_relabeling(self):
        r=review(self.row());self.assertEqual(r['original_source_label'],'human');self.assertFalse(r['source_label_changed'])
        self.assertFalse(r['human_only_candidate_after_conflict_filter']);self.assertFalse(r['resolved_authorship_established'])
    def test_unaligned_and_mixed_source_text_are_not_promoted(self):
        for source in [None,'both','llm']:
            r=review(self.row(source));self.assertFalse(r['human_only_candidate_after_conflict_filter'])
            self.assertEqual(r['original_source_label'],source)
    def test_generic_comment_prefix_is_not_inferred_to_be_llm(self):
        r=review(self.row(text='Comment 1\noriginal'))
        self.assertIsNone(r['text_prefix_claim']);self.assertTrue(r['human_only_candidate_after_conflict_filter'])
        self.assertFalse(r['resolved_authorship_established'])
