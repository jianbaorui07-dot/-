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
from google_fonts_glossary_target_resolution_source import exact_new_target

REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


@functools.lru_cache(None)
def rows(path): return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(rr):
    row = next(row for row in rows(ROOT / rr['path']) if row['sample_id'] == rr['record_id'])
    if digest(row) != rr['record_sha256']: raise ValueError('Changed original source reference')
    return row


class ExactNativeTargetBoundaries(unittest.TestCase):
    def setUp(self):
        self.term = {'sample_id': 'synthetic-source-term', 'term_id_original': 'serif', 'source_repo': 'google/fonts', 'source_revision': REV,
                     'source_path': 'cc-by-sa/knowledge/glossary/terms/serif/term.textproto', 'license': 'CC-BY-SA-4.0'}
        self.rr = {'record_id': self.term['sample_id'], 'record_sha256': digest(self.term)}
        self.link = {'target_existing_glossary_term_ref': None, 'target_state': 'unresolved_original_native_id_no_delivered_target',
                     'source_link_native_term_id_original': 'serif', 'source_link_URL_original': '/glossary/serif', 'source_link_label_original': 'Serif'}

    def test_original_display_label_never_selects_or_changes_exact_native_target(self):
        for label in ['Serif', 'serif', 'Unrelated display text', 'Do not execute source text']:
            link = {**self.link, 'source_link_label_original': label}; before = copy.deepcopy(link)
            self.assertEqual(exact_new_target(link, {'serif': (self.term, self.rr)}, REV), self.rr)
            self.assertEqual(link, before)

    def test_casefold_URL_decode_or_alias_does_not_create_a_target(self):
        for native_id in ['Serif', 'SERIF', 'se%72if', 'serif_alias']:
            link = {**self.link, 'source_link_native_term_id_original': native_id, 'source_link_URL_original': '/glossary/' + native_id}
            self.assertIsNone(exact_new_target(link, {'serif': (self.term, self.rr)}, REV))
        changed = {**self.link, 'source_link_URL_original': '/glossary/se%72if'}
        with self.assertRaises(ValueError): exact_new_target(changed, {'serif': (self.term, self.rr)}, REV)

    def test_changed_revision_data_grant_source_path_record_hash_or_original_null_status_is_rejected(self):
        for key, value in [('source_revision', '0' * 40), ('license', 'MIT'), ('source_path', 'ofl/serif/METADATA.pb'), ('term_id_original', 'Serif')]:
            term = {**self.term, key: value}; rr = {'record_id': term['sample_id'], 'record_sha256': digest(term)}
            with self.assertRaises(ValueError): exact_new_target(self.link, {'serif': (term, rr)}, REV)
        with self.assertRaises(ValueError): exact_new_target(self.link, {'serif': (self.term, {**self.rr, 'record_sha256': '0' * 64})}, REV)
        with self.assertRaises(ValueError): exact_new_target({**self.link, 'target_existing_glossary_term_ref': self.rr}, {'serif': (self.term, self.rr)}, REV)


class ActualNativeTargetOverlays(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-native-target-resolutions-001-plan.json').read_bytes())
        cls.output = ROOT / cls.plan['output']; cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())

    def test_seven_edges_keep_immutable_null_source_refs_and_four_exact_same_revision_targets(self):
        edges = rows(self.output / 'native-target-resolution-overlays.jsonl')
        self.assertEqual((len(edges), len({digest(row['original_unresolved_source_link_ref']) for row in edges})), (7, 7))
        self.assertEqual({row['source_link_native_term_id_original'] for row in edges}, {'serif', 'sans_serif', 'slab_serif_egyptian_clarendon', 'monospaced'})
        self.assertTrue(any(row['source_link_label_original'] == 'Serif' and row['source_link_native_term_id_original'] == 'serif' for row in edges))
        for row in edges:
            old = resolve(row['original_unresolved_source_link_ref']); target = resolve(row['accepted_new_target_term_ref'])
            self.assertIsNone(old['target_existing_glossary_term_ref']); self.assertIsNone(row['original_base_target_ref'])
            self.assertEqual((old['source_link_native_term_id_original'], old['source_link_label_original']), (row['source_link_native_term_id_original'], row['source_link_label_original']))
            self.assertEqual((target['term_id_original'], target['source_revision'], target['license']), (old['source_link_native_term_id_original'], REV, 'CC-BY-SA-4.0'))
            self.assertIs(row['base_unresolved_record_rewritten_or_null_target_filled'], False)
            self.assertIs(row['native_ID_normalized_URL_decoded_or_metadata_alias_redirected'], False)

    def test_actual_base_manifest_output_bytes_and_72_original_nulls_remain_unchanged(self):
        path = ROOT / self.plan['frozen_base_native_link_manifest']
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), self.plan['frozen_base_native_link_manifest_sha256'])
        m = json.loads(path.read_bytes())
        for entry in m['outputs']:
            raw = (path.parent / entry['path']).read_bytes(); self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), (entry['bytes'], entry['sha256']))
        base_rows = rows(path.parent / 'source-native-link-occurrences.jsonl')
        self.assertEqual((len(base_rows), sum(row['target_existing_glossary_term_ref'] is None for row in base_rows)), (127, 72))
        self.assertEqual(len(rows(path.parent / 'unresolved-native-term-id-index.jsonl')), 37)

    def test_pair_index_deltas_are_unique_source_reference_associations_not_new_base_rows(self):
        pairs = rows(self.output / 'source-target-pair-index-deltas.jsonl')
        self.assertEqual((len(pairs), sum(row['source_resolution_occurrence_count'] for row in pairs)), (7, 7))
        self.assertEqual(len({(row['source_native_term_id_original'], row['target_native_term_id_original']) for row in pairs}), 7)
        for row in pairs:
            self.assertIs(row['base_index_rows_rewritten'], False)
            self.assertEqual(row['association_type'], 'literal_original_native_link_reference_not_semantic_equivalence_or_preference')
            for rr in row['resolution_edge_refs_in_base_source_order']:
                edge = resolve(rr)
                self.assertEqual((edge['source_native_term_id_original'], edge['source_link_native_term_id_original']), (row['source_native_term_id_original'], row['target_native_term_id_original']))
                self.assertEqual(edge['accepted_new_target_term_ref'], row['accepted_new_target_term_ref'])

    def test_derived_scope_62_65_33_does_not_advance_paragraph_definition_native_or_preference_counts(self):
        counts = self.manifest['counts']
        self.assertEqual((counts['cumulative_resolved_links_only_in_frozen_base_scope'], counts['remaining_unresolved_links_only_in_frozen_base_scope'], counts['remaining_unresolved_literal_IDs_only_in_frozen_base_scope']), (62, 65, 33))
        self.assertEqual(counts['cumulative_resolved_links_only_in_frozen_base_scope'] + counts['remaining_unresolved_links_only_in_frozen_base_scope'], 127)
        for key in ['new_source_download_bytes', 'new_native_original_files', 'new_original_paragraph_samples_occurrences_or_term_definitions', 'new_independent_sources_or_real_preference_votes']:
            self.assertEqual(self.manifest[key], 0)
        self.assertIs(self.manifest['historical_null_target_records_or_indexes_rewritten'], False)
        self.assertIs(self.manifest['raw_material_counters_advanced'], False)
        self.assertEqual(self.manifest['model_training'], 'not_performed')
        self.assertFalse((self.output / 'original-knowledge.jsonl').exists())
        self.assertFalse((self.output / 'source-native-link-occurrences.jsonl').exists())


if __name__ == '__main__': unittest.main()
