import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from sac_review_integrity import group_evidence


class SourceConflictScopeTests(unittest.TestCase):
    def test_conflict_outside_review_is_not_lost(self):
        g = group_evidence([(1, 0, 11, 8, 0), (9, 0, 11, 2, 1)], {1})
        self.assertEqual(g['whole_source_score_status'], 'conflicting_original_scores')
        self.assertTrue(g['selected_review_alone_misses_score_conflict'])
        self.assertEqual(g['outside_review_observation_count'], 1)
        self.assertFalse(g['source_group_is_certified_unique_human'])

    def test_raw_verified_change_is_not_score_conflict_or_extra_vote_identity(self):
        g = group_evidence([(1, 7, 11, 8, 0), (2, 7, 11, 8, 1), (3, 7, 11, 8, 1)], {1, 2})
        self.assertEqual(g['whole_source_score_status'], 'repeated_consistent_original_score')
        self.assertEqual(g['identical_value_duplicate_extra_observation_rows'], 1)
        self.assertEqual(len(g['whole_source_score_verified_joint_counts_original']), 2)
        self.assertFalse(g['strict_pairwise_or_single_final_vote_derived'])

    def test_same_values_keep_distinct_rowid_membership(self):
        a = group_evidence([(1, 7, 11, 8, 0)], {1})
        b = group_evidence([(1, 7, 11, 8, 0), (4, 7, 11, 8, 0)], {1})
        self.assertNotEqual(a['typed_source_rowid_content_sha_sequence_sha256'], b['typed_source_rowid_content_sha_sequence_sha256'])
        self.assertEqual(b['whole_source_observation_count'], 2)
        self.assertNotEqual(a['sample_id'], b['sample_id'])

    def test_mixed_source_pairs_reordering_and_type_coercion_are_rejected(self):
        for rows in [[(1, 7, 11, 8, 0), (2, 8, 11, 8, 0)], [(3, 7, 11, 8, 0), (2, 7, 11, 8, 0)],
                     [(1, 7, 11, True, 0)], [(1, 7, 11, 8, 0), (1, 7, 11, 8, 0)]]:
            with self.assertRaises(ValueError):
                group_evidence(rows, {1, 2, 3})


if __name__ == '__main__':
    unittest.main()
