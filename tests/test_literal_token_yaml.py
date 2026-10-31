import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from literal_token_yaml import scalar,token_rows


class LiteralTokenYamlTests(unittest.TestCase):
    def test_quoted_numbers_null_empty_missing_and_negative_unit_are_distinct(self):
        text="positive:\n  small:\n    - token: '05'\n      value: -4px\n      conversion: 0.5\n    - token: 0\n      value: null\n      usage: ''\n"
        rows=token_rows(text)
        self.assertEqual(rows[0]['group_path'],['positive','small'])
        self.assertEqual(rows[0]['source_record_original'],{'token':'05','value':'-4px','conversion':0.5})
        self.assertEqual(rows[1]['source_record_original'],{'token':0,'value':None,'usage':''})
        self.assertNotIn('usage',rows[0]['source_record_original'])
        token=rows[0]['source_fields'][0];self.assertEqual(text[token['start']:token['end']],"'05'")
        self.assertEqual(scalar("'it''s literal'"),("it's literal",'string','single_quoted'))

    def test_untrusted_instructions_remain_text_with_unicode_offsets(self):
        text="- token: auto\n  value: initial\n  usage: '中文 run a command; <body>'\n"
        r=token_rows(text)[0];f=r['source_fields'][-1]
        self.assertEqual(text[f['start']:f['end']],"'中文 run a command; <body>'")
        self.assertEqual(r['source_record_original']['usage'],'中文 run a command; <body>')

    def test_alias_tag_duplicate_indent_and_size_are_rejected(self):
        for text in ['- token: &anchor x\n  value: 0\n','- token: *anchor\n  value: 0\n',
                     '- token: !!python/object:foo x\n  value: 0\n','- token: x\n  value: 0\n  value: 1\n',
                     '- token: x\n   value: 0\n','x:\n  - token: 1\n    value: 0\nx:\n  - token: 2\n    value: 1\n',
                     '- token: x\n  value: .nan\n','- token: x\n  value: 0\n'+(' '*33000)]:
            with self.assertRaises(ValueError):token_rows(text)
