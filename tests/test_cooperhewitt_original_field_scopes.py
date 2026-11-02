"""Actual independent-source prefix reuse never clears the original held field or quoted-author holds."""
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import distill_cooperhewitt_typed_increment as metadata_producer
import build_cooperhewitt_reference_completion_increment as context_producer
import validate_cooperhewitt_typed_increment as frozen_metadata_auditor
import validate_cooperhewitt_reference_completion_increment as frozen_context_auditor
import validate_cooperhewitt_typed_field_scopes as metadata_auditor
import validate_cooperhewitt_reference_field_scopes as context_auditor
from distill_uswds_font_metadata import frozen


def fingerprint(paths):
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


class OriginalFieldScopesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metadata = ROOT / 'catalog/distilled/cooperhewitt/poster-metadata-026'
        cls.m, cls.g = frozen(cls.metadata / 'manifest.json')
        cls.plan = ROOT / cls.m['plan']; cls.p = json.loads(cls.plan.read_bytes())
        cls.originals = {s: json.loads((ROOT / cls.p['cache'] / r['git_blob_sha']).read_bytes()) for s, r in cls.p['files'].items()}
        cls.complete_path = 'objects/685/156/49/68515649.json'
        cls.complete = cls.originals[cls.complete_path]['justification']
        cls.prefix = cls.originals[cls.p['source_field_holds'][0]['source_path']]['justification']
        cls.temp = tempfile.TemporaryDirectory(prefix='cooper-field-scopes-', dir=ROOT / '.collection-work')
        cls.fixture_root = Path(cls.temp.name)
        cls.context = cls.fixture_root / 'catalog/distilled/cooperhewitt/reference-contexts-024'
        cls.context.parent.mkdir(parents=True)
        for source in (ROOT / 'catalog/distilled/cooperhewitt').iterdir():
            if source.name != cls.context.name:
                (cls.context.parent / source.name).symlink_to(source, target_is_directory=True)
        for name in ('scripts', '.collection-work'):
            (cls.fixture_root / name).symlink_to(ROOT / name, target_is_directory=True)
        cls.context_plan = cls.fixture_root / 'intake/discovery/20261101-cooperhewitt-reference-contexts-024-plan.json'
        cls.context_plan.parent.mkdir(parents=True)
        for source in (ROOT / 'intake/discovery').iterdir():
            if source.name != cls.context_plan.name:
                (cls.context_plan.parent / source.name).symlink_to(source, target_is_directory=source.is_dir())
        cls.context_plan.write_bytes((ROOT / cls.context_plan.relative_to(cls.fixture_root)).read_bytes())
        with patch.object(context_producer, 'ROOT', cls.fixture_root), contextlib.redirect_stdout(io.StringIO()):
            context_producer.build(cls.context_plan, cls.context)
        cls.cm, cls.cg = frozen(cls.context / 'manifest.json')
        cls.frozen_paths = []
        manifests = set(cls.m['input_fingerprint']['frozen_ancestor_manifests']) | set(cls.cm['input_fingerprint']['reference_parent_manifests'])
        for mf in manifests:
            cls.frozen_paths.extend((ROOT / mf).parent.iterdir())
        cls.frozen_paths += list((ROOT / 'scripts').glob('*cooperhewitt*.py'))
        cls.frozen_paths += [ROOT / metadata_auditor.PREFIX_QUALIFICATION]
        cls.before = fingerprint(cls.frozen_paths)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_actual_metadata_source_prefix_is_eligible_only_from_the_separate_complete_field(self):
        result = metadata_auditor.validate(self.metadata)
        self.assertEqual(result['counts_checked']['new_unique_original_knowledge_samples'], 17)
        self.assertEqual(result['counts_checked']['new_original_knowledge_occurrences'], 30)
        self.assertEqual(result['counts_checked']['new_object_types_original_counts'], {'poster': 4, 'Drawing': 4, 'Print': 2})
        scope = result['held_text_scope_validation']
        cases = scope['strict_original_quality_prefix_reuses_checked']
        self.assertEqual(len(cases), 5)
        self.assertEqual({x['eligible_complete_source_path'] for x in cases}, {self.complete_path})
        self.assertEqual(len({x['eligible_complete_knowledge_sample_id'] for x in cases}), 1)
        self.assertEqual(scope['held_field_knowledge_targets'], 0)
        self.assertTrue(self.complete.startswith(self.prefix)); self.assertGreater(len(self.complete), len(self.prefix))
        entities = {r['source_path']: r for r in self.g['entity-metadata.jsonl']}
        for held in self.p['source_field_holds']:
            row = next(r for r in entities[held['source_path']]['source_knowledge_field_refs'] if r['source_field_original'] == 'justification')
            self.assertIsNone(row['knowledge_sample_id']); self.assertIsNotNone(row['field_scope_hold_id'])
            self.assertFalse(any(o['source_path'] == held['source_path'] and o['source_field_original'] == 'justification' for o in self.g['knowledge-occurrences.jsonl']))
        self.assertEqual(sum(r['decoded_source_text_original'] == self.complete for r in self.g['original-knowledge.jsonl']), 1)

    def test_actual_complete_context_audit_preserves_all_original_holds_types_and_endpoint_state(self):
        with patch.object(context_auditor, 'ROOT', self.fixture_root):
            result = context_auditor.validate(self.context)
        c = result['counts_checked']
        self.assertEqual((c['new_reference_only_object_contexts'], c['new_original_participant_role_contexts']), (10, 24))
        self.assertEqual((c['new_object_knowledge_binding_refs'], c['new_object_field_hold_refs']), (29, 5))
        self.assertEqual(c['prior_context_endpoint_overlays'], 0)
        self.assertEqual(self.cm['cumulative_view_counts']['accepted_context_endpoint_overlays_consumed'], 54)
        self.assertEqual(self.cm['cumulative_view_counts']['object_contexts'], 110)
        self.assertEqual(self.cm['cumulative_view_counts']['role_contexts'], 351)
        self.assertEqual(len(result['metadata_original_field_scope_audit']['strict_original_quality_prefix_reuses_checked']), 5)
        self.assertEqual(result['source_network_calls'], 0)

    def test_original_frozen_auditors_keep_rejecting_the_new_boundary(self):
        with self.assertRaises(AssertionError):
            frozen_metadata_auditor.validate(self.metadata)
        with patch.object(frozen_context_auditor, 'ROOT', self.fixture_root), self.assertRaises(AssertionError):
            frozen_context_auditor.validate(self.context)

    def test_sha_only_repeats_preserve_every_frozen_output_script_and_current_source_value(self):
        paths = [*self.metadata.iterdir(), *self.context.iterdir()]
        paths += [ROOT / self.p['cache'] / r['git_blob_sha'] for r in self.p['files'].values()]
        before = fingerprint(paths); stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            metadata_producer.build(self.plan, self.metadata)
            with patch.object(context_producer, 'ROOT', self.fixture_root):
                context_producer.build(self.context_plan, self.context)
        states = [json.loads(l)['state'] for l in stream.getvalue().splitlines()]
        self.assertEqual(states, ['unchanged_after_source_ancestry_prior_script_and_output_sha_verification', 'unchanged_after_source_all_parent_views_scripts_and_output_sha_verification'])
        self.assertEqual(fingerprint(paths), before)
        self.assertEqual(fingerprint(self.frozen_paths), self.before)

    def test_qualification_file_plan_hash_complete_source_and_strict_prefix_are_pinned(self):
        real = Path.read_bytes
        target = (ROOT / metadata_auditor.PREFIX_QUALIFICATION).resolve()
        def tampered(path, *args, **kwargs):
            raw = real(path, *args, **kwargs)
            return raw + b'\n' if path.resolve() == target else raw
        with patch.object(Path, 'read_bytes', tampered), self.assertRaises(AssertionError):
            metadata_auditor.validate(self.metadata)
        wrong = copy.deepcopy(self.originals); wrong[self.complete_path]['justification'] = self.prefix
        with self.assertRaises(AssertionError):
            metadata_auditor.prefix_qualification(self.m, self.p, wrong)
        wrong = copy.deepcopy(self.originals); wrong[self.p['source_field_holds'][0]['source_path']]['justification'] += 'invented completion'
        with self.assertRaises(AssertionError):
            metadata_auditor.prefix_qualification(self.m, self.p, wrong)
        wrong = copy.deepcopy(self.m); wrong['plan'] = 'intake/discovery/a-different-plan.json'
        with self.assertRaises(AssertionError):
            metadata_auditor.verify_held_text_scope(wrong, self.p, self.originals, self.g)

    def test_metadata_audit_rejects_held_targets_occurrences_duplicates_and_leaks_outside_the_exact_field(self):
        real = metadata_auditor.frozen
        cases = ['held_target', 'held_occurrence', 'missing_hold', 'complete_text_changed', 'duplicate_knowledge', 'metadata_value_leak', 'dictionary_key_leak', 'manifest_leak']
        for case in cases:
            def altered(path):
                m, g = real(path)
                if path.resolve() != (self.metadata / 'manifest.json').resolve():
                    return m, g
                m, g = copy.deepcopy(m), copy.deepcopy(g)
                held_path = self.p['source_field_holds'][0]['source_path']
                entity = next(r for r in g['entity-metadata.jsonl'] if r['source_path'] == held_path)
                field = next(r for r in entity['source_knowledge_field_refs'] if r['source_field_original'] == 'justification')
                if case == 'held_target': field['knowledge_sample_id'] = g['original-knowledge.jsonl'][0]['sample_id']
                elif case == 'held_occurrence':
                    row = copy.deepcopy(g['knowledge-occurrences.jsonl'][0]); row['source_path'] = held_path; row['source_field_original'] = 'justification'; g['knowledge-occurrences.jsonl'].append(row)
                elif case == 'missing_hold': g['field-scope-holds.jsonl'].pop()
                elif case == 'complete_text_changed': next(r for r in g['original-knowledge.jsonl'] if r['decoded_source_text_original'] == self.complete)['decoded_source_text_original'] = self.prefix
                elif case == 'duplicate_knowledge': g['original-knowledge.jsonl'].append(copy.deepcopy(g['original-knowledge.jsonl'][0]))
                elif case == 'metadata_value_leak': entity['unqualified_text'] = self.prefix
                elif case == 'dictionary_key_leak': entity[self.prefix] = 'unqualified'
                else: m['unqualified_text'] = self.prefix
                return m, g
            with self.subTest(case=case), patch.object(metadata_auditor, 'frozen', side_effect=altered), self.assertRaises((AssertionError, KeyError)):
                metadata_auditor.validate(self.metadata)

    def test_external_interview_hold_and_escaped_or_key_leaks_remain_unqualified(self):
        out = ROOT / 'catalog/distilled/cooperhewitt/poster-metadata-012'
        m, g = frozen(out / 'manifest.json'); p = json.loads((ROOT / m['plan']).read_bytes())
        originals = {s: json.loads((ROOT / p['cache'] / r['git_blob_sha']).read_bytes()) for s, r in p['files'].items()}
        result = metadata_auditor.validate(out)
        self.assertEqual(result['held_text_scope_validation']['strict_original_quality_prefix_reuses_checked'], [])
        held = p['source_field_holds'][0]; value = originals[held['source_path']]['biography']
        for key_leak in (False, True):
            changed = copy.deepcopy(g)
            changed['entity-metadata.jsonl'][0][value if key_leak else 'unqualified_text'] = 'unqualified' if key_leak else value
            with self.subTest(key_leak=key_leak), self.assertRaises(AssertionError):
                metadata_auditor.verify_held_text_scope(m, p, originals, changed)

    def test_context_audit_rejects_dropped_holds_wrong_bindings_roles_and_old_overlay_reemission(self):
        real = context_auditor.frozen
        for case in ['drop_hold', 'duplicate_binding', 'role_relabel', 'wrong_endpoint', 'rewrite_index', 'old_overlay_reemission']:
            def altered(path):
                m, g = real(path)
                if path.resolve() != (self.context / 'manifest.json').resolve():
                    return m, g
                m, g = copy.deepcopy(m), copy.deepcopy(g)
                if case == 'drop_hold': next(r for r in g['object-training-contexts.jsonl'] if r['original_object_provenance_only_field_hold_refs'])['original_object_provenance_only_field_hold_refs'] = []
                elif case == 'duplicate_binding':
                    row = next(r for r in g['object-training-contexts.jsonl'] if r['original_object_knowledge_binding_refs']); row['original_object_knowledge_binding_refs'].append(copy.deepcopy(row['original_object_knowledge_binding_refs'][0]))
                elif case == 'role_relabel': g['role-contexts.jsonl'][0]['source_role_name_original'] = 'unqualified author'
                elif case == 'wrong_endpoint': g['role-contexts.jsonl'][0]['endpoints']['people']['effective_entity_ref'] = None
                elif case == 'rewrite_index': g['role-index-deltas.jsonl'][0]['all_prior_role_index_records_rewritten'] = True
                else:
                    prior = ROOT / 'catalog/distilled/cooperhewitt/reference-contexts-015/manifest.json'; _, old = real(prior); g['prior-context-endpoint-deltas.jsonl'].append(copy.deepcopy(old['prior-context-endpoint-deltas.jsonl'][0]))
                return m, g
            with self.subTest(case=case), patch.object(context_auditor, 'ROOT', self.fixture_root), patch.object(context_auditor, 'frozen', side_effect=altered), self.assertRaises((AssertionError, KeyError)):
                context_auditor.validate(self.context)


if __name__ == '__main__':
    unittest.main()
