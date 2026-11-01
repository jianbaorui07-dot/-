"""Complete conventions, conditional typography, literal captions and original bytes."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_quotation_conventions_source import checked_conventions, checked_body_parts, plural_caption_anchors
from validate_google_fonts_glossary_quotation_conventions_source import original_conventions, body_parts, original_plural_caption_anchors
import validate_google_fonts_glossary_quotation_conventions as auditor


class NumeralsPunctuation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-018'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(line) for line in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes()); cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}
        cls.context = cls.q['source_complete_quotation_convention_contexts'][0]

    def body(self, term):
        path = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == key) for key in ids]

    def test_whole_house_style_paragraph_and_three_language_items_preserve_conditions_direction_and_spelling(self):
        c = self.context; t = self.body('quotation_mark')
        self.assertEqual(checked_conventions(t, c), original_conventions(t, c))
        self.assertIn('depending on the conventions of the publication’s style guide', c['source_lead_original'])
        self.assertIn('If in doubt', c['source_lead_original']); self.assertIn('quotes-inside-quotes', c['source_lead_original'])
        self.assertEqual([r['source_item_marker_original'] for r in c['source_items_original_in_order']], ['-', '-', '-'])
        self.assertTrue(c['source_items_original_in_order'][1]['source_item_content_original'].startswith('French, Russian, Portuguese, Turkish:'))
        self.assertTrue(c['source_items_original_in_order'][2]['source_item_content_original'].endswith('inverted quillemets; i.e., »Hamburgefonts«'))
        self.assertEqual(c['original_source_markup'], c['source_lead_original'] + c['source_lead_list_gap_original'] + ''.join(r['source_item_lexeme_original'] for r in c['source_items_original_in_order']))

    def test_partial_list_reordered_languages_changed_quotes_or_universal_claim_rejected(self):
        variants = []
        for key, value in [('original_source_markup', self.context['source_list_original_markup']), ('source_item_count', 2), ('source_English_style_guide_condition_or_language_items_rewritten_or_universally_generalized', True), ('source_fixing_instructions_quotation_tools_or_URLs_executed', True)]:
            r = copy.deepcopy(self.context); r[key] = value; variants.append(r)
        r = copy.deepcopy(self.context); r['source_items_original_in_order'].reverse(); variants.append(r)
        for r in variants:
            for parser in (checked_conventions, original_conventions):
                with self.subTest(parser=parser.__name__, row=r):
                    with self.assertRaises((AssertionError, ValueError)): parser(self.body('quotation_mark'), r)
        for parser in (checked_conventions, original_conventions):
            with self.assertRaises((AssertionError, ValueError)): parser(self.body('quotation_mark').replace('»Hamburgefonts«', '«Hamburgefonts»'), self.context)

    def test_context_lead_and_items_are_not_twenty_one_standalone_targets_or_executed_fixing_instructions(self):
        original = [r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl']]
        self.assertEqual((len(original), len(self.g['knowledge-occurrences.jsonl'])), (21, 21))
        self.assertNotIn(self.context['source_lead_original'], original)
        for item in self.context['source_items_original_in_order']: self.assertNotIn(item['source_item_content_original'], original)
        self.assertTrue(self.originals('quotation_mark')[-1].endswith('[Typographizer](https://github.com/frankrausch/Typographizer).'))
        self.assertTrue(all(r['source_instructions_executed'] is False and r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))
        for parser in (checked_body_parts, body_parts):
            with self.assertRaises((AssertionError, ValueError)): parser(self.body('quotation_mark'), [])

    def test_fraction_slash_distinction_repeated_three_eighths_and_source_coverage_claims_are_unrepaired(self):
        p = self.originals('fractions')
        self.assertIn('we’re usually referring', p[0]); self.assertIn('“3⁄4”', p[1]); self.assertIn('“3/4”', p[1])
        self.assertIn('many fonts', p[2]); self.assertIn('⅜, ⅜', p[2]); self.assertTrue(p[2].endswith('are not present in most fonts.'))
        alt = next(r['source_alt_text_original'] for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/fractions/content.md'))
        self.assertTrue(alt.endswith('The second version looks better.'))
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0)

    def test_numeral_source_four_flavors_and_embedded_guide_pointer_stay_in_one_complete_paragraph(self):
        p = self.originals('numerals_figures')
        self.assertIn('In many [fonts]', p[0])
        for literal in ['“lining”', '“oldstyle”', '“proportional”', '“tabular”', 'effectively four flavors']:
            self.assertIn(literal, p[1])
        self.assertTrue(p[1].endswith('[“Understanding numerals”](/lesson/understanding_numerals).'))
        self.assertEqual(len(p), 2)

    def test_ordinal_house_style_optical_design_and_faux_fallback_conditions_remain_complete(self):
        p = self.originals('ordinals')
        self.assertIn('publisher’s house style', p[1]); self.assertTrue(p[1].endswith('In French and Spanish, usage is much more common.'))
        self.assertIn('In most [typefaces]', p[2]); self.assertIn('not merely “shrunk”', p[2]); self.assertIn('optically sized', p[2])
        self.assertIn('without the ordinal [glyphs]', p[3]); self.assertIn('software may render', p[3])

    def test_super_subscript_usual_alignment_and_if_present_guidance_keep_both_source_figures(self):
        p = self.originals('superscript_subscript')
        self.assertIn('usually aligned slightly above', p[0]); self.assertIn('below the baseline', p[0]); self.assertIn('Subscript is mainly reserved', p[0])
        self.assertIn('if they exist', p[2])
        figs = [r for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/superscript_subscript/content.md')]
        self.assertEqual([r['image_path_original'] for r in figs], ['images/thumbnail.svg', 'images/superscript_subscript_2.svg'])
        self.assertIsNone(figs[1]['source_caption_text_original'])

    def test_hanging_left_to_right_conditions_double_space_and_ampersand_source_style_guide_qualifications_survive(self):
        p = self.originals('hanging_punctuation')
        self.assertIn('usually to the left in left-aligned, left-to-right text', p[0]); self.assertIn('margin,  the', p[1]); self.assertIn('(usually left)', p[1])
        p = self.originals('ampersand')
        self.assertIn('“et“', p[0]); self.assertIn('early use the character', p[0]); self.assertTrue(p[0].endswith('“Et” was originally the 27th letter of the alphabet.'))
        self.assertIn('“and."', p[1]); self.assertTrue(p[1].endswith('unless our style guide specifically allows for this.'))
        self.assertIn('usually shared', self.originals('dingbat')[1])

    def test_plural_caption_exact_labels_literal_broad_Noto_URL_and_UTF8_spans_are_preserved(self):
        figure = next(r for r in self.g['figure-source-associations.jsonl'] if r['source_caption_text_original'] is not None)
        caption = figure['source_caption_text_original']; anchors = plural_caption_anchors(caption)
        self.assertEqual(anchors, original_plural_caption_anchors(caption))
        refs = self.g['caption-font-metadata-reference-links.jsonl']
        self.assertEqual([r['source_visible_font_name_original'] for r in refs], ['EB Garamond', 'Space Grotesk', 'Noto Sans'])
        self.assertEqual(refs[-1]['source_url_original'], 'https://fonts.google.com/noto/fonts')
        t = self.body('superscript_subscript')
        for r in refs:
            for key, literal in [('source_visible_font_name_span', r['source_visible_font_name_original']), ('source_url_span', r['source_url_original'])]:
                s = r[key]; self.assertEqual(t.encode()[s['utf8_byte_start']:s['utf8_byte_end']], literal.encode())
            self.assertFalse(r['URL_decoded_fuzzy_or_casefolded_label_matching']); self.assertFalse(r['caption_promoted_to_visual_font_identity_native_permission_or_preference'])
        self.assertEqual(refs[1]['metadata_target_review_state_before_current_PR'], 'new_independently_validated_source_metadata_in_same_review')
        self.assertEqual([refs[0]['metadata_target_review_state_before_current_PR'], refs[2]['metadata_target_review_state_before_current_PR']], ['accepted_on_prior_main', 'accepted_on_prior_main'])

    def test_plural_parser_rejects_casefold_URL_replacement_label_reorder_or_missing_third_label(self):
        caption = next(r['source_caption_text_original'] for r in self.g['figure-source-associations.jsonl'] if r['source_caption_text_original'] is not None)
        variants = [caption.replace('>EB Garamond<', '>eb garamond<'), caption.replace('https://fonts.google.com/noto/fonts', 'https://fonts.google.com/specimen/Noto+Sans'), caption.replace('>Space Grotesk<', '>EB Garamond<'), caption.rsplit(', ', 1)[0]]
        for v in variants:
            for parser in (plural_caption_anchors, original_plural_caption_anchors):
                with self.subTest(parser=parser.__name__, caption=v):
                    with self.assertRaises((AssertionError, ValueError)): parser(v)

    def test_Space_Grotesk_nominal_400_Light_names_and_300_700_range_do_not_infer_axis_default_or_native_file(self):
        s = self.p['plural_caption_metadata_targets']['Space Grotesk']; rr = s['profile_reference']
        r = next(json.loads(l) for l in (ROOT / rr['path']).read_text().splitlines() if json.loads(l)['profile_id'] == rr['record_id'])
        self.assertEqual(r['axes'], [{'max_value': 700.0, 'min_value': 300.0, 'tag': 'wght'}])
        self.assertEqual(len(r['font_variants']), 1); v = r['font_variants'][0]
        self.assertEqual((v['weight'], v['full_name'], v['post_script_name']), (400, 'Space Grotesk Light', 'SpaceGrotesk-Light'))
        self.assertFalse(r['native_variant_or_visual_verification_performed'])
        report = json.loads((ROOT / s['independent_validation']).read_bytes())
        self.assertEqual((report['source_text_bytes'], report['literal_metadata_field_occurrences'], report['original_message_blocks']), (6004, 37, 10))
        self.assertEqual((report['new_design_source_links'], report['formal_font_profiles_promoted'], report['native_fonts_downloaded']), (0, 0, 0))

    def test_full_body_reconstruction_and_source_wording_observation_spans_include_all_nine_figures(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}
        terms = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = terms[context['source_glossary_term_ref']['record_id']]; t = self.body(term); contexts = [self.context] if term == 'quotation_mark' else []
            p, heads, _, res = checked_body_parts(t, contexts); independent, _ = body_parts(t, contexts)
            self.assertFalse(heads or res); self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]; s = r.get('source_span', r.get('source_figure_span'))
                pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']) for gap in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())
        self.assertEqual((len(self.g['figure-source-associations.jsonl']), self.m['counts']['original_figure_caption_absences']), (9, 8))
        observations = self.g['source-text-quality-observations.jsonl']; self.assertEqual((len(observations), sum(len(r['original_literal_occurrences']) for r in observations)), (4, 8))
        for r in observations:
            t = self.body(Path(r['source_path']).parent.name); self.assertFalse(r['source_text_repaired'])
            for item in r['original_literal_occurrences']:
                s = item['source_span']; self.assertEqual(t.encode()[s['utf8_byte_start']:s['utf8_byte_end']], item['literal_original'].encode())

    def test_independent_auditor_rejects_convention_claim_source_caption_case_change_or_prior_review_claim(self):
        real = auditor.frozen
        for kind in ('convention', 'caption', 'review'):
            def altered(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'convention': g['original-quotation-convention-contexts.jsonl'][0]['source_English_style_guide_condition_or_language_items_rewritten_or_universally_generalized'] = True
                    elif kind == 'caption': g['caption-font-metadata-reference-links.jsonl'][0]['source_visible_font_name_original'] = 'eb garamond'
                    else: g['caption-font-metadata-reference-links.jsonl'][1]['metadata_target_review_state_before_current_PR'] = 'accepted_on_prior_main'
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=altered):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
