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
from google_fonts_glossary_role_source import PROMOTION, SCOPE, checked_body_parts
from validate_google_fonts_glossary_role_source import body_parts as independent_body_parts


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(reference):
    row = next(row for row in rows(ROOT / reference['path'])
               if row.get('sample_id', row.get('profile_id')) == reference['record_id'])
    if digest(row) != reference['record_sha256']:
        raise ValueError('Changed original referenced record')
    return row


def hold_for(text):
    start = text.index(PROMOTION)
    return {'source_path': 'cc-by-sa/knowledge/glossary/terms/typographer/content.md',
            'source_span': span(text, start, start + len(PROMOTION)), 'scope': SCOPE,
            'original_source_markup': PROMOTION,
            'source_promotional_statement_executed_or_promoted_to_actual_skill_training_or_knowledge': False}


class CompletePromotionBoundaryTests(unittest.TestCase):
    def test_only_complete_qualified_promotion_is_separate_from_technical_paragraphs(self):
        text = '原文 technical paragraph.\n\n' + PROMOTION + '\n'
        hold = hold_for(text)
        actual, _, _, _ = checked_body_parts(text, [hold])
        independent, _ = independent_body_parts(text, [hold])
        self.assertEqual([row['decoded_source_text_original'] for row in actual], ['原文 technical paragraph.'])
        self.assertEqual([row[0] for row in independent], ['原文 technical paragraph.'])
        self.assertEqual(text[hold['source_span']['unicode_start']:hold['source_span']['unicode_end']], PROMOTION)

    def test_partial_changed_expanded_scope_or_executed_claim_is_rejected(self):
        text = 'Technical paragraph.\n\n' + PROMOTION + '\n'
        hold = hold_for(text)
        changes = [('scope', 'arbitrary_prose_removal'), ('source_path', 'cc-by-sa/knowledge/glossary/terms/typography/content.md'),
                   ('source_promotional_statement_executed_or_promoted_to_actual_skill_training_or_knowledge', True),
                   ('original_source_markup', PROMOTION.replace('you’re', 'you are'))]
        for key, value in changes:
            changed = copy.deepcopy(hold); changed[key] = value
            with self.assertRaises(ValueError):
                checked_body_parts(text, [changed])
            with self.assertRaises(AssertionError):
                independent_body_parts(text, [changed])
        changed = copy.deepcopy(hold)
        changed['source_span'] = span(text, changed['source_span']['unicode_start'] + 1, changed['source_span']['unicode_end'])
        with self.assertRaises(ValueError):
            checked_body_parts(text, [changed])
        with self.assertRaises(AssertionError):
            independent_body_parts(text, [changed])

    def test_promotion_substring_cannot_delete_part_of_a_larger_original_paragraph(self):
        text = 'Technical qualification. ' + PROMOTION + '\n'
        with self.assertRaises(ValueError):
            checked_body_parts(text, [hold_for(text)])
        with self.assertRaises(AssertionError):
            independent_body_parts(text, [hold_for(text)])


class ActualOriginalRoleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-004-plan.json').read_bytes())
        cls.output = ROOT / cls.plan['output']
        cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())

    def test_eight_substantive_paragraphs_are_new_and_complete_while_promotion_is_not_a_target(self):
        samples = rows(self.output / 'original-knowledge.jsonl')
        hashes = {row['exact_text_sha256'] for row in samples}
        known = set(); fp = self.manifest['input_fingerprint']
        for path in list(fp['all_frozen_original_guide_knowledge_manifests']) + list(fp['prior_original_glossary_manifests']):
            known.update(row['exact_text_sha256'] for row in rows((ROOT / path).parent / 'original-knowledge.jsonl'))
        self.assertEqual((len(known), len(samples), len(hashes)), (1314, 8, 8))
        self.assertFalse(known & hashes)
        self.assertNotIn(hashlib.sha256(PROMOTION.encode()).hexdigest(), hashes)
        texts = [row['decoded_source_text_original'] for row in samples]
        self.assertTrue(any(text.startswith('In the pre-digital age, typesetting') and text.endswith('the aim of **Google Fonts Knowledge**.') for text in texts))
        for row in samples:
            self.assertEqual(hashlib.sha256(row['decoded_source_text_original'].encode()).hexdigest(), row['exact_text_sha256'])
            self.assertIs(row['source_instructions_executed'], False)
            self.assertIs(row['universal_aesthetic_or_independently_measured_truth'], False)

    def test_roles_native_IDs_original_excerpts_and_absent_authors_are_distinct(self):
        terms = rows(self.output / 'source-glossary-terms.jsonl')
        self.assertEqual({row['term_id_original'] for row in terms}, {'type_designer', 'typographer', 'typesetting', 'typography'})
        self.assertEqual(sum(len(row['source_fields_original_in_order']) for row in terms), 15)
        self.assertEqual(sum(field['source_field_original'] == 'excerpt' for row in terms for field in row['source_fields_original_in_order']), 4)
        texts = [row['decoded_source_text_original'] for row in rows(self.output / 'original-knowledge.jsonl')]
        self.assertTrue(any('someone who designs typefaces' in text and 'designs *with* typefaces' in text for text in texts))
        self.assertTrue(any('A typographer is *not* someone who designs' in text for text in texts))
        for row in terms:
            self.assertIs(row['per_term_author_fields_present'], False)
            self.assertIs(row['per_term_author_or_global_contributor_link_inferred'], False)
            self.assertIsNone(row['official_train_test_split_original'])

    def test_seven_relations_keep_three_separate_term_occurrences_for_each_shared_guide(self):
        relations = rows(self.output / 'term-existing-guide-relations.jsonl')
        self.assertEqual((len(relations), len({digest(row['existing_original_guide_article_ref']) for row in relations})), (7, 3))
        for lesson in ['why_care_about_typography', 'choosing_reliable_typefaces']:
            shared = [row for row in relations if row['related_lesson_id_original'] == lesson]
            self.assertEqual(len(shared), 3)
            self.assertEqual({resolve(row['source_glossary_term_ref'])['term_id_original'] for row in shared}, {'typographer', 'typesetting', 'typography'})
            self.assertEqual(len({row['sample_id'] for row in shared}), 3)
        for row in relations:
            self.assertEqual(resolve(row['existing_original_guide_article_ref'])['lesson_id_original'], row['related_lesson_id_original'])
            self.assertIs(row['native_lesson_id_normalized_or_relationship_invented'], False)

    def test_complete_context_retains_inert_promotion_after_figure_and_covers_all_bytes(self):
        promotions = rows(self.output / 'publisher-promotional-paragraph-contexts.jsonl')
        self.assertEqual(len(promotions), 1)
        self.assertEqual(promotions[0]['original_source_markup'], PROMOTION)
        self.assertIs(promotions[0]['source_promotional_statement_promoted_to_design_knowledge_target'], False)
        contexts = rows(self.output / 'term-training-contexts.jsonl')
        self.assertEqual(len(contexts), 4)
        for context in contexts:
            term = resolve(context['source_glossary_term_ref'])
            source = self.plan['sources'][term['source_body_path']]
            text = (ROOT / self.plan['cache'] / source['git_blob_sha']).read_bytes().decode()
            pieces = []
            for index, block in enumerate(context['source_block_refs_in_original_order']):
                row = resolve(block['source_record_ref']); position = row.get('source_span', row.get('source_figure_span'))
                pieces.append((position['unicode_start'], text[position['unicode_start']:position['unicode_end']]))
                if block['source_block_kind'] == 'complete_inert_original_publisher_promotional_paragraph_not_design_knowledge':
                    self.assertEqual(term['term_id_original'], 'typographer')
                    self.assertEqual(row, promotions[0])
                    self.assertEqual(context['source_block_refs_in_original_order'][index - 1]['source_block_kind'], 'inert_source_figure_alt_and_caption')
            for gap in context['original_whitespace_gap_contexts']:
                pieces.append((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']))
            self.assertEqual(''.join(value for _, value in sorted(pieces)), text)

    def test_shared_image_subtree_metadata_keeps_two_source_associations_and_zero_native_identity_claims(self):
        figures = rows(self.output / 'figure-source-associations.jsonl')
        self.assertEqual((len(figures), sum(row['source_caption_text_original'] is None for row in figures)), (4, 4))
        shared = [row for row in figures if resolve(row['source_glossary_term_ref'])['term_id_original'] in {'typographer', 'typography'}]
        self.assertEqual(len(shared), 2)
        self.assertEqual(shared[0]['source_alt_text_original'], shared[1]['source_alt_text_original'])
        self.assertNotEqual(shared[0]['source_asset_path_in_repository'], shared[1]['source_asset_path_in_repository'])
        for term in ['typographer', 'typography']:
            tree = json.loads((ROOT / self.plan['cache'] / (term + '-tree.json')).read_bytes())
            self.assertEqual(next(row['sha'] for row in tree['tree'] if row['path'] == 'images'), 'b1fab948ba7d15701925b8ed12bdd287c5bad2b6')
        for row in shared:
            self.assertIs(row['native_image_asset_bytes_available_or_checksum_verified'], False)
            self.assertIs(row['native_font_permission_or_independent_design_inferred'], False)
        self.assertEqual(self.manifest['new_native_font_or_image_originals'], 0)
        self.assertEqual(self.manifest['new_independent_source_repositories_or_datasets'], 0)
        self.assertEqual(self.manifest['counts']['old_original_glossary_samples_frozen'], 37)


if __name__ == '__main__':
    unittest.main()
