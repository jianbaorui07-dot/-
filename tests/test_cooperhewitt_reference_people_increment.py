"""Real null-biography Client/Printer endpoint overlays preserve every frozen source row."""
import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build_cooperhewitt_reference_people_increment as producer
import cooperhewitt_reference_people_endpoint_union as reducer
import cooperhewitt_reference_endpoint_union as role_only
import validate_cooperhewitt_reference_people_increment as auditor
from cooperhewitt_reference_rules import source_ref
from distill_rico_annotation_metadata import digest
from distill_uswds_font_metadata import frozen


class CumulativePeopleEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/cooperhewitt/reference-contexts-007'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.plan_path = ROOT / cls.m['plan']
        cls.p, cls.entries, cls.views = producer.inputs(cls.plan_path)
        cls.groups = frozen(cls.output / 'manifest.json')[1]
        cls.current_mf = str((cls.output / 'manifest.json').relative_to(ROOT))
        cls.registry = {}
        for file, members in cls.entries.items():
            for row, rr in members: cls.registry[(rr['path'], rr['record_id'], rr['record_sha256'])] = row, rr
        for mf, groups in [*cls.views, (cls.current_mf, cls.groups)]:
            for file, rows in groups.items():
                for row in rows:
                    rr = source_ref(mf, file, row)
                    cls.registry[(rr['path'], rr['record_id'], rr['record_sha256'])] = row, rr
        cls.entities = {(row['source_entity_kind'], row['source_id_original']): (row, rr) for row, rr in cls.entries['entity-metadata.jsonl']}
        cls.participants = {row['relationship_id']: (row, rr) for row, rr in cls.entries['participant-links.jsonl']}
        cls.deltas = {(row['old_relationship_id'], row['endpoint_field']): (row, rr) for row, rr in cls.entries['participant-endpoint-deltas.jsonl']}

    @classmethod
    def lookup(cls, rr):
        row, expected = cls.registry[(rr['path'], rr['record_id'], rr['record_sha256'])]
        assert rr == expected and digest(row) == rr['record_sha256']
        return row

    def test_complete_independent_audit_keeps_old_nulls_and_all_source_field_holds(self):
        report = auditor.validate(self.output)
        self.assertEqual((report['counts_checked']['new_reference_only_object_contexts'], report['counts_checked']['new_original_participant_role_contexts'], report['counts_checked']['prior_people_endpoint_overlays']), (3, 9, 3))
        before = copy.deepcopy(self.views)
        _, roles, _, _, state = reducer.reference_union([*self.views, (self.current_mf, self.groups)], self.lookup)
        for overlay in self.groups['prior-context-endpoint-deltas.jsonl']:
            old = self.lookup(overlay['old_role_context_ref']); source = self.lookup(old['original_participant_ref'])
            self.assertIsNone(source['selected_person_entity_id'])
            self.assertIsNone(old['endpoints']['people']['effective_entity_ref'])
            self.assertEqual(state[(old['context_id'], 'people')]['effective_entity_ref'], overlay['new_effective_entity_ref'])
            self.assertEqual(overlay['profile_original_knowledge_binding_refs'], [])
            self.assertEqual(overlay['profile_provenance_only_field_hold_refs'], [])
            reducer.require_original_null_profile(self.lookup(overlay['new_effective_entity_ref']))
        self.assertEqual(self.views, before)
        self.assertEqual(len(roles), 150)
        self.assertEqual(sum(len(r['original_object_provenance_only_field_hold_refs']) for r in self.groups['object-training-contexts.jsonl']), 2)

    def test_repeat_preserves_every_frozen_source_output_and_previous_adapter_script(self):
        folders = [self.output] + [(ROOT / path).parent for key in ('metadata_parent_manifests', 'reference_parent_manifests') for path in self.p[key]]
        paths = [path for folder in folders for path in folder.iterdir()] + [ROOT / 'scripts/cooperhewitt_reference_endpoint_union.py', ROOT / 'scripts/build_cooperhewitt_reference_endpoint_increment.py', ROOT / 'scripts/validate_cooperhewitt_reference_endpoint_increment.py']
        before = {str(path): path.read_bytes() for path in paths}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream): producer.build(self.plan_path, self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_all_parent_views_scripts_and_output_sha_verification')
        _, roles, _, _, state = role_only.reference_union(self.views, self.lookup)
        with self.assertRaisesRegex(ValueError, 'separately qualified extension'):
            role_only.pending_endpoint_resolutions(roles, state, self.entities, self.participants, self.deltas)
        with self.assertRaises(ValueError): role_only.reference_union([*self.views, (self.current_mf, self.groups)], self.lookup)
        self.assertEqual({path: Path(path).read_bytes() for path in before}, before)

    def test_later_view_consumes_three_people_and_one_vendor_overlay_once(self):
        _, roles, _, _, state = reducer.reference_union([*self.views, (self.current_mf, self.groups)], self.lookup)
        self.assertEqual(reducer.pending_endpoint_resolutions(roles, state, self.entities, self.participants, self.deltas), [])
        self.assertEqual(sum(len(v['applied_context_overlay_refs_in_order']) for v in state.values()), 4)
        self.assertEqual(reducer.endpoint_state_sha256(state), self.m['effective_endpoint_view_sha256'])
        _, later_roles, _, _, later = reducer.reference_union([*self.views, (self.current_mf, self.groups), ('catalog/distilled/cooperhewitt/reference-contexts-later/manifest.json', {})], self.lookup)
        self.assertEqual(later, state)
        self.assertEqual(reducer.pending_endpoint_resolutions(later_roles, later, self.entities, self.participants, self.deltas), [])

    def test_replayed_people_and_vendor_overlays_are_rejected(self):
        vendor = next(rows['prior-context-endpoint-deltas.jsonl'][0] for _, rows in self.views if rows.get('prior-context-endpoint-deltas.jsonl'))
        for row in [*self.groups['prior-context-endpoint-deltas.jsonl'], vendor]:
            extra = ('catalog/distilled/cooperhewitt/reference-contexts-later/manifest.json', {'prior-context-endpoint-deltas.jsonl': [copy.deepcopy(row)]})
            with self.subTest(kind=row['endpoint_kind']), self.assertRaises(ValueError):
                reducer.reference_union([*self.views, (self.current_mf, self.groups), extra], self.lookup)

    def test_wrong_typed_ids_and_wrong_source_delta_cannot_resolve_an_old_null(self):
        for kind in ('wrong_kind', 'wrong_id', 'wrong_delta', 'nonboolean', 'invented_binding'):
            g = copy.deepcopy(self.groups); row = g['prior-context-endpoint-deltas.jsonl'][0]
            if kind == 'wrong_kind': row['new_effective_entity_ref'] = self.entities[('roles', '35236667')][1]
            elif kind == 'wrong_id': row['new_effective_entity_ref'] = self.entities[('people', '18061679')][1]
            elif kind == 'wrong_delta': row['separate_source_endpoint_delta_ref'] = g['prior-context-endpoint-deltas.jsonl'][1]['separate_source_endpoint_delta_ref']
            elif kind == 'nonboolean': row['exact_source_name_agrees'] = 1
            else: row['profile_original_knowledge_binding_refs'] = self.groups['role-contexts.jsonl'][0]['profile_original_knowledge_binding_refs'] or [{'invented': True}]
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                reducer.reference_union([*self.views, (self.current_mf, g)], self.lookup)

    def test_empty_missing_nonempty_and_held_profile_fields_do_not_become_source_nulls(self):
        original = self.lookup(self.groups['prior-context-endpoint-deltas.jsonl'][0]['new_effective_entity_ref'])
        for kind in ('empty', 'missing', 'nonempty', 'held', 'null_hash', 'wrong_pointer'):
            target = copy.deepcopy(original); f = target['source_knowledge_field_refs'][0]
            if kind == 'empty': f['null_or_empty_value_original'] = ''
            elif kind == 'missing': target['source_knowledge_field_refs'] = []
            elif kind == 'nonempty': f['knowledge_sample_id'] = 'an-existing-biography-is-not-a-null'
            elif kind == 'held': f['field_scope_hold_id'] = 'an-existing-hold-is-not-a-null'
            elif kind == 'null_hash': f['source_provenance']['decoded_value_sha256'] = digest('')
            else: f['source_provenance']['json_pointer'] = '/biography_75_words'
            with self.subTest(kind=kind), self.assertRaises(ValueError): reducer.require_original_null_profile(target)
            with self.subTest(independent_kind=kind), self.assertRaises(AssertionError): auditor.independent_null_biography(target)

    def test_nonempty_literal_overlay_grammar_stays_outside_this_extension(self):
        g = copy.deepcopy(self.groups); g['literal-accession-deltas.jsonl'] = [{'unqualified': True}]
        with self.assertRaises(ValueError): reducer.reference_union([*self.views, (self.current_mf, g)], self.lookup)

    def test_independent_auditor_rejects_coherent_overlay_drop_and_role_profile_state_mutations(self):
        real = auditor.frozen
        for kind in ('dropped_overlay', 'effective_hash', 'old_state_hash', 'profile_ref', 'overlay_kind', 'name_boolean', 'unknown_role_field', 'held_description_target', 'missing_script'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    m, g = copy.deepcopy(m), copy.deepcopy(g)
                    if kind == 'dropped_overlay':
                        g['prior-context-endpoint-deltas.jsonl'].pop(); m['counts']['prior_context_endpoint_overlays'] = 2; m['counts']['prior_people_endpoint_overlays'] = 2
                    elif kind == 'effective_hash': m['effective_endpoint_view_sha256'] = '0' * 64
                    elif kind == 'old_state_hash': m['input_fingerprint']['effective_prior_endpoint_state_sha256'] = '0' * 64
                    elif kind == 'profile_ref': g['prior-context-endpoint-deltas.jsonl'][0]['profile_original_knowledge_binding_refs'] = [{'invented': True}]
                    elif kind == 'overlay_kind': g['prior-context-endpoint-deltas.jsonl'][0]['endpoint_kind'] = 'roles'
                    elif kind == 'name_boolean': g['prior-context-endpoint-deltas.jsonl'][0]['exact_source_name_agrees'] = 1
                    elif kind == 'unknown_role_field': g['role-contexts.jsonl'][0]['human_vote'] = 1
                    elif kind == 'held_description_target': g['object-training-contexts.jsonl'][0]['original_object_knowledge_binding_refs'] = [{'full_held_description': 'should not be materialized'}]
                    else: m['input_fingerprint']['scripts'].pop('cooperhewitt_reference_people_endpoint_union.py')
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed), self.assertRaises((AssertionError, KeyError)):
                auditor.validate(self.output)


if __name__ == '__main__': unittest.main()
