"""Whole illustrative credits, customized logo context and conditional visual source claims."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_lettering_identity_source import checked_body_parts, named_caption_anchors, original_work_credit
from validate_google_fonts_glossary_lettering_identity_source import body_parts, named_caption_anchors as independent_anchors, original_work_credit as independent_credit
import validate_google_fonts_glossary_lettering_identity as auditor


class LetteringIdentity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-022'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}

    def body(self, term):
        path = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == i) for i in ids]

    def test_literal_work_credits_keep_multiline_margins_and_are_neither_term_authors_nor_native_work_receipts(self):
        self.assertEqual(len(self.g['figure-work-credit-contexts.jsonl']), 2)
        for f in self.g['figure-source-associations.jsonl']:
            c = f['source_caption_text_original']
            self.assertEqual(original_work_credit(c), independent_credit(c))
            if c and ' by [' in c:
                self.assertTrue(c.startswith('\n\n'))
                self.assertTrue(c.endswith('\n'))
                for parser in (original_work_credit, independent_credit):
                    with self.assertRaises((AssertionError, ValueError)): parser(c.strip())
        self.assertEqual({r['source_person_name_original'] for r in self.g['figure-work-credit-contexts.jsonl']}, {'Mara Zepeda', 'Jessica Hische'})
        for r in self.g['figure-work-credit-contexts.jsonl']:
            self.assertFalse(r['source_term_author_or_independent_work_or_preference_vote_inferred'])
            self.assertFalse(r['person_URL_navigated_or_person_identity_disambiguated'])
            self.assertFalse(r['native_work_bytes_or_rights_independently_reverified'])
        self.assertTrue(all(r['per_term_author_or_global_contributor_link_inferred'] is False for r in self.terms.values()))

    def test_attributed_quote_keeps_its_explanatory_paragraph_and_handwritten_genre_remains_distinct(self):
        paragraphs = self.originals('calligraphy')
        self.assertEqual(len(paragraphs), 3)
        self.assertIn('Jessica Hische says that “calligraphy is writing and lettering is drawing.”', paragraphs[1])
        self.assertIn('first sketches or draws', paragraphs[1])
        self.assertIn('large crossover', self.originals('handwriting')[1])
        self.assertIn('sometimes resemble lettering', self.originals('lettering')[1])
        self.assertIn('specific use case', self.originals('lettering')[1])
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl'])), (22, 22))

    def test_entire_numbered_logo_caption_retains_customized_diacritics_and_not_merely_typed_qualifiers(self):
        f = next(r for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/logo_logomark_logotype/content.md'))
        c = f['source_caption_text_original']
        self.assertIn('1 shows the full logo', c)
        self.assertIn('2 shows the isolated logomark', c)
        self.assertIn('3 shows a logotype', c)
        self.assertIn('customized version of', c)
        self.assertIn('not merely the brand name typed out', c)
        self.assertEqual(named_caption_anchors(c), independent_anchors(c))
        self.assertEqual(len(named_caption_anchors(c)), 1)
        self.assertNotIn(c, [r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl']])
        for changed in (c.replace('customized version of', 'unmodified version of'), c.replace('Anybody', 'anybody'), '<a href="https://fonts.google.com/specimen/Anybody">Anybody</a>'):
            for parser in (named_caption_anchors, independent_anchors):
                with self.assertRaises((AssertionError, ValueError)): parser(changed)

    def test_credit_name_URL_and_anchor_absolute_unicode_UTF8_spans_match_the_original_body(self):
        rows = self.g['figure-work-credit-contexts.jsonl'] + self.g['caption-source-anchor-contexts.jsonl']
        for r in rows:
            term = next(t for t, v in self.terms.items() if v['sample_id'] == r['source_glossary_term_ref']['record_id'])
            text = self.body(term)
            fields = [('source_credit_original_markup', 'source_credit_span'), ('source_person_name_original', 'source_person_name_span'), ('source_person_URL_original', 'source_person_URL_span')] if 'source_credit_span' in r else [('source_anchor_original_markup', 'source_anchor_span'), ('source_URL_original', 'source_URL_span')]
            for value, position in fields:
                s = r[position]; original = r[value]
                self.assertEqual(text[s['unicode_start']:s['unicode_end']], original)
                self.assertEqual(text.encode()[s['utf8_byte_start']:s['utf8_byte_end']], original.encode())
                self.assertEqual(hashlib.sha256(original.encode()).hexdigest(), s['exact_source_sha256'])

    def test_swash_conditions_source_comparison_caption_and_QUERTY_do_not_create_a_preference_vote(self):
        prose = self.originals('swash_glyph')
        self.assertEqual(len(prose), 4)
        self.assertIn('most commonly', prose[0])
        self.assertIn('Often, their most suitable', prose[1])
        self.assertIn('lesser quality are more likely', prose[2])
        self.assertIn('if they exist', prose[3])
        self.assertIn('QUERTY', self.body('swash_glyph'))
        self.assertNotIn('QWERTY', self.body('swash_glyph'))
        caption = next(r['source_caption_text_original'] for r in self.g['figure-source-associations.jsonl'] if r['image_path_original'] == 'images/Swash_2.svg')
        self.assertIn('looks much better', caption)
        self.assertNotIn(caption, prose)
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0)

    def test_reversed_out_print_screen_signage_conditions_stay_together_and_recommendation_URL_is_substantive_prose(self):
        p = self.originals('reversed_out')
        self.assertEqual(len(p), 3)
        self.assertIn('Depending on the medium', p[1])
        for wording in ['may bleed', 'less heavy', 'On screen, the reverse is true', 'heavier', 'depending on the light source']:
            self.assertIn(wording, p[1])
        self.assertIn('increase or decrease the font weight (or grade)', p[2])
        self.assertIn('/lesson/exploring_typefaces_with_multiple_weights_or_grades', p[2])
        self.assertIn('often dictated', self.originals('drop_cap')[1])
        self.assertIn('two, three, four, or even five lines', self.originals('drop_cap')[1])
        self.assertTrue(all(r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))

    def test_existing_Anybody_formal_metadata_only_uses_small_original_member_hashes_without_current_native_reverification(self):
        rows = self.g['caption-font-metadata-reference-links.jsonl']
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['source_visible_font_name_original'], 'Anybody')
        self.assertEqual(rows[0]['metadata_target_kind'], 'accepted_formal_family_metadata_no_current_native_reverification')
        self.assertFalse(rows[0]['current_native_font_or_glyph_coverage_reverified'])
        spec = self.p['caption_metadata_targets']['Anybody']; cache = ROOT / spec['original_source_cache']
        proof = json.loads((cache / 'source-files.json').read_bytes())
        self.assertEqual(sum(r['bytes'] for r in proof.values()), 5888)
        ofl = (cache / proof['ofl/anybody/OFL.txt']['git_blob_sha']).read_bytes()
        self.assertEqual(ofl.count(b'\n'), ofl.count(b'\r\n'))
        self.assertEqual(hashlib.sha256(ofl).hexdigest(), proof['ofl/anybody/OFL.txt']['sha256'])
        self.assertEqual(self.m['new_font_profiles_or_original_guide_articles_or_modules'], 0)

    def test_complete_body_reconstruction_preserves_original_double_spaces_trailing_spaces_and_figure_margins(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}
        names = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            text = self.body(names[context['source_glossary_term_ref']['record_id']])
            p, heads, _, code = checked_body_parts(text, []); independent, _ = body_parts(text, [])
            self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            self.assertFalse(heads or code)
            pieces = []
            for b in context['source_block_refs_in_original_order']:
                rr = b['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]; s = r.get('source_span', r.get('source_figure_span'))
                pieces.append((s['unicode_start'], text[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'], g['source_gap_lexeme_original']) for g in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), text.encode())
        self.assertIn('the  letterforms', self.body('logo_logomark_logotype'))
        self.assertIn('lockup. \n', self.body('lockup'))
        self.assertEqual(len(self.g['term-existing-guide-relations.jsonl']), 11)

    def test_independent_auditor_rejects_credit_to_term_author_or_stock_native_font_promotion(self):
        real = auditor.frozen
        for kind in ('author', 'native'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'author': g['figure-work-credit-contexts.jsonl'][0]['source_term_author_or_independent_work_or_preference_vote_inferred'] = True
                    else: g['caption-font-metadata-reference-links.jsonl'][0]['current_native_font_or_glyph_coverage_reverified'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
