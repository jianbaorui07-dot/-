import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from collect_ubuntu_font_metadata import EXPECTED,validate_plan
from distill_ubuntu_font_metadata import validate_ubuntu_notice

class UbuntuFontTests(unittest.TestCase):
    def test_only_two_reviewed_text_blobs_are_selected(self):
        rows=[{'path':p,'sha':s,'size':n,'type':'file'} for p,(s,n) in EXPECTED.items()]
        self.assertEqual(len(validate_plan(rows+[{'path':'ufl/ubuntu/font.ttf'}])),2)
        with self.assertRaises(ValueError):validate_plan(rows+[rows[0]])

    def test_generic_or_wrong_family_license_is_rejected(self):
        text='ubuntu font licence version 1.0 each copy of the font software must be distributed entirely under this licence copyright holder'
        validate_ubuntu_notice('ufl/ubuntu/METADATA.pb',text)
        for path,notice in [('ufl/other/METADATA.pb',text),('ufl/ubuntu/METADATA.pb','sil open font license version 1.1'),('ufl/ubuntu/METADATA.pb','ubuntu font licence version 1.0')]:
            with self.assertRaises(ValueError):validate_ubuntu_notice(path,notice)
