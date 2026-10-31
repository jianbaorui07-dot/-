import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from collect_govuk_guidance_metadata import FILES, reviewed_plan


class GovukGuidanceIntakeTests(unittest.TestCase):
    def test_only_reviewed_guidance_text_and_notices_are_allowed(self):
        p = reviewed_plan()
        self.assertEqual(len(FILES), 10)
        self.assertEqual(sum(size for blob, size in FILES.values()), 36227)
        self.assertLess(36227, p['maximum_new_text_bytes'])

    def test_code_license_or_font_asset_injection_does_not_qualify_prose(self):
        p = reviewed_plan()
        for changed in [{**p, 'prose_license': 'MIT'}, {**p, 'files': {**FILES, 'assets/transport.woff2': ['unreviewed', 100]}}]:
            with patch('collect_govuk_guidance_metadata.json.loads', return_value=changed):
                with self.assertRaises(ValueError): reviewed_plan()
