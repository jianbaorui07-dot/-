import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from distill_rico_annotation_metadata import digest
from google_fonts_glossary_ancestry import verified_glossary_parents


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(reference):
    row = next(row for row in rows(ROOT / reference['path'])
               if row.get('sample_id', row.get('profile_id')) == reference['record_id'])
    if digest(row) != reference['record_sha256']:
        raise ValueError('Changed original referenced record')
    return row


PLAN = ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-003-plan.json'


class OrderedGlossaryAncestryTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(PLAN.read_bytes())
        self.qualification = json.loads((ROOT / self.plan['source_scope_qualification']).read_bytes())

    def test_missing_reordered_or_wrong_last_parent_is_rejected(self):
        parents = self.plan['prior_original_glossary_manifests']
        for replacement in [dict(list(parents.items())[1:]), dict(reversed(list(parents.items())))]:
            changed = copy.deepcopy(self.plan)
            changed['prior_original_glossary_manifests'] = replacement
            with self.assertRaises(AssertionError):
                verified_glossary_parents(changed, self.qualification, changed['all_frozen_original_guide_knowledge_manifests'], {})
        changed = copy.deepcopy(self.qualification)
        changed['prepared_parent_glossary_manifest'] = next(iter(parents))
        with self.assertRaises(AssertionError):
            verified_glossary_parents(self.plan, changed, self.plan['all_frozen_original_guide_knowledge_manifests'], {})

    def test_parents_preserve_actual_hashes_IDs_and_reject_existing_text_collision(self):
        known = {}
        counts, terms = verified_glossary_parents(self.plan, self.qualification, self.plan['all_frozen_original_guide_knowledge_manifests'], known)
        self.assertEqual(dict(counts), {'samples': 26, 'occurrences': 26, 'terms': 8, 'figures': 9, 'caption_font_links': 1})
        self.assertEqual((len(known), len(terms)), (26, 8))
        self.assertIn(('google/fonts', self.plan['source_revision'], 'legibility'), terms)
        first_hash = next(iter(known))
        with self.assertRaises(AssertionError):
            verified_glossary_parents(self.plan, self.qualification, self.plan['all_frozen_original_guide_knowledge_manifests'], {first_hash: known[first_hash]})


class ActualOriginalSpacingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads(PLAN.read_bytes())
        cls.output = ROOT / cls.plan['output']
        cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())

    def test_eleven_original_paragraphs_are_unique_against_1303_prepared_samples(self):
        known = set()
        fp = self.manifest['input_fingerprint']
        for path in list(fp['all_frozen_original_guide_knowledge_manifests']) + list(fp['prior_original_glossary_manifests']):
            known.update(row['exact_text_sha256'] for row in rows((ROOT / path).parent / 'original-knowledge.jsonl'))
        samples = rows(self.output / 'original-knowledge.jsonl')
        self.assertEqual((len(known), len(samples), len({row['exact_text_sha256'] for row in samples})), (1303, 11, 11))
        self.assertFalse(known & {row['exact_text_sha256'] for row in samples})
        for row in samples:
            self.assertEqual(hashlib.sha256(row['decoded_source_text_original'].encode()).hexdigest(), row['exact_text_sha256'])
            self.assertIs(row['source_instructions_executed'], False)
            self.assertIs(row['universal_aesthetic_or_independently_measured_truth'], False)

    def test_ordinary_figure_captions_are_separate_from_prose_and_font_or_vote_labels(self):
        figures = rows(self.output / 'figure-source-associations.jsonl')
        captions = [row['source_caption_text_original'] for row in figures if row['source_caption_text_original'] is not None]
        self.assertEqual((len(figures), len(captions)), (4, 2))
        self.assertIn('Too tight, just right, and too open.', captions)
        self.assertTrue(any(caption.startswith('The first paragraph’s measure is very short') for caption in captions))
        samples = rows(self.output / 'original-knowledge.jsonl')
        self.assertFalse(set(captions) & {row['decoded_source_text_original'] for row in samples})
        self.assertFalse((self.output / 'caption-font-metadata-reference-links.jsonl').exists())
        for row in figures:
            self.assertIs(row['native_image_asset_bytes_available_or_checksum_verified'], False)
            self.assertIs(row['source_alt_caption_independently_visually_verified'], False)
            self.assertIs(row['native_font_permission_or_independent_design_inferred'], False)

    def test_original_punctuation_word_choice_and_metadata_excerpt_final_space_are_preserved(self):
        observations = rows(self.output / 'source-text-quality-observations.jsonl')
        self.assertEqual((len(observations), sum(len(row['original_literal_occurrences']) for row in observations)), (2, 2))
        literals = {item['literal_original'] for row in observations for item in row['original_literal_occurrences']}
        self.assertIn('(defined by the [type designer](/glossary/type_designer), or a custom kern', literals)
        self.assertIn('discreet base unit', literals)
        texts = [row['decoded_source_text_original'] for row in rows(self.output / 'original-knowledge.jsonl')]
        self.assertTrue(any('discreet base unit' in text for text in texts))
        self.assertFalse(any('discrete base unit' in text for text in texts))
        term = next(row for row in rows(self.output / 'source-glossary-terms.jsonl') if row['term_id_original'] == 'tracking_letter_spacing')
        excerpt = next(field for field in term['source_fields_original_in_order'] if field['source_field_original'] == 'excerpt')
        self.assertTrue(excerpt['decoded_value_original'].endswith('letter-spacing. '))
        self.assertTrue(excerpt['source_lexeme_original'].endswith('letter-spacing. "'))
        for row in observations:
            self.assertIs(row['source_text_repaired'], False)
            self.assertIsNone(row['suggested_text_replacement'])

    def test_readability_official_ID_stays_distinct_from_previous_legibility_alt_ID(self):
        current = next(row for row in rows(self.output / 'source-glossary-terms.jsonl') if row['term_id_original'] == 'readability')
        old = next(row for row in rows(ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-002/source-glossary-terms.jsonl') if row['term_id_original'] == 'legibility')
        self.assertNotEqual((current['sample_id'], current['source_path']), (old['sample_id'], old['source_path']))
        self.assertEqual(current['source_term_name_original'], 'Readability')
        self.assertEqual(old['source_fields_original_in_order'][0]['decoded_value_original'], 'legibility_readability')
        self.assertFalse(any(field['source_field_original'] == 'alt_ids' for field in current['source_fields_original_in_order']))
        self.assertFalse((self.output / 'original-alt-id-metadata-contexts.jsonl').exists())
        self.assertIs(current['per_term_author_or_global_contributor_link_inferred'], False)
        self.assertIsNone(current['official_train_test_split_original'])

    def test_two_distinct_term_occurrences_keep_the_same_existing_line_height_guide(self):
        relations = rows(self.output / 'term-existing-guide-relations.jsonl')
        self.assertEqual((len(relations), len({digest(row['existing_original_guide_article_ref']) for row in relations})), (7, 6))
        shared = [row for row in relations if row['related_lesson_id_original'] == 'choosing_a_suitable_line_height']
        self.assertEqual(len(shared), 2)
        self.assertEqual({resolve(row['source_glossary_term_ref'])['term_id_original'] for row in shared}, {'measure_line_length', 'rhythm'})
        self.assertEqual(shared[0]['existing_original_guide_article_ref'], shared[1]['existing_original_guide_article_ref'])
        self.assertNotEqual(shared[0]['sample_id'], shared[1]['sample_id'])
        for relation in relations:
            self.assertEqual(resolve(relation['existing_original_guide_article_ref'])['lesson_id_original'], relation['related_lesson_id_original'])
            self.assertIs(relation['native_lesson_id_normalized_or_relationship_invented'], False)

    def test_four_contexts_reconstruct_all_original_bytes_and_separate_frozen_histories(self):
        contexts = rows(self.output / 'term-training-contexts.jsonl')
        self.assertEqual(len(contexts), 4)
        for context in contexts:
            term = resolve(context['source_glossary_term_ref'])
            source = self.plan['sources'][term['source_body_path']]
            text = (ROOT / self.plan['cache'] / source['git_blob_sha']).read_bytes().decode()
            pieces = []
            for block in context['source_block_refs_in_original_order']:
                row = resolve(block['source_record_ref'])
                position = row.get('source_span', row.get('source_figure_span'))
                pieces.append((position['unicode_start'], text[position['unicode_start']:position['unicode_end']]))
            for gap in context['original_whitespace_gap_contexts']:
                pieces.append((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']))
            self.assertEqual(''.join(value for _, value in sorted(pieces)), text)
            self.assertEqual(context['source_additional_metadata_context_refs'], [])
            for reference in context['source_text_quality_observation_refs']:
                self.assertEqual(resolve(reference)['source_glossary_term_ref'], context['source_glossary_term_ref'])
        counts = self.manifest['counts']
        self.assertEqual((counts['old_original_glossary_manifests_frozen'], counts['old_original_glossary_samples_frozen'], counts['old_original_guide_unique_samples_frozen'], counts['old_original_guide_mentions_frozen'], counts['old_separate_guide_name_resolution_edges_frozen']), (2, 26, 1277, 105, 34))
        self.assertEqual((self.manifest['new_native_font_or_image_originals'], self.manifest['new_author_pairing_examples_or_human_preference_votes']), (0, 0))


if __name__ == '__main__':
    unittest.main()
