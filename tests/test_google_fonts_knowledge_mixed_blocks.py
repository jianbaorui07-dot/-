import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_mixed_blocks import article_structure_mixed, literal_list, standalone_image


class MixedOriginalGuideSourceBoundaries(unittest.TestCase):
    def test_standalone_image_is_inert_metadata_never_prose_or_caption(self):
        text = 'Original condition.\n\n![Exact ø alt](images/diagram.svg)\n\nNext condition.'
        a = text.index('!['); b = text.index('\n\n', a)
        approved = [{'kind': 'standalone_markdown_image_only_not_original_prose', 'source_span': span(text, a, b)}]
        prose, _, images, _ = article_structure_mixed(text, [], approved)
        self.assertEqual([r['decoded_source_text_original'] for r in prose], ['Original condition.', 'Next condition.'])
        self.assertEqual(images[0]['source_alt_text_original'], 'Exact ø alt')
        self.assertIsNone(images[0]['source_caption_text_original'])
        with self.assertRaises(ValueError): article_structure_mixed(text, [], [])
        for raw in ['![alt](https://example.org/a.svg)', '![alt](images/../a.svg)', 'prefix ![alt](images/a.svg)']:
            with self.assertRaises(ValueError): standalone_image(raw, 0, len(raw))

    def test_original_checklist_and_internal_reference_list_keep_roles_and_order(self):
        text = '- Language support\n- Legible details'
        row = literal_list(text, 0, len(text), 'literal_source_reliability_checklist')
        self.assertEqual([r['source_item_markup_original'] for r in row['source_items_original_in_order']], ['- Language support', '- Legible details'])
        self.assertEqual(row['source_list_markup_original'], text)
        with self.assertRaises(ValueError): literal_list(text, 0, len(text), 'external_resources_inferred')
        nested = '- First\n  - Nested'
        with self.assertRaises(ValueError): literal_list(nested, 0, len(nested), 'literal_source_reliability_checklist')

    def test_inline_external_quote_holds_entire_paragraph_and_keeps_next_context(self):
        text = 'Original condition.\n\nAuthor says, “Quoted wording.” Source context.\n\nNext condition.'
        a = text.index('Author'); b = text.index('\n\n', a)
        prose, _, _, _ = article_structure_mixed(text, [span(text, a, b)], [])
        self.assertEqual([r['decoded_source_text_original'] for r in prose], ['Original condition.', 'Next condition.'])
        with self.assertRaises(ValueError): article_structure_mixed(text, [span(text, a + 1, b)], [])
        fake = [{'kind': 'literal_internal_article_reference_list', 'source_span': span(text, a, b)}]
        with self.assertRaises(ValueError): article_structure_mixed(text, [], fake)


if __name__ == '__main__': unittest.main()
