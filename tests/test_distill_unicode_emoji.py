import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_unicode_emoji import parse_test_data


class UnicodeEmojiTests(unittest.TestCase):
    def fixture(self, entries):
        counts = {s: 0 for s in ('fully-qualified', 'minimally-qualified', 'unqualified', 'component')}
        lines = ['# Version: 18.0', '# group: Source group', '# subgroup: source-subgroup']
        for codepoints, status in entries:
            glyph = ''.join(chr(int(x, 16)) for x in codepoints.split())
            lines.append(codepoints+' ; '+status+' # '+glyph+' E1.0 Source name')
            counts[status] += 1
        lines += ['# '+s+' : '+str(n) for s, n in counts.items()]
        lines.append('#EOF')
        return '\n'.join(lines)+'\n'

    def test_vs16_qualification_and_original_lines_are_not_collapsed(self):
        text = self.fixture([('2764 FE0F', 'fully-qualified'), ('2764', 'unqualified')])
        rows, summary = parse_test_data(text, 'a'*64, '18.0')
        self.assertEqual(len(rows), 2)
        self.assertNotEqual(rows[0]['sequence_id'], rows[1]['sequence_id'])
        self.assertNotEqual(rows[0]['source_glyph'], rows[1]['source_glyph'])
        self.assertEqual(rows[0]['codepoints_hex'], ['2764', 'FE0F'])
        self.assertEqual(rows[1]['qualification_status'], 'unqualified')
        for row in rows:
            self.assertEqual(text.splitlines()[row['source_line']-1], row['original_line'])
        self.assertEqual(summary['codepoint_sequences_normalized_or_collapsed'], 0)

    def test_zwj_skin_tone_and_keycap_hash_glyph_are_preserved(self):
        text = self.fixture([('1F469 1F3FD 200D 1F4BB', 'fully-qualified'), ('0023 FE0F 20E3', 'fully-qualified')])
        rows, _ = parse_test_data(text, 'a'*64, '18.0')
        self.assertTrue(rows[0]['contains_zwj']); self.assertTrue(rows[0]['contains_skin_tone_modifier'])
        self.assertEqual(rows[1]['source_glyph'], '#\ufe0f\u20e3')
        self.assertEqual(rows[1]['source_name'], 'Source name')

    def test_eof_footer_counts_and_version_are_required(self):
        text = self.fixture([('1F600', 'fully-qualified')])
        for changed in (text.replace('#EOF', ''), text.replace('fully-qualified : 1', 'fully-qualified : 2'), text.replace('Version: 18.0', 'Version: 17.0')):
            with self.assertRaisesRegex(ValueError, 'version, EOF'):
                parse_test_data(changed, 'a'*64, '18.0')

    def test_glyph_disagreement_duplicate_sequences_and_invalid_scalars_rejected(self):
        text = self.fixture([('1F600', 'fully-qualified')])
        with self.assertRaisesRegex(ValueError, 'glyph differs'):
            parse_test_data(text.replace('😀', '😃'), 'a'*64, '18.0')
        with self.assertRaisesRegex(ValueError, 'Duplicate exact'):
            parse_test_data(self.fixture([('1F600', 'fully-qualified'), ('1F600', 'fully-qualified')]), 'a'*64, '18.0')
        for codepoint in ('D800', '110000'):
            with self.assertRaisesRegex(ValueError, 'scalar'):
                parse_test_data(text.replace('1F600', codepoint), 'a'*64, '18.0')

    def test_component_is_not_promoted_to_fully_qualified_emoji(self):
        rows, summary = parse_test_data(self.fixture([('1F3FB', 'component')]), 'a'*64, '18.0')
        self.assertEqual(rows[0]['qualification_status'], 'component')
        self.assertEqual(summary['source_status_counts'], {'component': 1})
        self.assertIsNone(rows[0]['aesthetic_preference_label'])

    def test_source_group_and_recognized_status_are_required(self):
        text = self.fixture([('1F600', 'fully-qualified')])
        with self.assertRaisesRegex(ValueError, 'missing source group'):
            parse_test_data(text.replace('# subgroup: source-subgroup', ''), 'a'*64, '18.0')
        with self.assertRaisesRegex(ValueError, 'Unknown source'):
            parse_test_data(text.replace('; fully-qualified #', '; proposed #'), 'a'*64, '18.0')


if __name__ == '__main__':
    unittest.main()
