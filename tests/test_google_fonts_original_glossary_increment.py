import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from distill_rico_annotation_metadata import digest
from distill_uswds_type_spacing import span
from google_fonts_glossary_increment_source import (
    checked_body_parts, checked_wording_observation, term_metadata,
)


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(reference):
    row = next(row for row in rows(ROOT / reference['path'])
               if row.get('sample_id', row.get('profile_id')) == reference['record_id'])
    if digest(row) != reference['record_sha256']:
        raise ValueError('Changed referenced original record')
    return row


class GlossaryIncrementSourceBoundaries(unittest.TestCase):
    def test_additional_metadata_order_duplicates_and_URL_lexemes_are_original_data(self):
        source = ('alt_ids: "LEGIBILITY_readability"\nname: "Legibility"\n'
                  'excerpt: "Original  spacing"\nalt_ids: "LEGIBILITY_readability"\n'
                  'related_content_urls: "https://example.test/a+b?q=1"\n')
        fields = term_metadata(source)
        self.assertEqual([field['source_field_original'] for field in fields],
                         ['alt_ids', 'name', 'excerpt', 'alt_ids', 'related_content_urls'])
        self.assertEqual([field['source_field_occurrence_ordinal'] for field in fields], [0, 0, 0, 1, 0])
        self.assertEqual(fields[2]['decoded_value_original'], 'Original  spacing')
        self.assertEqual(fields[4]['source_lexeme_original'], '"https://example.test/a+b?q=1"')
        for suffix in ('author: "Unknown"\n', 'name: "Other"\n', 'execute: "No"\n'):
            with self.assertRaises(ValueError):
                term_metadata(source + suffix)

    def test_only_complete_exact_qualified_CSS_fence_is_excluded_from_original_prose(self):
        text = '原文 introduction:\n\n```css\np {\n\tline height:150%;\n}\n```\n'
        start = text.index('```')
        hold = {'source_span': span(text, start, len(text)),
                'original_source_markup': text[start:],
                'scope': 'complete_original_css_fence_inert_reference_not_author_prose_target',
                'original_source_language_label': 'css',
                'source_code_or_comments_executed_or_repaired': False}
        prose, headings, figures, resources = checked_body_parts(text, [hold])
        self.assertEqual([row['decoded_source_text_original'] for row in prose], ['原文 introduction:'])
        self.assertFalse(headings or figures or resources)
        with self.assertRaises(ValueError):
            checked_body_parts(text, [])
        with self.assertRaises(ValueError):
            checked_body_parts(text.replace('line height', 'line-height'), [hold])
        changed = copy.deepcopy(hold)
        changed['source_code_or_comments_executed_or_repaired'] = True
        with self.assertRaises(ValueError):
            checked_body_parts(text, [changed])
        changed = copy.deepcopy(hold)
        changed['source_span'] = span(text, start, len(text) - 4)
        changed['original_source_markup'] = text[start:-4]
        with self.assertRaises(ValueError):
            checked_body_parts(text, [changed])

    def test_wording_observations_reject_repairs_or_changed_UTF8_spans(self):
        text = '字 within in; “WAVE"; trailing space. '
        start = text.index('within in')
        observation = {'source_text_repaired': False, 'suggested_text_replacement': None,
                       'svg_pixels_code_or_browser_behavior_independently_tested': False,
                       'original_literal_occurrences': [{'literal_original': 'within in',
                           'source_span': span(text, start, start + len('within in'))}]}
        self.assertEqual(checked_wording_observation(text, observation), observation)
        changed = copy.deepcopy(observation)
        changed['original_literal_occurrences'][0]['source_span']['utf8_byte_start'] = start
        with self.assertRaises(ValueError):
            checked_wording_observation(text, changed)
        for key, value in [('source_text_repaired', True), ('suggested_text_replacement', 'within'),
                           ('svg_pixels_code_or_browser_behavior_independently_tested', True)]:
            changed = copy.deepcopy(observation)
            changed[key] = value
            with self.assertRaises(ValueError):
                checked_wording_observation(text, changed)


class ActualGlossaryIncrementBoundaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-002-plan.json').read_bytes())
        cls.output = ROOT / cls.plan['output']
        cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())

    def test_fourteen_complete_paragraphs_remain_distinct_and_keep_source_wording(self):
        samples = rows(self.output / 'original-knowledge.jsonl')
        self.assertEqual((len(samples), len({row['exact_text_sha256'] for row in samples})), (14, 14))
        prior = set()
        old = self.manifest['input_fingerprint']
        for path in list(old['all_frozen_original_guide_knowledge_manifests']) + list(old['prior_original_glossary_manifests']):
            for row in rows((ROOT / path).parent / 'original-knowledge.jsonl'):
                prior.add(row['exact_text_sha256'])
        self.assertEqual(len(prior), 1289)
        self.assertFalse(prior & {row['exact_text_sha256'] for row in samples})
        texts = [row['decoded_source_text_original'] for row in samples]
        self.assertTrue(any('within in' in text for text in texts))
        self.assertTrue(any(text.endswith('guide. ') for text in texts))
        self.assertFalse(any('```' in text or 'line height:150%' in text for text in texts))
        for row in samples:
            self.assertEqual(hashlib.sha256(row['decoded_source_text_original'].encode()).hexdigest(), row['exact_text_sha256'])
            self.assertIs(row['source_instructions_executed'], False)
            self.assertIs(row['universal_aesthetic_or_independently_measured_truth'], False)

    def test_original_alt_ID_URL_and_missing_caption_are_not_promoted(self):
        alt = rows(self.output / 'original-alt-id-metadata-contexts.jsonl')[0]
        term = resolve(alt['source_glossary_term_ref'])
        self.assertEqual((term['term_id_original'], alt['source_metadata_field_position']), ('legibility', 0))
        self.assertEqual(term['source_fields_original_in_order'][0], alt['source_original_alt_id_field'])
        self.assertEqual(alt['source_original_alt_id_field']['decoded_value_original'], 'legibility_readability')
        self.assertEqual(term['source_fields_original_in_order'][1]['source_field_original'], 'name')
        self.assertIs(alt['semantic_term_merge_profile_alias_or_navigation_action_inferred'], False)
        self.assertIs(alt['source_alt_id_promoted_to_crawler_next_work'], False)
        url = rows(self.output / 'inert-related-content-url-contexts.jsonl')[0]
        term = resolve(url['source_glossary_term_ref'])
        self.assertEqual(term['source_fields_original_in_order'][url['source_metadata_field_position']], url['source_original_related_content_url_field'])
        self.assertEqual(url['source_original_related_content_url_field']['decoded_value_original'], 'https://www.youtube.com/embed/ponRmWSzpDg')
        self.assertIs(url['external_content_downloaded_embedded_or_executed'], False)
        self.assertIs(url['outside_video_license_native_availability_duration_or_preference_inferred'], False)
        figures = rows(self.output / 'figure-source-associations.jsonl')
        self.assertEqual((len(figures), sum(row['source_caption_text_original'] is None for row in figures)), (4, 4))
        self.assertFalse((self.output / 'caption-font-metadata-reference-links.jsonl').exists())

    def test_contexts_cover_all_original_bytes_and_preserve_prose_CSS_adjacency(self):
        contexts = rows(self.output / 'term-training-contexts.jsonl')
        self.assertEqual(len(contexts), 4)
        for context in contexts:
            term = resolve(context['source_glossary_term_ref'])
            source = self.plan['sources'][term['source_body_path']]
            text = (ROOT / self.plan['cache'] / source['git_blob_sha']).read_bytes().decode()
            pieces, starts = [], []
            blocks = context['source_block_refs_in_original_order']
            for i, block in enumerate(blocks):
                row = resolve(block['source_record_ref'])
                position = row.get('source_span', row.get('source_figure_span'))
                starts.append(position['unicode_start'])
                pieces.append((position['unicode_start'], text[position['unicode_start']:position['unicode_end']]))
                if block['source_block_kind'] == 'complete_inert_original_CSS_fence_not_author_prose':
                    self.assertEqual(term['term_id_original'], 'line_height_leading')
                    self.assertEqual(len(row['original_source_markup']), 79)
                    self.assertIn('line height:150%; /* Equivalent to 24px */', row['original_source_markup'])
                    self.assertEqual(blocks[i - 1]['source_block_kind'], 'complete_original_author_prose')
                    occurrence = resolve(blocks[i - 1]['source_record_ref'])
                    paragraph = resolve(occurrence['original_knowledge_ref'])['decoded_source_text_original']
                    self.assertTrue(paragraph.endswith(':'))
            for gap in context['original_whitespace_gap_contexts']:
                pieces.append((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']))
            self.assertEqual(starts, sorted(starts))
            self.assertEqual(''.join(value for _, value in sorted(pieces)), text)
            for reference in context['source_additional_metadata_context_refs'] + context['source_text_quality_observation_refs']:
                self.assertEqual(resolve(reference)['source_glossary_term_ref'], context['source_glossary_term_ref'])

    def test_ten_exact_native_lesson_relations_keep_existing_guide_and_metadata_references(self):
        relations = rows(self.output / 'term-existing-guide-relations.jsonl')
        self.assertEqual((len(relations), len({digest(row['existing_original_guide_article_ref']) for row in relations})), (10, 10))
        for relation in relations:
            term = resolve(relation['source_glossary_term_ref'])
            article = resolve(relation['existing_original_guide_article_ref'])
            self.assertEqual(article['lesson_id_original'], relation['related_lesson_id_original'])
            self.assertEqual(term['source_fields_original_in_order'][relation['source_metadata_field_position']], relation['source_original_related_lesson_field'])
            self.assertIs(relation['native_lesson_id_normalized_or_relationship_invented'], False)
            self.assertIs(relation['existing_guide_article_rewritten_or_new_guide_inferred'], False)

    def test_source_quality_spans_and_frozen_histories_remain_separate(self):
        observations = rows(self.output / 'source-text-quality-observations.jsonl')
        self.assertEqual((len(observations), sum(len(row['original_literal_occurrences']) for row in observations)), (3, 5))
        literals = [item['literal_original'] for row in observations for item in row['original_literal_occurrences']]
        self.assertIn('“WAVE"', literals)
        self.assertIn('the the', literals)
        for row in observations:
            source = self.plan['sources'][row['source_path']]
            text = (ROOT / self.plan['cache'] / source['git_blob_sha']).read_bytes().decode()
            checked_wording_observation(text, row)
        old_path, expected = next(iter(self.manifest['input_fingerprint']['prior_original_glossary_manifests'].items()))
        self.assertEqual(hashlib.sha256((ROOT / old_path).read_bytes()).hexdigest(), expected)
        counts = self.manifest['counts']
        self.assertEqual((counts['old_original_guide_unique_samples_frozen'], counts['old_original_glossary_samples_frozen'], counts['old_original_guide_mentions_frozen'], counts['old_separate_guide_name_resolution_edges_frozen']), (1277, 12, 105, 34))
        self.assertEqual((self.manifest['new_native_font_or_image_originals'], self.manifest['new_author_pairing_examples_or_human_preference_votes']), (0, 0))
        self.assertIs(self.manifest['old_records_rewritten_or_regenerated'], False)


if __name__ == '__main__':
    unittest.main()
