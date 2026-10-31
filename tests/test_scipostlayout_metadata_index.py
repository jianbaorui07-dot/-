import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from index_scipostlayout_metadata import make_index


class PosterMetadataIndexTests(unittest.TestCase):
    def row(self, idx, title):
        return {'idx': idx, 'url': 'https://source.example/' + str(idx), 'title': title, 'license': 'source-declared-license'}
    def build(self, rows, refs=None):
        return make_index(rows, refs or [], {'repo': 'source/repo', 'revision': 'pinned'}, {'path': 'meta.json'})

    def test_same_title_keeps_distinct_ids_and_original_eval_splits(self):
        rows = [self.row(1, 'Identical literal title'), self.row(2, 'Identical literal title')]
        records, groups = self.build(rows, [{'poster_idx': 1, 'official_source_split': 'dev'}, {'poster_idx': 2, 'official_source_split': 'test'}])
        self.assertEqual([r['publisher_metadata_original'] for r in records], rows)
        self.assertNotEqual(records[0]['record_id'], records[1]['record_id'])
        self.assertEqual(groups[0]['existing_official_eval_splits_observed'], ['dev', 'test'])
        self.assertFalse(groups[0]['same_title_is_verified_same_design_or_pixels'])
        self.assertFalse(records[0]['origin_license_independently_verified'])

    def test_titles_are_not_case_or_whitespace_normalized_and_unlinked_stays_unassigned(self):
        rows = [self.row(1, 'Paper'), self.row(2, 'paper'), self.row(3, 'Paper ')]
        records, groups = self.build(rows)
        self.assertEqual(groups, [])
        self.assertEqual(records[2]['publisher_metadata_original']['title'], 'Paper ')
        self.assertTrue(all(r['existing_official_eval_layout_refs'] == [] for r in records))
        self.assertTrue(all(not r['media_available'] for r in records))

    def test_duplicate_or_fuzzy_ids_and_unresolved_relations_are_rejected(self):
        with self.assertRaises(ValueError):
            self.build([self.row(1, 'A'), self.row(1, 'B')])
        with self.assertRaises(ValueError):
            self.build([self.row(True, 'A')])
        with self.assertRaises(ValueError):
            self.build([self.row(1, 'A')], [{'poster_idx': 2, 'official_source_split': 'dev'}])
