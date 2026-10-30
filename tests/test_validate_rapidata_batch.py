import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from validate_rapidata_batch import validate


class RapidataValidationTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.batch = self.base / 'batch-002'; self.batch.mkdir()
        self.cache = self.base / 'cache'; self.cache.mkdir()
        original = {'aggregatedResults': {'a.png': 1, 'b.png': 1},
                    'detailedResults': [{'votedFor': 'b.png', 'userDetails': {'userScore': None}},
                                        {'votedFor': 'a.png', 'userDetails': {}}],
                    'summedUserScores': None, 'prompt': None}
        data = json.dumps({'results': [original]}).encode()
        (self.cache / 'source.json').write_bytes(data)
        self.source = {'source_id': 'source-one', 'criterion': 'style_preference',
                       'repo': 'owner/dataset', 'revision': 'fixed', 'path': 'source.json',
                       'cache_file': 'source.json', 'bytes': len(data),
                       'sha256': hashlib.sha256(data).hexdigest(),
                       'git_blob': hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()}
        self.row = {'record_id': 'record-one', 'source_file_id': 'source-one', 'source_row': 0,
                    'criterion': 'style_preference', 'pair_id': 'pair-one',
                    'image_keys': ['a.png', 'b.png'], 'raw_vote_counts': [1, 1],
                    'vote_choices': [1, 0], 'vote_user_scores': [None, None],
                    'vote_user_score_present': [True, False], 'publisher_weight_sums': None,
                    'prompt': None, 'media_verified': False, 'eligible_for_training': False}
        for criterion in ('visual_coherence', 'text_image_alignment'):
            (self.batch / (criterion + '.jsonl')).write_text('')
        self.write_projection()

    def write_projection(self, rows=None):
        rows = [self.row] if rows is None else rows
        (self.batch / 'style_preference.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in rows))
        outputs = []
        for path in self.batch.glob('*.jsonl'):
            data = path.read_bytes()
            outputs.append({'path': path.name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
        (self.batch / 'manifest.json').write_text(json.dumps({'sources': [self.source],
            'summary': {'criterion_relations': len(rows), 'original_vote_observations': 2*len(rows)},
            'outputs': outputs}))

    def test_original_null_and_absence_validate(self):
        report = validate(self.base, self.batch, self.cache)
        self.assertEqual(report['all_projected_rows_checked_against_source'], 1)

    def test_missing_prompt_is_not_interchangeable_with_null(self):
        del self.row['prompt']; self.write_projection()
        with self.assertRaisesRegex(ValueError, 'Missing prompt'):
            validate(self.base, self.batch, self.cache)

    def test_missing_score_is_not_interchangeable_with_null(self):
        self.row['vote_user_score_present'] = [False, False]; self.write_projection()
        with self.assertRaisesRegex(ValueError, 'score presence'):
            validate(self.base, self.batch, self.cache)

    def test_source_position_cannot_be_duplicated_with_new_record_id(self):
        other = dict(self.row, record_id='record-two'); self.write_projection([self.row, other])
        with self.assertRaisesRegex(ValueError, 'Duplicate source-row'):
            validate(self.base, self.batch, self.cache)
