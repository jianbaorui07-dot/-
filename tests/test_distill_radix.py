import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_radix import parse_color, parse_scales, contrast, contrast_facts


class RadixKnowledgeTests(unittest.TestCase):
    def scale(self, name='gray', token='gray', value='#111111', path='src/light.ts'):
        text = 'export const '+name+' = {\n'+''.join('  '+token+str(i)+': "'+value+'",\n' for i in range(1, 13))+'};\n'
        return text, {'source_path': path, 'sha256': 'a'*64}

    def test_raw_literal_and_source_position_are_preserved(self):
        text, material = self.scale(); scales = parse_scales(text, material)
        self.assertEqual(scales[0]['source_export'], 'gray')
        self.assertIsNone(scales[0]['publisher_step_roles'])
        for i, step in enumerate(scales[0]['steps'], 1):
            self.assertEqual(step['step'], i)
            start, end = step['source_character_range']
            self.assertEqual(text[start:end], step['original_value'])
            self.assertEqual(step['source_line'], i+1)

    def test_dark_namespace_does_not_overwrite_reused_source_tokens(self):
        light = parse_scales(*self.scale())[0]
        dark = parse_scales(*self.scale(name='grayDark', path='src/dark.ts'))[0]
        self.assertEqual(light['steps'][0]['source_token'], dark['steps'][0]['source_token'])
        self.assertNotEqual(light['scale_id'], dark['scale_id'])
        self.assertEqual(dark['theme'], 'dark')
        with self.assertRaisesRegex(ValueError, 'theme'):
            parse_scales(*self.scale(name='grayDark'))

    def test_transparent_and_p3_values_keep_channels_and_alpha(self):
        self.assertAlmostEqual(parse_color('#abcdef01')['alpha'], 1/255)
        self.assertEqual(parse_color('#abcdef01')['channels'], [171/255, 205/255, 239/255])
        self.assertEqual(parse_color('rgba(255, 255, 255, 0.05)')['alpha'], .05)
        p3 = parse_color('color(display-p3 0.1 0.2 0.3 / 0.4)')
        self.assertEqual(p3['channels'], [.1, .2, .3]); self.assertEqual(p3['alpha'], .4)
        self.assertEqual(p3['color_space'], 'display-p3')

    def test_unparsed_typescript_missing_duplicate_or_reordered_steps_fail_closed(self):
        text, material = self.scale()
        for changed in (text+'doSomething();', text.replace('gray12', 'gray13'), text.replace('  gray12: "#111111",\n', ''), text+text):
            with self.assertRaises(ValueError):
                parse_scales(changed, material)

    def test_gamut_or_alpha_variant_mismatch_is_rejected(self):
        for args in (self.scale(name='grayP3'), self.scale(value='#ffffff80'),
                     self.scale(name='grayP3', value='color(display-p3 0 0 0 / 0.5)')):
            with self.assertRaises(ValueError):
                parse_scales(*args)
        for value in ('rgba(256, 0, 0, 0.5)', 'color(display-p3 1.1 0 0)', '#000', 'unknown()'):
            with self.assertRaises(ValueError):
                parse_color(value)

    def test_alpha_variant_may_contain_implicit_fully_opaque_steps(self):
        for args in (self.scale(name='grayA', token='grayA'), self.scale(name='grayP3A', token='grayA', value='color(display-p3 0 0 0)')):
            scales = parse_scales(*args)
            self.assertTrue(scales[0]['alpha_variant'])
            self.assertTrue(all(s['alpha'] == 1 for s in scales[0]['steps']))
            self.assertEqual(contrast_facts(scales), [])

    def test_known_srgb_contrast_results_and_symmetry(self):
        black, white, middle = map(parse_color, ('#000000', '#ffffff', '#777777'))
        self.assertAlmostEqual(contrast(black, white), 21)
        self.assertAlmostEqual(contrast(middle, middle), 1)
        self.assertAlmostEqual(contrast(middle, white), 4.478089453577214)
        self.assertEqual(contrast(black, middle), contrast(middle, black))

    def test_no_p3_or_alpha_contrast_without_color_management_or_background(self):
        opaque = parse_scales(*self.scale())
        alpha = parse_scales(*self.scale(name='grayA', token='grayA', value='#ffffff80'))
        p3 = parse_scales(*self.scale(name='grayP3', value='color(display-p3 0.1 0.1 0.1)'))
        original = copy.deepcopy(opaque+alpha+p3)
        facts = contrast_facts(opaque+alpha+p3)
        self.assertEqual(opaque+alpha+p3, original)
        self.assertEqual(len(facts), 66)
        self.assertTrue(all(not r['human_preference_vote'] and r['contrast_ratio'] == 1 for r in facts))
        for value in ('#00000000', 'color(display-p3 0 0 0)'):
            with self.assertRaisesRegex(ValueError, 'opaque sRGB'):
                contrast(parse_color(value), parse_color('#ffffff'))

    def test_threshold_comparisons_use_unrounded_ratio(self):
        scales = parse_scales(*self.scale())
        scales[0]['steps'][0].update(parse_color('#777777'))
        scales[0]['steps'][1].update(parse_color('#ffffff'))
        facts = contrast_facts(scales)
        first = facts[0]
        self.assertTrue(first['ratio_at_least_3'])
        self.assertFalse(first['ratio_at_least_4_5'])
        self.assertFalse(first['ratio_at_least_7'])


if __name__ == '__main__':
    unittest.main()
