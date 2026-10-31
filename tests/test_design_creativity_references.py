import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from read_design_creativity_references import COLUMNS,plan_ranges
from distill_design_creativity_references import join
class ReferenceTests(unittest.TestCase):
    def test_excluded_html_payload_cannot_overlap_selected_or_framing(self):
        cols=[{'name':n,'start':10+i*10,'end':19+i*10} for i,n in enumerate(COLUMNS)]+[{'name':'html','start':100,'end':200}]
        allowed,_=plan_ranges(cols,[(0,3),(201,210)])
        self.assertFalse(any(a<=150<=b for a,b in allowed))
        with self.assertRaises(ValueError):plan_ranges(cols,[(0,3),(190,210)])
        with self.assertRaises(ValueError):plan_ranges(cols[1:],[(0,3),(201,210)])
    def data(self):
        row=dict(zip(COLUMNS,['m','label','lab','effort','p','task','domain','archetype']))
        return row,[{'sample_id':'prompt','source_cells':{k:row[k] for k in ['prompt_id','task','domain','archetype']}}],[{'sample_id':'model','source_cells':{k:row[k] for k in ['model','label','lab','effort']}}]
    def test_exact_joins_do_not_promote_raw_designs_or_preferences(self):
        row,p,m=self.data();r=join([row],p,m)[0]
        self.assertEqual(r['prompt_sample_id'],'prompt');self.assertEqual(r['source_cells'],row)
        self.assertFalse(r['html_available_in_verified_corpus']);self.assertFalse(r['human_preference_vote'])
    def test_ambiguous_duplicates_and_changed_model_facts_rejected(self):
        row,p,m=self.data()
        with self.assertRaises(ValueError):join([row,row],p,m)
        with self.assertRaises(ValueError):join([row],p+p,m)
        with self.assertRaises(ValueError):join([{**row,'effort':'different'}],p,m)
        with self.assertRaises(ValueError):join([{**row,'prompt_id':'missing'}],p,m)
