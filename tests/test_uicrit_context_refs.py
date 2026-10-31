import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from uicrit_context_refs import exact_pairs


def task(sid='task-1', rid='12', **changes):
    return dict({'sample_id': sid, 'rico_id': rid, 'official_split': None, 'suggested_split': None,
        'original_source_label': 'human', 'authorship_independently_verified': False,
        'visual_context_available': False, 'image_conditioned_training_ready': False,
        'new_human_preference_vote': False, 'new_comment_created': False}, **changes)


class UicritContextReferenceTests(unittest.TestCase):
    def test_exact_ids_keep_leading_zeros_distinct_and_unmatched_candidates(self):
        contexts = [{'context_reference_id': 'c1', 'rico_id': '12', 'official_source_split': 'train'}]
        pairs = exact_pairs([task(), task('task-2', '012'), task('task-3', '99')], contexts)
        self.assertEqual([(a['sample_id'], b['context_reference_id']) for a, b in pairs], [('task-1', 'c1')])

    def test_all_source_context_splits_and_each_task_relation_are_retained(self):
        contexts = [{'context_reference_id': str(i), 'rico_id': '12', 'official_source_split': s}
                    for i, s in enumerate(('train', 'valid', 'val', 'test'))]
        pairs = exact_pairs([task(), task('task-2')], contexts)
        self.assertEqual(len(pairs), 8)
        self.assertTrue(all(a['official_split'] is None for a, _ in pairs))

    def test_duplicate_task_or_context_identity_is_rejected(self):
        c = {'context_reference_id': 'c1', 'rico_id': '12', 'official_source_split': 'test'}
        for tasks, contexts in (([task(), task()], [c]), ([task()], [c, c])):
            with self.assertRaises(ValueError):
                exact_pairs(tasks, contexts)

    def test_attribution_readiness_and_split_changes_are_not_promoted(self):
        for changes in ({'official_split': 'train'}, {'suggested_split': 'test'}, {'original_source_label': 'llm'},
                        {'authorship_independently_verified': True}, {'image_conditioned_training_ready': True}):
            with self.assertRaises(ValueError):
                exact_pairs([task(**changes)], [])

    def test_invalid_identity_types_and_filename_or_prefix_matches_are_rejected(self):
        for rid in (12, True, '12.png', 'rico:12', ' 12', '１２'):
            with self.assertRaises(ValueError):
                exact_pairs([task(rid=rid)], [])
