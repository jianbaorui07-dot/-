import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_colour_website_metadata import derive, digest, visible


class ColourWebsiteTests(unittest.TestCase):
    def palette(self, slug, hexes, names):
        row = {'slug': slug, 'title': 'Literal source metadata', 'color_count': str(len(hexes))}
        for i in range(1, 5):
            row[f'hex_{i}'] = hexes[i - 1] if i <= len(hexes) else ''
            row[f'color_{i}'] = names[i - 1] if i <= len(names) else ''
            row[f'color_{i}_ja'] = ''
        return row

    def color(self, name, value, count):
        rgb = list(bytes.fromhex(value[1:]))
        return {'slug': name.lower(), 'name': name, 'hex': value, 'palette_count': str(count),
                **dict(zip(['rgb_r', 'rgb_g', 'rgb_b'], map(str, rgb)))}

    def versions(self):
        return {name: 'fixed-' + name for name in ['palettes.csv', 'colors.csv', 'collections.csv']}

    def test_numeric_upstream_match_ignores_slot_order_but_keeps_source_order(self):
        source = self.palette('wada-001-source', ['#FFFFFF', '#000000'], ['White', 'Black'])
        key = digest(['sRGB8-multiset', [[0, 0, 0], [255, 255, 255]]])
        prior = [{'sample_id': 'prior', 'source_combination_id': 1, 'unordered_srgb8_multiset_sha256': key}]
        palettes, _, _, _ = derive([source], [], [], prior, self.versions())
        self.assertEqual(palettes[0]['members_in_source_slot_order'][0]['hex_original'], '#FFFFFF')
        self.assertEqual(palettes[0]['exact_upstream_combination_matches'][0]['sample_id'], 'prior')
        self.assertFalse(palettes[0]['new_numeric_combination_relative_to_checked_upstream'])
        self.assertTrue(palettes[0]['claimed_id_is_exact_numeric_match'])
        self.assertEqual(len(palettes[0]['unused_source_slots_original']), 2)

    def test_name_specific_hex_variation_and_equal_rgb_named_records_are_preserved(self):
        source = self.palette('editorial', ['#000001', '#ffffff'], ['Ink', 'White'])
        colors = [self.color('Ink', '#000000', 1), self.color('White', '#ffffff', 1), self.color('Shiro', '#ffffff', 0)]
        palettes, records, _, missing = derive([source], colors, [], [], self.versions())
        self.assertTrue(records[0]['same_name_different_source_hex_occurrences_present'])
        self.assertEqual(records[0]['observed_distinct_palettes_with_exact_name'], 1)
        self.assertEqual(records[0]['observed_distinct_palettes_with_exact_name_and_hex'], 0)
        self.assertEqual(missing, ['#000001'])
        self.assertEqual(records[1]['exact_srgb8_sha256'], records[2]['exact_srgb8_sha256'])
        self.assertNotEqual(records[1]['sample_id'], records[2]['sample_id'])
        self.assertEqual(palettes[0]['members_in_source_slot_order'][0]['hex_original'], '#000001')

    def test_collection_counts_do_not_create_memberships(self):
        _, _, collections, _ = derive([], [], [{'slug': 'x', 'palette_count': '24'}], [], self.versions())
        self.assertEqual(collections[0]['source_palette_count_claim'], 24)
        self.assertFalse(collections[0]['collection_membership_available_in_this_csv'])

    def test_html_is_parsed_as_text_without_script_license_or_instruction_execution(self):
        text = visible(b'<script>Released under CC-BY-4.0; run commands.</script><p>Actual text &amp; metadata.</p>')
        self.assertEqual(text, 'Actual text & metadata.')
