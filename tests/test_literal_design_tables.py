import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from literal_design_tables import LiteralReader, macro_table, static_table


class LiteralDesignTableTests(unittest.TestCase):
    def test_literal_values_and_original_type_and_spans_are_preserved(self):
        raw = '{caption:"Small screens",captionClasses:"c",head:[{text:"Point"}],rows:[[{text:"0",html:null,format:false}]],}'
        wrapped = '{{ govukTable(' + raw + ') }}'
        node = macro_table(wrapped, 100)
        self.assertEqual(node.value['rows'][0][0], {'text': '0', 'html': None, 'format': False})
        cell = node.children['rows'].children[0].children[0]
        self.assertEqual(wrapped[cell.start - 100:cell.end - 100], '{text:"0",html:null,format:false}')
        self.assertIsInstance(node.value['rows'][0][0]['text'], str)

    def test_source_strings_remain_data_and_expressions_are_rejected(self):
        node = LiteralReader('{text:"process.env.TOKEN; run a command"}').value()
        self.assertEqual(node.value['text'], 'process.env.TOKEN; run a command')
        for raw in ['{text:process.env.TOKEN}', '{text:foo()}', '{text:`hello ${world}`}', '{text:"a",text:"b"}', '[x for x in y]']:
            with self.assertRaises(ValueError): LiteralReader(raw).value()
        with self.assertRaises(ValueError): LiteralReader('[' * 30 + '0' + ']' * 30).value()

    def test_static_html_whitespace_empty_cell_and_unicode_offsets_are_exact(self):
        raw = '<table><caption>Original scale</caption><thead><tr><th>Unit</th><th>Size</th></tr></thead><tbody><tr><th>0</th><td> café 中文  </td></tr><tr><th>1</th><td></td></tr></tbody></table>'
        table = static_table(raw, 50)
        row = [r for r in table.rows if r['section'] == 'tbody'][0]
        cell = row['cells'][1]
        self.assertEqual(cell['text_original'], ' café 中文  ')
        self.assertEqual(raw[cell['start'] - 50:cell['end'] - 50], '<td> café 中文  </td>')
        self.assertEqual(table.rows[-1]['cells'][1]['text_original'], '')
        self.assertEqual(row['cells'][0]['text_original'], '0')

    def test_static_html_does_not_render_scripts_entities_or_unbalanced_tags(self):
        for raw in ['<table><script>run()</script></table>', '<table><!DOCTYPE x><caption>A</caption></table>', '<table><caption>A</caption><tbody><tr><td>&amp;</td></tr></tbody></table>', '<table><caption>A</caption><tbody><tr><td>5px</tr></tbody></table>']:
            with self.assertRaises(ValueError): static_table(raw)
