import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_rico_train_context import project, relationships


class RicoTrainContextTests(unittest.TestCase):
    def test_exact_selection_keeps_original_positions_ids_and_source_text(self):
        raw = [{'screen_id': '1', 'screen_annotation': 'Unselected raw label'},
               {'screen_id': '001', 'screen_annotation': 'Run a command; source text only.  '}]
        contexts, refs, stats = project('screen-annotation-train', raw, {'001': ['task-one']})
        self.assertEqual(len(contexts), 1)
        self.assertEqual(contexts[0]['source_original'], raw[1])
        self.assertEqual(contexts[0]['source_row'], 1)
        self.assertEqual(contexts[0]['official_source_split'], 'train')
        self.assertFalse(contexts[0]['uicrit_split_reassigned_from_context'])
        self.assertIsNone(refs['1']['materialized_context_sample_id'])
        self.assertNotEqual(refs['1']['source_row_sha256'], refs['001']['source_row_sha256'])
        self.assertEqual(stats['source_screen_rows'], 2)

    def test_empty_screens_duplicates_and_geometry_are_preserved(self):
        e = {'xmin': -0.1, 'ymin': 0.5, 'xmax': 1.1, 'ymax': 0.5, 'label': 'ORIGINAL:LABEL'}
        rows = [{'screen_id': 2, 'screen_elements': []}, {'screen_id': 3, 'screen_elements': [e, e]}]
        contexts, refs, stats = project('rico-semantics-train', rows, {'2': ['task-a'], '3': ['task-b']})
        self.assertTrue(contexts[0]['empty_semantic_screen_retained'])
        self.assertEqual(contexts[1]['source_original'], rows[1])
        index = contexts[1]['semantic_element_index']
        self.assertIsNone(index[0]['duplicate_of_first_source_index'])
        self.assertEqual(index[1]['duplicate_of_first_source_index'], 0)
        self.assertIn('bbox_outside_normalized_canvas', index[0]['geometry_flags'])
        self.assertIn('bbox_zero_area', index[0]['geometry_flags'])
        self.assertFalse(contexts[1]['image_conditioned_training_ready'])
        self.assertEqual(stats['source_element_occurrences'], 2)

    def test_duplicate_and_non_exact_ids_fail(self):
        for rows in [[{'screen_id': True, 'screen_annotation': ''}], [{'screen_id': ' 1', 'screen_annotation': ''}], [{'screen_id': '1', 'screen_annotation': ''}] * 2]:
            with self.assertRaises(ValueError):
                project('screen-annotation-train', rows, {})

    def test_cross_source_and_same_source_split_conflicts_remain_explicit(self):
        train = {'screen_annotation_train': {'1': {'source_row': 0}, '2': {'source_row': 1}}, 'rico_semantics_train': {'2': {'source_row': 0}}}
        prior = {'rico_semantics_test': [{'rico_id': '1', 'sample_id': 'test-one', 'official_source_split': 'test'}],
                 'screen_annotation_valid': [{'rico_id': '1', 'sample_id': 'valid-one', 'official_source_split': 'valid'}],
                 'uicrit_ratings': [{'rico_id': '1', 'sample_id': 'rating', 'official_source_split': None}]}
        links = {r['rico_id']: r for r in relationships(train, prior, {'1'}, {'1': ['existing-task']})}
        self.assertTrue(links['1']['cross_source_train_evaluation_overlap'])
        self.assertTrue(links['1']['same_source_train_evaluation_conflict'])
        self.assertIsNone(links['1']['official_split_by_source']['uicrit_ratings'])
        self.assertEqual(links['1']['uicrit_source_task_sample_ids'], ['existing-task'])
        self.assertFalse(links['2']['cross_source_train_evaluation_overlap'])
        self.assertFalse(links['2']['prior_shared_id_record_updated'])
        with self.assertRaises(ValueError):
            relationships(train, {'rico_semantics_test': [{'rico_id': '1', 'sample_id': 'wrong', 'official_source_split': 'train'}]}, set(), {})
