"""Actual-source endpoint completion keeps old nulls/holds and rejects invented progress."""
import collections
import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build_cooperhewitt_reference_completion_increment as producer
import build_cooperhewitt_reference_people_increment as old_producer
import validate_cooperhewitt_reference_completion_increment as auditor
import validate_cooperhewitt_reference_typed_increment as old_auditor
from distill_uswds_font_metadata import frozen


def snapshot():
    paths = list((ROOT / 'catalog/distilled/cooperhewitt').glob('*/*'))
    paths += list((ROOT / 'scripts').glob('*cooperhewitt*'))
    return {p: p.read_bytes() for p in paths if p.is_file()}


class Fixture:
    """Only new test outputs and a copied plan are writable; all accepted data stay read-only."""
    def __init__(self, ordinal=15, mode='endpoint_only_original_null_profiles'):
        self.temp = tempfile.TemporaryDirectory(prefix='cooper-completion-test-')
        self.root = Path(self.temp.name)
        self.output = self.root / f'catalog/distilled/cooperhewitt/reference-contexts-{ordinal:03d}'
        self.output.parent.mkdir(parents=True)
        for source in (ROOT / 'catalog/distilled/cooperhewitt').iterdir():
            if source.name != self.output.name:
                (self.output.parent / source.name).symlink_to(source, target_is_directory=True)
        for name in ('scripts', '.collection-work'):
            (self.root / name).symlink_to(ROOT / name, target_is_directory=True)
        self.plan = self.root / f'intake/discovery/20261101-cooperhewitt-reference-contexts-{ordinal:03d}-plan.json'
        self.plan.parent.mkdir(parents=True)
        for source in (ROOT / 'intake/discovery').iterdir():
            if source.name != self.plan.name:
                (self.plan.parent / source.name).symlink_to(source, target_is_directory=source.is_dir())
        self.p = json.loads((ROOT / self.plan.relative_to(self.root)).read_bytes())
        self.p['context_increment_mode'] = mode
        self.p['maximum_new_endpoint_overlays'] = self.p['preflight_not_yet_materialized']['new_prior_context_endpoint_overlay_candidates']
        self.write()

    def write(self):
        self.plan.write_text(json.dumps(self.p, ensure_ascii=False, indent=2) + '\n')

    def build(self):
        with patch.object(producer, 'ROOT', self.root), contextlib.redirect_stdout(io.StringIO()):
            producer.build(self.plan, self.output)

    def audit(self):
        with patch.object(auditor, 'ROOT', self.root):
            return auditor.validate(self.output)

    def close(self):
        self.temp.cleanup()


class ReferenceCompletionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = snapshot()
        cls.fixture = Fixture()
        cls.fixture.build()
        cls.m, cls.g = frozen(cls.fixture.output / 'manifest.json')

    @classmethod
    def tearDownClass(cls):
        cls.fixture.close()
        if snapshot() != cls.before:
            raise AssertionError('An accepted source, old script or old output changed during tests')

    def test_actual_source_null_profiles_complete_44_old_endpoints_without_new_rows(self):
        report = self.fixture.audit()
        self.assertTrue(report['explicit_novel_object_or_endpoint_only_mode_and_complete_prefix_checked'])
        self.assertEqual(report['counts_checked']['prior_people_endpoint_overlays'], 44)
        self.assertEqual(self.m['cumulative_view_counts'], {
            'object_contexts': 69, 'role_contexts': 212, 'accepted_context_endpoint_overlays_consumed': 53,
            'newly_emitted_context_endpoint_overlays': 44, 'old_original_context_rows_rewritten': 0})
        for file, rows in self.g.items():
            if file != 'prior-context-endpoint-deltas.jsonl':
                self.assertEqual(rows, [])
        targets = set()
        for delta in self.g['prior-context-endpoint-deltas.jsonl']:
            targets.add(delta['new_effective_entity_ref']['record_id'])
            old_ref = delta['old_role_context_ref']
            rows = [json.loads(line) for line in (ROOT / old_ref['path']).read_text().splitlines()]
            old = next(r for r in rows if r['context_id'] == old_ref['record_id'])
            self.assertIsNone(old['endpoints']['people']['effective_entity_ref'])
            self.assertEqual(delta['profile_original_knowledge_binding_refs'], [])
            self.assertEqual(delta['profile_provenance_only_field_hold_refs'], [])
        self.assertEqual(len(targets), 24)
        plan = json.loads((ROOT / 'intake/discovery/20261101-cooperhewitt-poster-metadata-017-plan.json').read_bytes())
        names = []
        for e in plan['files'].values():
            raw = json.loads((ROOT / plan['cache'] / e['git_blob_sha']).read_bytes())
            self.assertIn('biography', raw)
            self.assertIsNone(raw['biography'])
            names.append(raw['name'])
        self.assertIn('Anonymous', names)
        self.assertIn('Unknown donor: unsolicited gift', names)
        self.assertEqual(report['source_network_calls'], 0)

    def test_new_explicit_novel_object_mode_retains_actual_types_and_held_profiles(self):
        f = Fixture(14, 'novel_objects')
        try:
            f.build()
            report = f.audit()
            self.assertEqual(report['counts_checked']['new_reference_only_object_contexts'], 6)
            self.assertEqual(report['counts_checked']['new_original_participant_role_contexts'], 16)
            self.assertEqual(report['counts_checked']['new_profile_field_hold_refs'], 12)
            self.assertEqual(report['counts_checked']['prior_context_endpoint_overlays'], 0)
        finally:
            f.close()

    def test_frozen_old_adapter_and_auditor_reject_new_prefix_and_endpoint_only_scope(self):
        with self.assertRaisesRegex(ValueError, 'bounded complete metadata prefix'):
            old_producer.inputs(ROOT / self.fixture.plan.relative_to(self.fixture.root))
        with patch.object(old_auditor, 'ROOT', self.fixture.root), self.assertRaises(AssertionError):
            old_auditor.validate(self.fixture.output)

    def test_repeat_checks_all_sources_and_preserves_current_and_prior_bytes(self):
        before = {p: p.read_bytes() for p in self.fixture.output.iterdir()}
        self.fixture.build()
        self.assertEqual({p: p.read_bytes() for p in self.fixture.output.iterdir()}, before)
        self.assertEqual(snapshot(), self.before)
        with patch.object(producer, 'SCRIPTS', producer.SCRIPTS[1:]), self.assertRaisesRegex(ValueError, 'Changed reference inputs'):
            self.fixture.build()

    def test_producer_rejects_mode_prefix_object_placeholder_bound_and_incomplete_candidates(self):
        cases = {
            'unknown_mode': ('explicitly qualified', lambda p: p.update(context_increment_mode='inProgress')),
            'empty_novel_object': ('Repeated or out-of-bound', lambda p: p.update(context_increment_mode='novel_objects')),
            'invented_object': ('fabricate or skip', lambda p: p.update(selected_new_object_ids=['18651893'], maximum_new_object_contexts=1)),
            'new_roles': ('fabricate or skip', lambda p: p.update(maximum_new_role_contexts=1)),
            'boolean_bound': ('finite overlay bound', lambda p: p.update(maximum_new_endpoint_overlays=True)),
            'small_bound': ('overlay bound reached', lambda p: p.update(maximum_new_endpoint_overlays=43)),
            'dropped_candidate': ('exact source-qualified', lambda p: p['exact_original_endpoint_overlay_candidate_evidence_not_materialized'].pop()),
            'missing_prefix': ('bounded complete metadata prefix', lambda p: p['metadata_parent_manifests'].pop(next(iter(p['metadata_parent_manifests'])))),
        }
        for key, (message, mutate) in cases.items():
            with self.subTest(case=key):
                f = Fixture()
                try:
                    mutate(f.p); f.write()
                    with self.assertRaisesRegex(ValueError, message):
                        f.build()
                    self.assertFalse(f.output.exists())
                finally:
                    f.close()

    def test_endpoint_only_rejects_empty_progress_and_unused_profile_even_before_candidate_checks(self):
        real = producer.pending_endpoint_resolutions
        for mode in ('no_pending_work', 'unused_new_profile'):
            def filtered(*args):
                pending = real(*args)
                if mode == 'no_pending_work':
                    return []
                excluded = pending[0][3]
                return [row for row in pending if row[3] != excluded]
            f = Fixture()
            try:
                with patch.object(producer, 'pending_endpoint_resolutions', side_effect=filtered), self.assertRaisesRegex(ValueError, 'resolve real old nulls using every new null profile'):
                    f.build()
                self.assertFalse(f.output.exists())
            finally:
                f.close()

    def test_missing_empty_nonempty_and_held_biographies_cannot_be_promoted_as_null_profiles(self):
        f = Fixture()
        try:
            with patch.object(producer, 'ROOT', f.root):
                original = producer.inputs(f.plan)
            for mode in ('missing', 'empty', 'nonempty', 'held'):
                p, entries, views = original[0], copy.deepcopy(original[1]), original[2]
                target = next(row for row, rr in entries['entity-metadata.jsonl'] if rr['source_manifest'] == p['new_metadata_manifest'])
                if mode == 'missing':
                    target['source_knowledge_field_refs'] = []
                else:
                    field = target['source_knowledge_field_refs'][0]
                    if mode == 'empty':
                        field['null_or_empty_value_original'] = ''
                        field['source_provenance']['decoded_value_kind'] = 'string'
                    elif mode == 'nonempty':
                        field['knowledge_sample_id'] = 'invented-biography'
                    else:
                        field['field_scope_hold_id'] = 'held-biography'
                with self.subTest(case=mode), patch.object(producer, 'inputs', return_value=(p, entries, views)), self.assertRaisesRegex(ValueError, 'profile|profiles'):
                    f.build()
                with self.assertRaises(AssertionError):
                    auditor.independent_null_biography(target)
                self.assertFalse(f.output.exists())
        finally:
            f.close()

    def test_independent_reconstruction_rejects_coherent_overlay_loss_duplication_and_wrong_references(self):
        real = auditor.frozen
        for kind in ('drop', 'duplicate', 'wrong_target_id', 'wrong_namespace', 'invented_profile_binding', 'rewrite_old_null', 'coerced_name_agreement', 'extra_object', 'literal_delta', 'effective_state'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.fixture.output / 'manifest.json').resolve():
                    m, g = copy.deepcopy(m), copy.deepcopy(g)
                    overlays = g['prior-context-endpoint-deltas.jsonl']
                    if kind == 'drop':
                        overlays.pop(); m['counts']['prior_context_endpoint_overlays'] -= 1
                        m['counts']['prior_people_endpoint_overlays'] -= 1
                        m['counts']['people_overlay_original_null_profile_bindings_preserved'] -= 1
                        m['cumulative_view_counts']['accepted_context_endpoint_overlays_consumed'] -= 1
                        m['cumulative_view_counts']['newly_emitted_context_endpoint_overlays'] -= 1
                    elif kind == 'duplicate': overlays.append(copy.deepcopy(overlays[0]))
                    elif kind == 'wrong_target_id': overlays[0]['new_effective_entity_ref']['record_id'] = overlays[1]['new_effective_entity_ref']['record_id'] + '-forged'
                    elif kind == 'wrong_namespace': overlays[0]['endpoint_kind'] = 'roles'
                    elif kind == 'invented_profile_binding': overlays[0]['profile_original_knowledge_binding_refs'] = [overlays[0]['new_effective_entity_ref']]
                    elif kind == 'rewrite_old_null': overlays[0]['old_context_record_rewritten'] = True
                    elif kind == 'coerced_name_agreement': overlays[0]['exact_source_name_agrees'] = 1
                    elif kind == 'extra_object': g['object-training-contexts.jsonl'] = [{'object_id_original': 'placeholder'}]
                    elif kind == 'literal_delta': g['literal-accession-deltas.jsonl'] = [{'unqualified': True}]
                    else: m['effective_endpoint_view_sha256'] = '0' * 64
                return m, g
            with self.subTest(case=kind), patch.object(auditor, 'frozen', side_effect=changed), self.assertRaises((AssertionError, KeyError)):
                self.fixture.audit()


if __name__ == '__main__':
    unittest.main()
