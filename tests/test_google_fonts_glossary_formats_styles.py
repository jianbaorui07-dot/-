"""Whole examples, conditional source meanings, exact reuse and inert metadata edges."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_weight_axis_examples_source import checked_table, checked_css_example, checked_body_parts
from validate_google_fonts_glossary_weight_axis_examples_source import original_table, original_css_example, body_parts
import validate_google_fonts_glossary_weight_axis_examples as auditor


class FormatsStyles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-017'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(line) for line in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}
        cls.table = cls.q['source_complete_API_axis_table_contexts'][0]
        cls.css = cls.q['source_complete_inert_CSS_example_contexts'][0]

    def body(self, term):
        path = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        refs = [r['original_knowledge_ref'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        result = []
        for rr in refs:
            row = next(json.loads(line) for line in (ROOT / rr['path']).read_text().splitlines() if json.loads(line)['sample_id'] == rr['record_id'])
            result.append(row['decoded_source_text_original'])
        return result

    def test_complete_API_context_keeps_four_original_value_strings_cell_spaces_and_figure_boundary(self):
        t = self.body('weight_axis')
        self.assertEqual(checked_table(t, self.table), original_table(t, self.table))
        self.assertEqual(self.table['source_data_values_original'], ['400', '1', '1000', '1'])
        self.assertEqual([c['source_cell_lexeme_original'] for c in self.table['source_rows_original_in_order'][2]['source_cells_original_in_order']], [' 400 ', ' 1 ', ' 1000 ', ' 1 '])
        self.assertEqual(t[self.table['source_span']['unicode_end']:][:9], '\n<figure>')
        self.assertFalse(self.table['source_values_units_or_qualifications_rewritten_or_native_defaults_inferred'])

    def test_table_partial_lead_reordered_cells_changed_value_or_native_default_claim_rejected(self):
        variants = []
        for key, value in [('original_source_markup', self.table['source_table_original_markup']), ('source_data_values_original', ['400', '100', '900', '1']), ('source_values_units_or_qualifications_rewritten_or_native_defaults_inferred', True)]:
            r = copy.deepcopy(self.table); r[key] = value; variants.append(r)
        r = copy.deepcopy(self.table); r['source_rows_original_in_order'][2]['source_cells_original_in_order'].reverse(); variants.append(r)
        for r in variants:
            for parser in (checked_table, original_table):
                with self.subTest(parser=parser.__name__, variant=r):
                    with self.assertRaises((AssertionError, ValueError)): parser(self.body('weight_axis'), r)
        for parser in (checked_table, original_table):
            with self.assertRaises((AssertionError, ValueError)): parser(self.body('weight_axis').replace('| 400 | 1 | 1000 | 1 |', '| 400 | 100 | 900 | 1 |'), self.table)

    def test_complete_CSS_lead_two_selectors_fence_and_following_qualification_stay_together(self):
        t = self.body('weight_axis')
        self.assertEqual(checked_css_example(t, self.css), original_css_example(t, self.css))
        self.assertEqual(self.css['original_source_markup'], self.css['source_lead_original'] + '\n\n' + self.css['source_fence_original_markup'])
        self.assertIn('p {\n  font-weight: 350;\n}\nstrong {\n  font-weight: 780;\n}', self.css['source_fence_original_markup'])
        self.assertTrue(t[self.css['source_span']['unicode_end']:].startswith('\nUnlike in non-variable fonts,'))
        self.assertTrue(self.css['original_dependent_CSS_lead_paragraph_not_standalone_target'])

    def test_CSS_only_code_missing_selector_changed_number_or_execution_claim_rejected(self):
        for key, value in [('original_source_markup', self.css['source_fence_original_markup']), ('source_CSS_font_controls_or_example_code_executed', True), ('native_font_parameters_or_rendered_behavior_inferred', True), ('original_dependent_CSS_lead_paragraph_not_standalone_target', False)]:
            r = copy.deepcopy(self.css); r[key] = value
            for parser in (checked_css_example, original_css_example):
                with self.subTest(parser=parser.__name__, key=key):
                    with self.assertRaises((AssertionError, ValueError)): parser(self.body('weight_axis'), r)
        for parser in (checked_css_example, original_css_example):
            with self.assertRaises((AssertionError, ValueError)): parser(self.body('weight_axis').replace('font-weight: 780;', 'font-weight: 700;'), self.css)

    def test_one_exact_existing_UPPERCASE_paragraph_gets_new_occurrence_without_new_canonical_sample(self):
        proof = self.q['exact_prior_prose_reuse_occurrences']
        self.assertEqual(len(proof), 1)
        self.assertIn('glossary-original-012/manifest.json', proof[0]['existing_original_knowledge_ref']['source_manifest'])
        occ = next(r for r in self.g['knowledge-occurrences.jsonl'] if r['source_span'] == proof[0]['source_span'] and r['source_path'] == proof[0]['source_path'])
        self.assertEqual(occ['original_knowledge_ref'], proof[0]['existing_original_knowledge_ref'])
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl'])), (21, 22))
        self.assertNotIn(occ['original_knowledge_ref']['record_id'], {r['sample_id'] for r in self.g['original-knowledge.jsonl']})
        p = self.originals('weight_axis')
        self.assertIn('`wght` in CSS', p[0]); self.assertIn('referenced in UPPERCASE', p[-1])
        self.assertIn('which would usually sit at 400', p[-2]); self.assertIn('heavier than a Bold (700), but not quite as heavy as an ExtraBold (800)', p[-2])

    def test_En_half_em_example_narrower_qualification_excerpt_difference_and_unterminated_space_preserved(self):
        t = self.body('en'); p = self.originals('en')
        self.assertTrue(t.startswith('\nAn en is')); self.assertTrue(t.endswith('narrower. ')); self.assertFalse(t.endswith('\n'))
        self.assertIn('16px, one en is 8px.', p[0]); self.assertIn('in theory', p[1]); self.assertTrue(p[1].endswith('narrower. '))
        excerpt = next(f['decoded_value_original'] for f in self.terms['en']['source_fields_original_in_order'] if f['source_field_original'] == 'excerpt')
        self.assertIn('capital M', excerpt); self.assertIn('approximately', excerpt)

    def test_width_keeps_majority_normal_and_multiplexed_exception_as_conditional_source_prose(self):
        p = self.originals('width')
        self.assertIn('bespoke widths in between', p[1]); self.assertIn('in the majority of typefaces', p[2]); self.assertIn('normally', p[2])
        self.assertTrue(p[2].endswith('The exception to this rule is a [multiplexed](/glossary/multiplexed_duplexed_uniwidth) design.'))

    def test_OpenType_relative_dates_format_subtypes_CFF_v2_and_conversion_claims_not_rewritten_or_executed(self):
        p = self.originals('open_type')
        self.assertIn('in the 1990s', p[0]); self.assertIn('2010–2015', p[1]); self.assertIn('recently expanded', p[2])
        f = self.originals('font_format')[1]
        for literal in ['TrueType (with the extension of .ttf)', 'CFF (.otf)', 'only in CFF v2', 'converted losslessly', '.woff2']:
            self.assertIn(literal, f)
        url = self.g['inert-related-content-url-contexts.jsonl'][0]
        self.assertFalse(url['external_content_downloaded_embedded_or_executed'])

    def test_Oblique_structure_and_optical_correction_Faux_installation_conditions_and_multiline_caption_stay_original(self):
        p = self.originals('oblique')
        self.assertIn('informed by cursive writing', p[0]); self.assertIn('optical corrections are made', p[1]); self.assertIn('usually only', p[2])
        p = self.originals('faux_fake_pseudo_synthesized')
        self.assertIn('in lieu of actual', p[0]); self.assertIn('Typically', p[1]); self.assertIn('installed (or activated)', p[1]); self.assertIn('isn’t actually serving', p[1])
        caption = next(r['source_caption_text_original'] for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/faux_fake_pseudo_synthesized/content.md'))
        self.assertTrue(caption.startswith('\nCAPTION: ')); self.assertTrue(caption.endswith('\n')); self.assertIn('appears too crowded', caption)

    def test_stylistic_personal_tastes_conditionals_and_original_alt_quote_do_not_become_votes_or_profiles(self):
        p = self.originals('stylistic_sets')
        self.assertIn('personal tastes', p[1]); self.assertIn('might contain multiple', p[1]); self.assertIn('limited to just one character', p[1])
        self.assertTrue(p[2].startswith('If the type designer')); self.assertIn('“ss01”, “ss02”', p[2])
        figure = next(r for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/stylistic_sets/content.md'))
        self.assertIn('”a”', figure['source_alt_text_original'])
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0); self.assertEqual(self.m['new_font_profiles_or_original_guide_articles_or_modules'], 0)

    def test_literal_Epilogue_caption_reference_preserves_metadata_range_separate_from_API_table_and_native_availability(self):
        rr = self.g['caption-font-metadata-reference-links.jsonl'][0]
        self.assertEqual(rr['source_visible_font_name_original'], 'Epilogue')
        ref = rr['accepted_existing_source_only_font_metadata_ref']; self.assertIn('source-only-batch-079', ref['source_manifest'])
        profile = next(json.loads(l) for l in (ROOT / ref['path']).read_text().splitlines() if json.loads(l)['profile_id'] == ref['record_id'])
        self.assertEqual(profile['axes'], [{'max_value': 900.0, 'min_value': 100.0, 'tag': 'wght'}])
        self.assertFalse(profile['native_variant_or_visual_verification_performed']); self.assertFalse(rr['caption_promoted_to_visual_font_identity_native_permission_or_preference'])
        for source in (profile['metadata_reference'], profile['family_notice_reference']):
            raw = (ROOT / self.p['accepted_caption_font_source_cache'] / source['git_blob_sha']).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), source['sha256']); self.assertEqual(len(raw), source['bytes'])
        self.assertEqual((self.m['counts']['new_exact_existing_guide_relation_occurrences'], self.m['counts']['unique_existing_related_guide_articles']), (20, 13))

    def test_body_bytes_and_all_context_boundaries_reconstruct_without_dependent_leads_as_targets(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}
        names = {r['sample_id']: name for name, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = names[context['source_glossary_term_ref']['record_id']]; t = self.body(term)
            tables, csss = ([self.table], [self.css]) if term == 'weight_axis' else ([], [])
            p, heads, _, resources = checked_body_parts(t, tables, csss); independent, _ = body_parts(t, tables, csss)
            self.assertFalse(heads or resources); self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            pieces = []
            for block in context['source_block_refs_in_original_order']:
                ref = block['source_record_ref']; row = rows[(Path(ref['path']).name, ref['record_id'])]; s = row.get('source_span', row.get('source_figure_span'))
                pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'], g['source_gap_lexeme_original']) for g in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())
        originals = self.originals('weight_axis')
        self.assertNotIn(self.table['source_lead_original'], originals); self.assertNotIn(self.css['source_lead_original'], originals)
        with self.assertRaises((AssertionError, ValueError)): checked_body_parts(self.body('weight_axis'), [], [])

    def test_independent_auditor_rejects_transformed_context_native_claim_and_fuzzy_caption_identity(self):
        real = auditor.frozen
        for kind in ('table', 'css', 'caption'):
            def altered(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'table': g['original-API-axis-table-contexts.jsonl'][0]['source_data_values_original'][1] = '100'
                    elif kind == 'css': g['original-CSS-lead-fence-contexts.jsonl'][0]['source_CSS_font_controls_or_example_code_executed'] = True
                    else: g['caption-font-metadata-reference-links.jsonl'][0]['source_visible_font_name_original'] = 'epilogue'
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=altered):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
