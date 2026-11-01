"""Original parametric/substitution conditions and exact table/figure boundary regression tests."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_axis_controls_adjacent_source import checked_body_parts, source_contexts
from validate_google_fonts_glossary_axis_controls_adjacent_source import body_parts, source_contexts as independent_contexts
from google_fonts_glossary_axis_controls_source import source_contexts as prior_contexts
import validate_google_fonts_glossary_axis_controls_adjacent as audit


class AxisAdjacency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-027'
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

    def test_fourteen_novel_samples_twenty_two_occurrences_keep_eight_prior_boilerplate_refs_and_separate_axes(self):
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl'])), (14, 22))
        self.assertEqual(len(self.q['exact_prior_prose_reuse_occurrences']), 8)
        self.assertFalse(self.q['exact_in_batch_prose_reuse_occurrences'])
        refs = [r['original_knowledge_ref'] for r in self.g['knowledge-occurrences.jsonl'] if r['original_knowledge_ref']['source_manifest'] != str(self.output.relative_to(ROOT) / 'manifest.json')]
        self.assertEqual(len(refs), 8)
        self.assertEqual(len({r['record_id'] for r in refs}), 1)
        self.assertEqual(len({r['sample_id'] for r in self.terms.values()}), 8)

    def test_all_eight_API_snapshots_preserve_negative_and_decimal_strings_and_zero_step(self):
        expected = {'casual_axis': ['0', '0', '1', '0.01'], 'cursive_axis': ['0.5', '0', '1', '0.1'],
                    'softness_axis': ['0', '0', '100', '0.1'], 'wonky_axis': ['0', '0', '1', '1'],
                    'xtra_axis': ['400', '-1000', '2000', '0'], 'ytas_axis': ['750', '0', '1000', '0'],
                    'ytde_axis': ['-250', '-1000', '0', '0'], 'ytfi_axis': ['600', '-1000', '2000', '0']}
        self.assertEqual({k: r['source_data_values_original'] for k, r in self.apis.items()}, expected)
        self.assertEqual(sum(r['source_data_cell_count'] for r in self.apis.values()), 32)
        self.assertFalse(any(r['different_native_axes_or_parameter_semantics_merged'] for r in self.apis.values()))

    def test_CASL_reuses_prior_MONO_complete_table_text_without_aliasing_native_axis_or_body(self):
        r = self.apis['casual_axis']; ref = r['exact_prior_or_in_batch_API_context_markup_ref']
        self.assertIn('glossary-original-026/', ref['path'])
        old = next(row for row in map(json.loads, (ROOT / ref['path']).read_text().splitlines()) if row['sample_id'] == ref['record_id'])
        self.assertEqual(old['term_id_original'], 'monospace_axis')
        self.assertEqual(r['original_source_markup'], old['original_source_markup'])
        self.assertNotEqual(r['source_glossary_term_ref'], old['source_glossary_term_ref'])
        self.assertEqual(sum(x['exact_prior_or_in_batch_API_context_markup_ref'] is not None for x in self.apis.values()), 1)

    def test_YTFI_no_blank_before_figure_is_preserved_without_inserting_whitespace_or_merging_figure(self):
        text = self.body('ytfi_axis'); r = self.apis['ytfi_axis']
        self.assertIn('| 600 | -1000 | 2000 | 0 |\n<figure>\n', text)
        self.assertNotIn('| 600 | -1000 | 2000 | 0 |\n\n<figure>', text)
        self.assertEqual(r['source_span']['unicode_end'], text.index('<figure>'))
        self.assertTrue(r['original_source_markup'].endswith('| 600 | -1000 | 2000 | 0 |\n'))
        with self.assertRaises(AssertionError): prior_contexts(text, 'ytfi_axis')
        self.assertEqual(source_contexts(text, 'ytfi_axis'), independent_contexts(text, 'ytfi_axis'))
        # The narrow exception must not silently accept the same malformed boundary on another native axis.
        for parser in (source_contexts, independent_contexts):
            with self.assertRaises(AssertionError): parser(text, 'ytas_axis')

    def test_CRSV_auto_requires_combined_slant_and_on_keeps_upright_zero_condition_and_original_punctuation(self):
        p = self.prose('cursive_axis')[0]
        self.assertIn('“auto” (0.5)', p)
        self.assertIn('when combined with the [slant axis]', p)
        self.assertIn('even in [upright]', p)
        self.assertIn('with a slant of 0.', p)
        self.assertIn('"g,"', p)
        self.assertIn('cursive substitution of cursive forms', p)
        self.assertEqual(self.apis['cursive_axis']['source_data_values_original'][-1], '0.1')
        self.assertIn('on/off switch', self.body('cursive_axis'))

    def test_soft_wonky_original_spaces_binary_condition_static_set_and_figure_grammar_remain_source_claims(self):
        self.assertIn('`SOFT` in CSS)  is', self.prose('softness_axis')[0])
        self.assertIn('At its softest', self.prose('softness_axis')[1])
        self.assertIn('Souvenir or Bookman', self.prose('softness_axis')[1])
        self.assertTrue(self.body('wonky_axis').startswith('\n'))
        self.assertIn('`WONK` in CSS)  is', self.prose('wonky_axis')[0])
        self.assertIn('is binary.', self.prose('wonky_axis')[0])
        self.assertIn('In static fonts', self.prose('wonky_axis')[1])
        self.assertIn('modified the “s”, “n”, and “k”', self.body('wonky_axis'))

    def test_XTRA_substantive_external_example_and_YTAS_YTDE_YTFI_qualifiers_remain_whole_prose(self):
        p = self.prose('xtra_axis')
        self.assertIn('TypeNetwork’s example', p[0])
        self.assertIn('affecting the number of [characters]', p[0])
        self.assertIn('without changing the stroke weights', p[1])
        self.assertIn('may be used in conjunction', self.prose('ytas_axis')[1])
        self.assertIn('especially', self.prose('ytas_axis')[1])
        self.assertIn('scaled as negative height', self.prose('ytde_axis')[0])
        self.assertIn('by varying their counterforms', self.prose('ytfi_axis')[0])
        self.assertNotIn('inert-resource-pointer-contexts.jsonl', self.g)
        self.assertEqual(len(self.g['caption-font-metadata-reference-links.jsonl']), 4)
        self.assertEqual({r['metadata_target_review_state_before_current_PR'] for r in self.g['caption-font-metadata-reference-links.jsonl']}, {'accepted_on_prior_main'})
        self.assertEqual(len(self.p['frozen_accepted_source_only_manifests']), 90)
        self.assertFalse(self.m['new_native_font_or_image_originals'])

    def test_entire_body_bytes_reconstruct_once_including_immediate_table_figure_and_leading_blank_lines(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}
        names = {r['sample_id']: term for term, r in self.terms.items()}
        for c in self.g['term-training-contexts.jsonl']:
            term = names[c['source_glossary_term_ref']['record_id']]; t = self.body(term)
            pieces = []
            for b in c['source_block_refs_in_original_order']:
                rr = b['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]
                s = r.get('source_span', r.get('source_figure_span'))
                pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'], g['source_gap_lexeme_original']) for g in c['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(value for _, value in sorted(pieces)).encode(), t.encode())

    def test_full_independent_audit_rejects_repaired_table_boundary_changed_numeric_value_or_caption_native_promotion(self):
        real = audit.base.frozen
        for kind in ('boundary', 'number', 'caption'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'caption':
                        g['caption-font-metadata-reference-links.jsonl'][0]['current_native_axis_defaults_glyph_coverage_or_visual_identity_reverified'] = True
                    else:
                        r = next(r for r in g['original-axis-control-contexts.jsonl'] if r['term_id_original'] == 'ytfi_axis')
                        if kind == 'boundary': r['original_source_markup'] += '\n'
                        else: r['source_data_values_original'][-1] = '1'
                return m, g
            with self.subTest(kind=kind), patch.object(audit.base, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): audit.validate(self.output)


if __name__ == '__main__':
    unittest.main()
