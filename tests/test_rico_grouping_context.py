import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_rico_grouping_context import link_delta, project


class RicoGroupingContextTests(unittest.TestCase):
    def test_group_label_is_original_region_not_pair_or_membership(self):
        e = {'xmin': 0.1, 'ymin': 0.2, 'xmax': 0.7, 'ymax': 0.5, 'label': 'GROUP'}
        rows = [{'screen_id': '001', 'screen_elements': [e, e]}, {'screen_id': '1', 'screen_elements': []}]
        contexts, refs, counts = project('val', rows, {'001': ['source-task'], '1': ['other-task']})
        self.assertEqual(contexts[0]['source_original'], rows[0])
        self.assertEqual(contexts[0]['source_element_index'][1]['duplicate_of_first_source_index'], 0)
        self.assertFalse(contexts[0]['explicit_source_element_pairing_fields_available'])
        self.assertFalse(contexts[0]['group_membership_or_control_label_pairings_inferred'])
        self.assertTrue(contexts[1]['empty_screen_retained'])
        self.assertNotEqual(refs['1']['source_row_sha256'], refs['001']['source_row_sha256'])
        self.assertEqual(counts['source_label_counts'], {'GROUP': 2})

    def test_unselected_contexts_not_emitted_but_locators_and_flags_retained(self):
        e = {'xmin': -0.1, 'ymin': 1, 'xmax': 1.1, 'ymax': 1, 'label': 'LABEL'}
        contexts, refs, counts = project('test', [{'screen_id': '2', 'screen_elements': [e]}], {})
        self.assertEqual(contexts, [])
        self.assertIsNone(refs['2']['materialized_context_sample_id'])
        self.assertEqual(counts['geometry_flag_counts'], {'bbox_outside_normalized_canvas': 1, 'bbox_zero_area': 1})
        with self.assertRaises(ValueError): project('train', [], {})
        with self.assertRaises(ValueError): project('val', [{'screen_id': '2', 'screen_elements': []}] * 2, {})
        with self.assertRaises(ValueError): project('val', [{'screen_id': '2', 'screen_elements': [{**e, 'pair_id': 1}]}], {})

    def test_split_and_existing_context_references_are_not_promoted(self):
        grouping = {'val': {'1': {'source_row': 0}}, 'test': {'2': {'source_row': 1}}}
        previous = {'screen_annotation_train': {'1': {'source_locator': {'materialized_context_sample_id': 'existing-context'}}}, 'uicrit_ratings': {'1': {'sample_ids': ['rating']}}, 'rico_semantics_val': {'2': {'sample_ids': ['prior-val']}}}
        splits = {'screen_annotation_train': 'train', 'uicrit_ratings': None, 'rico_semantics_val': 'val'}
        links = {r['rico_id']: r for r in link_delta(grouping, previous, splits, {'1'}, {'1': ['source-task']})}
        self.assertTrue(links['1']['cross_source_train_evaluation_overlap'])
        self.assertIsNone(links['1']['official_split_by_source']['uicrit_ratings'])
        self.assertEqual(links['1']['prior_source_annotation_refs']['screen_annotation_train']['source_locator']['materialized_context_sample_id'], 'existing-context')
        self.assertTrue(links['2']['cross_source_validation_test_overlap'])
        self.assertFalse(links['2']['source_split_reassigned'])
