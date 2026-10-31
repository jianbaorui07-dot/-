import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from cooperhewitt_reference_rules import accession_matches, role_key


class MuseumLiteralReferenceTests(unittest.TestCase):
    def test_full_accession_not_numeric_prefix_or_subpart(self):
        text = '(1981-29-206) 1981-29-2067 1981-29-206-a 1981-29-206.2 x1981-29-206 1981-29-206.'
        rows = accession_matches(text, ['1981-29-206'])
        self.assertEqual(len(rows), 2)
        self.assertEqual([text[r['decoded_text_match_span']['unicode_start']:r['decoded_text_match_span']['unicode_end']] for r in rows], ['1981-29-206'] * 2)

    def test_repeated_literal_mentions_keep_each_decoded_unicode_and_byte_interval(self):
        text = '中文 (1-02) and (1-02)'
        rows = accession_matches(text, ['1-02', '1-02'])
        self.assertEqual(len(rows), 2)
        self.assertGreater(rows[0]['decoded_text_match_span']['utf8_byte_start'], rows[0]['decoded_text_match_span']['unicode_start'])
        self.assertNotEqual(rows[0]['decoded_text_match_span'], rows[1]['decoded_text_match_span'])

    def test_original_role_id_label_and_display_are_not_collapsed_by_names(self):
        r = {'role_id': '01', 'role_name': 'Designer', 'role_display_name': ''}
        self.assertNotEqual(role_key(r), role_key(dict(r, role_id='1')))
        self.assertNotEqual(role_key(r), role_key(dict(r, role_name='Graphic Designer')))
        self.assertNotEqual(role_key(r), role_key(dict(r, role_display_name='Designed by')))
        with self.assertRaises(ValueError):
            role_key(dict(r, role_id=1))
