"""Source-boundary checks for conditional comparisons and inert font wording."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_optical_comparison_source import checked_body_parts, checked_comparison
from validate_google_fonts_glossary_optical_comparison_source import body_parts, original_comparison


class OpticalComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-008-plan.json').read_bytes())
        cls.qualification = json.loads((ROOT / cls.plan['source_scope_qualification']).read_bytes())
        cls.spec = cls.qualification['source_complete_optical_comparison_contexts'][0]
        cls.cache = ROOT / cls.plan['cache']
        cls.sources = json.loads((cls.cache / 'source-files.json').read_bytes())
        cls.output = ROOT / cls.plan['output']
        cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.groups = {entry['path']: [json.loads(line) for line in (cls.output / entry['path']).read_bytes().splitlines()]
                      for entry in cls.manifest['outputs']}

    def text(self, term):
        source = self.sources[f'cc-by-sa/knowledge/glossary/terms/{term}/content.md']
        return (self.cache / source['git_blob_sha']).read_bytes().decode()

    def test_whole_comparison_keeps_qualifier_list_and_following_comparison(self):
        text = self.text('optical_sizes')
        self.assertEqual(checked_comparison(text, self.spec), original_comparison(text, self.spec))
        self.assertIn('tend to have:', self.spec['source_lead_original'])
        self.assertTrue(self.spec['source_following_continuation_original'].startswith('than those of their large'))
        self.assertEqual([item['source_item_ordinal'] for item in self.spec['source_items_original_in_order']], [0, 1, 2])
        self.assertEqual([item['source_item_content_original'] for item in self.spec['source_items_original_in_order']],
                         ['less stroke [contrast](/glossary/contrast),', 'more open spacing,', 'and taller [x-heights](/glossary/x_height)'])
        position = self.spec['source_span']
        self.assertGreater(position['utf8_byte_start'], position['unicode_start'])
        self.assertEqual(text.encode()[position['utf8_byte_start']:position['utf8_byte_end']], self.spec['original_source_markup'].encode())

    def test_partial_reordered_rewritten_or_independent_claim_specifications_rejected(self):
        bad = []
        item = copy.deepcopy(self.spec); item['original_source_markup'] = item['source_list_original_markup']; bad.append(item)
        item = copy.deepcopy(self.spec); item['source_items_original_in_order'].reverse(); bad.append(item)
        item = copy.deepcopy(self.spec); item['source_lead_original'] = item['source_lead_original'].replace('tend to have', 'have'); bad.append(item)
        item = copy.deepcopy(self.spec); item['source_following_continuation_original'] = ''; bad.append(item)
        item = copy.deepcopy(self.spec); item['source_qualifier_or_comparison_rewritten_or_items_promoted_to_independent_claims'] = True; bad.append(item)
        item = copy.deepcopy(self.spec); item['source_list_span']['utf8_byte_end'] -= 1; bad.append(item)
        item = copy.deepcopy(self.spec); item['source_path'] = item['source_path'].replace('optical_sizes', 'weight'); bad.append(item)
        for specification in bad:
            for parser in (checked_comparison, original_comparison):
                with self.subTest(parser=parser.__name__, changed=specification):
                    with self.assertRaises((ValueError, AssertionError)):
                        parser(self.text('optical_sizes'), specification)

    def test_unqualified_list_or_missing_original_comparison_cannot_become_prose(self):
        text = self.text('optical_sizes')
        for parser in (checked_body_parts, body_parts):
            with self.assertRaises((ValueError, AssertionError)):
                parser(text, [])
        for changed in (text.replace('tend to have:', 'have:'), text.replace('than those of their large', 'Different from large'),
                        text.replace('- more open spacing,\n', '')):
            for parser in (checked_comparison, original_comparison):
                with self.assertRaises((ValueError, AssertionError)):
                    parser(changed, self.spec)

    def test_dependent_paragraphs_and_three_items_excluded_from_standalone_targets(self):
        source_prose = []
        for term in ('optical_sizes', 'x_height', 'weight', 'style'):
            text = self.text(term)
            comparisons = [self.spec] if term == 'optical_sizes' else []
            prose, headings, _, resources = checked_body_parts(text, comparisons)
            independent, _ = body_parts(text, comparisons)
            self.assertFalse(headings or resources)
            self.assertEqual([(row['decoded_source_text_original'], row['source_span']) for row in prose], independent)
            source_prose.extend(row['decoded_source_text_original'] for row in prose)
        self.assertEqual(len(source_prose), 9)
        self.assertNotIn(self.spec['source_lead_original'], source_prose)
        self.assertNotIn(self.spec['source_following_continuation_original'], source_prose)
        self.assertTrue(all(item['source_item_content_original'] not in source_prose for item in self.spec['source_items_original_in_order']))
        delivered = [row['decoded_source_text_original'] for row in self.groups['original-knowledge.jsonl']]
        self.assertEqual(source_prose, delivered)
        self.assertEqual(len(self.groups['original-optical-comparison-contexts.jsonl']), 1)

    def test_full_context_restores_every_original_body_byte_and_exact_block_order(self):
        terms = {row['sample_id']: row for row in self.groups['source-glossary-terms.jsonl']}
        records = {(file, row['sample_id']): row for file, rows in self.groups.items() for row in rows}
        for context in self.groups['term-training-contexts.jsonl']:
            term = terms[context['source_glossary_term_ref']['record_id']]
            text = self.text(term['term_id_original'])
            fragments = []
            kinds = []
            for block in context['source_block_refs_in_original_order']:
                reference = block['source_record_ref']
                row = records[(Path(reference['path']).name, reference['record_id'])]
                self.assertEqual(hashlib.sha256(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest(), reference['record_sha256'])
                position = row.get('source_span', row.get('source_figure_span'))
                fragments.append((position['unicode_start'], text[position['unicode_start']:position['unicode_end']]))
                kinds.append(block['source_block_kind'])
            for gap in context['original_whitespace_gap_contexts']:
                fragments.append((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']))
            self.assertEqual(''.join(fragment for _, fragment in sorted(fragments)), text)
            if term['term_id_original'] == 'optical_sizes':
                self.assertEqual(kinds, ['complete_original_author_prose', 'inert_source_figure_alt_and_caption', 'complete_original_conditional_optical_size_comparison'])

    def test_descriptive_caption_and_style_source_serif_pro_alt_are_not_font_links(self):
        figures = self.groups['figure-source-associations.jsonl']
        captions = [row['source_caption_text_original'] for row in figures if row['source_caption_text_original'] is not None]
        self.assertEqual(len(captions), 1)
        self.assertTrue(captions[0].startswith('On the left, text set in four different optical sizes'))
        style = next(row for row in figures if row['source_path'].endswith('/style/content.md'))
        self.assertIn('of of', style['source_alt_text_original'])
        self.assertIn('Source Serif Pro', style['source_alt_text_original'])
        self.assertIsNone(style['source_caption_text_original'])
        self.assertNotIn('caption-font-metadata-reference-links.jsonl', self.groups)
        observations = self.groups['source-text-quality-observations.jsonl']
        self.assertEqual([occurrence['literal_original'] for occurrence in observations[0]['original_literal_occurrences']], ['of of', 'Source Serif Pro'])
        self.assertIs(observations[0]['source_text_repaired'], False)
        self.assertTrue(any('`font-style`' in row['decoded_source_text_original'] for row in self.groups['original-knowledge.jsonl']))
        self.assertNotIn('source-code-hold-contexts.jsonl', self.groups)

    def test_source_metadata_order_repeated_lesson_edges_and_absent_authors_preserved(self):
        terms = self.groups['source-glossary-terms.jsonl']
        self.assertEqual(sum(len(row['source_fields_original_in_order']) for row in terms), 22)
        for term in terms:
            self.assertFalse(term['per_term_author_fields_present'])
            self.assertIsNone(term['official_train_test_split_original'])
        relations = self.groups['term-existing-guide-relations.jsonl']
        self.assertEqual(len(relations), 14)
        self.assertEqual(len({row['related_lesson_id_original'] for row in relations}), 7)
        repeated = [row for row in relations if row['related_lesson_id_original'] == 'introducing_variable_fonts']
        self.assertEqual(len(repeated), 3)
        self.assertEqual(len({row['sample_id'] for row in repeated}), 3)

    def test_old_artifacts_remain_frozen_and_comparison_is_separately_counted(self):
        counts = self.manifest['counts']
        self.assertEqual((counts['new_unique_complete_original_author_prose_samples'], counts['new_complete_original_optical_comparison_contexts'], counts['original_list_item_occurrences_not_independent_claims']), (9, 1, 3))
        self.assertEqual((counts['frozen_original_native_link_occurrences'], counts['frozen_historical_null_targets'], counts['frozen_separate_native_target_resolution_edges']), (127, 72, 28))
        for path, expected in {self.plan['frozen_native_link_association_manifest']: self.plan['frozen_native_link_association_manifest_sha256'], **self.plan['frozen_native_target_resolution_manifests']}.items():
            raw = (ROOT / path).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), expected)
            manifest = json.loads(raw)
            for output in manifest['outputs']:
                self.assertEqual(hashlib.sha256((ROOT / path).parent.joinpath(output['path']).read_bytes()).hexdigest(), output['sha256'])
        self.assertEqual(self.manifest['new_native_font_or_image_originals'], 0)
        self.assertEqual(self.manifest['new_author_pairing_examples_or_human_preference_votes'], 0)
        self.assertFalse(self.manifest['raw_material_counters_advanced'])
        self.assertEqual(self.manifest['model_training'], 'not_performed')


if __name__ == '__main__':
    unittest.main()
