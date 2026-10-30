import copy
import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from distill_rapidata import project_votes, verify_source_object


class RapidataDistillationTests(unittest.TestCase):
    def test_git_lfs_payload_and_pointer_are_both_verified(self):
        data = b'{"results": []}'
        digest = hashlib.sha256(data).hexdigest()
        pointer = f'version https://git-lfs.github.com/spec/v1\noid sha256:{digest}\nsize {len(data)}\n'.encode()
        blob = hashlib.sha1(b'blob ' + str(len(pointer)).encode() + b'\0' + pointer).hexdigest()
        source = {'path': 'raw_files/example.json', 'bytes': len(data), 'sha256': digest,
                  'lfs_sha256': digest, 'git_blob': blob}
        verify_source_object(data, source)
        wrong = dict(source, git_blob=hashlib.sha1(b'blob ' + str(len(data)).encode()+b'\0'+data).hexdigest())
        with self.assertRaisesRegex(ValueError, 'pinned Git object'):
            verify_source_object(data, wrong)

    def test_lfs_scope_and_publisher_digest_cannot_be_substituted(self):
        data = b'{"results": []}'
        source = {'path': 'images.zip', 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
                  'lfs_sha256': '0'*64, 'git_blob': 'unused'}
        with self.assertRaisesRegex(ValueError, 'publisher SHA'):
            verify_source_object(data, source)

    def fixture(self):
        row = {"aggregatedResults": {"a.jpg": 2, "b.jpg": 1},
               "aggregatedResultsRatios": {"a.jpg": 0.6667, "b.jpg": 0.3333},
               "summedUserScores": {"a.jpg": 0.3001, "b.jpg": 0.9},
               "summedUserScoresRatios": {"a.jpg": 0.2501, "b.jpg": 0.7499},
               "detailedResults": [{"votedFor": key, "userDetails": {"userScore": score, "country": "source-country", "language": "source-language"}}
                    for key,score in (("a.jpg",0.1),("a.jpg",0.2),("b.jpg",0.9))]}
        return {"results": [row]}, {"criterion":"style_preference", "source_id":"source-one"}

    def test_original_counts_rounding_weights_and_vote_order_are_preserved(self):
        doc, source = self.fixture();original=copy.deepcopy(doc)
        rows, summary, _ = project_votes(doc,source);row=rows[0]
        self.assertEqual(row['raw_vote_counts'],[2,1])
        self.assertEqual(row['publisher_raw_ratios'],[0.6667,0.3333])
        self.assertEqual(row['publisher_weight_sums'],[0.3001,0.9])
        self.assertEqual(row['vote_choices'],[0,0,1])
        self.assertEqual(row['vote_user_scores'],[0.1,0.2,0.9])
        self.assertEqual(summary['raw_vs_weighted_winner_set_differences'],1)
        self.assertEqual(doc,original)

    def test_shared_pair_keeps_distinct_criterion_observations(self):
        doc, source=self.fixture();a=project_votes(doc,source)[0][0]
        b=project_votes(doc,{'criterion':'visual_coherence','source_id':'another-source'})[0][0]
        self.assertEqual(a['pair_id'],b['pair_id'])
        self.assertNotEqual(a['record_id'],b['record_id'])
        self.assertNotEqual(a['criterion'],b['criterion'])

    def test_missing_media_never_becomes_training_eligible(self):
        doc,source=self.fixture();rows,_,names=project_votes(doc,source)
        self.assertEqual(names,{'a.jpg','b.jpg'})
        self.assertFalse(rows[0]['media_verified'])
        self.assertFalse(rows[0]['eligible_for_training'])
        self.assertNotIn('country',str(rows[0]))
        self.assertNotIn('participant_id',rows[0])

    def test_raw_ties_remain_distinct_from_publisher_weighted_decisions(self):
        doc,source=self.fixture();row=doc['results'][0]
        row['aggregatedResults']['b.jpg']=2
        row['detailedResults'].append({'votedFor':'b.jpg','userDetails':{'userScore':0.9}})
        rows,stats,_=project_votes(doc,source)
        self.assertEqual(rows[0]['raw_count_winner_indices'],[0,1])
        self.assertEqual(rows[0]['publisher_weight_winner_indices'],[1])
        self.assertEqual(stats['raw_count_ties'],1)

    def test_missing_and_null_prompt_and_score_fields_are_not_filled(self):
        doc,source=self.fixture();row=doc['results'][0]
        row['detailedResults'][0]['userDetails'].pop('userScore')
        row['detailedResults'][1]['userDetails']['userScore']=None
        first=project_votes(doc,source)[0][0]
        self.assertNotIn('prompt',first)
        self.assertEqual(first['vote_user_scores'][:2],[None,None])
        self.assertEqual(first['vote_user_score_present'][:2],[False,True])
        row['prompt']=None
        self.assertIsNone(project_votes(doc,source)[0][0]['prompt'])

    def test_inconsistent_vote_totals_are_rejected_without_correction(self):
        doc,source=self.fixture();doc['results'][0]['aggregatedResults']['a.jpg']=3
        with self.assertRaisesRegex(ValueError,'Detailed votes'):
            project_votes(doc,source)


if __name__=='__main__':
    unittest.main()
