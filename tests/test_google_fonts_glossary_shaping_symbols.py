"""Joint lead/figure context, complete icon benefits, source Unicode and inert bibliography."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_shaping_symbols_source import checked_body_parts, checked_context
from validate_google_fonts_glossary_shaping_symbols_source import body_parts, original_context
import validate_google_fonts_glossary_shaping_symbols as auditor


class ShapingSymbols(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-024'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}
        cls.contexts = {r['term_id_original']: r for r in cls.q['source_qualified_shaping_symbol_contexts']}

    def body(self, term):
        path = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == i) for i in ids]

    def test_whole_icon_benefit_lead_and_four_unordered_items_are_not_four_independent_benchmarks(self):
        c = self.contexts['icon_font']; t = self.body('icon_font')
        self.assertEqual(checked_context(t, c), original_context(t, c))
        self.assertEqual(c['source_item_count'], 4)
        self.assertEqual([r['source_item_marker_original'] for r in c['source_items_original_in_order']], ['-'] * 4)
        self.assertIn('browser support is excellent', c['source_list_original_markup'])
        self.assertIn('When using variable icon fonts', c['source_items_original_in_order'][-1]['source_item_content_original'])
        self.assertEqual(len(self.originals('icon_font')), 1)
        self.assertNotIn(c['source_lead_original'], self.originals('icon_font'))
        for parser in (checked_body_parts, body_parts):
            with self.assertRaises((AssertionError, ValueError)): parser(t, [])

    def test_joint_shaping_condition_and_Bengali_figure_keep_full_context_but_explicit_lead_only_training_span(self):
        c = self.contexts['shaping']; t = self.body('shaping')
        self.assertEqual(checked_context(t, c), original_context(t, c))
        self.assertIn('many other scripts', c['source_lead_original'])
        self.assertIn('World Ready Paragraph Composer', c['source_lead_original'])
        self.assertIn('Latin-centric default', c['source_lead_original'])
        self.assertTrue(c['source_lead_original'].endswith('consequences are more serious:'))
        self.assertIn('Ra + Hoshonto (Virama) + Ba + Hoshonto + Ra + Dirgho I', c['source_following_figure_original_markup'])
        lead = c['source_training_block_span']; whole = c['source_span']; fig = c['source_following_figure_span']
        self.assertEqual(t[lead['unicode_start']:lead['unicode_end']], c['source_lead_original'])
        self.assertEqual(t[whole['unicode_start']:whole['unicode_end']], c['original_source_markup'])
        self.assertLess(lead['unicode_end'], fig['unicode_start'])
        self.assertEqual(whole['unicode_end'], fig['unicode_end'])
        self.assertNotIn(c['source_lead_original'], self.originals('shaping'))
        self.assertTrue(any('Ramsey Nasser' in p for p in self.originals('shaping')))

    def test_entire_Max_Halford_reading_pointer_is_inert_outside_knowledge_with_original_single_final_newline(self):
        c = self.contexts['homoglyph']; t = self.body('homoglyph')
        self.assertEqual(checked_context(t, c), original_context(t, c))
        self.assertEqual(t[c['source_span']['unicode_start']:], c['original_source_markup'] + '\n')
        self.assertEqual(c['source_resource_person_name_original'], 'Max Halford')
        self.assertEqual(c['source_resource_URL_original'], 'https://maxhalford.github.io/blog/homoglyphs/')
        self.assertFalse(c['source_reading_pointer_promoted_to_standalone_knowledge'])
        self.assertNotIn(c['original_source_markup'], self.originals('homoglyph'))

    def test_partial_context_removed_condition_reordered_items_or_executed_URL_is_rejected(self):
        for term, key, value in [('icon_font', 'source_item_count', 3), ('shaping', 'source_lead_original', 'Shaping always works automatically.'), ('homoglyph', 'original_source_markup', 'https://maxhalford.github.io/blog/homoglyphs/'), ('homoglyph', 'source_instructions_URLs_or_font_features_executed', True)]:
            c = copy.deepcopy(self.contexts[term]); c[key] = value
            for parser in (checked_context, original_context):
                with self.subTest(term=term, key=key, parser=parser.__name__):
                    with self.assertRaises((AssertionError, ValueError)): parser(self.body(term), c)
        c = copy.deepcopy(self.contexts['icon_font']); c['source_items_original_in_order'].reverse()
        for parser in (checked_context, original_context):
            with self.assertRaises((AssertionError, ValueError)): parser(self.body('icon_font'), c)

    def test_abugida_alphasyllabary_nuance_and_substantive_Wikipedia_reference_do_not_become_an_alias(self):
        p = self.originals('abugidas_alphasyllabary'); self.assertEqual(len(p), 3)
        self.assertIn('often also referred to', p[0])
        self.assertIn('technically possible', p[2])
        self.assertIn('not an alphasyllabary', p[2])
        self.assertIn('not an abugida', p[2])
        self.assertIn('often debated nuances', p[2])
        self.assertIn('https://en.wikipedia.org/wiki/Abugida', p[2])
        self.assertTrue(p[0].endswith(' ')); self.assertTrue(p[1].endswith(' '))

    def test_homoglyph_original_omission_and_same_ASCII_H_prose_stay_distinct_from_Greek_Eta_alt(self):
        p = self.originals('homoglyph')
        self.assertIn('or least very similar', p[0])
        self.assertIn('“H” glyph in English', p[2])
        self.assertIn('look-alike “H” glyph (for the “eta” character)', p[2])
        self.assertNotIn('“Η”', p[2])
        fig = next(r for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/homoglyph/content.md'))
        self.assertIn('“Η”', fig['source_alt_text_original'])
        self.assertNotEqual(ord('H'), ord('Η'))

    def test_emoji_source_version_count_and_tofu_fallback_claims_do_not_advance_native_inventory_or_votes(self):
        p = self.originals('emoji')
        self.assertIn('over 1,874 in version 15', p[2])
        self.assertIn('number known as a code point', p[2])
        self.assertIn('Depending on the system', p[3])
        self.assertIn('wink ;)', p[1])
        t = self.originals('tofu')
        self.assertIn('and no fallback option is available', t[0])
        self.assertIn('arguably worse', t[2])
        self.assertIn('are an attempt', t[2])
        self.assertIn('erroneously', self.originals('placeholder_text')[0])
        for key in ('new_native_font_or_image_originals', 'new_independent_source_repositories_or_datasets', 'new_font_profiles_or_original_guide_articles_or_modules', 'new_author_pairing_examples_or_human_preference_votes'):
            self.assertEqual(self.m[key], 0)
        self.assertFalse(self.m['raw_material_counters_advanced'])

    def test_all_body_bytes_reconstruct_once_with_joint_context_lead_only_and_separate_figures(self):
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
                rr = b['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]
                s = r.get('source_training_block_span', r.get('source_span', r.get('source_figure_span')))
                pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'], g['source_gap_lexeme_original']) for g in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl']), len(self.g['term-existing-guide-relations.jsonl'])), (24, 24, 9))

    def test_full_independent_auditor_rejects_duplicating_joint_figure_bytes_or_promoting_pointer_or_source_visual_claim(self):
        real = auditor.frozen
        for kind in ('duplicate', 'pointer', 'native'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g); rows = g['original-qualified-shaping-symbol-contexts.jsonl']
                    if kind == 'duplicate':
                        r = next(x for x in rows if x['term_id_original'] == 'shaping'); r['source_training_block_span'] = r['source_span']
                    elif kind == 'pointer': next(x for x in rows if x['term_id_original'] == 'homoglyph')['source_reading_pointer_promoted_to_standalone_knowledge'] = True
                    else: g['figure-source-associations.jsonl'][0]['source_alt_caption_independently_visually_verified'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
