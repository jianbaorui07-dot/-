import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from literal_font_yaml import font_rows


class LiteralFontYamlTests(unittest.TestCase):
    def test_false_defaults_optional_stack_names_and_zero_are_preserved(self):
        text="type:\n  - token: icon\n    default: false\n  - token: mono\n    default: 0\nfont:\n  - token: example\n    name: '示例'\n    stack: 'system'\n    normal: 362\n"
        rows=font_rows(text)
        self.assertIs(rows[0]['source_record_original']['default'],False)
        self.assertIs(type(rows[1]['source_record_original']['default']),int)
        self.assertNotIn('stack-name',rows[2]['source_record_original'])
        f=rows[2]['source_fields'][1];self.assertEqual(text[f['start']:f['end']],"'示例'")

    def test_base_scalar_lexeme_is_distinct_from_rendered_font_measurement(self):
        row=font_rows('normal: 362.0\n',base_normal=True)[0]
        self.assertEqual(row['source_record_original'],{'normal':362.0})
        self.assertEqual(row['source_fields'][0]['source_lexeme'],'362.0')
        self.assertEqual(row['source_fields'][0]['scalar_kind'],'number')

    def test_tags_duplicate_fields_unknown_nesting_and_extra_base_values_are_rejected(self):
        for text in ['- token: x\n  name: !!python/object:foo x\n','- token: x\n  name: x\n  name: y\n',
                     'font:\n  nested:\n    - token: x\n      name: x\n','font:\n  - token: x\n    name: *alias\n']:
            with self.assertRaises(ValueError):font_rows(text)
        with self.assertRaises(ValueError):font_rows('normal: 362.0\nnormal: 300.0\n',base_normal=True)
