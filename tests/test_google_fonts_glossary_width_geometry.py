"""Conditional geometry, complete numeric examples and literal source-only targets."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_scale_examples_source import checked_examples, checked_body_parts
from validate_google_fonts_glossary_scale_examples_source import examples_from_lines, body_parts
import validate_google_fonts_glossary_scale_examples as auditor


class WidthGeometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-019'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes()); cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}
        cls.examples = cls.q['source_complete_scale_example_contexts']

    def body(self, term):
        path = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == i) for i in ids]

    def test_two_whole_leads_unlabelled_fences_and_all_size_strings_line_spaces_are_preserved(self):
        t = self.body('scale')
        self.assertEqual(checked_examples(t, self.examples), examples_from_lines(t, self.examples))
        self.assertEqual(self.examples[0]['source_lead_original'], 'Default font sizes found on most software are:')
        self.assertEqual(len(self.examples[0]['source_example_text_original'].split(', ')), 17)
        self.assertTrue(self.examples[1]['source_lead_original'].startswith('In practice, however'))
        self.assertIn('much more likely to be harmonious', self.examples[1]['source_lead_original'])
        self.assertEqual(self.examples[1]['source_example_text_original'], 'Body font size  = 1rem\nHeading level 3 = 2rem\nHeading level 2 = 4rem\nHeading level 1 = 8rem')
        for e in self.examples:
            self.assertIsNone(e['source_language_label_original'])
            self.assertEqual(e['original_source_markup'], e['source_lead_original'] + e['source_lead_example_gap_original'] + e['source_example_fence_original_markup'])
            s = e['source_span']; self.assertEqual(t.encode()[s['utf8_byte_start']:s['utf8_byte_end']], e['original_source_markup'].encode())

    def test_partial_lead_changed_value_added_language_label_or_independent_claim_is_rejected(self):
        for kind in ('lead', 'value', 'label', 'scope', 'order'):
            rows = copy.deepcopy(self.examples)
            if kind == 'lead': rows[1]['original_source_markup'] = rows[1]['source_example_fence_original_markup']
            elif kind == 'value': rows[1]['source_example_text_original'] = rows[1]['source_example_text_original'].replace('8rem', '6rem')
            elif kind == 'label': rows[0]['source_language_label_original'] = 'css'
            elif kind == 'scope': rows[0]['source_lead_qualifications_or_example_rewritten_or_promoted_to_independent_claims'] = True
            else: rows.reverse()
            for parser in (checked_examples, examples_from_lines):
                with self.subTest(kind=kind, parser=parser.__name__):
                    with self.assertRaises((AssertionError, ValueError)): parser(self.body('scale'), rows)

    def test_twenty_standalone_paragraphs_exclude_dependent_leads_and_keep_full_resource_and_preference_prose(self):
        all_original = [r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl']]
        self.assertEqual((len(all_original), len(self.g['knowledge-occurrences.jsonl'])), (20, 20))
        for e in self.examples:
            self.assertNotIn(e['source_lead_original'], all_original); self.assertNotIn(e['source_example_text_original'], all_original)
        p = self.originals('scale'); self.assertEqual(len(p), 4)
        self.assertIn('type.  More information', p[2]); self.assertEqual(p[2].count('https://') + p[2].count('http://'), 3)
        self.assertIn('personal preference', p[3]); self.assertIn('the important thing is is', p[3])
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0)
        self.assertEqual(self.m['counts']['new_complete_inert_external_resource_pointer_contexts_not_knowledge_targets'], 0)

    def test_narrow_and_wide_source_relative_conditions_and_unclosed_parenthesis_are_not_normalized_or_fuzzy_merged(self):
        p = self.originals('condensed_narrow_compressed')
        self.assertIn('usually implying', p[0]); self.assertIn('typically even *more*', p[0]); self.assertIn('often form part', p[0])
        self.assertIn('not merely scaled horizontally', p[1]); self.assertIn('/faux_fake_pseudo_synthesized). They sit', p[1])
        w = self.originals('wide_extended')
        self.assertIn('typically take up', w[0]); self.assertTrue(w[1].endswith('/faux_fake_pseudo_synthesized)).'))
        self.assertNotEqual(p[1], w[1])

    def test_multiplexed_equal_width_definition_and_hover_example_remain_source_conditions_without_UI_action(self):
        p = self.originals('multiplexed_duplexed_uniwidth')
        self.assertIn('each of its [weights]', p[0]); self.assertIn('unlike most typefaces', p[0]); self.assertIn('will usually', p[0])
        self.assertIn('button might switch', p[1]); self.assertTrue(p[1].endswith('button size can stay the same in both states.'))
        self.assertTrue(all(r['source_instructions_executed'] is False and r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))

    def test_point_source_ratios_keep_print_browser_qualifiers_approximations_and_font_specific_limits(self):
        p = self.originals('point_size')
        self.assertIn('absolute unit', p[0]); self.assertIn('1/72nd of an inch in print', p[1]); self.assertIn('1⅓ pixels', p[1])
        for phrase in ['the  average', 'about 70%', 'roughly half', 'may approximately', 'no specific, required relationship', 'font-specific', 'very likely']:
            self.assertIn(phrase, p[2])
        self.assertTrue(self.body('point_size').startswith('“Point”'))

    def test_spacing_distinguishes_glyph_surround_kerning_and_setting_type_without_visual_claim_and_preserves_missing_LF(self):
        t = self.body('spacing'); p = self.originals('spacing')
        self.assertFalse(t.startswith('\n')); self.assertFalse(t.endswith('\n'))
        self.assertIn('different from kerning', p[0]); self.assertIn('for the typical size', p[0]); self.assertIn('When *setting* type', p[1])
        c = next(r['source_caption_text_original'] for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/spacing/content.md'))
        self.assertTrue(c.endswith('left and right values are intentionally unequal.'))

    def test_overshoot_and_ink_trap_conditions_examples_and_literal_David_Libre_target_stay_source_only(self):
        p = self.originals('overshoot')
        self.assertIn('Latin script', p[0]); self.assertIn('optical illusion', p[1]); self.assertIn('could be considered', p[2]); self.assertIn('some [old style]', p[2])
        p = self.originals('ink_trap'); self.assertIn('might pool or bleed', p[0]); self.assertIn('often serve a more stylistic purpose', p[1]); self.assertIn('can still be found', p[1])
        r = self.g['caption-font-metadata-reference-links.jsonl'][0]
        self.assertEqual((r['source_visible_font_name_original'], r['source_url_original']), ('David Libre', 'https://fonts.google.com/specimen/David+Libre'))
        self.assertEqual(r['metadata_target_review_state_before_current_PR'], 'new_independently_validated_source_metadata_in_same_review')
        self.assertFalse(r['caption_promoted_to_visual_font_identity_native_permission_or_preference'])

    def test_David_metadata_three_static_variants_reserved_names_and_composite_designer_are_not_native_metrics(self):
        ref = self.p['literal_caption_font_profile_reference']
        row = next(json.loads(l) for l in (ROOT / ref['path']).read_text().splitlines() if json.loads(l)['profile_id'] == ref['record_id'])
        self.assertEqual([r['weight'] for r in row['font_variants']], [400, 500, 700]); self.assertEqual(row['axes'], [])
        self.assertEqual(row['designer'], 'Monotype Imaging Inc., SIL International, Meir Sadan')
        notice = row['family_notice_reference']
        first_line = (ROOT / self.p['current_caption_font_source_cache'] / notice['git_blob_sha']).read_bytes().splitlines()[0].decode()
        for literal in ['Copyright 2016', '"Hadash"', '"Gentium"', "'SIL'"]:
            self.assertIn(literal, first_line)
        report = json.loads((ROOT / self.p['current_caption_font_independent_validation']).read_bytes())
        self.assertEqual((report['source_text_bytes'], report['literal_metadata_field_occurrences'], report['original_message_blocks']), (6414, 46, 8))
        self.assertEqual((report['new_design_source_links'], report['native_fonts_downloaded'], report['formal_font_profiles_promoted']), (0, 0, 0))
        self.assertFalse(row['native_variant_or_visual_verification_performed'])

    def test_every_body_byte_and_eight_figures_reconstruct_with_unlabelled_examples_in_order(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}; names = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = names[context['source_glossary_term_ref']['record_id']]; t = self.body(term); es = self.examples if term == 'scale' else []
            p, heads, _, res = checked_body_parts(t, es, []); independent, _ = body_parts(t, es, [])
            self.assertFalse(heads or res); self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]; s = r.get('source_span', r.get('source_figure_span')); pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'], g['source_gap_lexeme_original']) for g in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())
        self.assertEqual((len(self.g['figure-source-associations.jsonl']), self.m['counts']['original_figure_caption_absences']), (8, 6))
        with self.assertRaises((AssertionError, ValueError)): checked_body_parts(self.body('scale'), [], [])

    def test_independent_auditor_rejects_example_relabelling_or_false_prior_target_review_state(self):
        real = auditor.frozen
        for kind in ('language', 'review'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'language': g['original-scale-example-contexts.jsonl'][0]['source_language_label_original'] = 'css'
                    else: g['caption-font-metadata-reference-links.jsonl'][0]['metadata_target_review_state_before_current_PR'] = 'accepted_on_prior_main'
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
