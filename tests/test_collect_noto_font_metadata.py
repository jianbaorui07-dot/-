import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from collect_noto_font_metadata import EXPECTED, validate_plan

class NotoPlanTests(unittest.TestCase):
    def plan(self):
        return [{'path': p, 'sha': s, 'size': n, 'type': 'file'} for p, (s, n) in EXPECTED.items()]

    def test_only_reviewed_text_is_selected_from_binary_directory(self):
        rows = self.plan() + [{'path': 'ofl/notosans/font.ttf', 'size': 99999999, 'type': 'file'}]
        selected = validate_plan(rows)
        self.assertEqual(len(selected), 4)
        self.assertEqual(sum(r['size'] for r in selected), 59115)

    def test_missing_duplicate_changed_blob_or_symlink_rejected(self):
        rows = self.plan()
        for bad in [rows[:-1], rows + [rows[0]], [{**rows[0], 'sha': '0'*40}] + rows[1:],
                    [{**rows[0], 'size': 32769}] + rows[1:], [{**rows[0], 'type': 'symlink'}] + rows[1:]]:
            with self.assertRaises(ValueError): validate_plan(bad)
