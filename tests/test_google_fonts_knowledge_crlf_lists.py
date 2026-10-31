import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks, original_figure, original_list, source_asset_path, structured_article


class OriginalNewlineAndStructuredGuideBoundaries(unittest.TestCase):
    def test_crlf_source_offsets_and_list_newlines_are_not_normalized(self):
        text = 'É first.\r\n\r\n* Dynamic\r\n* Rational\r\n* Geometric\r\n\r\nNext.'
        intervals = original_blocks(text); self.assertEqual([text[a:b] for a, b in intervals], ['É first.', '* Dynamic\r\n* Rational\r\n* Geometric', 'Next.'])
        a, b = intervals[1]; row = original_list(text, a, b, 'three_original_form_model_names')
        self.assertIn('\r\n', row['source_list_markup_original'])
        item = row['source_items_original_in_order'][1]; s = item['source_item_span']
        self.assertEqual(text.encode()[s['utf8_byte_start']:s['utf8_byte_end']].decode(), '* Rational')
        self.assertEqual(item['source_following_line_ending_original'], '\r\n')
        normalized = text.replace('\r\n', '\n'); na, nb = original_blocks(normalized)[1]
        self.assertNotEqual(span(text, a, b), span(normalized, na, nb))

    def test_nested_checklist_preserves_parent_positions_and_source_numbers(self):
        text = '1. First\n    - Child one\n2. Second\n    - Child two\n3. Third\n4. Fourth'
        row = original_list(text, 0, len(text), 'four_section_nested_typeface_checklist'); items = row['source_items_original_in_order']
        self.assertEqual([i['source_parent_item_ordinal_from_indentation'] for i in items], [None, 0, None, 2, None, None])
        self.assertEqual(items[2]['source_explicit_number_original'], '2')
        for bad in [text.replace('    - Child one', '  - Child one'), text.replace('2. Second', '3. Second')]:
            with self.assertRaises(ValueError): original_list(bad, 0, len(bad), 'four_section_nested_typeface_checklist')

    def test_jpg_and_html_caption_are_literal_metadata_and_paths_never_traverse(self):
        text = '<figure>\r\n\r\n![Source alt](images/photo.jpg)\r\n<figcaption>Typeface: <a href="https://example.org">Name</a></figcaption>\r\n</figure>'
        row = original_figure(text, re.search(r'<figure>[\s\S]*?</figure>', text))
        self.assertEqual(row['image_path_original'], 'images/photo.jpg')
        self.assertIn('<a href=', row['source_caption_text_original'])
        self.assertTrue(source_asset_path('cc-by-sa/knowledge/modules/m/lessons/l/content.md', 'images/photo.jpg').endswith('/l/images/photo.jpg'))
        with self.assertRaises(ValueError): source_asset_path('cc-by-sa/knowledge/modules/m/lessons/l/content.md', '../photo.jpg')

    def test_quote_gap_cannot_leak_into_prose_or_consume_an_unapproved_list(self):
        text = 'Original.\r\n\r\n> External book quote.\r\n\r\nNext.'; a, b = original_blocks(text)[1]
        prose, _, _, _ = structured_article(text, [span(text, a, b)], [])
        self.assertEqual([r['decoded_source_text_original'] for r in prose], ['Original.', 'Next.'])
        with self.assertRaises(ValueError): structured_article(text, [], [])
        raw = '* Dynamic\n* Rational\n* Geometric'
        with self.assertRaises(ValueError): structured_article(raw, [], [])


if __name__ == '__main__': unittest.main()
