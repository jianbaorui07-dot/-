"""Typed metadata and a whole-profile hold stay traced through the cumulative context graph."""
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
import validate_cooperhewitt_reference_typed_increment as auditor
import validate_cooperhewitt_reference_people_increment as old_auditor
from distill_uswds_font_metadata import frozen


class TypedMetadataContextAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/cooperhewitt/reference-contexts-010'
        cls.m, cls.g = frozen(cls.output / 'manifest.json')
        cls.plan = ROOT / cls.m['plan']; cls.p = json.loads(cls.plan.read_bytes())

    def test_full_independent_typed_source_context_graph_and_profile_hold(self):
        report = auditor.validate(self.output)
        self.assertTrue(report['original_object_type_links_and_profile_holds_checked_through_typed_metadata_validator'])
        self.assertEqual((report['counts_checked']['new_reference_only_object_contexts'], report['counts_checked']['new_original_participant_role_contexts'], report['counts_checked']['new_profile_field_hold_refs']), (2, 5, 1))
        role = next(r for r in self.g['role-contexts.jsonl'] if r['source_person_id_original'] == '18041675')
        self.assertEqual(role['profile_original_knowledge_binding_refs'], [])
        self.assertEqual(len(role['profile_provenance_only_field_hold_refs']), 1)
        self.assertEqual(role['profile_provenance_only_field_hold_refs'][0]['source_manifest'], 'catalog/distilled/cooperhewitt/poster-metadata-012/manifest.json')
        self.assertEqual(self.m['cumulative_view_counts']['accepted_context_endpoint_overlays_consumed'], 9)
        self.assertEqual(self.m['new_unique_original_knowledge_samples'], 0)

    def test_old_context_auditor_does_not_claim_typed_metadata_schema_support(self):
        with self.assertRaises(AssertionError): old_auditor.validate(self.output)

    def test_unchanged_producer_repeat_preserves_all_prior_and_current_source_references(self):
        folders = [self.output] + [(ROOT / p).parent for key in ('metadata_parent_manifests', 'reference_parent_manifests') for p in self.p[key]]
        before = {str(p): p.read_bytes() for d in folders for p in d.iterdir()}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream): producer.build(self.plan, self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_all_parent_views_scripts_and_output_sha_verification')
        self.assertEqual({p: Path(p).read_bytes() for p in before}, before)

    def test_independent_auditor_rejects_wrong_type_links_hold_promotion_and_state_repairs(self):
        real = auditor.frozen
        for kind in ('other_object_type_link', 'type_link_hash', 'missing_profile_hold', 'wrong_profile_knowledge', 'extra_type_class', 'effective_state', 'pixel_ready'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    m, g = copy.deepcopy(m), copy.deepcopy(g)
                    role = next(r for r in g['role-contexts.jsonl'] if r['source_person_id_original'] == '18041675')
                    if kind == 'other_object_type_link': g['object-training-contexts.jsonl'][0]['original_object_type_link_refs'] = g['object-training-contexts.jsonl'][1]['original_object_type_link_refs']
                    elif kind == 'type_link_hash': g['object-training-contexts.jsonl'][0]['original_object_type_link_refs'][0]['record_sha256'] = '0' * 64
                    elif kind == 'missing_profile_hold': role['profile_provenance_only_field_hold_refs'] = []; m['counts']['new_profile_field_hold_refs'] = 0
                    elif kind == 'wrong_profile_knowledge': role['profile_original_knowledge_binding_refs'] = g['object-training-contexts.jsonl'][0]['original_object_knowledge_binding_refs']
                    elif kind == 'extra_type_class': g['object-training-contexts.jsonl'][0]['reclassified_source_type'] = 'poster'
                    elif kind == 'effective_state': m['effective_endpoint_view_sha256'] = '0' * 64
                    else: g['object-training-contexts.jsonl'][0]['image_bytes_available_or_pixel_training_ready'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed), self.assertRaises((AssertionError, KeyError)):
                auditor.validate(self.output)


if __name__ == '__main__': unittest.main()
