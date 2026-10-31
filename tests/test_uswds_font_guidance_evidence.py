import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from uswds_font_guidance_evidence import FAMILY, literal_group, original_paragraph


class OriginalFontDocumentScopeTests(unittest.TestCase):
    def test_complete_false_condition_and_lead_are_not_cropped(self):
        text = '---\nlead: Font guidance.\n---\n\n## Conditions\nFirst set the type. Set unused types to `false`.\n\n'
        a = text.index('First set'); b = text.index('\n\n', a)
        self.assertIn('false', original_paragraph(text, {'kind': 'complete_original_markdown_paragraph', 'source_span': span(text, a, b)}))
        with self.assertRaises(ValueError):
            original_paragraph(text, {'kind': 'complete_original_markdown_paragraph', 'source_span': span(text, a + 19, b)})
        a = text.index('Font guidance.'); self.assertEqual(original_paragraph(text, {'kind': 'frontmatter_lead_original', 'source_span': span(text, a, a + 14)}), 'Font guidance.')

    def fixture(self):
        text = '{% assign tokens = site.data.tokens.typesetting %}\n<table>{% for item in tokens.family.role %}{{ item.default }}{% endfor %}</table>'
        a = text.index('<table>'); c = text.index('{% for'); d = text.index(' %}', c) + 3
        selection = {'source_path': FAMILY, 'symbolic_group_expression_original': 'tokens.family.role',
            'source_metadata_path': '_data/tokens/typesetting/family.yml', 'source_metadata_group_path_original': ['role'],
            'source_table_span': span(text, a, len(text)), 'loop_span': span(text, c, d), 'loop_lexeme_original': text[c:d], 'expected_old_metadata_rows': 1}
        row = {'sample_id': 'old-alt-row', 'source_path': selection['source_metadata_path'], 'source_group_path': ['role'],
            'source_record_original': {'token': 'alt', 'default': False}}
        return text, selection, row

    def test_style_attribute_before_a_whole_paragraph_is_not_conditional_prose(self):
        text = '---\nlead: Scope.\n---\n\n{:.source-style}\nKeep the original condition and `false`.\n\n'
        a = text.index('Keep the'); b = text.index('\n\n', a)
        self.assertEqual(original_paragraph(text, {'kind': 'complete_original_markdown_paragraph', 'source_span': span(text, a, b)}),
                         'Keep the original condition and `false`.')

    def test_literal_group_keeps_alt_token_and_false_without_runtime_resolution(self):
        text, selection, row = self.fixture(); targets, evidence = literal_group(text, selection, [row])
        self.assertEqual(targets[0]['source_record_original'], {'token': 'alt', 'default': False})
        self.assertIn('assign tokens', evidence['tokens_assignment_original'])
        self.assertNotIn('alternate', targets[0]['source_record_original'].values())

    def test_wrong_namespace_and_repeated_metadata_rows_are_rejected(self):
        text, selection, row = self.fixture()
        with self.assertRaises(ValueError):
            literal_group(text, {**selection, 'source_metadata_group_path_original': ['type']}, [row])
        with self.assertRaises(ValueError):
            literal_group(text, {**selection, 'expected_old_metadata_rows': 2}, [row, row])

    def test_extra_template_loop_cannot_be_mistaken_for_rendered_data(self):
        text, selection, row = self.fixture(); text = text.replace('</table>', '{% for item in unsafe %}{% endfor %}</table>')
        selection['source_table_span'] = span(text, text.index('<table>'), len(text))
        with self.assertRaises(ValueError):
            literal_group(text, selection, [row])


if __name__ == '__main__':
    unittest.main()
