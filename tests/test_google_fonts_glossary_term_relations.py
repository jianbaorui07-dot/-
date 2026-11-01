import functools
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from distill_rico_annotation_metadata import digest
from distill_uswds_type_spacing import span
from google_fonts_glossary_native_links import exact_native_target, paragraph_links
from validate_google_fonts_glossary_native_links import source_links


@functools.lru_cache(None)
def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(rr):
    row = next(row for row in rows(ROOT / rr['path']) if row['sample_id'] == rr['record_id'])
    if digest(row) != rr['record_sha256']:
        raise ValueError('Changed original source reference')
    return row


class LiteralNativeLinkBoundaries(unittest.TestCase):
    def test_original_labels_and_absolute_Unicode_UTF8_spans_are_preserved(self):
        original = 'See [字形](/glossary/typeface) and [type](/glossary/typeface).'
        body = '前文\n\n' + original + '\n'
        position = span(body, 4, len(body) - 1)
        parsed = paragraph_links(original, body, position)
        self.assertEqual(parsed, source_links(original, body, position))
        self.assertEqual([row['source_link_label_original'] for row in parsed], ['字形', 'type'])
        self.assertNotEqual(parsed[0]['source_link_span']['unicode_start'], parsed[0]['source_link_span']['utf8_byte_start'])
        for row in parsed:
            a, b = row['source_link_span']['unicode_start'], row['source_link_span']['unicode_end']
            self.assertEqual(body[a:b], row['original_source_link_markup'])

    def test_only_exact_canonical_native_ID_resolves_without_alt_ID_or_URL_normalization(self):
        canonical = {'typeface': {'record_id': 'typeface'}, 'legibility': {'record_id': 'legibility'}}
        self.assertEqual(exact_native_target('typeface', canonical), canonical['typeface'])
        for value in ['Typeface', 'TYPEFACE', 'typeface ', '/glossary/typeface', 'type%66ace', 'legibility_readability']:
            self.assertIsNone(exact_native_target(value, canonical))

    def test_unreviewed_URL_shapes_nested_labels_or_changed_source_spans_are_rejected(self):
        for original in ['[A](/glossary/../typeface)', '[A](/glossary/type%66ace)', '[A](/glossary/Typeface)', '[outer[inner](/glossary/typeface)']:
            position = span(original, 0, len(original))
            with self.assertRaises(ValueError):
                paragraph_links(original, original, position)
        original = '[A](/glossary/typeface)'
        changed = span(original, 0, len(original)); changed['utf8_byte_end'] += 1
        with self.assertRaises(ValueError):
            paragraph_links(original, original, changed)
        with self.assertRaises(AssertionError):
            source_links(original, original, changed)


