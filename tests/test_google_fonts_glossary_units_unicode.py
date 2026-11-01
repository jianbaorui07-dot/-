"""Original unit/Unicode/dash claims, qualifications and source-byte boundaries."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from google_fonts_glossary_increment_source import checked_body_parts
from validate_google_fonts_glossary_increment_source import body_parts


class OriginalUnitsUnicodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-glossary-015-plan.json').read_bytes())
        cls.q = json.loads((ROOT/cls.p['source_scope_qualification']).read_bytes())
        cls.output = ROOT/cls.p['output']; cls.m = json.loads((cls.output/'manifest.json').read_bytes())
        cls.g = {entry['path']: [json.loads(line) for line in (cls.output/entry['path']).read_bytes().splitlines()] for entry in cls.m['outputs']}
        cls.terms = {row['term_id_original']: row for row in cls.g['source-glossary-terms.jsonl']}

    def body(self, term):
        r = self.p['sources'][self.terms[term]['source_body_path']]
        return (ROOT/self.p['cache']/r['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == rid) for rid in ids]

    def test_thirteen_complete_paragraphs_and_occurrences_have_independent_source_boundaries(self):
        original = []
        for term in self.terms:
            p, heads, _, resources = checked_body_parts(self.body(term), [])
            independent, _ = body_parts(self.body(term), [])
            self.assertFalse(heads or resources)
            self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            original.extend(text for text, _ in independent)
        self.assertEqual(original, [r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl']])
        self.assertEqual((len(original), len(self.g['knowledge-occurrences.jsonl'])), (13, 13))
        self.assertEqual(len({hashlib.sha256(text.encode()).hexdigest() for text in original}), 13)

    def test_Em_font_relative_examples_and_dash_width_exceptions_are_not_converted_or_generalized(self):
        p = self.originals('em'); self.assertEqual(len(p), 4)
        self.assertIn('a `font-size` of 16px, one em is 16px.', p[0])
        self.assertIn('at 12 points, the em square is 12 points wide', p[1])
        self.assertIn('typically sits slightly above', p[1])
        self.assertIn('in theory, is one em—although in many fonts the em dash is somewhat narrower', p[2])
        self.assertIn('approximately half the space', p[2])
        self.assertIn('the “M” may be wider or narrower than the em square', p[3])
        self.assertTrue(self.body('em').startswith('\n\nAn em'))

    def test_Unit_absolute_relative_and_pixel_device_qualifications_stay_complete_source_claims(self):
        p = self.originals('unit')
        self.assertIn('points, pixels, and ems (or rems)', p[0])
        self.assertIn('Some units are *absolute*', p[1]); self.assertIn('some units are *relative*', p[1])
        self.assertIn('In print, it usually makes the most sense', p[2])
        self.assertIn('It could be argued that pixel is both an absolute *and* relative unit', p[2])
        self.assertTrue(p[2].endswith('the exact physical size of a pixel varies between computing devices.'))
        self.assertTrue(all(r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))

    def test_Unicode_original_universal_and_conditional_statements_are_not_native_mapping_certification(self):
        p = self.originals('unicode')
        self.assertTrue(p[0].startswith('Every single [glyph]'))
        self.assertIn('regardless of the language.', p[0])
        self.assertIn('and perhaps more.', p[1]); self.assertIn('a capital A, swash capital A, and small cap A', p[1])
        self.assertTrue(p[2].startswith('In theory every font can contain a custom set of characters'))
        self.assertIn('in practice, most tend to cover', p[2])
        excerpt = next(r['decoded_value_original'] for r in self.terms['unicode']['source_fields_original_in_order'] if r['source_field_original'] == 'excerpt')
        self.assertNotIn('regardless of the language', excerpt)
        self.assertTrue(any('without correction or independent Unicode/OpenType/font-cmap/native glyph coverage validation' in note for note in self.q['source_scope_notes']))
        self.assertEqual(self.m['new_native_font_or_image_originals'], 0)
        self.assertEqual(self.m['new_font_profiles_or_original_guide_articles_or_modules'], 0)

    def test_Dash_typical_width_usually_style_guide_qualifiers_and_original_repeated_wording_are_preserved(self):
        p = self.originals('dashes')
        self.assertIn('em dash typically takes up typically the full width', p[1])
        self.assertIn('en dashes are (usually) used to indicate ranges (depending on the rules dictated by the style guide)', p[2])
        self.assertTrue(p[2].endswith('should be consistent and dictated by the style guide.'))
        observations = self.g['source-text-quality-observations.jsonl']
        self.assertEqual([r['original_literal_occurrences'][0]['literal_original'] for r in observations], ['“M;”', 'typically takes up typically'])
        for row in observations:
            self.assertFalse(row['source_text_repaired']); self.assertIsNone(row['suggested_text_replacement'])
            text = self.body(Path(row['source_path']).parent.name)
            for occurrence in row['original_literal_occurrences']:
                p = occurrence['source_span']; self.assertEqual(text.encode()[p['utf8_byte_start']:p['utf8_byte_end']], occurrence['literal_original'].encode())

    def test_five_figure_references_include_two_distinct_Em_assets_without_native_or_visual_claims(self):
        figures = self.g['figure-source-associations.jsonl']
        self.assertEqual(len(figures), 5)
        em = [r for r in figures if r['source_path'].endswith('/em/content.md')]
        self.assertEqual([r['image_path_original'] for r in em], ['images/thumbnail.svg', 'images/em_2.svg'])
        self.assertTrue(all(r['source_caption_text_original'] is None and r['native_image_asset_bytes_available_or_checksum_verified'] is False and r['source_alt_caption_independently_visually_verified'] is False for r in figures))

    def test_metadata_relationships_excerpts_author_absence_and_null_splits_remain_distinct(self):
        relations = self.g['term-existing-guide-relations.jsonl']
        self.assertEqual((len(relations), len({r['related_lesson_id_original'] for r in relations})), (7, 6))
        self.assertEqual(sum(r['related_lesson_id_original'] == 'exploring_punctuation' for r in relations), 2)
        for term in self.terms.values():
            self.assertFalse(term['per_term_author_fields_present']); self.assertIsNone(term['official_train_test_split_original'])
            self.assertEqual(sum(r['source_field_original'] == 'excerpt' for r in term['source_fields_original_in_order']), 1)

    def test_full_body_bytes_preserve_leading_LFs_internal_order_figure_positions_and_record_hashes(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}
        terms = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = terms[context['source_glossary_term_ref']['record_id']]; text = self.body(term); pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; row = rows[(Path(rr['path']).name, rr['record_id'])]
                self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
                p = row.get('source_span', row.get('source_figure_span')); pieces.append((p['unicode_start'], text[p['unicode_start']:p['unicode_end']]))
            pieces.extend((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']) for gap in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(value for _, value in sorted(pieces)).encode(), text.encode())
            if term == 'em': self.assertEqual(context['original_whitespace_gap_contexts'][0]['source_gap_lexeme_original'], '\n\n')


if __name__ == '__main__':
    unittest.main()
