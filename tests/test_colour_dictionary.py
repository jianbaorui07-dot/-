import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_colour_dictionary import derive


class ColourDictionaryTests(unittest.TestCase):
    def color(self, rgb, memberships):
        return {'name': 'Source name', 'combinations': memberships, 'swatch': 0,
                'cmyk': [0, 1, 2, 3], 'lab': [10.5, -20.1, 30.2], 'rgb': rgb,
                'hex': '#' + ''.join(f'{v:02x}' for v in rgb)}

    def test_membership_occurrences_and_numeric_values_are_not_dropped(self):
        original = self.color([1, 2, 3], [2, 2])
        colors, combinations = derive([original], {})
        self.assertEqual(colors[0]['source_color_original'], original)
        self.assertEqual(combinations[0]['member_occurrences'], 2)
        self.assertEqual([r['source_membership_index'] for r in combinations[0]['source_color_memberships_in_source_row_order']], [0, 1])
        self.assertFalse(combinations[0]['source_row_order_is_original_palette_visual_order'])

    def test_equal_color_sets_keep_each_source_combination_relation(self):
        rows = [self.color([0, 0, 0], [1, 3]), self.color([255, 255, 255], [1, 3])]
        _, combinations = derive(rows, {})
        self.assertEqual(len(combinations), 2)
        self.assertEqual(combinations[0]['unordered_srgb8_multiset_sha256'], combinations[1]['unordered_srgb8_multiset_sha256'])
        self.assertEqual(combinations[1]['duplicate_of_first_exact_rgb_multiset'], combinations[0]['sample_id'])
        self.assertNotEqual(combinations[0]['sample_id'], combinations[1]['sample_id'])

    def test_rgb_hex_disagreement_is_preserved_and_flagged(self):
        original = {**self.color([1, 2, 3], [1]), 'hex': '#ffffff', 'cmyk': [95, 106, 38, 50]}
        colors, _ = derive([original], {'#010203': [{'scale_id': 'prior', 'source_token': 'x'}]})
        self.assertEqual(colors[0]['source_color_original']['hex'], '#ffffff')
        self.assertIn('source_hex_rgb_disagreement', colors[0]['numeric_consistency_flags'])
        self.assertEqual(colors[0]['source_color_original']['cmyk'], [95, 106, 38, 50])
        self.assertIn('source_cmyk_outside_percent_range', colors[0]['numeric_consistency_flags'])
        self.assertEqual(len(colors[0]['exact_prior_radix_hex_matches']), 1)

    def test_invalid_source_channels_are_not_quantized_or_clipped(self):
        original = {**self.color([1, 2, 3], [1]), 'rgb': [1.5, 2, 3]}
        with self.assertRaises(ValueError):
            derive([original], {})
