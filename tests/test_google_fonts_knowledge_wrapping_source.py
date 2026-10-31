import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_existing_module import exact_existing_module
from google_fonts_knowledge_wrapping_source import structured_wrapping_article
from distill_rico_annotation_metadata import digest


class OriginalWrappingSourceGuards(unittest.TestCase):
    def test_html_css_languages_and_whole_fences_stay_inert(self):
        text = '说明🧪\n\n```html\n<p>sample</p>\n```\n\n```css\np {\n  margin-left: -1rem;\n}\n```\n\nAfter.'
        holds = []; cursor = 0
        for language in ['html', 'css']:
            a = text.index('```' + language, cursor); b = text.index('```', a + 3) + 3; cursor = b
            holds.append({'scope': 'inert_original_html_or_css_fence_not_executed_or_training_prose', 'source_code_language_original': language, 'source_span': span(text, a, b)})
        self.assertEqual([r['decoded_source_text_original'] for r in structured_wrapping_article(text, holds, [])[0]], ['说明🧪', 'After.'])
        with self.assertRaises(ValueError): structured_wrapping_article(text, holds[:1], [])
        with self.assertRaises(ValueError): structured_wrapping_article(text, [{**holds[0], 'source_code_language_original': 'css'}, holds[1]], [])

    def test_conditional_list_keeps_screen_print_background_and_action_order(self):
        lines = ['- on screen, **increase** the weight (or grade) for dark type on a light background,',
            '- in print, **decrease** the weight (or grade) for dark type on a light background,',
            '- on screen, **decrease** the weight (or grade) for light type on a dark background, and',
            '- in print, **increase** the weight (or grade) for light type on a dark background.']
        text = '前言\r\n\r\n' + '\r\n'.join(lines); a = text.index('- ')
        boundary = {'kind': 'original_four_screen_print_weight_grade_conditions', 'source_span': span(text, a, len(text)), 'source_item_count': 4}
        items = structured_wrapping_article(text, [], [boundary])[3][0]['source_items_original_in_order']
        self.assertEqual([r['source_item_markup_original'] for r in items], lines); self.assertEqual(items[0]['source_following_line_ending_original'], '\r\n')
        bad = text.replace('on screen, **increase**', 'on screen, **decrease**', 1)
        with self.assertRaises(ValueError): structured_wrapping_article(bad, [], [{**boundary, 'source_span': span(bad, a, len(bad))}])
        with self.assertRaises(ValueError): structured_wrapping_article(text, [], [])

    def test_same_title_or_wrong_module_fields_do_not_replace_exact_existing_module(self):
        module = {'sample_id': 'id', 'source_path': 'cc-by-sa/knowledge/modules/using_type/module.textproto', 'source_revision': 'fixed', 'source_fields_original_in_order': ['a', 'pending', 'b']}
        ref = {'record_id': 'id', 'record_sha256': digest(module)}
        self.assertEqual(exact_existing_module(module, [(module, ref)]), ref)
        for candidates in [[], [(module, ref), (module, ref)], [({**module, 'source_fields_original_in_order': ['a', 'b']}, ref)], [(module, {**ref, 'record_sha256': '0' * 64})]]:
            with self.assertRaises(ValueError): exact_existing_module(module, candidates)
