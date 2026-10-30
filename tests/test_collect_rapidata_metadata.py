import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from collect_rapidata_metadata import select


class RapidataIntakeTest(unittest.TestCase):
    def candidate(self, path, size=100, **extra):
        return {'repo': 'owner/dataset', 'revision': 'fixed', 'path': path, 'bytes': size,
                'criterion': 'style_preference', 'git_blob': path, **extra}

    def test_previously_seen_source_and_alias_blob_are_excluded(self):
        a, b, c = [self.candidate(s) for s in ('a', 'b', 'c')]
        rows = select([a, b, c], {('owner/dataset', 'fixed', 'a')}, {('style_preference', 'b')}, 1000, 3)
        self.assertEqual(rows, [c])

    def test_budget_and_file_limit_are_enforced(self):
        rows = select([self.candidate('c', 600), self.candidate('a', 400), self.candidate('b', 400)], set(), set(), 900, 3)
        self.assertEqual([r['path'] for r in rows], ['a', 'b'])
        self.assertEqual(len(select(rows, set(), set(), 900, 1)), 1)

    def test_lfs_and_oversized_payloads_are_not_fetched(self):
        rows = select([self.candidate('a', lfs={'oid': 'x'}), self.candidate('b', 13*1024**2)], set(), set(), 1000, 3)
        self.assertEqual(rows, [])

    def test_lfs_metadata_can_be_explicitly_selected_with_same_limits(self):
        row = self.candidate('metadata.json', lfs={'oid': 'a'*64, 'size': 100})
        self.assertEqual(select([row], set(), set(), 1000, 3, allow_lfs=True), [row])

    def test_duplicate_candidate_identity_rejected(self):
        row = self.candidate('a')
        with self.assertRaisesRegex(ValueError, 'Duplicate candidate'):
            select([row, row], set(), set(), 1000, 3)

    def test_new_aliases_deduplicate_within_criterion_only(self):
        rows = select([self.candidate('a', git_blob='same'), self.candidate('b', git_blob='same'),
                       self.candidate('c', criterion='visual_coherence', git_blob='same')], set(), set(), 1000, 3)
        self.assertEqual([row['path'] for row in rows], ['a', 'c'])

    def test_unsafe_batch_bounds_rejected(self):
        with self.assertRaisesRegex(ValueError, 'bound'):
            select([], set(), set(), 1000000000, 3)
