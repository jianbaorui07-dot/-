"""Real Vendor null resolution survives cumulative reads without rewriting original contexts."""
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
import build_cooperhewitt_reference_endpoint_increment as producer
import build_cooperhewitt_reference_union_increment as earlier
import cooperhewitt_reference_endpoint_union as reducer
import validate_cooperhewitt_reference_endpoint_increment as auditor
from cooperhewitt_reference_rules import source_ref
from distill_rico_annotation_metadata import digest
from distill_uswds_font_metadata import frozen


class CumulativeRoleEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/cooperhewitt/reference-contexts-004'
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

    @classmethod
    def lookup(cls, rr):
        row, expected = cls.registry[(rr['path'], rr['record_id'], rr['record_sha256'])]
        assert rr == expected and digest(row) == rr['record_sha256']
        return row

    def test_full_independent_audit_and_original_null_are_preserved(self):
        report = auditor.validate(self.output)
        self.assertEqual((report['counts_checked']['new_reference_only_object_contexts'], report['counts_checked']['new_original_participant_role_contexts'], report['counts_checked']['prior_context_endpoint_overlays']), (2, 5, 1))
        before = copy.deepcopy(self.views)
        _, roles, _, _, state = reducer.reference_union([*self.views, (self.current_mf, self.groups)], self.lookup)
        overlay = self.groups['prior-context-endpoint-deltas.jsonl'][0]
        old = self.lookup(overlay['old_role_context_ref'])
        self.assertIsNone(old['endpoints']['roles']['effective_entity_ref'])
        self.assertEqual(state[(old['context_id'], 'roles')]['effective_entity_ref'], overlay['new_effective_entity_ref'])
        self.assertEqual(self.views, before)
        self.assertEqual(len(roles), 126)

    def test_unchanged_repeat_and_earlier_builder_rejection_do_not_modify_any_frozen_output(self):
        folders = [self.output] + [(ROOT / path).parent for key in ('metadata_parent_manifests', 'reference_parent_manifests') for path in self.p[key]]
        paths = [path for folder in folders for path in folder.iterdir()]
        before = {str(path): path.read_bytes() for path in paths}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream): producer.build(self.plan_path, self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_all_parent_views_scripts_and_output_sha_verification')
        with self.assertRaises(ValueError): earlier.inputs(self.plan_path)
        self.assertEqual({path: Path(path).read_bytes() for path in before}, before)

    def test_later_read_keeps_overlay_and_has_no_pending_duplicate_resolution(self):
        _, roles, _, _, effective = reducer.reference_union([*self.views, (self.current_mf, self.groups)], self.lookup)
        entities = {(row['source_entity_kind'], row['source_id_original']): (row, rr) for row, rr in self.entries['entity-metadata.jsonl']}
        participants = {row['relationship_id']: (row, rr) for row, rr in self.entries['participant-links.jsonl']}
        deltas = {(row['old_relationship_id'], row['endpoint_field']): (row, rr) for row, rr in self.entries['participant-endpoint-deltas.jsonl']}
        self.assertEqual(reducer.pending_endpoint_resolutions(roles, effective, entities, participants, deltas), [])
        self.assertEqual(sum(len(value['applied_context_overlay_refs_in_order']) for value in effective.values()), 1)
        self.assertEqual(reducer.endpoint_state_sha256(effective), self.m['effective_endpoint_view_sha256'])

    def test_duplicate_overlay_and_wrong_exact_source_role_target_are_rejected(self):
        overlay = copy.deepcopy(self.groups['prior-context-endpoint-deltas.jsonl'][0])
        extra = ('catalog/distilled/cooperhewitt/reference-contexts-test/manifest.json', {'prior-context-endpoint-deltas.jsonl': [overlay]})
        with self.assertRaises(ValueError): reducer.reference_union([*self.views, (self.current_mf, self.groups), extra], self.lookup)
        changed = copy.deepcopy(self.groups)
        changed['prior-context-endpoint-deltas.jsonl'][0]['new_effective_entity_ref'] = next(rr for row, rr in self.entries['entity-metadata.jsonl'] if row['source_entity_kind'] == 'roles' and row['source_id_original'] == '35236565')
        with self.assertRaises(ValueError): reducer.reference_union([*self.views, (self.current_mf, changed)], self.lookup)

    def test_unqualified_person_or_literal_overlay_grammars_fail_closed(self):
        for kind in ('people', 'literal'):
            changed = copy.deepcopy(self.groups)
            if kind == 'people': changed['prior-context-endpoint-deltas.jsonl'][0]['endpoint_kind'] = 'people'
            else: changed['literal-accession-deltas.jsonl'] = [{'unqualified': True}]
            with self.subTest(kind=kind), self.assertRaises(ValueError): reducer.reference_union([*self.views, (self.current_mf, changed)], self.lookup)

    def test_independent_auditor_rejects_dropped_state_repairs_and_extra_targets(self):
        real = auditor.frozen
        for kind in ('dropped_overlay', 'effective_hash', 'old_state_hash', 'role_label', 'knowledge_ref', 'unknown_field'):
            def changed(path):
                m, groups = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    m, groups = copy.deepcopy(m), copy.deepcopy(groups)
                    if kind == 'dropped_overlay':
                        groups['prior-context-endpoint-deltas.jsonl'] = []
                        m['counts']['prior_context_endpoint_overlays'] = 0
                    elif kind == 'effective_hash': m['effective_endpoint_view_sha256'] = '0' * 64
                    elif kind == 'old_state_hash': m['input_fingerprint']['effective_prior_endpoint_state_sha256'] = '0' * 64
                    elif kind == 'role_label': groups['role-contexts.jsonl'][0]['source_role_display_name_original'] = 'Artist:'
                    elif kind == 'knowledge_ref': groups['object-training-contexts.jsonl'][0]['original_object_knowledge_binding_refs'][0]['knowledge_sample_ref']['record_sha256'] = '0' * 64
                    else: groups['role-contexts.jsonl'][0]['invented_preference_target'] = 'not a source field'
                return m, groups
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed), self.assertRaises((AssertionError, KeyError)):
                auditor.validate(self.output)


if __name__ == '__main__': unittest.main()
