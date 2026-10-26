import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_fluent_variants import literal_assignment, modifier_folders, build_variants


class FluentVariantTests(unittest.TestCase):
    folders = {'Default', 'Light', 'Medium-Light', 'Medium', 'Medium-Dark', 'Dark'}
    styles = {'3D', 'Color'}

    def fixture(self):
        names = ['light', 'medium-light', 'medium', 'medium-dark', 'dark']
        reference = {(0x1f9d1,): {'sequence_id': 'person', 'source_name': 'person', 'qualification_status': 'fully-qualified'}}
        allowed = ['1f9d1']
        for n, name in enumerate(names):
            cp = 0x1f3fb+n
            reference[(cp,)] = {'sequence_id': name, 'source_name': name+' skin tone', 'qualification_status': 'component'}
            reference[(0x1f9d1, cp)] = {'sequence_id': 'person-'+name, 'source_name': 'person '+name, 'qualification_status': 'fully-qualified'}
            allowed.append('1f9d1 '+f'{cp:x}')
        row = {'unicode': '1f9d1', 'glyph': '🧑', 'unicodeSkintones': allowed, 'optional': None}
        profile = {'path': 'assets/Person/metadata.json', 'annotation': row, 'material': {'sha256': 'a'*64}}
        assets = {}
        for folder in self.folders:
            for style, role in [('3D', 'image'), ('Color', 'vector')]:
                path = f'assets/Person/{folder}/{style}/person.file'; assets[path] = {'source_path': path, 'role': role}
        return [profile], assets, reference

    def test_publisher_literals_are_read_without_executing_program_text(self):
        source = "SK_FOLDERS = {'Default', 'Light'}\nraise RuntimeError('must not execute')\n"
        self.assertEqual(literal_assignment(source, 'SK_FOLDERS'), {'Default', 'Light'})
        with self.assertRaises(ValueError):
            literal_assignment("SK_FOLDERS = dangerous_call()", 'SK_FOLDERS')

    def test_tone_attributes_use_exact_unicode_component_names(self):
        _, _, reference = self.fixture(); result = modifier_folders(self.folders, reference)
        self.assertEqual(result['Light']['codepoint'], 0x1f3fb)
        self.assertEqual(result['Dark']['codepoint'], 0x1f3ff)
        reference[(0x1f3fb,)]['source_name'] = 'similar light color'
        with self.assertRaisesRegex(ValueError, 'exact Unicode'):
            modifier_folders(self.folders, reference)

    def test_variant_array_order_is_not_used_for_folder_binding(self):
        sources, assets, reference = self.fixture(); sources[0]['annotation']['unicodeSkintones'].reverse()
        original = copy.deepcopy(sources)
        profiles, variants, quarantine = build_variants(sources, assets, reference, self.folders, self.styles)
        self.assertEqual(sources, original);self.assertEqual(quarantine, [])
        self.assertEqual(variants[0]['source_tone_folder'], 'Dark')
        self.assertEqual(variants[-1]['source_tone_folder'], 'Default')
        self.assertEqual(variants[0]['source_field'], '/unicodeSkintones/0')
        self.assertEqual(profiles[0]['source_annotation'], original[0]['annotation'])

    def test_raw_nulls_codepoints_and_graphic_types_are_preserved(self):
        sources, assets, reference = self.fixture()
        profiles, variants, _ = build_variants(sources, assets, reference, self.folders, self.styles)
        self.assertIsNone(profiles[0]['source_annotation']['optional'])
        light = next(v for v in variants if v['source_tone_folder'] == 'Light')
        self.assertEqual(light['original_unicode_variant'], '1f9d1 1f3fb')
        self.assertEqual(light['variant_codepoints_hex'], ['1F9D1', '1F3FB'])
        self.assertEqual({g['graphic_material']['role'] for g in light['graphics']}, {'image', 'vector'})
        self.assertEqual(light['computed_variant_glyph'], '🧑🏻')

    def test_parent_direction_or_glyph_conflict_quarantines_all_variants(self):
        sources, assets, reference = self.fixture(); sources[0]['annotation']['glyph'] = '🧑\u200d➡️'
        profiles, variants, quarantine = build_variants(sources, assets, reference, self.folders, self.styles)
        self.assertEqual(len(quarantine), 6)
        self.assertTrue(all(not v['eligible_for_exact_style_grouping'] for v in variants))
        self.assertTrue(all('parent_unicode_field_and_glyph_disagree' in v['identity_review_flags'] for v in variants))
        self.assertEqual(sum(len(v['graphics']) for v in variants), 12)
        self.assertEqual(profiles[0]['source_annotation']['glyph'], '🧑\u200d➡️')

    def test_duplicate_allowed_variants_remain_ambiguous(self):
        sources, assets, reference = self.fixture(); sources[0]['annotation']['unicodeSkintones'].append('1f9d1 1f3fb')
        _, variants, quarantine = build_variants(sources, assets, reference, self.folders, self.styles)
        self.assertEqual(len(variants), 7);self.assertEqual(len(quarantine), 2)
        light = [v for v in variants if v['source_tone_folder'] == 'Light']
        self.assertTrue(all(not v['eligible_for_exact_style_grouping'] and not v['graphics'] for v in light))

    def test_mixed_or_unrelated_variants_cannot_claim_a_tone_folder(self):
        sources, assets, reference = self.fixture(); sources[0]['annotation']['unicodeSkintones'][1] = '1f9d1 1f3fb 200d 1f9d1 1f3ff'
        _, variants, _ = build_variants(sources, assets, reference, self.folders, self.styles)
        self.assertIsNone(variants[1]['source_tone_folder']);self.assertFalse(variants[1]['eligible_for_exact_style_grouping'])
        sources[0]['annotation']['unicodeSkintones'][1] = '1f600 1f3fb'
        _, variants, _ = build_variants(sources, assets, reference, self.folders, self.styles)
        self.assertIn('variant_first_codepoint_differs_from_publisher_base_check', variants[1]['identity_review_flags'])

    def test_missing_source_metadata_or_unknown_graphic_folder_fails_closed(self):
        sources, assets, reference = self.fixture()
        with self.assertRaisesRegex(ValueError, 'cover formal nested graphics'):
            build_variants([], assets, reference, self.folders, self.styles)
        path = 'assets/Person/Undocumented/Color/person.svg';assets[path] = {'source_path': path, 'role': 'vector'}
        with self.assertRaisesRegex(ValueError, 'differs from publisher'):
            build_variants(sources, assets, reference, self.folders, self.styles)


if __name__ == '__main__':
    unittest.main()
