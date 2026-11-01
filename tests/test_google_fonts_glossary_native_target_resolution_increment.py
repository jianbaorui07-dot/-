import copy
import functools
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from distill_rico_annotation_metadata import digest
from google_fonts_glossary_target_resolution_ancestry import checked_prior_edge, verified_resolution_history
from google_fonts_knowledge_source import source_ref


@functools.lru_cache(None)
def rows(path): return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(rr):
    row = next(row for row in rows(ROOT / rr['path']) if row['sample_id'] == rr['record_id'])
    if digest(row) != rr['record_sha256']: raise ValueError('Changed source reference')
    return row


class NativeResolutionPrefixTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-native-target-resolutions-002-plan.json').read_bytes())
        self.base = self.plan['frozen_base_native_link_manifest']
        self.bg = {'source-native-link-occurrences.jsonl': rows((ROOT / self.base).parent / 'source-native-link-occurrences.jsonl')}

    def test_missing_skipped_or_wrong_output_history_prefix_is_rejected(self):
        first, value = next(iter(self.plan['frozen_prior_native_target_resolution_manifests'].items()))
        for prior in [{}, {first.replace('-001/', '-002/'): value}, {first: value, first.replace('-001/', '-003/'): value}]:
            p = copy.deepcopy(self.plan); p['frozen_prior_native_target_resolution_manifests'] = prior
            with self.assertRaises(AssertionError): verified_resolution_history(p, self.bg)
        p = copy.deepcopy(self.plan); p['output'] = p['output'].replace('-002', '-001')
        with self.assertRaises(AssertionError): verified_resolution_history(p, self.bg)

    def prior_fixture(self):
        prior = next(iter(self.plan['frozen_prior_native_target_resolution_manifests']))
        edge = rows((ROOT / prior).parent / 'native-target-resolution-overlays.jsonl')[0]
        old_target = edge['accepted_new_target_term_ref']['source_manifest']
        terms = {row['term_id_original']: (row, source_ref(old_target, 'source-glossary-terms.jsonl', row)) for row in rows((ROOT / old_target).parent / 'source-glossary-terms.jsonl')}
        return edge, {row['sample_id']: row for row in self.bg['source-native-link-occurrences.jsonl']}, terms

    def test_actual_prior_seven_source_records_are_verified_and_duplicate_resolution_is_rejected(self):
        seen = verified_resolution_history(self.plan, self.bg); self.assertEqual(len(seen), 7)
        edge, links, terms = self.prior_fixture(); once = set()
        checked_prior_edge(edge, self.base, links, terms, once, self.plan['source_revision'])
        self.assertEqual(once, {edge['original_unresolved_source_link_ref']['record_id']})
        with self.assertRaises(AssertionError): checked_prior_edge(edge, self.base, links, terms, once, self.plan['source_revision'])

    def test_changed_prior_source_record_label_or_target_reference_is_rejected(self):
        edge, links, terms = self.prior_fixture()
        changed = copy.deepcopy(edge); changed['original_unresolved_source_link_ref']['record_sha256'] = '0' * 64
        with self.assertRaises(AssertionError): checked_prior_edge(changed, self.base, links, terms, set(), self.plan['source_revision'])
        changed = copy.deepcopy(edge); changed['source_link_label_original'] = 'Changed original label'
        with self.assertRaises(AssertionError): checked_prior_edge(changed, self.base, links, terms, set(), self.plan['source_revision'])
        changed = copy.deepcopy(edge); changed['accepted_new_target_term_ref']['record_sha256'] = '0' * 64
        with self.assertRaises(AssertionError): checked_prior_edge(changed, self.base, links, terms, set(), self.plan['source_revision'])


