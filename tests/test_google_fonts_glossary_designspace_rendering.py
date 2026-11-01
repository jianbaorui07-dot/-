"""Original paragraph granularity, inert resources and conditional design/rendering statements."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_designspace_rendering_source import checked_body_parts, checked_context
from validate_google_fonts_glossary_designspace_rendering_source import body_parts, original_context
import validate_google_fonts_glossary_designspace_rendering as auditor


class DesignspaceRendering(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-025'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}
        cls.contexts = {r['term_id_original']: r for r in cls.q['source_qualified_resource_pointer_contexts']}

    def body(self, term):
        path = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == i) for i in ids]

    def test_parametric_first_two_lines_stay_one_complete_paragraph_and_source_recommendation_is_not_a_vote(self):
        p = self.originals('parametric_font'); self.assertEqual(len(p), 3)
        self.assertIn('\nParametric axes adjust specific attributes', p[0])
        self.assertEqual(len(p[0].splitlines()), 2)
        self.assertIn('We recommended', p[1])
        self.assertIn('only after setting more typical axes', p[1])
        self.assertIn('visually perfect typography', p[2])
        self.assertIn('bluntly can easily create unappealing', p[2])
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0)

    def test_two_entire_terminal_pointers_keep_exact_URL_spans_and_near_wording_different_prior_pointer_stays_distinct(self):
        self.assertEqual(len(self.contexts), 2)
        for term, c in self.contexts.items():
            t = self.body(term)
            self.assertEqual(checked_context(t, c), original_context(t, c))
            self.assertEqual(t[c['source_span']['unicode_start']:], c['original_source_markup'] + '\n')
            s = c['source_resource_URL_span']
            self.assertEqual(t[s['unicode_start']:s['unicode_end']], c['source_resource_URL_original'])
            self.assertEqual(t.encode()[s['utf8_byte_start']:s['utf8_byte_end']], c['source_resource_URL_original'].encode())
            self.assertNotIn(c['original_source_markup'], self.originals(term))
            self.assertFalse(c['resource_pointer_promoted_to_standalone_knowledge_new_guide_or_plugin_installation'])
            self.assertFalse(c['source_URL_navigated_or_plugin_font_feature_or_instructions_executed'])
        old = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-012/inert-internal-resource-pointer-contexts.jsonl'
        previous = json.loads(old.read_text().splitlines()[0])['original_source_markup']
        self.assertNotEqual(previous, self.contexts['parametric_font']['original_source_markup'])
        self.assertEqual(self.m['input_fingerprint']['exact_prior_complete_new_context_string_reuses'], [0, 0])

    def test_partial_pointer_changed_URL_or_plugin_invocation_claim_is_rejected(self):
        c = self.contexts['material_symbols']
        for key, value in [('original_source_markup', c['source_resource_URL_original']), ('source_resource_URL_original', 'https://www.figma.com/'), ('source_URL_navigated_or_plugin_font_feature_or_instructions_executed', True), ('external_resource_license_native_availability_or_current_integration_verified', True)]:
            changed = copy.deepcopy(c); changed[key] = value
            for parser in (checked_context, original_context):
                with self.subTest(key=key, parser=parser.__name__):
                    with self.assertRaises((AssertionError, ValueError)): parser(self.body('material_symbols'), changed)

    def test_interpolation_vector_addition_and_masters_qualifications_remain_complete_unmeasured_source_claims(self):
        p = self.originals('interpolation')
        for phrase in ['areas not covered by a specific master', 'strictly speaking it is different', 'technically called vector addition', 'light extended master']:
            self.assertIn(phrase, p[1])
        m = self.originals('masters')
        self.assertIn('masters embedded', m[1])
        self.assertIn('in practice, an extra master is often used', m[2])
        self.assertIn('Generally speaking', m[3])
        self.assertIn('10 or more dimensions', self.originals('designspace')[1])
        fig = next(r for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/interpolation/content.md'))
        self.assertIn('was generate', fig['source_alt_text_original'])
        self.assertFalse(fig['source_alt_caption_independently_visually_verified'])

    def test_hinting_source_era_pixel_values_and_trailing_space_do_not_become_current_rendering_measurements(self):
        p = self.originals('hinting'); self.assertEqual(len(p), 4)
        self.assertIn('Until recently', p[1]); self.assertIn('72dpi', p[1]); self.assertTrue(p[1].endswith(' '))
        for phrase in ['on (0; i.e., black)', 'off (255; i.e., white)', 'red, blue, or green']:
            self.assertIn(phrase, p[2])
        self.assertIn('generally recommended', p[3]); self.assertIn('today', p[3])
        self.assertTrue(all(r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))

    def test_viewport_substantive_two_link_paragraph_and_conditional_caption_stay_whole_while_reflow_is_not_rendered(self):
        p = self.originals('viewport'); self.assertEqual(len(p), 3)
        for phrase in ['two relatively new units', 'vw and vh', 'https://web.dev/learn/css/sizing/#viewport-relative-units', 'https://web.dev/learn/design/media-queries/']:
            self.assertIn(phrase, p[2])
        fig = next(r for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/viewport/content.md'))
        self.assertIn('only if viewed in full-screen, and only if there’s no other chrome', fig['source_caption_text_original'])
        self.assertFalse(fig['native_image_asset_bytes_available_or_checksum_verified'])
        r = self.originals('reflow')
        self.assertIn('it’s likely', r[0]); self.assertIn('may then move', r[0]); self.assertIn('may take up multiple lines', r[2])

    def test_material_symbols_source_count_styles_axes_and_perfect_match_do_not_add_native_profiles_or_icons(self):
        p = self.originals('material_symbols'); self.assertEqual(len(p), 2)
        self.assertIn('over 2,000', p[0])
        self.assertIn('Outlined, Rounded, and Sharp', p[1])
        self.assertIn('two-tone and a filled version', p[1])
        for term in ['weight_axis', 'fill_axis', 'optical_size_axis', 'grade_axis', 'perfectly match']:
            self.assertIn(term, p[1])
        for key in ('new_native_font_or_image_originals', 'new_font_profiles_or_original_guide_articles_or_modules', 'new_independent_source_repositories_or_datasets'):
            self.assertEqual(self.m[key], 0)
        self.assertFalse(self.m['raw_material_counters_advanced'])

    def test_all_original_body_bytes_reconstruct_with_pointers_figures_gaps_and_hard_newline(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}
        names = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = names[context['source_glossary_term_ref']['record_id']]; t = self.body(term)
            cs = [self.contexts[term]] if term in self.contexts else []
            p, heads, _, code = checked_body_parts(t, cs); independent, _ = body_parts(t, cs)
            self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            self.assertFalse(heads or code)
            pieces = []
            for b in context['source_block_refs_in_original_order']:
                rr = b['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]; s = r.get('source_span', r.get('source_figure_span'))
                pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'], g['source_gap_lexeme_original']) for g in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl']), len(self.g['term-existing-guide-relations.jsonl'])), (25, 25, 13))

    def test_full_independent_auditor_rejects_paragraph_fragment_or_plugin_execution_promotion(self):
        real = auditor.frozen
        for kind in ('fragment', 'plugin'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'fragment':
                        r = next(r for r in g['original-knowledge.jsonl'] if '\nParametric axes adjust' in r['decoded_source_text_original']); r['decoded_source_text_original'] = r['decoded_source_text_original'].splitlines()[0]
                    else: g['inert-resource-pointer-contexts.jsonl'][-1]['source_URL_navigated_or_plugin_font_feature_or_instructions_executed'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
