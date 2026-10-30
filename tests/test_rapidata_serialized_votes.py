import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import distill_rapidata_parquet as old
import distill_rapidata_parquet_v2 as new
from validate_rapidata_parquet import original_document

class SerializedVotesTests(unittest.TestCase):
    def row(self, serialized):
        votes=[{'votedFor':'alpha_a.jpg','userDetails':{'userScore':None}},
               {'votedFor':'beta_b.jpg','userDetails':{}}]
        return {'model1':'alpha','model2':'beta','image1_path':'alpha/a.jpg','image2_path':'beta/b.jpg',
                'prompt':None,'votes_image1':1,'votes_image2':1,
                'detailed_results':json.dumps({'votes':repr(votes) if serialized else votes,'metadata':None})}

    def test_old_list_records_unchanged(self):
        identity={'repo':'a/b','revision':'fixed','path':'train.parquet','publisher_lfs_sha256':'a'*64}
        self.assertEqual(old.project([self.row(False)],identity,'style_preference',{}),
                         new.project([self.row(False)],identity,'style_preference',{}))

    def test_serialized_votes_preserve_order_null_and_missing(self):
        row=self.row(True)
        identity={'repo':'a/b','revision':'fixed','path':'train.parquet','publisher_lfs_sha256':'a'*64}
        records,aliases,counts=new.project([row],identity,'style_preference',{})
        self.assertEqual(records[0]['vote_choices'],[0,1])
        self.assertEqual(records[0]['vote_user_score_present'],[True,False])
        self.assertIsNone(records[0]['publisher_detail_metadata'])
        self.assertEqual(counts['new_verified_annotation_relations'],1)
        original,votes=original_document(row)
        self.assertIsInstance(original['votes'],str)
        self.assertEqual(votes,new.details(row)['votes'])

    def test_executable_expression_rejected_by_both_parsers(self):
        row={'detailed_results':json.dumps({'votes':"__import__('os').getcwd()"})}
        for parse in [new.details,original_document]:
            with self.assertRaises(ValueError):parse(row)

    def test_non_list_and_oversized_literals_rejected(self):
        for literal in ['{}','[1]',"'"+'a'*(1024**2)+"'"]:
            row={'detailed_results':json.dumps({'votes':literal})}
            for parse in [new.details,original_document]:
                with self.assertRaises(ValueError):parse(row)
