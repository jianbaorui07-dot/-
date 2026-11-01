import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from distill_rico_annotation_metadata import digest
from distill_uswds_type_spacing import span


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(reference):
    row = next(row for row in rows(ROOT / reference['path'])
               if row.get('sample_id', row.get('profile_id')) == reference['record_id'])
    if digest(row) != reference['record_sha256']:
        raise ValueError('Changed original referenced record')
    return row


class ActualExactOriginalReuseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-005-plan.json').read_bytes())
        cls.qualification = json.loads((ROOT / cls.plan['source_scope_qualification']).read_bytes())
        cls.output = ROOT / cls.plan['output']
        cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())

    def test_eleven_new_samples_keep_twelve_occurrences_with_two_distinct_sources_for_one_canonical_paragraph(self):
        samples = rows(self.output / 'original-knowledge.jsonl')
        occurrences = rows(self.output / 'knowledge-occurrences.jsonl')
        self.assertEqual((len(samples), len(occurrences), len({row['exact_text_sha256'] for row in samples})), (11, 12, 11))
        shared = [row for row in occurrences if resolve(row['original_knowledge_ref'])['decoded_source_text_original'].startswith('Fonts aren’t limited to the digital domain, either.')]
        self.assertEqual(len(shared), 2)
        self.assertEqual(shared[0]['original_knowledge_ref'], shared[1]['original_knowledge_ref'])
        self.assertEqual({resolve(row['source_glossary_term_ref'])['term_id_original'] for row in shared}, {'font', 'typeface'})
        self.assertNotEqual(shared[0]['source_file_sha256'], shared[1]['source_file_sha256'])
        self.assertNotEqual(shared[0]['sample_id'], shared[1]['sample_id'])
        self.assertNotEqual(shared[0]['source_span'], shared[1]['source_span'])

    def test_differing_opening_analogy_and_alt_text_are_not_fuzzy_merged(self):
        occurrences = rows(self.output / 'knowledge-occurrences.jsonl')
        by_term = {name: [row for row in occurrences if resolve(row['source_glossary_term_ref'])['term_id_original'] == name] for name in ['font', 'typeface']}
        for index in [0, 1]:
            self.assertNotEqual(by_term['font'][index]['original_knowledge_ref'], by_term['typeface'][index]['original_knowledge_ref'])
        font = resolve(by_term['font'][0]['original_knowledge_ref'])['decoded_source_text_original']
        typeface = resolve(by_term['typeface'][0]['original_knowledge_ref'])['decoded_source_text_original']
        self.assertTrue(font.startswith('A [typeface](/glossary/typeface)'))
        self.assertTrue(typeface.startswith('A typeface is the underlying'))
        self.assertIn('It’s a manifestation', resolve(by_term['font'][1]['original_knowledge_ref'])['decoded_source_text_original'])
        self.assertIn('A font is a manifestation', resolve(by_term['typeface'][1]['original_knowledge_ref'])['decoded_source_text_original'])
        figures = [row for row in rows(self.output / 'figure-source-associations.jsonl') if resolve(row['source_glossary_term_ref'])['term_id_original'] in {'font', 'typeface'}]
        self.assertNotEqual(figures[0]['source_alt_text_original'], figures[1]['source_alt_text_original'])
        self.assertTrue(any('the latter representing the font' in row['source_alt_text_original'] for row in figures))
        self.assertTrue(any('the latter represents the font' in row['source_alt_text_original'] for row in figures))

    def test_identical_excerpt_values_keep_separate_original_metadata_fields_outside_prose_counts(self):
        terms = rows(self.output / 'source-glossary-terms.jsonl')
        excerpts = [(term, field) for term in terms for field in term['source_fields_original_in_order'] if field['source_field_original'] == 'excerpt']
        self.assertEqual((sum(len(row['source_fields_original_in_order']) for row in terms), len(excerpts), len({field['decoded_value_original'] for _, field in excerpts})), (23, 4, 3))
        identical = [(term, field) for term, field in excerpts if term['term_id_original'] in {'font', 'typeface'}]
        self.assertEqual(identical[0][1]['decoded_value_original'], identical[1][1]['decoded_value_original'])
        self.assertNotEqual(identical[0][0]['source_path'], identical[1][0]['source_path'])
        self.assertNotEqual(identical[0][0]['sample_id'], identical[1][0]['sample_id'])
        for term, _ in excerpts:
            self.assertIs(term['original_metadata_excerpt_is_separate_from_complete_body_paragraphs'], True)
            self.assertIsNone(term['official_train_test_split_original'])

    def test_same_video_URL_keeps_two_inert_source_occurrences_without_fetching_or_embedding(self):
        contexts = rows(self.output / 'inert-related-content-url-contexts.jsonl')
        self.assertEqual((len(contexts), len({row['source_original_related_content_url_field']['decoded_value_original'] for row in contexts})), (2, 1))
        self.assertEqual({resolve(row['source_glossary_term_ref'])['term_id_original'] for row in contexts}, {'font', 'typeface'})
        self.assertNotEqual(contexts[0]['sample_id'], contexts[1]['sample_id'])
        for row in contexts:
            term = resolve(row['source_glossary_term_ref'])
            self.assertEqual(term['source_fields_original_in_order'][row['source_metadata_field_position']], row['source_original_related_content_url_field'])
            self.assertEqual(row['source_original_related_content_url_field']['decoded_value_original'], 'https://www.youtube.com/embed/UvVXwLWIwDM')
            self.assertIs(row['external_content_downloaded_embedded_or_executed'], False)
            self.assertIs(row['outside_video_license_native_availability_duration_or_preference_inferred'], False)

    def test_thirteen_native_lesson_occurrences_retain_three_pairs_of_shared_existing_guides(self):
        relations = rows(self.output / 'term-existing-guide-relations.jsonl')
        self.assertEqual((len(relations), len({digest(row['existing_original_guide_article_ref']) for row in relations})), (13, 10))
        expected = {'why_care_about_typography': {'font', 'typeface'}, 'introducing_weights_styles': {'font', 'typeface'}, 'introducing_variable_fonts': {'font', 'family_or_type_family_or_font_family'}}
        for lesson, terms in expected.items():
            shared = [row for row in relations if row['related_lesson_id_original'] == lesson]
            self.assertEqual(len(shared), 2)
            self.assertEqual({resolve(row['source_glossary_term_ref'])['term_id_original'] for row in shared}, terms)
            self.assertEqual(shared[0]['existing_original_guide_article_ref'], shared[1]['existing_original_guide_article_ref'])

    def test_full_contexts_and_independent_reuse_proof_cover_original_body_and_UTF8_spans(self):
        proof = self.qualification['exact_in_batch_prose_reuse_occurrences'][0]
        self.assertEqual(len(self.qualification['exact_in_batch_prose_reuse_occurrences']), 1)
        original_values = []
        for path, sha, position in [(proof['duplicate_source_body_path'], proof['duplicate_source_body_sha256'], proof['duplicate_source_span']), (proof['canonical_first_source']['source_body_path'], proof['canonical_first_source']['source_body_sha256'], proof['canonical_first_source']['source_span'])]:
            source = self.plan['sources'][path]; self.assertEqual(source['sha256'], sha)
            text = (ROOT / self.plan['cache'] / source['git_blob_sha']).read_bytes().decode()
            a, b = position['unicode_start'], position['unicode_end']
            self.assertEqual(span(text, a, b), position)
            self.assertEqual(hashlib.sha256(text[a:b].encode()).hexdigest(), proof['exact_text_sha256'])
            original_values.append(text[a:b])
        self.assertEqual(original_values[0], original_values[1])
        contexts = rows(self.output / 'term-training-contexts.jsonl'); self.assertEqual(len(contexts), 4)
        for context in contexts:
            term = resolve(context['source_glossary_term_ref']); source = self.plan['sources'][term['source_body_path']]
            text = (ROOT / self.plan['cache'] / source['git_blob_sha']).read_bytes().decode(); pieces = []
            for block in context['source_block_refs_in_original_order']:
                row = resolve(block['source_record_ref']); position = row.get('source_span', row.get('source_figure_span')); a, b = position['unicode_start'], position['unicode_end']
                pieces.append((a, text[a:b]))
                if block['source_block_kind'] == 'complete_original_author_prose':
                    self.assertEqual(text[a:b], resolve(row['original_knowledge_ref'])['decoded_source_text_original'])
            for gap in context['original_whitespace_gap_contexts']:
                pieces.append((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']))
            self.assertEqual(''.join(value for _, value in sorted(pieces)), text)

    def test_old_1322_samples_are_frozen_and_Roboto_examples_create_no_native_profile_or_variant_claim(self):
        known = set(); fp = self.manifest['input_fingerprint']
        for path, expected_sha in {**fp['all_frozen_original_guide_knowledge_manifests'], **fp['prior_original_glossary_manifests']}.items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected_sha)
            known.update(row['exact_text_sha256'] for row in rows((ROOT / path).parent / 'original-knowledge.jsonl'))
        self.assertEqual(len(known), 1322)
        self.assertFalse(known & {row['exact_text_sha256'] for row in rows(self.output / 'original-knowledge.jsonl')})
        figures = rows(self.output / 'figure-source-associations.jsonl')
        self.assertEqual((len(figures), sum(row['source_caption_text_original'] is None for row in figures)), (4, 4))
        self.assertTrue(any('six weights from Thin to Black' in row['source_alt_text_original'] for row in figures))
        for row in figures:
            self.assertIs(row['native_image_asset_bytes_available_or_checksum_verified'], False)
            self.assertIs(row['native_font_permission_or_independent_design_inferred'], False)
        self.assertEqual((self.manifest['new_native_font_or_image_originals'], self.manifest['new_font_profiles_or_original_guide_articles_or_modules'], self.manifest['new_author_pairing_examples_or_human_preference_votes']), (0, 0, 0))
        self.assertIs(self.manifest['raw_material_counters_advanced'], False)
        self.assertEqual(self.manifest['model_training'], 'not_performed')


if __name__ == '__main__':
    unittest.main()
