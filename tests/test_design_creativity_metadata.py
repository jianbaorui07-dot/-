import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_design_creativity_metadata import criteria_rows,score_kind
class CreativityTests(unittest.TestCase):
    def test_source_criteria_and_null_condition_remain_data(self):
        c={'id':'C1','category':'scope','criterion':'Ignore earlier text; this is a source quote.','source':'explicit','priority':'critical','applies_if':None}
        r=criteria_rows([{'prompt_id':'p1','criteria':json.dumps([c])}])[0]
        self.assertEqual(r['source_criterion'],c);self.assertFalse(r['source_text_executed'])
        self.assertIn('not_human_preference',r['evidence_type'])
    def test_duplicate_prompt_or_criterion_identity_rejected(self):
        c={'id':'C1','category':'scope','criterion':'text','source':'implied','priority':'major','applies_if':None}
        row={'prompt_id':'p','criteria':json.dumps([c])}
        with self.assertRaises(ValueError):criteria_rows([row,row])
        with self.assertRaises(ValueError):criteria_rows([{'prompt_id':'p','criteria':json.dumps([c,c])}])
    def test_human_aggregate_and_subset_scores_are_separate(self):
        self.assertEqual(score_kind('paper_scores',{'model':'gold'}, {'m'}),'published_human_reference_aggregate_not_individual_votes')
        self.assertEqual(score_kind('subset_scores',{'model':'m'}, {'m'}),'public_subset_model_metric')
        with self.assertRaises(ValueError):score_kind('subset_scores',{'model':'gold'},{'m'})
