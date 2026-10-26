import copy
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_aesmmit import build_samples, conversation_issues
from stream_aesmmit import extract_subset, verify_cache, ANNOTATION_SHA, ANNOTATION_BYTES, REVISION


class AesMMITTests(unittest.TestCase):
    def fixture(self):
        rows = [{'id': 'same', 'image': 'a.png', 'conversations': [{'from': 'human', 'value': 'Source question'}, {'from': 'gpt', 'value': None}], 'type': 'human_q2', 'qtype': None},
                {'id': 'other', 'image': 'pending.png', 'conversations': []},
                {'id': 'same', 'image': 'a.png', 'conversations': None, 'type': 'gpt_q3'}]
        return rows, {0: 'images/a.png', 2: 'images/a.png'}

    def test_full_hash_before_subset_promotion_and_pending_rows_excluded(self):
        rows, expected = self.fixture(); data = json.dumps(rows).encode()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)/'subset.jsonl'
            receipt = extract_subset(io.BytesIO(data), target, {'a.png': 'images/a.png'}, expected, hashlib.sha256(data).hexdigest(), len(data))
            subset = [json.loads(line) for line in target.read_text().splitlines()]
            self.assertEqual([x['source_row'] for x in subset], [0, 2])
            self.assertEqual([x['source_annotation'] for x in subset], [rows[0], rows[2]])
            self.assertEqual(receipt['annotation_rows'], 3)
            self.assertEqual(receipt['annotation_bytes'], len(data))

    def test_bad_hash_truncation_or_size_removes_unverified_output(self):
        rows, expected = self.fixture(); data = json.dumps(rows).encode()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)/'subset.jsonl'
            for stream, sha, size in ((data, '0'*64, len(data)), (data[:-4], hashlib.sha256(data).hexdigest(), len(data)), (data, hashlib.sha256(data).hexdigest(), len(data)-1)):
                with self.assertRaises(Exception):
                    extract_subset(io.BytesIO(stream), target, {'a.png': 'images/a.png'}, expected, sha, size)
                self.assertFalse(target.exists())

    def test_incomplete_association_index_and_subset_limit_fail_closed(self):
        rows, expected = self.fixture(); data = json.dumps(rows).encode()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)/'subset.jsonl'
            with self.assertRaisesRegex(ValueError, 'missing from'):
                extract_subset(io.BytesIO(data), target, {'a.png': 'images/a.png'}, {0: 'images/a.png'}, hashlib.sha256(data).hexdigest(), len(data))
            with self.assertRaisesRegex(ValueError, 'exceeds its bound'):
                extract_subset(io.BytesIO(data), target, {'a.png': 'images/a.png'}, expected, hashlib.sha256(data).hexdigest(), len(data), subset_limit=2)
            self.assertFalse(target.exists())

    def test_raw_path_collision_is_not_resolved_by_basename(self):
        rows, expected = self.fixture(); rows[2]['image'] = 'different/a.png'; data = json.dumps(rows).encode()
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, 'Ambiguous raw'):
                extract_subset(io.BytesIO(data), Path(directory)/'subset.jsonl', {'a.png': 'images/a.png'}, expected, hashlib.sha256(data).hexdigest(), len(data))

    def samples(self):
        rows, expected = self.fixture()
        image = {'source_path': 'images/a.png', 'sha256': 'a'*64, 'pixel_sha': 'b'*64}
        links = {'images/a.png': {'annotation_row_indices': [0, 2], 'task_types': {'human_q2': 1, 'gpt_q3': 1}, 'question_types': {'None': 2}}}
        selected = [{'source_row': i, 'image_id': path, 'source_annotation': rows[i]} for i, path in expected.items()]
        return selected, {'images/a.png': image}, expected, links

    def test_raw_roles_nulls_missing_fields_and_repeated_ids_stay_unchanged(self):
        args = self.samples(); original = copy.deepcopy(args)
        families, summary = build_samples(*args)
        self.assertEqual(args, original)
        self.assertEqual(families['instructions'][0]['source_annotation'], args[0][0]['source_annotation'])
        self.assertIsNone(families['instructions'][0]['source_annotation']['qtype'])
        self.assertNotIn('qtype', families['instructions'][1]['source_annotation'])
        self.assertEqual(summary['source_id_values'], 1)
        self.assertEqual(len({r['sample_id'] for r in families['instructions']}), 2)
        self.assertTrue(all(r['source_split'] is None and not r['eligible_for_training'] for r in families['instructions']))
        self.assertEqual(families['images'][0]['split_constraint_keys'], ['file-sha256:'+'a'*64, 'pixel-sha256:'+'b'*64])

    def test_source_row_duplicates_and_mismatched_task_aggregates_rejected(self):
        selected, images, expected, links = self.samples()
        with self.assertRaisesRegex(ValueError, 'unique formal'):
            build_samples(selected*2, images, expected, links)
        links['images/a.png']['task_types']['human_q2'] = 2
        with self.assertRaisesRegex(ValueError, 'types differ'):
            build_samples(selected, images, expected, links)

    def test_cache_corruption_and_wrong_selection_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory); (cache/'selected.jsonl').write_bytes(b'[]\n')
            receipt = {'selection_fingerprint': 'x', 'annotation_sha256': ANNOTATION_SHA, 'annotation_bytes': ANNOTATION_BYTES,
                       'source_revision': REVISION, 'subset_sha256': hashlib.sha256(b'[]\n').hexdigest(), 'subset_bytes': 3}
            (cache/'receipt.json').write_text(json.dumps(receipt))
            self.assertEqual(verify_cache(cache, 'x'), receipt)
            with self.assertRaisesRegex(ValueError, 'differs'):
                verify_cache(cache, 'other')
            (cache/'selected.jsonl').write_bytes(b'{}\n')
            with self.assertRaisesRegex(ValueError, 'differs'):
                verify_cache(cache, 'x')

    def test_conversation_anomalies_are_marked_without_filling(self):
        self.assertEqual(conversation_issues({}), ['missing_conversations'])
        self.assertEqual(conversation_issues({'conversations': []}), ['empty_or_nonlist_conversations'])
        self.assertEqual(conversation_issues({'conversations': [{'from': 'human', 'value': 'x'}]}), [])
        self.assertEqual(conversation_issues({'conversations': [None]}), ['nonobject_turn'])


if __name__ == '__main__':
    unittest.main()