class ActualNativeLinkAssociations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-term-relations-001-plan.json').read_bytes())
        cls.qualification = json.loads((ROOT / cls.plan['source_scope_qualification']).read_bytes())
        cls.output = ROOT / cls.plan['output']; cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())

    def test_link_occurrence_pair_and_candidate_grains_stay_separate(self):
        links = rows(self.output / 'source-native-link-occurrences.jsonl')
        pairs = rows(self.output / 'resolved-term-pair-index.jsonl')
        unknown = rows(self.output / 'unresolved-native-term-id-index.jsonl')
        self.assertEqual((len(links), len(pairs), len(unknown)), (127, 54, 37))
        self.assertEqual((sum(row['target_existing_glossary_term_ref'] is not None for row in links), sum(row['target_existing_glossary_term_ref'] is None for row in links)), (55, 72))
        self.assertEqual((sum(row['source_occurrence_count'] for row in pairs), sum(row['source_occurrence_count'] for row in unknown)), (55, 72))
        self.assertEqual(len({row['source_native_term_id_original'] for row in links}), 20)
        self.assertEqual(len({row['source_link_native_term_id_original'] for row in links if row['target_existing_glossary_term_ref'] is not None}), 13)

    def test_repeated_readability_legibility_pair_retains_both_original_labels_and_positions(self):
        pair = next(row for row in rows(self.output / 'resolved-term-pair-index.jsonl') if (row['source_native_term_id_original'], row['target_native_term_id_original']) == ('readability', 'legibility'))
        self.assertEqual(pair['source_occurrence_count'], 2)
        links = [resolve(rr) for rr in pair['source_link_occurrence_refs_in_original_order']]
        self.assertEqual([row['source_link_label_original'] for row in links], ['legible', 'legibility'])
        self.assertNotEqual(links[0]['sample_id'], links[1]['sample_id'])
        self.assertEqual(links[0]['source_original_paragraph_occurrence_ref'], links[1]['source_original_paragraph_occurrence_ref'])
        self.assertLess(links[0]['source_link_span']['unicode_start'], links[1]['source_link_span']['unicode_start'])
        self.assertEqual(pair['association_type'], 'literal_original_paragraph_reference_not_semantic_equivalence_or_preference')

    def test_unmatched_links_keep_null_targets_and_existing_directory_candidates_are_not_promoted(self):
        inventory = json.loads((ROOT / self.plan['candidate_inventory']).read_bytes())
        candidate_trees = {row['term_id_original']: row['git_tree_sha'] for row in inventory['candidate_rows']}
        self.assertEqual(inventory['observed_term_directory_candidates'], 185)
        for row in rows(self.output / 'unresolved-native-term-id-index.jsonl'):
            self.assertIsNone(row['target_existing_glossary_term_ref'])
            self.assertEqual(row['fixed_candidate_directory_git_tree_sha'], candidate_trees[row['source_link_native_term_id_original']])
            self.assertIs(row['new_discovery_definition_or_crawl_request_inferred'], False)
            for rr in row['source_link_occurrence_refs_in_original_order']:
                link = resolve(rr)
                self.assertIsNone(link['target_existing_glossary_term_ref'])
                self.assertEqual(link['source_link_native_term_id_original'], row['source_link_native_term_id_original'])

    def test_every_link_resolves_immutable_source_records_and_exact_original_absolute_spans(self):
        sources = self.qualification['source_small_text_receipts']
        for row in rows(self.output / 'source-native-link-occurrences.jsonl'):
            occurrence = resolve(row['source_original_paragraph_occurrence_ref'])
            sample = resolve(row['source_original_knowledge_ref']); term = resolve(row['source_glossary_term_ref'])
            self.assertEqual(occurrence['original_knowledge_ref'], row['source_original_knowledge_ref'])
            self.assertEqual(occurrence['source_glossary_term_ref'], row['source_glossary_term_ref'])
            self.assertEqual(term['term_id_original'], row['source_native_term_id_original'])
            source = sources[occurrence['source_path']]
            body = (ROOT / source['cache'] / source['git_blob_sha']).read_bytes().decode()
            self.assertEqual(hashlib.sha256(body.encode()).hexdigest(), occurrence['source_file_sha256'])
            a, b = occurrence['source_span']['unicode_start'], occurrence['source_span']['unicode_end']
            self.assertEqual(body[a:b], sample['decoded_source_text_original'])
            for key, value in [('source_link_span', 'original_source_link_markup'), ('source_link_label_span', 'source_link_label_original'), ('source_link_URL_span', 'source_link_URL_original'), ('source_link_native_term_id_span', 'source_link_native_term_id_original')]:
                position = row[key]; start, end = position['unicode_start'], position['unicode_end']
                self.assertEqual(body[start:end], row[value]); self.assertEqual(span(body, start, end), position)
                self.assertTrue(a <= start < end <= b)
            if row['target_existing_glossary_term_ref'] is not None:
                target = resolve(row['target_existing_glossary_term_ref'])
                self.assertEqual((target['term_id_original'], target['source_revision']), (row['source_link_native_term_id_original'], term['source_revision']))
            self.assertIs(row['source_native_link_or_instructions_executed'], False)
            self.assertIs(row['native_id_normalized_URL_decoded_or_metadata_alias_redirected'], False)

    def test_knowledge_native_and_preference_counters_do_not_advance_for_derived_reference_indexes(self):
        fp = self.manifest['input_fingerprint']; known = set(); occurrences = 0
        for path, value in fp['frozen_original_glossary_manifests'].items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), value)
            known.update(row['exact_text_sha256'] for row in rows((ROOT / path).parent / 'original-knowledge.jsonl'))
            occurrences += len(rows((ROOT / path).parent / 'knowledge-occurrences.jsonl'))
        self.assertEqual((len(known), occurrences), (56, 57))
        for key in ['new_source_download_bytes', 'new_native_original_files', 'new_original_knowledge_samples_or_occurrences', 'new_independent_source_candidates_or_datasets', 'new_real_human_preference_votes']:
            self.assertEqual(self.manifest[key], 0)
        self.assertIs(self.manifest['old_records_rewritten_or_regenerated'], False)
        self.assertIs(self.manifest['raw_material_counters_advanced'], False)
        self.assertEqual(self.manifest['model_training'], 'not_performed')
        self.assertFalse((self.output / 'original-knowledge.jsonl').exists())


if __name__ == '__main__':
    unittest.main()
