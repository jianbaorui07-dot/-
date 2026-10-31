import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from literal_grid_table import grid_table


class LiteralGridTableTests(unittest.TestCase):
    def test_nested_cell_markup_and_original_whitespace_have_exact_offsets(self):
        raw = '<table><thead><tr><th scope="col">Utility</th></tr></thead><tbody><tr><td data-title="Example"><span> 05 <br/><code>中文</code></span></td></tr></tbody></table>'
        parsed = grid_table(raw, 17); cell = parsed.rows[1]['cells'][0]
        self.assertEqual(cell['inner_markup_original'], '<span> 05 <br/><code>中文</code></span>')
        self.assertEqual(raw[cell['opening_end'] - 17:cell['text_end'] - 17], cell['inner_markup_original'])
        self.assertEqual(cell['attributes_original'], [('data-title', 'Example')])

    def test_dynamic_templates_and_executable_or_unknown_markup_are_rejected(self):
        for inner in ('{{ value }}', '{% include x %}', '<script>x</script>', '<span onclick="x">x</span>', '&amp;'):
            with self.assertRaises(ValueError):
                grid_table('<table><tbody><tr><td>' + inner + '</td></tr></tbody></table>')

    def test_structural_nesting_and_multiple_tables_are_rejected(self):
        for raw in ('<table><tr><td>x</td></tr></table>', '<table><tbody><tr><td><span>x</td></span></tr></tbody></table>', '<table></table><table></table>'):
            with self.assertRaises(ValueError):
                grid_table(raw)

    def test_source_text_bound_is_enforced(self):
        with self.assertRaises(ValueError):
            grid_table('<table>' + 'x' * 65536 + '</table>')
