import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from collect_rico_grouping_metadata import FILES, reviewed_plan


class RicoGroupingIntakeTests(unittest.TestCase):
    def test_fixed_eval_file_allowlist_excludes_train_and_media(self):
        p = reviewed_plan()
        self.assertEqual(set(FILES), {'README.md', 'LICENSE', 'data/grouping/val.json', 'data/grouping/test.json'})
        self.assertLess(sum(size for blob, size in FILES.values()), p['maximum_new_text_bytes'])

    def test_changed_license_or_train_injection_is_rejected(self):
        original = reviewed_plan()
        for changed in [{**original, 'data_license': 'MIT'}, {**original, 'files': {**FILES, 'data/grouping/train.json': ['unreviewed', 10]}}]:
            with patch('collect_rico_grouping_metadata.json.loads', return_value=changed):
                with self.assertRaises(ValueError):
                    reviewed_plan()
