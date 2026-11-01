"""Existing guide text reuse and source-scoped typography/rendering knowledge."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from google_fonts_glossary_library_filter_source import checked_library_context, checked_body_parts
from validate_google_fonts_glossary_library_filter_source import original_library_context, body_parts
import validate_google_fonts_glossary_library_filter as auditor


class RenderingOriginalKnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-glossary-014-plan.json').read_bytes())
        cls.q = json.loads((ROOT/cls.p['source_scope_qualification']).read_bytes())
        cls.hold = cls.q['source_scope_holds_and_exclusions'][0]
        cls.output = ROOT/cls.p['output']; cls.m = json.loads((cls.output/'manifest.json').read_bytes())
        cls.g = {entry['path']: [json.loads(line) for line in (cls.output/entry['path']).read_bytes().splitlines()] for entry in cls.m['outputs']}
        cls.terms = {row['term_id_original']: row for row in cls.g['source-glossary-terms.jsonl']}

    def body(self, term):
        r = self.p['sources'][self.terms[term]['source_body_path']]
        return (ROOT/self.p['cache']/r['git_blob_sha']).read_bytes().decode()

    def test_whole_support_and_filter_paragraph_links_exact_old_canonical_guide_text_without_duplicate_sample(self):
        text = self.body('color_fonts')
        self.assertEqual(checked_library_context(text, self.hold), original_library_context(text, self.hold))
        rr = self.hold['existing_original_guide_knowledge_ref']
        prior = [json.loads(line) for line in (ROOT/rr['path']).read_bytes().splitlines()]
        canonical = next(row for row in prior if row['sample_id'] == rr['record_id'])
        self.assertEqual(canonical['decoded_source_text_original'], self.hold['original_source_markup'])
        self.assertEqual(hashlib.sha256(json.dumps(canonical, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
        self.assertEqual(canonical['exact_text_sha256'], self.hold['source_exact_text_sha256'])
        delivered = self.g['inert-library-filter-context-occurrences.jsonl'][0]
        self.assertEqual(delivered['existing_original_guide_knowledge_ref'], rr)
        self.assertNotIn('original_source_markup', delivered)
        self.assertNotIn(canonical['decoded_source_text_original'], [row['decoded_source_text_original'] for row in self.g['original-knowledge.jsonl']])
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl'])), (8, 8))

    def test_partial_claim_only_rewritten_toggle_wrong_old_reference_or_navigation_promotion_is_rejected(self):
        variants = []
        for key, value in [('original_source_markup', 'Google Fonts now supports a growing number of color fonts in its library.'),
                           ('source_library_filter_URL_original', 'https://fonts.google.com/'), ('source_toggle_text_original', 'Show all fonts'),
                           ('source_library_instructions_or_filter_URL_executed', True), ('source_pointer_promoted_to_new_independent_knowledge_sample', True)]:
            row = copy.deepcopy(self.hold); row[key] = value; variants.append(row)
        row = copy.deepcopy(self.hold); row['existing_original_guide_knowledge_ref']['record_sha256'] = '0'*64; variants.append(row)
        row = copy.deepcopy(self.hold); row['source_span']['utf8_byte_end'] -= 1; variants.append(row)
        for row in variants:
            for parser in (checked_library_context, original_library_context):
                with self.subTest(parser=parser.__name__, row=row):
                    with self.assertRaises((AssertionError, ValueError)):
                        parser(self.body('color_fonts'), row)

    def test_unqualified_pointer_cannot_become_new_standalone_knowledge_and_filter_URL_stays_inert(self):
        for parser in (checked_body_parts, body_parts):
            with self.assertRaises((AssertionError, ValueError)):
                parser(self.body('color_fonts'), [])
        row = self.g['inert-library-filter-context-occurrences.jsonl'][0]
        self.assertFalse(row['source_library_instructions_or_filter_URL_executed'])
        self.assertFalse(row['source_library_pointer_promoted_to_new_original_knowledge'])
        self.assertTrue(row['source_snapshot_claim_preserved_without_current_library_size_or_support_verification'])
        for field, expected in [('source_library_filter_URL_span', 'https://fonts.google.com/?coloronly=true'), ('source_toggle_text_span', '“Show only color fonts”')]:
            p = row[field]; self.assertEqual(self.body('color_fonts').encode()[p['utf8_byte_start']:p['utf8_byte_end']], expected.encode())

    def test_monolinear_optical_appearance_and_caps_conditional_guidance_remain_source_claims(self):
        originals = [row['decoded_source_text_original'] for row in self.g['original-knowledge.jsonl']]
        self.assertTrue(any('little or no [contrast]' in row and 'Typically,' in row for row in originals))
        self.assertTrue(any('All-caps text can be hard to read unless that text is very short' in row and 'At any but the larger sizes' in row for row in originals))
        self.assertTrue(any('If you have to use uppercase text within body text, consider using' in row for row in originals))
        self.assertTrue(any('Poppins' in row and 'Montserrat' in row for row in originals))
        captions = [row['source_caption_text_original'] for row in self.g['figure-source-associations.jsonl'] if row['source_caption_text_original'] is not None]
        self.assertEqual(len(captions), 2)
        self.assertTrue(any('(or optically appears to be the same)' in row for row in captions))
        self.assertTrue(all(row['universal_aesthetic_or_independently_measured_truth'] is False and row['source_instructions_executed'] is False for row in self.g['original-knowledge.jsonl']))

    def test_ligature_availability_desktop_web_and_contextual_alternate_distinctions_are_unexecuted(self):
        originals = [row['decoded_source_text_original'] for row in self.g['original-knowledge.jsonl']]
        self.assertTrue(any('“fi” ligature' in row and 'shoulder of the f doesn’t clash' in row for row in originals))
        self.assertTrue(any('Not all fonts contain ligatures and they won’t necessarily be visible by default.' in row and '(`liga`)' in row and '(`dlig`)' in row for row in originals))
        self.assertTrue(any('individual glyphs change rather than two or more being replaced by a single glyph' in row for row in originals))
        url = self.g['inert-related-content-url-contexts.jsonl'][0]
        self.assertEqual(url['source_original_related_content_url_field']['decoded_value_original'], 'https://www.youtube.com/embed/D4G_3ULOHTg')
        self.assertFalse(url['external_content_downloaded_embedded_or_executed'])
        self.assertNotIn('caption-font-metadata-reference-links.jsonl', self.g)

    def test_all_caps_mixed_quotes_are_four_original_alt_caption_occurrences_without_visual_certification(self):
        observation = self.g['source-text-quality-observations.jsonl'][0]
        self.assertFalse(observation['source_text_repaired'])
        literals = [row['literal_original'] for row in observation['original_literal_occurrences']]
        self.assertEqual((literals.count('“QUIET"'), literals.count('“LOUD"')), (2, 2))
        for row in observation['original_literal_occurrences']:
            p = row['source_span']; self.assertEqual(self.body('all_caps').encode()[p['utf8_byte_start']:p['utf8_byte_end']], row['literal_original'].encode())
        self.assertTrue(all(row['native_image_asset_bytes_available_or_checksum_verified'] is row['source_alt_caption_independently_visually_verified'] is False for row in self.g['figure-source-associations.jsonl']))

    def test_independent_auditor_rejects_wrong_guide_pointer_or_duplicate_canonical_markup(self):
        real = auditor.frozen
        for kind in ('reference', 'duplicate_text'):
            def altered(path):
                m, g = real(path)
                if path.resolve() == (self.output/'manifest.json').resolve():
                    g = copy.deepcopy(g); row = g['inert-library-filter-context-occurrences.jsonl'][0]
                    if kind == 'reference': row['existing_original_guide_knowledge_ref']['record_id'] = 'invented-guide-sample'
                    else: row['original_source_markup'] = self.hold['original_source_markup']
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=altered):
                with self.assertRaises(AssertionError): auditor.validate(self.output)

    def test_complete_body_bytes_order_gaps_and_guide_reference_reconstruct_without_rewriting_old_sample(self):
        rows = {(name, row['sample_id']): row for name, group in self.g.items() for row in group}
        terms = {row['sample_id']: term for term, row in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            text = self.body(terms[context['source_glossary_term_ref']['record_id']]); pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; row = rows[(Path(rr['path']).name, rr['record_id'])]
                self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
                p = row.get('source_span', row.get('source_figure_span')); pieces.append((p['unicode_start'], text[p['unicode_start']:p['unicode_end']]))
            pieces.extend((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']) for gap in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(value for _, value in sorted(pieces)).encode(), text.encode())
        for term in self.terms.values():
            self.assertFalse(term['per_term_author_fields_present']); self.assertIsNone(term['official_train_test_split_original'])


if __name__ == '__main__':
    unittest.main()
