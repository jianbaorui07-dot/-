import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_rico_iconnet_context import coordinate_associations, link_delta, project
from distill_rico_annotation_metadata import digest


class RicoIconnetContextTests(unittest.TestCase):
    def element(self, label='ICON_X', xmax=0.8):
        return {'xmin': 0.1, 'ymin': 0.2, 'xmax': xmax, 'ymax': 0.6, 'label': label}
    def semantic(self, sid, label, box=None):
        e = self.element(label)
        return {'sample_id': sid, 'rico_id': '1', 'bbox_original_normalized_xyxy': box or [0.1, 0.2, 0.8, 0.6],
                'source_element_original': e, 'source_element_sha256': digest(e), 'official_source_split': 'val'}

    def test_exact_bbox_pair_keeps_labels_and_nearby_box_is_excluded(self):
        raw = {'val': [{'screen_id': '1', 'screen_elements': [self.element()]}], 'test': []}
        contexts = {'val': project('val', raw['val'], {'1': ['existing-task']})[0], 'test': []}
        semantic = [self.semantic('exact', 'ICON_X:CLOSE'), self.semantic('nearby', 'ICON_X:OTHER', [0.1, 0.2, 0.8000000001, 0.6])]
        associations, labels, counts = coordinate_associations(raw, semantic, contexts)
        self.assertEqual(len(associations), 1)
        self.assertEqual(associations[0]['prior_semantic_annotation_sample_id'], 'exact')
        self.assertEqual(labels[0]['source_label_original'], 'ICON_X')
        self.assertEqual(labels[0]['context_specific_semantic_label_candidate_occurrences'], {'ICON_X:CLOSE': 1})
        self.assertFalse(labels[0]['label_name_is_universal_function_mapping'])
        self.assertFalse(associations[0]['source_annotation_identity_or_pixels_verified'])
        self.assertEqual(contexts['val'][0]['source_element_index'][0]['exact_bbox_semantic_association_ids'], [associations[0]['association_id']])

    def test_every_multiple_candidate_is_retained_with_ambiguity_flag(self):
        raw = {'val': [{'screen_id': '1', 'screen_elements': [self.element()]}], 'test': []}
        associations, labels, counts = coordinate_associations(raw, [self.semantic('a', 'ICON_X:CLOSE'), self.semantic('b', 'ICON_X:DELETE_TEXT')], {'val': [], 'test': []})
        self.assertEqual({r['prior_semantic_annotation_sample_id'] for r in associations}, {'a', 'b'})
        self.assertTrue(all(r['multiple_semantic_candidates_for_source_element'] for r in associations))
        self.assertEqual(counts['multiple_semantic_candidate_source_elements'], 1)
        self.assertEqual(counts['semantic_candidate_association_records'], 2)

    def test_screen_ids_and_source_element_positions_are_not_collapsed(self):
        e = self.element()
        raw = {'val': [{'screen_id': '1', 'screen_elements': [e, e]}, {'screen_id': '001', 'screen_elements': [e]}], 'test': []}
        contexts, refs, stats = project('val', raw['val'], {'1': ['task']})
        associations, labels, counts = coordinate_associations(raw, [self.semantic('a', 'ICON_X:CLOSE')], {'val': contexts, 'test': []})
        self.assertEqual(len(associations), 2)
        self.assertEqual(len({r['association_id'] for r in associations}), 2)
        self.assertIsNone(refs['001']['materialized_context_sample_id'])
        self.assertEqual(contexts[0]['source_element_index'][1]['duplicate_of_first_source_index'], 0)

    def test_empty_screens_and_split_boundaries_are_preserved(self):
        contexts, refs, counts = project('test', [{'screen_id': '2', 'screen_elements': []}], {'2': ['task']})
        self.assertTrue(contexts[0]['empty_screen_retained'])
        self.assertEqual(contexts[0]['official_source_split'], 'test')
        self.assertFalse(contexts[0]['semantic_function_inferred_from_icon_label_name'])
        with self.assertRaises(ValueError): project('train', [], {})
        with self.assertRaises(ValueError): project('val', [{'screen_id': True, 'screen_elements': []}], {})

    def test_grouping_train_and_null_task_roles_survive_new_iconnet_delta(self):
        new = {'val': {'1': {'source_row': 0}}, 'test': {}}
        old = {'rico_grouping_test': {'1': {'source_locator': {'source_row': 4}}}, 'screen_annotation_train': {'1': {'source_locator': {'source_row': 5}}}, 'uicrit_ratings': {'1': {'sample_ids': ['rating']}}}
        splits = {'rico_grouping_test': 'test', 'screen_annotation_train': 'train', 'uicrit_ratings': None}
        row = link_delta(new, old, splits, {'1'}, {'1': ['task']})[0]
        self.assertTrue(row['cross_source_validation_test_overlap'])
        self.assertTrue(row['cross_source_train_evaluation_overlap'])
        self.assertIsNone(row['official_split_by_source']['uicrit_ratings'])
        self.assertEqual(row['official_split_by_source']['rico_iconnet_val'], 'val')
        self.assertFalse(row['source_split_reassigned'])
