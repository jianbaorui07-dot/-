import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from cooperhewitt_increment import endpoint_resolution, knowledge_identity, matching_hold, record_ref, unique_index
from distill_rico_annotation_metadata import digest


class MuseumIncrementScopeTests(unittest.TestCase):
    def test_exact_quoted_field_hold_does_not_spread_to_other_fields(self):
        value = 'MoMA, P.S. 1: quoted statement'
        holds = [{'source_path': 'people/1.json', 'json_pointer': '/biography', 'decoded_value_sha256': digest(value),
                  'minimal_origin_evidence': 'MoMA, P.S. 1:', 'source_text_or_original_field_rewritten': False}]
        self.assertIs(matching_hold('people/1.json', 'biography', value, holds), holds[0])
        self.assertIsNone(matching_hold('people/2.json', 'biography', value, holds))
        with self.assertRaises(ValueError):
            matching_hold('people/1.json', 'biography', value + ' changed', holds)

    def test_knowledge_identity_uses_exact_decoded_text_and_fixed_source(self):
        k = knowledge_identity('repo', 'rev', 'café\nline')
        self.assertNotEqual(k, knowledge_identity('repo', 'rev', 'cafe\nline'))
        self.assertNotEqual(k, knowledge_identity('repo', 'other', 'café\nline'))
        self.assertNotEqual(k, knowledge_identity('repo', 'rev', 'café line'))
        with self.assertRaises(ValueError):
            knowledge_identity('repo', 'rev', '')

    def test_duplicate_frozen_id_is_rejected_instead_of_overwriting_a_prior_record(self):
        r = {'sample_id': 'one', 'id': '01'}
        ref = record_ref('catalog/m/manifest.json', 'e.jsonl', r)
        self.assertEqual(ref['record_sha256'], digest(r))
        with self.assertRaises(ValueError):
            unique_index([(r, ref), (dict(r, id='1'), ref)], lambda x: x['sample_id'])

    def test_endpoint_delta_is_exact_id_and_cannot_rewrite_an_existing_endpoint(self):
        old = {'relationship_id': 'link', 'selected_role_entity_id': None,
               'source_participant_original': {'role_id': '01'}}
        target = {'sample_id': 'role', 'source_entity_kind': 'roles', 'source_id_original': '01'}
        delta = endpoint_resolution(old, {'record_sha256': digest(old)}, 'selected_role_entity_id', target, {'record_sha256': digest(target)})
        self.assertIsNone(old['selected_role_entity_id']); self.assertFalse(delta['old_record_or_original_role_rewritten'])
        for t in (dict(target, source_id_original='1'), dict(target, source_entity_kind='people')):
            with self.assertRaises(ValueError):
                endpoint_resolution(old, {}, 'selected_role_entity_id', t, {})
        with self.assertRaises(ValueError):
            endpoint_resolution(dict(old, selected_role_entity_id='old'), {}, 'selected_role_entity_id', target, {})
