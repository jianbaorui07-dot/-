import functools
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from distill_rico_annotation_metadata import digest


@functools.lru_cache(None)
def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(rr):
    row = next(row for row in rows(ROOT / rr['path']) if row['sample_id'] == rr['record_id'])
    if digest(row) != rr['record_sha256']:
        raise ValueError('Changed original source reference')
    return row


class OriginalFontClassificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-006-plan.json').read_bytes())
        cls.output = ROOT / cls.plan['output']; cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())

    def test_fifteen_complete_original_paragraphs_are_distinct_from_1333_prior_samples(self):
        known = set(); fp = self.manifest['input_fingerprint']
        for path in list(fp['all_frozen_original_guide_knowledge_manifests']) + list(fp['prior_original_glossary_manifests']):
            known.update(row['exact_text_sha256'] for row in rows((ROOT / path).parent / 'original-knowledge.jsonl'))
        samples = rows(self.output / 'original-knowledge.jsonl')
        self.assertEqual((len(known), len(samples), len({row['exact_text_sha256'] for row in samples})), (1333, 15, 15))
        self.assertFalse(known & {row['exact_text_sha256'] for row in samples})
        self.assertEqual(len(rows(self.output / 'knowledge-occurrences.jsonl')), 15)
        for row in samples:
            self.assertEqual(hashlib.sha256(row['decoded_source_text_original'].encode()).hexdigest(), row['exact_text_sha256'])

    def test_original_genre_qualifiers_and_monospaced_all_or_most_are_not_strengthened(self):
        by_term = {}
        for occurrence in rows(self.output / 'knowledge-occurrences.jsonl'):
            term = resolve(occurrence['source_glossary_term_ref'])['term_id_original']
            by_term.setdefault(term, []).append(resolve(occurrence['original_knowledge_ref'])['decoded_source_text_original'])
        self.assertIn('sometimes', by_term['serif'][0])
        self.assertIn('Typically', by_term['sans_serif'][0])
        self.assertIn('all or most', by_term['monospaced'][0])
        self.assertIn('generally low', by_term['slab_serif_egyptian_clarendon'][0])
        self.assertIn('arguably', by_term['slab_serif_egyptian_clarendon'][1])
        self.assertIn('usually', by_term['slab_serif_egyptian_clarendon'][1])
        self.assertIn('perhaps an exception', by_term['slab_serif_egyptian_clarendon'][2])
        for row in rows(self.output / 'original-knowledge.jsonl'):
            self.assertIs(row['universal_aesthetic_or_independently_measured_truth'], False)
            self.assertIs(row['source_instructions_executed'], False)

    def test_twenty_font_examples_nineteen_original_URLs_and_unlinked_Courier_remain_prose(self):
        examples = [row['decoded_source_text_original'] for row in rows(self.output / 'original-knowledge.jsonl') if row['decoded_source_text_original'].startswith('Examples of ')]
        self.assertEqual(len(examples), 4)
        links = [match for text in examples for match in re.findall(r'\[([^\]]+)\]\((https://fonts\.google\.com/specimen/[^)]+)\)', text)]
        self.assertEqual(len(links), 19)
        self.assertIn(('EB Garamond', 'https://fonts.google.com/specimen/EB+Garamond?sort=popularity&category=Serif'), links)
        self.assertIn(('Roboto Slab', 'https://fonts.google.com/specimen/Roboto+Slab?query=slab'), links)
        mono = next(text for text in examples if text.startswith('Examples of monospaced'))
        self.assertIn('include Courier,', mono); self.assertNotIn('[Courier](', mono)
        self.assertFalse((self.output / 'inert-related-content-url-contexts.jsonl').exists())
        self.assertFalse((self.output / 'caption-font-metadata-reference-links.jsonl').exists())

    def test_seven_source_lesson_relations_keep_four_classification_and_three_pairing_occurrences(self):
        relations = rows(self.output / 'term-existing-guide-relations.jsonl')
        self.assertEqual((len(relations), len({digest(row['existing_original_guide_article_ref']) for row in relations})), (7, 2))
        classification = [row for row in relations if row['related_lesson_id_original'] == 'making_sense_of_typographic_classifications']
        pairing = [row for row in relations if row['related_lesson_id_original'] == 'pairing_typefaces_within_a_family_superfamily']
        self.assertEqual((len(classification), len(pairing)), (4, 3))
        self.assertEqual({resolve(row['source_glossary_term_ref'])['term_id_original'] for row in classification}, {'serif', 'sans_serif', 'slab_serif_egyptian_clarendon', 'monospaced'})
        for row in relations:
            self.assertEqual(resolve(row['existing_original_guide_article_ref'])['lesson_id_original'], row['related_lesson_id_original'])
            self.assertIs(row['native_lesson_id_normalized_or_relationship_invented'], False)

    def test_four_contexts_reconstruct_every_original_byte_and_metadata_grains(self):
        terms = rows(self.output / 'source-glossary-terms.jsonl')
        self.assertEqual((len(terms), sum(len(row['source_fields_original_in_order']) for row in terms)), (4, 15))
        self.assertEqual(sum(field['source_field_original'] == 'excerpt' for row in terms for field in row['source_fields_original_in_order']), 4)
        contexts = rows(self.output / 'term-training-contexts.jsonl'); self.assertEqual(len(contexts), 4)
        for context in contexts:
            term = resolve(context['source_glossary_term_ref']); source = self.plan['sources'][term['source_body_path']]
            body = (ROOT / self.plan['cache'] / source['git_blob_sha']).read_bytes().decode(); pieces = []
            for block in context['source_block_refs_in_original_order']:
                row = resolve(block['source_record_ref']); position = row.get('source_span', row.get('source_figure_span'))
                pieces.append((position['unicode_start'], body[position['unicode_start']:position['unicode_end']]))
            for gap in context['original_whitespace_gap_contexts']:
                pieces.append((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']))
            self.assertEqual(''.join(value for _, value in sorted(pieces)), body)
            self.assertIsNone(term['official_train_test_split_original'])
            self.assertIs(term['per_term_author_or_global_contributor_link_inferred'], False)

    def test_actual_prior_relation_snapshot_and_all_output_hashes_stay_frozen_with_72_null_targets(self):
        path = ROOT / self.plan['frozen_native_link_association_manifest']
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), self.plan['frozen_native_link_association_manifest_sha256'])
        manifest = json.loads(path.read_bytes())
        for entry in manifest['outputs']:
            raw = (path.parent / entry['path']).read_bytes()
            self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), (entry['bytes'], entry['sha256']))
        links = rows(path.parent / 'source-native-link-occurrences.jsonl')
        unresolved = [row for row in links if row['target_existing_glossary_term_ref'] is None]
        self.assertEqual(len(unresolved), 72)
        selected = {'serif', 'sans_serif', 'slab_serif_egyptian_clarendon', 'monospaced'}
        possible = [row for row in unresolved if row['source_link_native_term_id_original'] in selected]
        self.assertEqual(len(possible), 7)
        self.assertTrue(all(row['target_state'] == 'unresolved_original_native_id_no_delivered_target' for row in possible))

    def test_original_examples_and_inert_figures_do_not_create_profiles_native_variants_or_preferences(self):
        figures = rows(self.output / 'figure-source-associations.jsonl')
        self.assertEqual((len(figures), sum(row['source_caption_text_original'] is None for row in figures)), (4, 4))
        for row in figures:
            self.assertIs(row['native_image_asset_bytes_available_or_checksum_verified'], False)
            self.assertIs(row['source_alt_caption_independently_visually_verified'], False)
            self.assertIs(row['native_font_permission_or_independent_design_inferred'], False)
        for key in ['new_source_download_bytes', 'new_native_font_or_image_originals', 'new_font_profiles_or_original_guide_articles_or_modules', 'new_author_pairing_examples_or_human_preference_votes', 'new_independent_source_repositories_or_datasets']:
            self.assertEqual(self.manifest[key], 0)
        self.assertIs(self.manifest['old_records_rewritten_or_regenerated'], False)
        self.assertIs(self.manifest['raw_material_counters_advanced'], False)
        self.assertEqual(self.manifest['model_training'], 'not_performed')


if __name__ == '__main__':
    unittest.main()
