import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from literal_colour_yaml import colour_rows
from distill_uswds_colours import value_projection


class LiteralColourYamlTests(unittest.TestCase):
    def test_scoped_conflicting_names_and_special_values_are_not_collapsed(self):
        text='grayscale:\n  - token: gray-90\n    value: "#171717"\nrequired:\n  - token: transparent\n    value: transparent\nsystem:\n  gray:\n    - token: gray-90\n      value: "#1b1b1b"\n'
        rows=colour_rows(text)
        self.assertEqual([r['group_path'] for r in rows],[['grayscale'],['required'],['system','gray']])
        self.assertEqual([r['source_record_original']['value'] for r in rows],['#171717','transparent','#1b1b1b'])
        f=rows[-1]['source_fields'][-1];self.assertEqual(text[f['start']:f['end']],'"#1b1b1b"')

    def test_mixed_default_value_setting_and_false_remain_distinct(self):
        rows=colour_rows('theme:\n  - token: accent\n    value: "#c05600"\n    default: orange-50v\n    setting: "$theme-color-accent"\n  - token: unused\n    default: false\n')
        self.assertEqual(list(rows[0]['source_record_original']),['token','value','default','setting'])
        self.assertEqual(rows[0]['source_record_original']['setting'],'$theme-color-accent')
        self.assertIs(rows[1]['source_record_original']['default'],False)

    def test_aliases_tags_duplicates_and_unknown_groups_are_rejected(self):
        for text in ['theme:\n  - token: x\n    value: *alias\n','theme:\n  - token: x\n    value: !!python/object:foo x\n',
                     'theme:\n  - token: x\n    value: red\n    value: blue\n','system:\n  a:\n    b:\n      - token: x\n        value: red\n']:
            with self.assertRaises(ValueError):colour_rows(text)

    def test_false_value_is_not_zero_transparent_or_a_missing_default(self):
        self.assertEqual(value_projection({'token':'x','value':False}),('source_boolean_false',None))
        self.assertEqual(value_projection({'token':'x','value':'transparent'}),('special_source_literal',None))
        self.assertEqual(value_projection({'token':'x','default':'red-50'}),('default_token_reference_only',None))
        self.assertEqual(value_projection({'token':'x','value':'#000000'}),('opaque_hex_literal',[0,0,0]))
        for v in [0,None,True,'false','#00000000']:
            with self.assertRaises(ValueError):value_projection({'token':'x','value':v})
