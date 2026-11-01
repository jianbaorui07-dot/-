"""Original variable-font context boundaries, inert metadata and caption provenance."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_variable_benefits_source import checked_benefits, checked_body_parts, caption_font_anchor
from validate_google_fonts_glossary_variable_benefits_source import original_benefits, body_parts
import validate_google_fonts_glossary_variable_benefits as auditor


class VariableFontKnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-011-plan.json').read_bytes())
        cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.hold = cls.q['source_complete_variable_benefits_contexts'][0]
        cls.output = ROOT / cls.p['output']
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {entry['path']: [json.loads(line) for line in (cls.output / entry['path']).read_bytes().splitlines()]
                 for entry in cls.m['outputs']}
        cls.terms = {row['term_id_original']: row for row in cls.g['source-glossary-terms.jsonl']}

    def body(self, term):
        receipt = self.p['sources'][self.terms[term]['source_body_path']]
        return (ROOT / self.p['cache'] / receipt['git_blob_sha']).read_bytes().decode()

    def test_whole_benefit_context_preserves_numbered_order_qualifiers_numbers_and_final_LF(self):
        text = self.body('variable_fonts')
        self.assertEqual(checked_benefits(text, self.hold), original_benefits(text, self.hold))
        items = self.hold['source_items_original_in_order']
        self.assertEqual([item['source_item_marker_original'] for item in items], ['1.', '2.', '3.'])
        self.assertEqual(self.hold['original_source_markup'], self.hold['source_lead_original'] + self.hold['source_lead_list_gap_original'] + ''.join(item['source_item_lexeme_original'] for item in items))
        self.assertIn('_directly_', items[1]['source_item_content_original'])
        self.assertIn('Regular (400) and Medium (500), a weight of 427 might', items[1]['source_item_content_original'])
        self.assertIn('_indirectly_, based on context. For example,', items[2]['source_item_content_original'])
        self.assertTrue(self.hold['original_source_markup'].endswith('\n'))
        p = self.hold['source_span']
        self.assertEqual(p['utf8_byte_end'], len(text.encode()))
        self.assertEqual(text.encode()[p['utf8_byte_start']:p['utf8_byte_end']], self.hold['original_source_markup'].encode())

    def test_partial_reordered_relabelled_or_rewritten_contexts_are_rejected_by_both_parsers(self):
        variants = []
        for key, value in [('original_source_markup', self.hold['source_list_original_markup']),
                           ('source_lead_list_gap_original', '\n'), ('source_item_count', 2),
                           ('source_instructions_CSS_or_font_controls_executed', True)]:
            item = copy.deepcopy(self.hold); item[key] = value; variants.append(item)
        item = copy.deepcopy(self.hold); item['source_items_original_in_order'].reverse(); variants.append(item)
        item = copy.deepcopy(self.hold); item['source_span']['utf8_byte_end'] -= 1; variants.append(item)
        item = copy.deepcopy(self.hold); item['source_items_original_in_order'][1]['source_item_content_original'] = '427 is the perfect weight.'; variants.append(item)
        for item in variants:
            for parser in (checked_benefits, original_benefits):
                with self.subTest(parser=parser.__name__, item=item):
                    with self.assertRaises((ValueError, AssertionError)):
                        parser(self.body('variable_fonts'), item)
        for source in (self.body('variable_fonts').replace('2. **To express:**', '1. **To express:**'),
                       self.body('variable_fonts').replace('427 might', '428 will'), self.body('variable_fonts').rstrip('\n')):
            for parser in (checked_benefits, original_benefits):
                with self.assertRaises((ValueError, AssertionError)):
                    parser(source, self.hold)

    def test_unqualified_ordered_lists_cannot_become_standalone_paragraphs(self):
        for parser in (checked_body_parts, body_parts):
            for text in (self.body('variable_fonts'), 'Lead\n\n1. one\n2. two\n', '1) one\n', '```css\np {}\n```\n'):
                with self.subTest(parser=parser.__name__, text=text[:30]):
                    with self.assertRaises((ValueError, AssertionError)):
                        parser(text, [])

    def test_standalone_targets_exclude_dependent_lead_and_list_items(self):
        originals = [row['decoded_source_text_original'] for row in self.g['original-knowledge.jsonl']]
        source = []
        for term in self.terms:
            holds = [self.hold] if term == 'variable_fonts' else []
            p, headings, _, resources = checked_body_parts(self.body(term), holds)
            independent, _ = body_parts(self.body(term), holds)
            self.assertEqual([(row['decoded_source_text_original'], row['source_span']) for row in p], independent)
            self.assertFalse(headings or resources)
            source.extend(row['decoded_source_text_original'] for row in p)
        self.assertEqual(originals, source)
        self.assertEqual(len(originals), 12)
        self.assertNotIn(self.hold['source_lead_original'], originals)
        for item in self.hold['source_items_original_in_order']:
            self.assertNotIn(item['source_item_content_original'], originals)
        self.assertFalse(self.g['original-variable-benefit-contexts.jsonl'][0]['dependent_lead_or_list_items_promoted_to_standalone_targets'])

    def test_source_snapshot_inline_CSS_variable_axis_ID_and_instance_examples_remain_original(self):
        originals = [row['decoded_source_text_original'] for row in self.g['original-knowledge.jsonl']]
        self.assertTrue(any('relatively new' in row and 'introduced in 2016' in row for row in originals))
        self.assertTrue(any('all five of which are registered' in row for row in originals))
        self.assertTrue(any('`font-variation-settings` attribute' in row and '`font-optical-sizing`' in row for row in originals))
        self.assertTrue(any('“[Recursive](https://fonts.google.com/specimen/Recursive) Light”' in row for row in originals))
        self.assertIn('axis_in_variable_fonts', self.terms)
        self.assertNotIn('axis_in_type_design', self.terms)
        self.assertTrue(all(row['source_instructions_executed'] is False and row['universal_aesthetic_or_independently_measured_truth'] is False for row in self.g['original-knowledge.jsonl']))

    def test_Grade_print_screen_paper_qualifications_and_source_alt_wording_are_not_repaired(self):
        originals = [row['decoded_source_text_original'] for row in self.g['original-knowledge.jsonl']]
        self.assertTrue(any('With printed text, the opposite is true (although the amount depends on the quality of the paper, as noted).' in row for row in originals))
        self.assertTrue(any('without changing the width of the [glyph]' in row and 'which usually has an effect' in row for row in originals))
        observation = self.g['source-text-quality-observations.jsonl'][0]
        self.assertFalse(observation['source_text_repaired'])
        self.assertEqual([row['literal_original'] for row in observation['original_literal_occurrences']], ['a their'])
        p = observation['original_literal_occurrences'][0]['source_span']
        self.assertEqual(self.body('variable_fonts').encode()[p['utf8_byte_start']:p['utf8_byte_end']], b'a their')

    def test_duplicate_literal_URL_occurrences_are_separate_inert_metadata(self):
        rows = self.g['inert-related-content-url-contexts.jsonl']
        self.assertEqual([row['source_original_related_content_url_field']['decoded_value_original'] for row in rows], ['https://www.youtube.com/embed/SXxI0fLtQyE'] * 2)
        self.assertNotEqual(rows[0]['source_glossary_term_ref'], rows[1]['source_glossary_term_ref'])
        self.assertTrue(all(row['external_content_downloaded_embedded_or_executed'] is False for row in rows))
        for term in self.terms.values():
            self.assertIsNone(term['official_train_test_split_original'])
            self.assertFalse(term['per_term_author_fields_present'])

    def test_caption_matches_only_literal_name_and_encoded_URL_without_visual_inference(self):
        caption = 'Typeface: <a href="https://fonts.google.com/specimen/Roboto+Serif">Roboto Serif</a>'
        self.assertEqual(caption_font_anchor(caption)['name_original'], 'Roboto Serif')
        for changed in (caption.replace('Roboto Serif', 'roboto serif'), caption.replace('+', '%20'), caption.replace('Roboto', 'Source')):
            with self.assertRaises(ValueError):
                caption_font_anchor(changed)
        self.assertIsNone(caption_font_anchor('Variations can be combined.'))
        link = self.g['caption-font-metadata-reference-links.jsonl'][0]
        self.assertEqual(link['accepted_existing_source_only_font_metadata_ref'], self.p['prepared_new_caption_font_profile_reference'])
        self.assertFalse(link['url_decoded_or_name_normalized'])
        self.assertFalse(link['caption_promoted_to_visual_font_identity_native_permission_or_preference'])
        for key, text in [('source_visible_font_name_span', 'Roboto Serif'), ('source_url_span', 'https://fonts.google.com/specimen/Roboto+Serif')]:
            p = link[key]
            self.assertEqual(self.body('grade').encode()[p['utf8_byte_start']:p['utf8_byte_end']], text.encode())

    def test_independent_auditor_rejects_wrong_caption_profile_revision_or_notice_hash(self):
        original_frozen = auditor.frozen
        font_path = (ROOT / self.p['prepared_new_caption_font_profile_manifest']).resolve()
        for key, value in [('revision', 'wrong-revision'), ('sha256', '0' * 64)]:
            def altered(path):
                m, g = original_frozen(path)
                if path.resolve() == font_path:
                    g = copy.deepcopy(g); g['family-profiles.jsonl'][0]['metadata_reference' if key == 'revision' else 'family_notice_reference'][key] = value
                return m, g
            with self.subTest(key=key), patch.object(auditor, 'frozen', side_effect=altered):
                with self.assertRaises(AssertionError):
                    auditor.validate(self.output)

    def test_full_body_reconstruction_retains_list_final_LF_order_and_all_original_UTF8_bytes(self):
        terms = {row['sample_id']: term for term, row in self.terms.items()}
        records = {(name, row['sample_id']): row for name, rows in self.g.items() for row in rows}
        for context in self.g['term-training-contexts.jsonl']:
            term = terms[context['source_glossary_term_ref']['record_id']]; text = self.body(term); pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; row = records[(Path(rr['path']).name, rr['record_id'])]
                self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
                p = row.get('source_span', row.get('source_figure_span'))
                pieces.append((p['unicode_start'], text[p['unicode_start']:p['unicode_end']]))
            pieces.extend((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']) for gap in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(original for _, original in sorted(pieces)).encode(), text.encode())
            if term == 'variable_fonts':
                self.assertEqual(context['source_block_refs_in_original_order'][-1]['source_block_kind'], 'complete_original_variable_benefits_lead_and_ordered_list')


if __name__ == '__main__':
    unittest.main()
