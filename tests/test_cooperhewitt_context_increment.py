import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from cooperhewitt_context_increment import endpoint_overlay, reviewed_new_ids, role_context


class MuseumFrozenContextIncrementTests(unittest.TestCase):
    def test_selection_excludes_old_contexts_and_requires_complete_novel_scope(self):
        self.assertEqual(reviewed_new_ids({'01', '02'}, {'01'}, ['02'], 2), {'02'})
        for selected in (['01'], ['01', '02'], ['02', '02'], []):
            with self.assertRaises(ValueError):
                reviewed_new_ids({'01', '02'}, {'01'}, selected, 2)

    def test_overlay_cannot_replace_an_already_resolved_frozen_endpoint(self):
        old = {'endpoints': {'roles': {'effective_entity_ref': {'record_id': 'prior'}}}}
        with self.assertRaises(ValueError):
            endpoint_overlay(old, {}, 'roles', {'record_id': 'new'}, {}, True, [], [])
        old['endpoints']['roles']['effective_entity_ref'] = None
        out = endpoint_overlay(old, {}, 'roles', {'record_id': 'new'}, {'record_id': 'delta'}, False, [], [])
        self.assertIsNone(old['endpoints']['roles']['effective_entity_ref']); self.assertFalse(out['old_context_record_rewritten'])
        self.assertFalse(out['exact_source_name_agrees'])

    def test_source_unresolved_endpoint_needs_separate_archived_delta(self):
        row = {'relationship_id': 'r', 'selected_person_entity_id': None, 'selected_role_entity_id': None,
            'source_participant_original': {'person_id': '01', 'person_name': 'Original Name', 'role_id': '02', 'role_name': 'Artist', 'role_display_name': ''}}
        target = {'sample_id': 'p', 'selected_metadata_original': {'name': 'Original Name'}}
        with self.assertRaises(ValueError):
            role_context(row, {'record_id': 'r'}, {('people', '01'): (target, {'record_id': 'p'})}, {}, [], {})
