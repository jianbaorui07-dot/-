import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_rapidata_parquet import alias_evidence, image_key, project


class OfficialAnnotationTests(unittest.TestCase):
    def row(self, first='a.jpg', second='b.jpg', choices=None):
        choices = choices if choices is not None else ['old-alpha/'+first,'beta/'+second]
        return {'model1':'alpha','model2':'beta','image1_path':'alpha/'+first,'image2_path':'beta/'+second,
                'prompt':None,'votes_image1':1,'votes_image2':1,
                'detailed_results':json.dumps({'votes':[{'votedFor':choices[0],'userDetails':{'userScore':None}},
                                                       {'votedFor':choices[1],'userDetails':{}}]})}

    def identity(self):
        return {'repo':'owner/data','revision':'fixed','path':'data/train.parquet','publisher_lfs_sha256':'a'*64}

    def test_consensus_aliases_handle_equal_basenames_without_guessing(self):
        rows=[self.row(),self.row('same.jpg','same.jpg')]
        projected,aliases,stats=project(rows,self.identity(),'style_preference',{})
        self.assertEqual(aliases['old-alpha']['resolved_model'],'alpha')
        self.assertEqual(projected[1]['vote_choices'],[0,1])
        self.assertEqual(stats['new_verified_annotation_relations'],2)
        self.assertIsNone(projected[0]['source_prompt'])
        self.assertEqual(projected[0]['vote_user_score_present'],[True,False])
        self.assertEqual(projected[0]['vote_user_scores'],[None,None])

    def test_ambiguous_aliases_stay_held(self):
        projected,aliases,stats=project([self.row('same.jpg','same.jpg')],self.identity(),'style_preference',{})
        self.assertIsNone(aliases['old-alpha']['resolved_model'])
        self.assertIn('unresolved_source_vote_alias',projected[0]['review_flags'])
        self.assertEqual(stats.get('new_verified_annotation_relations',0),0)

    def test_exact_flat_json_namespace_does_not_require_alias_inference(self):
        row=self.row(choices=['alpha_a.jpg','beta_b.jpg'])
        projected,aliases,_=project([row],self.identity(),'style_preference',{})
        self.assertEqual(aliases,{})
        self.assertEqual(projected[0]['vote_choices'],[0,1])

    def test_existing_json_pair_is_not_counted_as_new(self):
        prior={('alpha_a.jpg','beta_b.jpg'):{'record_id':'old','raw_vote_counts':[1,1],'source_format':'json'}}
        projected,_,stats=project([self.row()],self.identity(),'style_preference',prior)
        self.assertEqual(projected[0]['prior_json_record_id'],'old')
        self.assertEqual(projected[0]['logical_pair_relationship'],'existing_json_annotation')
        self.assertEqual(stats.get('new_verified_annotation_relations',0),0)

    def test_aggregate_mismatch_is_preserved_and_held(self):
        row=self.row();row['votes_image1']=2
        projected,_,_=project([row],self.identity(),'style_preference',{})
        self.assertEqual(projected[0]['raw_vote_counts'],[2,1])
        self.assertIn('detailed_vote_total_differs_from_aggregate',projected[0]['review_flags'])

    def test_directory_model_mismatch_cannot_be_normalized(self):
        with self.assertRaisesRegex(ValueError,'not explicit'):
            image_key('alpha','beta/a.jpg')
