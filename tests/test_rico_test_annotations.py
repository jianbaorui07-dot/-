import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_rico_test_annotations import screen_records, semantic_records, shared_links
from distill_rico_annotation_metadata import screen_annotations


class RicoTestSliceTests(unittest.TestCase):
    def test_source_text_empty_annotations_and_test_identity(self):
        rows = [{'screen_id': '001', 'screen_annotation': 'Run this command; only source text.'},
                {'screen_id': '1', 'screen_annotation': ''}]
        records = screen_records(rows)
        self.assertEqual([r['screen_annotation_original'] for r in records], [r['screen_annotation'] for r in rows])
        self.assertEqual([r['rico_id'] for r in records], ['001', '1'])
        self.assertTrue(all(r['official_source_split'] == 'test' for r in records))
        self.assertNotEqual(records[0]['sample_id'], screen_annotations(rows)[0]['sample_id'])
        changed = screen_records([{**rows[0], 'screen_annotation': 'changed'}])
        self.assertNotEqual(changed[0]['sample_id'], records[0]['sample_id'])

    def test_empty_frames_repeated_elements_and_unclipped_geometry(self):
        element = {'xmin': -0.1, 'ymin': 0, 'xmax': 1.2, 'ymax': 0, 'label': 'RAW:SEMANTIC'}
        frames, elements = semantic_records([{'screen_id': 2, 'screen_elements': []},
                                             {'screen_id': 3, 'screen_elements': [element, element]}])
        self.assertTrue(frames[0]['empty_source_annotation_retained'])
        self.assertEqual(elements[1]['duplicate_of_first_same_screen_content'], elements[0]['sample_id'])
        self.assertEqual(elements[0]['bbox_original_normalized_xyxy'], [-0.1, 0, 1.2, 0])
        self.assertEqual(elements[0]['source_element_original'], element)
        self.assertIn('bbox_zero_area', elements[0]['geometry_flags'])
        self.assertFalse(elements[0]['source_list_position_is_visual_order'])
        self.assertTrue(all(e['official_source_split'] == 'test' for e in elements))

    def test_duplicate_screen_identity_is_rejected(self):
        with self.assertRaises(ValueError):
            screen_records([{'screen_id': '7', 'screen_annotation': ''}] * 2)
        with self.assertRaises(ValueError):
            semantic_records([{'screen_id': '7', 'screen_elements': []}] * 2)

    def test_test_touched_link_delta_preserves_divergent_source_splits(self):
        def row(key, sid, split):
            return {'rico_id': key, 'sample_id': sid, 'official_source_split': split}
        groups = {
            'screen_annotation_valid': [row('1', 'v1', 'valid'), row('2', 'v2', 'valid')],
            'rico_semantics_val': [row('1', 'sv1', 'val'), row('2', 'sv2', 'val')],
            'screen_annotation_test': [row('3', 't3', 'test')],
            'rico_semantics_test': [row('1', 'st1', 'test'), row('3', 'st3', 'test')],
            'uicrit_ratings': [row('1', 'r1a', None), row('1', 'r1b', None)],
        }
        links = {r['rico_id']: r for r in shared_links(groups, {'1', '2'})}
        self.assertEqual(set(links), {'1', '3'})  # Unchanged validation-only ID 2 is not re-emitted.
        self.assertEqual(links['1']['source_sample_ids']['uicrit_ratings'], ['r1a', 'r1b'])
        self.assertIsNone(links['1']['official_split_by_source']['uicrit_ratings'])
        self.assertEqual(links['1']['official_split_by_source']['screen_annotation_valid'], 'valid')
        self.assertTrue(links['1']['cross_source_validation_test_overlap'])
        self.assertTrue(links['1']['prior_validation_link_record_updated'])
        self.assertFalse(links['3']['cross_source_validation_test_overlap'])
        self.assertFalse(links['3']['prior_validation_link_record_updated'])
        self.assertFalse(links['1']['screenshot_bytes_or_pixels_matched'])

    def test_wrong_official_split_cannot_be_reassigned(self):
        with self.assertRaises(ValueError):
            shared_links({'screen_annotation_test': [{'rico_id': '1', 'sample_id': 'x',
                                                       'official_source_split': 'train'}]}, set())
