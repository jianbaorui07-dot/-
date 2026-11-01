"""Literal padded-table, declared-family range and ordered same-review provenance boundaries."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_axis_controls_table_spacing_source import source_contexts, checked_body_parts
from validate_google_fonts_glossary_axis_controls_table_spacing_source import source_contexts as independent_contexts, body_parts
from google_fonts_glossary_axis_caption_staged_targets import caption_targets
from validate_google_fonts_glossary_axis_caption_staged_targets import caption_targets as independent_targets
import validate_google_fonts_glossary_axis_controls_table_spacing as audit


class TableSpacing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-028'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}
        cls.apis = {r['term_id_original']: r for r in cls.g['original-axis-control-contexts.jsonl']}

    def body(self, term):
        p = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][p]['git_blob_sha']).read_bytes().decode()

    def prose(self, term):
        cs = [r for r in self.q['source_axis_control_contexts'] if r['term_id_original'] == term]
        return [text for text, _ in body_parts(self.body(term), cs, term)[0]]

    def test_twenty_new_prose_twenty_four_occurrences_four_prior_reuses_and_separate_metadata_excerpts(self):
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl'])), (20, 24))
        self.assertEqual(len(self.q['exact_prior_prose_reuse_occurrences']), 4)
        self.assertEqual(len(self.g['source-glossary-terms.jsonl']), 8)
        self.assertEqual(self.m['counts']['new_original_literal_metadata_field_occurrences'], 38)
        self.assertEqual(self.m['counts']['new_publisher_metadata_excerpt_fields_separate_from_prose'], 8)

    def test_EDPT_unequal_separator_dashes_and_padded_raw_numeric_cells_remain_byte_exact(self):
        r = self.apis['edpt_axis']
        self.assertEqual(r['source_rows_original_in_order'][1]['source_row_lexeme_original'], '| -------- | ---- | ---- | ----- |\n')
        self.assertEqual(r['source_rows_original_in_order'][2]['source_row_lexeme_original'], '| 100      | 0    | 1000 | 1     |\n')
        self.assertEqual(r['source_rows_original_in_order'][2]['source_cells_original_in_order'][0]['source_cell_lexeme_original'], ' 100      ')
        self.assertEqual(r['source_data_values_original'], ['100', '0', '1000', '1'])
        self.assertEqual(source_contexts(self.body('edpt_axis'), 'edpt_axis'), independent_contexts(self.body('edpt_axis'), 'edpt_axis'))

    def test_all_API_literals_and_BNCE_Contrast_text_reuse_keep_native_axis_relations_distinct(self):
        expected = {'ytlc_axis': ['500', '0', '1000', '0'], 'ytuc_axis': ['725', '0', '1000', '0'], 'arrr_axis': ['10', '10', '60', '1'],
                    'bled_axis': ['0', '0', '100', '1'], 'bnce_axis': ['0', '-100', '100', '1'], 'edpt_axis': ['100', '0', '1000', '1'],
                    'ehlt_axis': ['12', '0', '1000', '1'], 'elgr_axis': ['1', '1', '2', '0.1']}
        self.assertEqual({k: r['source_data_values_original'] for k, r in self.apis.items()}, expected)
        ref = self.apis['bnce_axis']['exact_prior_or_in_batch_API_context_markup_ref']
        old = next(r for r in map(json.loads, (ROOT / ref['path']).read_text().splitlines()) if r['sample_id'] == ref['record_id'])
        self.assertEqual(old['term_id_original'], 'contrast_axis')
        self.assertEqual(old['original_source_markup'], self.apis['bnce_axis']['original_source_markup'])
        self.assertFalse(self.apis['bnce_axis']['different_native_axes_or_parameter_semantics_merged'])

    def test_YTLC_proportions_caveat_and_YTUC_Counter_name_difference_are_not_repaired(self):
        self.assertIn('does not control the x-height proportions', self.prose('ytlc_axis')[1])
        self.assertIn('only the vertical space', self.prose('ytlc_axis')[1])
        for t in ('ytuc_axis', 'ytas_axis', 'ytde_axis', 'ytfi_axis'): self.assertIn('/glossary/' + t, self.prose('ytlc_axis')[1])
        self.assertIn('“Parametric Uppercase Counter Height”', self.prose('ytuc_axis')[0])
        self.assertEqual(self.terms['ytuc_axis']['source_term_name_original'], 'Parametric Uppercase Height axis (YTUC)')

    def test_AR_intent_BLED_negative_values_and_BNCE_percentages_unclosed_parenthesis_are_source_claims(self):
        self.assertIn('PPD (Pixels Per Degree)', self.prose('arrr_axis')[0])
        self.assertIn('intended to make', self.prose('arrr_axis')[1])
        self.assertIn('Negative values', self.prose('bled_axis')[1])
        self.assertEqual(self.apis['bled_axis']['source_data_values_original'][1], '0')
        self.assertIn('default value of 50%', self.body('bnce_axis'))
        self.assertIn('increased to 95%', self.body('bnce_axis'))
        self.assertTrue(self.prose('bnce_axis')[1].endswith('in tandem. '))
        self.assertIn('(in the case of Shantell Sans,', self.prose('bnce_axis')[1])
        self.assertFalse(self.prose('bnce_axis')[1].endswith(').'))

    def test_Nabla_declared_ranges_do_not_replace_educational_API_or_copied_EHLT_example(self):
        spec = self.p['caption_metadata_targets']['Nabla']
        rows = [json.loads(l) for l in (ROOT / spec['profile_reference']['path']).read_text().splitlines()]
        r = next(r for r in rows if r['name'] == 'Nabla')
        self.assertEqual({a['tag']: (a['min_value'], a['max_value']) for a in r['axes']}, {'EDPT': (0.0, 200.0), 'EHLT': (0.0, 24.0)})
        self.assertTrue(all('default_value' not in a for a in r['axes']))
        self.assertEqual(self.apis['ehlt_axis']['source_data_values_original'][2], '1000')
        self.assertIn('setting Extrusion Depth to 500', self.prose('ehlt_axis')[0])
        self.assertIn('20 px if the font size is set to 40 px', self.prose('ehlt_axis')[0])
        self.assertEqual(self.prose('edpt_axis')[1], self.prose('ehlt_axis')[1])
        self.assertIn('expected to differ per family', self.prose('ehlt_axis')[1])

    def test_ELGR_grid_count_and_conditional_legibility_pleasant_effects_keep_caption_whitespace(self):
        p = self.prose('elgr_axis')
        self.assertIn('may change the minimum font size', p[1])
        self.assertIn('pleasant visual effects', p[1])
        self.assertIn('replaced by 4 elements in a two-by-two pattern', p[2])
        self.assertIn('ELSH, ELGR, ELXP', p[3])
        self.assertIn('<figcaption> The letters', self.body('elgr_axis'))
        self.assertIn('</figcaption> \n', self.body('elgr_axis'))

    def test_ordered_two_current_review_batches_are_not_accepted_main_and_skip_fake_audit_or_promotion_rejected(self):
        specs = self.p['caption_metadata_targets']; accepted = self.p['frozen_accepted_source_only_manifests']
        self.assertEqual(len(accepted), 90)
        self.assertEqual(caption_targets(specs, accepted), independent_targets(specs, accepted))
        self.assertEqual(len(self.g['caption-font-metadata-reference-links.jsonl']), 6)
        self.assertEqual({r['metadata_target_review_state_before_current_PR'] for r in self.g['caption-font-metadata-reference-links.jsonl']}, {'new_source_only_metadata_independently_validated_for_same_current_PR'})
        for kind in ('skip', 'audit', 'promotion'):
            changed = copy.deepcopy(specs)
            if kind == 'skip': changed = {k: v for k, v in changed.items() if k in ('Nabla', 'Handjet')}
            elif kind == 'audit': changed['Nabla']['independent_validation_sha256'] = '0' * 64
            else: changed['Handjet']['review_state_before_current_PR'] = 'accepted_on_prior_main'
            for checker in (caption_targets, independent_targets):
                with self.subTest(kind=kind, checker=checker.__module__):
                    with self.assertRaises((AssertionError, KeyError, ValueError)): checker(changed, accepted)

    def test_original_body_bytes_reconstruct_once_with_padded_table_figure_caption_and_all_gaps(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group};names = {r['sample_id']: t for t, r in self.terms.items()}
        for c in self.g['term-training-contexts.jsonl']:
            t = self.body(names[c['source_glossary_term_ref']['record_id']]); pieces = []
            for b in c['source_block_refs_in_original_order']:
                rr = b['source_record_ref'];r = rows[(Path(rr['path']).name, rr['record_id'])];s = r.get('source_span', r.get('source_figure_span'));pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((r['source_gap_span']['unicode_start'], r['source_gap_lexeme_original']) for r in c['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())

    def test_full_independent_audit_rejects_separator_normalization_or_native_caption_certification(self):
        real = audit.base.frozen
        for kind in ('separator', 'native'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'native': g['caption-font-metadata-reference-links.jsonl'][0]['current_native_axis_defaults_glyph_coverage_or_visual_identity_reverified'] = True
                    else: next(r for r in g['original-axis-control-contexts.jsonl'] if r['term_id_original'] == 'edpt_axis')['source_rows_original_in_order'][1]['source_row_lexeme_original'] = '| --- | --- | --- | --- |\n'
                return m, g
            with self.subTest(kind=kind), patch.object(audit.base, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): audit.validate(self.output)


if __name__ == '__main__':
    unittest.main()
