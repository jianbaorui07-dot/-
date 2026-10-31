import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from collect_rico_iconnet_metadata import FILES, reviewed_plan


class RicoIconnetIntakeTests(unittest.TestCase):
    def test_exact_eval_allowlist_and_16_mib_bound(self):
        p = reviewed_plan()
        self.assertEqual(set(FILES), {'README.md', 'LICENSE', 'data/iconnet/val.json', 'data/iconnet/test.json'})
        self.assertLess(sum(size for blob, size in FILES.values()), p['maximum_new_text_bytes'])

    def test_train_or_license_change_requires_new_reviewed_adapter(self):
        p = reviewed_plan()
        for changed in [{**p, 'data_license': 'Apache-2.0'}, {**p, 'files': {**FILES, 'data/iconnet/train.json': ['unreviewed', 100]}}]:
            with patch('collect_rico_iconnet_metadata.json.loads', return_value=changed):
                with self.assertRaises(ValueError): reviewed_plan()
