"""Original literal URL formats remain distinct; no repair or unqualified host/path acceptance."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_guide_native_urls import paragraph_links
from validate_google_fonts_guide_native_urls import source_links
from google_fonts_glossary_native_links import paragraph_links as old_relative_links


class LiteralGuideURLs(unittest.TestCase):
    def test_all_ten_actual_absolute_candidates_preserve_source_bytes_and_literal_native_IDs(self):
        evidence = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-guide-native-URI-shapes.json').read_bytes())
        candidates = evidence['absolute_official_URL_candidate_evidence']
        self.assertEqual(len(candidates), 10)
        self.assertEqual(len({row['source_original_paragraph_occurrence_ref']['record_id'] for row in candidates}), 8)
        for row in candidates:
            self.assertTrue(row['source_link_URL_original'].startswith('https://fonts.google.com/knowledge/glossary/'))
            self.assertEqual(row['source_link_URL_original'], 'https://fonts.google.com/knowledge/glossary/' + row['source_link_native_term_id_original'])
            self.assertFalse(row['URL_rewritten_decoded_redirected_or_used_for_acquisition'])
            rr = row['candidate_exact_same_revision_literal_native_ID_target']
            target = next(r for r in map(json.loads, (ROOT / rr['path']).read_text().splitlines()) if r['sample_id'] == rr['record_id'])
            self.assertEqual(target['term_id_original'], row['source_link_native_term_id_original'])
        self.assertEqual(evidence['new_native_graph_edges_or_original_prose_or_assets_materialized_by_this_qualification'], 0)

    def test_mixed_literal_URLs_and_repeated_IDs_keep_original_full_URLs_and_UTF8_spans(self):
        original = 'É [字体](/glossary/font) и [字体](https://fonts.google.com/knowledge/glossary/font), [type](/glossary/type).'
        body = '前置\r\n' + original + '\r\n后置'
        s = span(body, len('前置\r\n'), len('前置\r\n') + len(original))
        first, second = paragraph_links(original, body, s), source_links(original, body, s)
        self.assertEqual(first, second)
        self.assertEqual([r['source_link_native_term_id_original'] for r in first], ['font', 'font', 'type'])
        self.assertEqual([r['source_literal_glossary_URI_format'] for r in first], ['literal_relative_glossary_URL', 'literal_absolute_official_knowledge_glossary_URL', 'literal_relative_glossary_URL'])
        self.assertEqual(len({r['source_link_span']['unicode_start'] for r in first}), 3)
        for row in first:
            u = row['source_link_URL_span']
            self.assertEqual(body.encode()[u['utf8_byte_start']:u['utf8_byte_end']].decode(), row['source_link_URL_original'])
        with self.assertRaises(ValueError):
            old_relative_links(original, body, s)

    def test_query_fragment_percent_escape_host_scheme_case_and_unreviewed_path_fail_closed(self):
        urls = ['http://fonts.google.com/knowledge/glossary/font',
                'https://Fonts.google.com/knowledge/glossary/font',
                'https://example.invalid/knowledge/glossary/font',
                '//fonts.google.com/knowledge/glossary/font',
                'https://fonts.google.com/glossary/font',
                'https://fonts.google.com/knowledge/glossary/Font',
                'https://fonts.google.com/knowledge/glossary/fo%6et',
                'https://fonts.google.com/knowledge/glossary/font?x=1',
                'https://fonts.google.com/knowledge/glossary/font#section',
                'https://fonts.google.com/knowledge/glossary/font/',
                '/glossary/font?x=1', '/glossary/Font']
        for url in urls:
            original = '[font](' + url + ')'
            for parser in (paragraph_links, source_links):
                with self.subTest(url=url, implementation=parser.__module__), self.assertRaises((ValueError, AssertionError)):
                    parser(original, original, span(original, 0, len(original)))
        original = '[[font]](https://fonts.google.com/knowledge/glossary/font)'
        for parser in (paragraph_links, source_links):
            with self.subTest(kind='nested_label', implementation=parser.__module__), self.assertRaises((ValueError, AssertionError)):
                parser(original, original, span(original, 0, len(original)))

    def test_relative_shape_keeps_prior_parser_values_and_changed_paragraphs_are_rejected(self):
        original = 'The [typeface](/glossary/typeface) and [字体](/glossary/font).'
        s = span(original, 0, len(original))
        old = old_relative_links(original, original, s)
        for parser in (paragraph_links, source_links):
            rows = parser(original, original, s)
            for row in rows:
                self.assertEqual(row.pop('source_literal_glossary_URI_format'), 'literal_relative_glossary_URL')
            self.assertEqual(rows, old)
            with self.assertRaises((ValueError, AssertionError)):
                parser(original.strip('.'), original, s)


if __name__ == '__main__':
    unittest.main()
