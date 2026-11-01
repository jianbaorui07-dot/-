"""Whole reading pointer, style/history distinctions and conditional source licensing prose."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_classification_pointer_source import checked_pointer, checked_body_parts
from validate_google_fonts_glossary_classification_pointer_source import original_pointer, body_parts
import validate_google_fonts_glossary_classification_pointer as auditor


class StyleClassification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-020'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes()); cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}
        cls.pointer = cls.q['source_complete_inert_internal_resource_pointer_contexts'][0]

    def body(self, term):
        path = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == i) for i in ids]

    def test_whole_final_reading_pointer_is_inert_and_outside_twenty_four_targets(self):
        t = self.body('classification'); p = self.pointer
        self.assertEqual(checked_pointer(t, p), original_pointer(t, p))
        self.assertEqual(t[p['source_span']['unicode_start']:], p['original_source_markup'] + '\n')
        self.assertIn('[“Making sense of typographic classifications.”]', p['original_source_markup'])
        self.assertEqual(p['source_resource_URL_original'], '/lesson/making_sense_of_typographic_classifications')
        self.assertNotIn(p['original_source_markup'], [r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl']])
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl'])), (24, 24))

    def test_partial_pointer_changed_URL_navigation_or_new_guide_claim_is_rejected(self):
        for key, value in [('original_source_markup', self.pointer['source_resource_URL_original']), ('source_resource_URL_original', '/lesson/new_guide'), ('source_resource_instructions_executed_or_URL_navigated', True), ('source_resource_pointer_promoted_to_standalone_knowledge_or_new_guide', True)]:
            r = copy.deepcopy(self.pointer); r[key] = value
            for parser in (checked_pointer, original_pointer):
                with self.subTest(key=key, parser=parser.__name__):
                    with self.assertRaises((AssertionError, ValueError)): parser(self.body('classification'), r)

    def test_historical_genre_qualifications_prevent_date_or_style_equivalence_inference(self):
        self.assertIn('usually by genre or historical period', self.originals('classification')[0])
        for term in ['grotesque_neo_grotesque', 'transitional_neo_classical', 'blackletter']:
            self.assertTrue(any('don’t necessarily come from this period in history' in p for p in self.originals(term)))
        black = self.originals('blackletter')[0]
        self.assertIn('Fraktur is a specific *style* of blackletter', black)
        self.assertIn('Textura, Schwabacher, Rotunda, Bastarda', black)
        transitional = self.originals('transitional_neo_classical')[0]
        self.assertIn('usually with a higher', transitional); self.assertIn('often interchangeable', transitional); self.assertIn('usually exhibit an even greater', transitional)

    def test_geometric_source_readability_and_optical_ninety_percent_are_complete_unmeasured_claims(self):
        p = self.originals('geometric')
        self.assertIn('almost always [sans serifs]', p[0]); self.assertIn('can hinder readability', p[1])
        self.assertIn('not entirely geometric', p[2]); self.assertIn('horizontals at 90% thickness', p[2]); self.assertIn('optical corrections', p[2])
        self.assertIn('don’t necessarily come from these periods', p[3])
        self.assertTrue(all(r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))

    def test_humanist_history_serif_and_sans_possibility_today_and_original_query_links_remain_source_prose(self):
        p = self.originals('humanist_old_style')
        self.assertIn('Carolingian minuscule', p[0]); self.assertIn('Nicolas Jenson', p[1]); self.assertIn("Gutenberg's Textura", p[1])
        self.assertIn('also possible to have [sans serifs]', p[2]); self.assertIn('today', p[3])
        self.assertIn('EB+Garamond?category=Serif&sort=popularity#glyphs', p[4])
        self.assertEqual(self.m['new_font_profiles_or_original_guide_articles_or_modules'], 0)

    def test_bespoke_body_and_double_negative_excerpt_remain_distinct_without_font_or_contract_rights_inference(self):
        p = self.originals('bespoke_custom_type')
        self.assertIn('usually to serve as a brand typeface', p[0]); self.assertIn('normally not available to the public', p[0])
        excerpt = next(f['decoded_value_original'] for f in self.terms['bespoke_custom_type']['source_fields_original_in_order'] if f['source_field_original'] == 'excerpt')
        self.assertIn("It's not normally not available to the public.", excerpt)
        self.assertIn('usually charge', p[2]); self.assertIn('potentially huge money saver', p[2]); self.assertIn('may offer a license', p[3])
        fig = next(r for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/bespoke_custom_type/content.md'))
        self.assertIn('Google Sans', fig['source_alt_text_original']); self.assertFalse(fig['native_font_permission_or_independent_design_inferred'])

    def test_script_style_native_ID_stays_distinct_from_writing_system_and_examples_do_not_create_profiles_or_authors(self):
        self.assertIn('script_typeface_style', self.terms); self.assertNotIn('script', self.terms)
        p = self.originals('script_typeface_style'); self.assertIn('potential for crossover', p[0]); self.assertIn('most script', p[0]); self.assertIn('common feature', p[1])
        self.assertIn('query=Sudtipos#standard-styles', p[2])
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0)
        for r in self.terms.values():
            self.assertFalse(r['per_term_author_or_global_contributor_link_inferred']); self.assertIsNone(r['official_train_test_split_original'])

    def test_complete_bodies_eight_null_captions_and_original_missing_leading_LF_reconstruct(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}; names = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = names[context['source_glossary_term_ref']['record_id']]; t = self.body(term); ptr = [self.pointer] if term == 'classification' else []
            p, heads, _, res = checked_body_parts(t, [], ptr); independent, _ = body_parts(t, [], ptr)
            self.assertFalse(heads or res); self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]; s = r.get('source_span', r.get('source_figure_span')); pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'], g['source_gap_lexeme_original']) for g in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())
        self.assertFalse(self.body('grotesque_neo_grotesque').startswith('\n'))
        self.assertTrue(all(r['source_caption_text_original'] is None for r in self.g['figure-source-associations.jsonl']))
        self.assertEqual((len(self.g['term-existing-guide-relations.jsonl']), self.m['counts']['unique_existing_related_guide_articles']), (10, 3))
        with self.assertRaises((AssertionError, ValueError)): checked_body_parts(self.body('classification'), [], [])

    def test_independent_auditor_rejects_source_pointer_execution_and_brand_permission_promotion(self):
        real = auditor.frozen
        for kind in ('pointer', 'brand'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'pointer': g['inert-internal-resource-pointer-contexts.jsonl'][0]['source_resource_instructions_executed_or_URL_navigated'] = True
                    else: g['figure-source-associations.jsonl'][-1]['native_font_permission_or_independent_design_inferred'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
