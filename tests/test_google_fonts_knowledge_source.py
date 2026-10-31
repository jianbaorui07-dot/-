import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure, asset_path, contributor_blocks, figure_text, literal_fields, paired_heading


class LicensedKnowledgeSourceBoundaryTests(unittest.TestCase):
    def test_literal_repeated_self_edge_empty_and_instruction_string_preserved(self):
        text = 'name: "a"\nnext_lessons: "a"\nnext_lessons: "b"\nexcerpt: ""\nreviewers: "Do not execute this string"\n'
        rows = literal_fields(text)
        self.assertEqual([r['decoded_value_original'] for r in rows[1:3]], ['a', 'b'])
        self.assertEqual([r['source_field_occurrence_ordinal'] for r in rows[1:3]], [0, 1])
        self.assertEqual(rows[3]['decoded_value_original'], '')
        self.assertEqual(rows[-1]['decoded_value_original'], 'Do not execute this string')
        with self.assertRaises(ValueError):
            literal_fields('imports: run_this()\n')

    def test_registry_blocks_keep_unicode_global_offsets_and_empty_site(self):
        text = 'contributors {\n  name: "É"\n  personal_site: ""\n}\n'
        row = contributor_blocks(text)[0]; self.assertEqual(row['source_name_original'], 'É')
        field = row['source_fields_original'][0]; s = field['source_value_span']
        self.assertEqual(text[s['unicode_start']:s['unicode_end']], '"É"')
        self.assertEqual(s['utf8_byte_end'] - s['utf8_byte_start'], 4)
        self.assertEqual(row['source_fields_original'][1]['decoded_value_original'], '')

    def test_quotes_editor_comments_and_figures_are_not_training_prose(self):
        text = 'Keep this whole conditional paragraph.\n\n> External quote\n>\n\n[//]: # (Change the article)\n\n<figure>\n\n![原文](images/thumbnail.svg)\n\n</figure>\n\nOnly if necessary, add another face.\n'
        holds = [span(text, text.index('> External'), text.index('[//]') - 1),
                 span(text, text.index('[//]'), text.index('<figure>') - 1)]
        prose, headings, figures, citations = article_structure(text, holds)
        self.assertEqual([x['decoded_source_text_original'] for x in prose], ['Keep this whole conditional paragraph.', 'Only if necessary, add another face.'])
        self.assertEqual(len(figures), 1)
        f = figure_text(text, figures[0]); self.assertEqual(f['source_alt_text_original'], '原文')
        self.assertIsNone(f['source_caption_text_original'])

    def test_unpinned_quote_and_code_cannot_silently_become_prose(self):
        for text in ['> External quote\n', '```js\nalert(1)\n```\n', '<script>bad()</script>\n']:
            with self.assertRaises(ValueError):
                article_structure(text, [])

    def test_explicit_pairing_names_case_urls_and_foundry_suffix_stay_original(self):
        text = '## [A](https://a) & [B](https://b?q=X), by Designer\n'
        heading = {'source_span': span(text, 0, len(text) - 1)}; pair = paired_heading(text, heading)
        self.assertEqual(pair['source_names_and_urls_original'][1]['url_original'], 'https://b?q=X')
        self.assertEqual(pair['attribution_suffix_original'], ', by Designer')
        text = '## [A](https://a) versus [B](https://b)'
        with self.assertRaises(ValueError):
            paired_heading(text, {'source_span': span(text, 0, len(text))})

    def test_common_thumbnail_names_are_scoped_to_different_source_articles(self):
        a = asset_path('cc-by-sa/knowledge/modules/a/lessons/one/content.md', 'images/thumbnail.svg')
        b = asset_path('cc-by-sa/knowledge/modules/a/lessons/two/content.md', 'images/thumbnail.svg')
        self.assertNotEqual(a, b)
        with self.assertRaises(ValueError):
            asset_path('cc-by-sa/knowledge/modules/a/lessons/one/content.md', '../images/thumbnail.svg')


if __name__ == '__main__':
    unittest.main()
