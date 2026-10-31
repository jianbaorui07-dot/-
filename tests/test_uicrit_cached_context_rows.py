import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from uicrit_cached_context_rows import project_row


def spec(key='rico-semantics-train'):
    path = 'train.csv' if key == 'screen-annotation-train' else 'data/' + ('semantics/train' if key == 'rico-semantics-train' else key.removeprefix('rico-').replace('-', '/')) + '.json'
    return {'key': key, 'repo': 'source/repo', 'revision': 'fixed', 'annotation_path': path,
            'data_license': 'CC-BY-4.0' if key == 'screen-annotation-train' else 'CC-BY-SA-4.0'}


class CachedOriginalContextTests(unittest.TestCase):
    def test_serialized_label_remains_original_data_without_grammar_inference(self):
        raw = {'screen_id': '0012', 'screen_annotation': '[source actions; unknown coordinate units]'}
        row = project_row(spec('screen-annotation-train'), 47, raw, ['task-1'])
        self.assertEqual(row['source_original'], raw); self.assertEqual(row['rico_id'], '0012')
        self.assertEqual(row['source_row'], 47); self.assertIsNone(row['semantic_element_index'])
        self.assertFalse(row['serialized_screen_annotation_grammar_or_units_inferred'])

    def test_empty_semantic_source_and_integer_identity_are_preserved(self):
        raw = {'screen_id': 12, 'screen_elements': []}; row = project_row(spec(), 8, raw, [])
        self.assertEqual(row['source_original']['screen_id'], 12); self.assertEqual(row['rico_id'], '12')
        self.assertTrue(row['empty_semantic_screen_retained']); self.assertEqual(row['semantic_element_index'], [])

    def test_duplicate_elements_zero_area_and_source_order_remain_original(self):
        e = {'xmin': 0.1, 'ymin': 0.2, 'xmax': 0.1, 'ymax': 0.4, 'label': 'GROUP'}
        raw = {'screen_id': '12', 'screen_elements': [e, copy.deepcopy(e)]}; before = copy.deepcopy(raw)
        row = project_row(spec('rico-grouping-val'), 9, raw, ['task-1'])
        self.assertEqual(raw, before); self.assertEqual(row['official_source_split'], 'val')
        self.assertIn('bbox_zero_area', row['source_element_index'][0]['geometry_flags'])
        self.assertEqual(row['source_element_index'][1]['duplicate_of_first_source_index'], 0)
        self.assertFalse(row['group_membership_or_control_label_pairings_inferred'])

    def test_icon_label_is_not_converted_to_semantic_function_or_pixel_proof(self):
        raw = {'screen_id': '12', 'screen_elements': [{'xmin': -0.1, 'ymin': 0, 'xmax': 0.2, 'ymax': 1.1, 'label': 'ICON_X'}]}
        row = project_row(spec('rico-iconnet-test'), 3, raw, ['task-1'])
        self.assertFalse(row['semantic_function_inferred_from_icon_label_name'])
        self.assertIn('bbox_outside_normalized_canvas', row['source_element_index'][0]['geometry_flags'])
        self.assertFalse(row['visual_context_available']); self.assertFalse(row['image_conditioned_training_ready'])

    def test_unreviewed_source_fields_and_null_serialized_labels_are_rejected(self):
        for s, raw in [(spec(), {'screen_id': '12', 'screen_elements': [], 'pair_id': 3}),
                       (spec('screen-annotation-train'), {'screen_id': '12', 'screen_annotation': None})]:
            with self.assertRaises(ValueError):
                project_row(s, 0, raw, [])