class ActualSecondNativeTargetOverlay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-native-target-resolutions-002-plan.json').read_bytes())
        cls.output = ROOT / cls.plan['output']; cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())

    def test_twenty_one_exact_source_links_do_not_repeat_prior_seven_and_target_four_accepted_IDs(self):
        prior_path = next(iter(self.plan['frozen_prior_native_target_resolution_manifests']))
        previous = {row['original_unresolved_source_link_ref']['record_id'] for row in rows((ROOT / prior_path).parent / 'native-target-resolution-overlays.jsonl')}
        edges = rows(self.output / 'native-target-resolution-overlays.jsonl')
        current = {row['original_unresolved_source_link_ref']['record_id'] for row in edges}
        self.assertEqual((len(edges), len(current), len(previous)), (21, 21, 7)); self.assertFalse(current & previous)
        self.assertEqual({row['source_link_native_term_id_original'] for row in edges}, {'body', 'display', 'text_copy', 'type'})
        for row in edges:
            old = resolve(row['original_unresolved_source_link_ref']); target = resolve(row['accepted_new_target_term_ref'])
            self.assertIsNone(old['target_existing_glossary_term_ref']); self.assertIsNone(row['original_base_target_ref'])
            self.assertEqual((target['term_id_original'], target['source_revision'], target['license']), (old['source_link_native_term_id_original'], self.plan['source_revision'], 'CC-BY-SA-4.0'))
            self.assertEqual(row['source_link_label_original'], old['source_link_label_original'])

    def test_actual_base_and_first_overlay_manifest_and_all_output_bytes_are_frozen(self):
        snapshots = {self.plan['frozen_base_native_link_manifest']: self.plan['frozen_base_native_link_manifest_sha256'], **self.plan['frozen_prior_native_target_resolution_manifests']}
        for path, value in snapshots.items():
            file = ROOT / path; self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(), value)
            m = json.loads(file.read_bytes())
            for entry in m['outputs']:
                raw = (file.parent / entry['path']).read_bytes(); self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), (entry['bytes'], entry['sha256']))
        base = ROOT / self.plan['frozen_base_native_link_manifest']
        links = rows(base.parent / 'source-native-link-occurrences.jsonl')
        self.assertEqual((len(links), sum(row['target_existing_glossary_term_ref'] is None for row in links)), (127, 72))
        first = json.loads((ROOT / next(iter(self.plan['frozen_prior_native_target_resolution_manifests']))).read_bytes())
        self.assertEqual(first['counts']['cumulative_resolved_links_only_in_frozen_base_scope'], 62)

    def test_twenty_one_pair_deltas_reference_only_current_edges_and_preserve_source_target_IDs(self):
        pairs = rows(self.output / 'source-target-pair-index-deltas.jsonl')
        self.assertEqual((len(pairs), sum(row['source_resolution_occurrence_count'] for row in pairs)), (21, 21))
        self.assertEqual(len({(row['source_native_term_id_original'], row['target_native_term_id_original']) for row in pairs}), 21)
        for row in pairs:
            self.assertIs(row['base_index_rows_rewritten'], False)
            for rr in row['resolution_edge_refs_in_base_source_order']:
                self.assertEqual(rr['source_manifest'], str((self.output / 'manifest.json').relative_to(ROOT)))
                edge = resolve(rr)
                self.assertEqual((edge['source_native_term_id_original'], edge['source_link_native_term_id_original']), (row['source_native_term_id_original'], row['target_native_term_id_original']))

    def test_83_44_29_is_a_derived_fixed_base_view_and_no_new_knowledge_links_native_or_preferences_are_counted(self):
        c = self.manifest['counts']
        self.assertEqual((c['frozen_prior_target_resolution_edges'], c['new_exact_native_ID_target_resolution_edges'], c['cumulative_resolution_overlay_edges_only_in_frozen_base_scope']), (7, 21, 28))
        self.assertEqual((c['cumulative_resolved_links_only_in_frozen_base_scope'], c['remaining_unresolved_links_only_in_frozen_base_scope'], c['remaining_unresolved_literal_IDs_only_in_frozen_base_scope']), (83, 44, 29))
        self.assertEqual(c['cumulative_resolved_links_only_in_frozen_base_scope'] + c['remaining_unresolved_links_only_in_frozen_base_scope'], 127)
        for key in ['new_source_download_bytes', 'new_native_original_files', 'new_original_paragraph_samples_occurrences_or_term_definitions', 'new_independent_sources_or_real_preference_votes']:
            self.assertEqual(self.manifest[key], 0)
        self.assertIs(self.manifest['historical_null_target_records_or_indexes_rewritten'], False)
        self.assertIs(self.manifest['raw_material_counters_advanced'], False)
        self.assertEqual(self.manifest['model_training'], 'not_performed')
        self.assertFalse((self.output / 'source-native-link-occurrences.jsonl').exists())
        self.assertFalse((self.output / 'original-knowledge.jsonl').exists())


if __name__ == '__main__': unittest.main()
