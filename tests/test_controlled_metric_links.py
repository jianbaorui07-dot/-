import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from link_design_creativity_controlled_metrics import link
class MetricLinksTests(unittest.TestCase):
    def examples(self):
        edit={'sample_id':'e','source_identity_fields':{'study':'case','facets':'ds','role':'variant','level':2}}
        metric={'sample_id':'m','source_cells':{'series':'model judge','case':'case','facets':'ds','L1':0.1,'L2':0.4,'L3':0.2}}
        return edit,metric
    def test_exact_level_value_is_not_treated_as_a_preference_or_rank(self):
        e,m=self.examples();r=link([e],[m])[0]
        self.assertEqual(r['source_score_field'],'L2');self.assertEqual(r['source_score_value'],0.4)
        self.assertFalse(r['human_preference_vote']);self.assertFalse(r['quality_rank_inferred'])
    def test_context_rows_are_not_given_missing_level_zero_scores(self):
        e,m=self.examples();e['source_identity_fields'].update(role='anchor',level=0)
        self.assertEqual(link([e],[m]),[])
    def test_ambiguous_or_missing_metric_identity_rejected(self):
        e,m=self.examples()
        with self.assertRaises(ValueError):link([e],[m,m])
        e['source_identity_fields']['facets']='ia'
        with self.assertRaises(ValueError):link([e],[m])
