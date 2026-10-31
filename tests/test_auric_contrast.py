import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_auric_contrast import contrast, luminance, verdicts, rgb


class ColorMeasurementTests(unittest.TestCase):
    def test_wcag_reference_cases(self):
        self.assertEqual(contrast([0, 0, 0], [255, 255, 255]), 21)
        self.assertEqual(contrast([255, 255, 255], [0, 0, 0]), 21)
        self.assertEqual(contrast([128, 128, 128], [128, 128, 128]), 1)
        self.assertAlmostEqual(luminance([128, 128, 128]), .21586050011389926)

    def test_rounding_cannot_change_threshold_decisions(self):
        self.assertEqual(round(4.49996, 4), 4.5)
        self.assertFalse(verdicts(4.49996)['wcag_aa'])
        self.assertTrue(verdicts(4.5)['wcag_aa'])
        self.assertTrue(verdicts(3)['wcag_aa_large'])
        self.assertFalse(verdicts(6.99999)['wcag_aaa'])

    def test_alpha_or_short_hex_cannot_be_assumed_opaque_srgb(self):
        self.assertEqual(rgb('#aBcD01'), [171, 205, 1])
        for value in ['#fff', '#ffffffff', 'rgb(0 0 0)', '#gg0000']:
            with self.assertRaises(ValueError):
                rgb(value)
