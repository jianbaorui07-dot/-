"""Real Greeting card/booklet source types, old-source reuse and whole quoted-biography hold."""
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
import distill_cooperhewitt_typed_increment as producer
import distill_cooperhewitt_increment as old_producer
import validate_cooperhewitt_typed_increment as auditor
import validate_cooperhewitt_increment as old_auditor
from distill_uswds_font_metadata import frozen


class SourceTypedMuseumIncrementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/cooperhewitt/poster-metadata-012'
        cls.m, cls.g = frozen(cls.output / 'manifest.json')
        cls.plan = ROOT / cls.m['plan']; cls.p = json.loads(cls.plan.read_bytes())

    def test_full_independent_source_audit_keeps_actual_types_separate_from_folder_name(self):
        report = auditor.validate(self.output)
        self.assertTrue(report['all_original_type_namespace_rows_exact_ID_name_joins_and_separate_type_counts_checked'])
        self.assertEqual(report['counts_checked']['new_object_types_original_counts'], {'Greeting card': 1, 'booklet': 1})
        self.assertEqual(report['counts_checked']['new_type_definitions'], 2)
        self.assertEqual(report['counts_checked']['new_unique_original_knowledge_samples'], 4)
        self.assertEqual(report['counts_checked']['provenance_only_field_scope_holds'], 1)
        by_id = {r['sample_id']: r for r in self.g['entity-metadata.jsonl']}
        for row in self.g['object-type-links.jsonl']:
            obj, typ = by_id[row['object_entity_id']], by_id[row['type_entity_id']]
            self.assertEqual(obj['selected_metadata_original']['type_id'], typ['source_id_original'])
            self.assertEqual(obj['selected_metadata_original']['type'], typ['selected_metadata_original']['name'])
            self.assertNotEqual(obj['selected_metadata_original']['type'], 'poster')

    def test_whole_interview_biography_stays_held_without_extracting_adjacent_prose(self):
        p, sources, *_ = producer.inputs(self.plan)
        biography = json.loads(sources['people/180/416/75/18041675.json'])['biography']
        self.assertIn('In a 2006 interview for Print Magazine', biography)
        self.assertEqual(len(self.g['field-scope-holds.jsonl']), 1)
        for entry in self.m['outputs']:
            self.assertNotIn(biography, (self.output / entry['path']).read_text())
        person = next(r for r in self.g['entity-metadata.jsonl'] if r['source_entity_kind'] == 'people')
        field = person['source_knowledge_field_refs'][0]
        self.assertIsNone(field['knowledge_sample_id']); self.assertIsNotNone(field['field_scope_hold_id'])
        self.assertFalse(self.g['field-scope-holds.jsonl'][0]['full_field_text_materialized_as_training_knowledge'])
        self.assertEqual(self.m['new_independent_designs'], 0)

    def test_repeat_preserves_all_old_outputs_scripts_and_previously_held_small_candidate_bytes(self):
        folders = [self.output] + [(ROOT / p).parent for p in self.m['input_fingerprint']['frozen_ancestor_manifests']]
        paths = [p for d in folders for p in d.iterdir()]
        paths += [ROOT / 'scripts/distill_cooperhewitt_increment.py', ROOT / 'scripts/validate_cooperhewitt_increment.py']
        paths += [ROOT / entry['source_cache'] / entry['git_blob_sha'] for entry in self.p['promoted_earlier_unselected_small_metadata_candidates']]
        before = {str(p): p.read_bytes() for p in paths}; stream = io.StringIO()
        with contextlib.redirect_stdout(stream): producer.build(self.plan, self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_ancestry_prior_script_and_output_sha_verification')
        self.assertEqual({p: Path(p).read_bytes() for p in before}, before)
        self.assertEqual(sum(e['bytes'] for e in self.p['promoted_earlier_unselected_small_metadata_candidates']), 15205)

    def test_frozen_poster_only_adapter_and_auditor_still_reject_new_type_namespace(self):
        with self.assertRaisesRegex(ValueError, 'Only original objects/people/new roles'): old_producer.inputs(self.plan)
        with self.assertRaises(AssertionError): old_auditor.validate(self.output)

    def test_independent_auditor_rejects_type_join_namespace_hold_and_count_mutations(self):
        real = auditor.frozen
        for kind in ('wrong_type_ref', 'type_name_case', 'poster_reclassification', 'dropped_type_row', 'held_biography_target', 'original_types_count', 'publisher_iterations_as_designs', 'raw_image_permission'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    m, g = copy.deepcopy(m), copy.deepcopy(g)
                    if kind == 'wrong_type_ref': g['object-type-links.jsonl'][0]['type_entity_ref'] = g['object-type-links.jsonl'][1]['type_entity_ref']
                    elif kind == 'type_name_case': next(r for r in g['entity-metadata.jsonl'] if r['source_entity_kind'] == 'types')['selected_metadata_original']['name'] = 'greeting card'
                    elif kind == 'poster_reclassification': next(r for r in g['entity-metadata.jsonl'] if r['source_entity_kind'] == 'objects')['selected_metadata_original']['type'] = 'poster'
                    elif kind == 'dropped_type_row':
                        g['entity-metadata.jsonl'] = [r for r in g['entity-metadata.jsonl'] if r['source_id_original'] != '35285127']; m['counts']['new_type_definitions'] = 1
                    elif kind == 'held_biography_target': next(r for r in g['entity-metadata.jsonl'] if r['source_entity_kind'] == 'people')['source_knowledge_field_refs'][0]['knowledge_sample_id'] = g['original-knowledge.jsonl'][0]['sample_id']
                    elif kind == 'original_types_count': m['counts']['new_object_types_original_counts'] = {'poster': 2}
                    elif kind == 'publisher_iterations_as_designs': m['new_independent_designs'] = 500
                    else: g['image-locators.jsonl'][0]['image_rights_granted_by_metadata_license'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed), self.assertRaises((AssertionError, KeyError)):
                auditor.validate(self.output)

    def test_duplicate_or_missing_selected_type_IDs_are_rejected_before_new_output(self):
        real = Path.read_text
        for selected in (['35285127', '35285127'], ['35285127'], ['35285127', '35247571', 'not-an-original-ID']):
            def wrong(path, *args, **kwargs):
                text = real(path, *args, **kwargs)
                if path.resolve() == self.plan.resolve():
                    p = json.loads(text); p['selected_new_type_ids'] = selected; return json.dumps(p)
                return text
            with self.subTest(selected=selected), patch.object(Path, 'read_text', wrong), self.assertRaises(ValueError): producer.inputs(self.plan)


if __name__ == '__main__': unittest.main()
