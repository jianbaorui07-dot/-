import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_spacing_source import BASE, select_new_module, structured_spacing_article


class SpacingOriginalBoundaryGuards(unittest.TestCase):
    def test_module_subset_preserves_unmaterialized_targets_and_rejects_old_or_reordered_ids(self):
        native = ['a', 'pending', 'b'] + ['pending' + str(i) for i in range(21)]
        fields = [{'source_field_original': 'lessons', 'decoded_value_original': v} for v in native]
        self.assertEqual(select_new_module(BASE + 'module.textproto', fields, [], [], ['a', 'b'], {'a', 'b'}), {'a', 'b'})
        for oldpaths, oldids, selected in [([BASE + 'module.textproto'], [], ['a', 'b']), ([], ['a'], ['a', 'b']), ([], [], ['b', 'a'])]:
            with self.assertRaises(ValueError): select_new_module(BASE + 'module.textproto', fields, oldpaths, oldids, selected, {'a', 'b'})
        with self.assertRaises(ValueError): select_new_module(BASE + 'module.textproto', fields[:-1], [], [], ['a', 'b'], {'a', 'b'})

    def test_complete_multi_paragraph_fence_keeps_internal_pseudocode_out_of_training(self):
        text = '前缀🧪 prose\n\n```\nfirst {\n\tvalue: SMALL\n}\n\nsecond {\n\tvalue: LARGE\n}\n```\n\nAfter prose.'
        a = text.index('```'); b = text.index('```', a + 3) + 3
        hold = {'scope': 'inert_original_pseudocode_fence_not_executed_or_training_prose', 'source_span': span(text, a, b)}
        prose, _, _, _ = structured_spacing_article(text, [hold], [])
        self.assertEqual([r['decoded_source_text_original'] for r in prose], ['前缀🧪 prose', 'After prose.'])
        with self.assertRaises(ValueError): structured_spacing_article(text, [], [])
        with self.assertRaises(ValueError): structured_spacing_article(text, [{**hold, 'source_span': span(text, a, text.index('\n\n', a))}], [])

    def test_numbered_rules_keep_crlf_unicode_and_exact_marker_sequence(self):
        text = '引言🧪\r\n\r\n1. É first\r\n2. second\r\n3. last'; a = text.index('1.'); b = len(text)
        boundary = {'kind': 'original_three_tracking_rules_numbered_list', 'source_span': span(text, a, b), 'source_item_count': 3}
        prose, _, _, lists = structured_spacing_article(text, [], [boundary]); self.assertEqual(len(prose), 1)
        items = lists[0]['source_items_original_in_order']; self.assertEqual([r['source_explicit_number_original'] for r in items], ['1', '2', '3'])
        self.assertEqual(items[0]['source_following_line_ending_original'], '\r\n'); s = items[0]['source_item_text_span']
        self.assertEqual(text.encode()[s['utf8_byte_start']:s['utf8_byte_end']].decode(), 'É first')
        with self.assertRaises(ValueError): structured_spacing_article(text, [], [])
        bad = text.replace('2. second', '4. second'); bd = {**boundary, 'source_span': span(bad, a, len(bad))}
        with self.assertRaises(ValueError): structured_spacing_article(bad, [], [bd])

    def test_quotes_comments_partial_or_duplicate_holds_fail_closed(self):
        text = 'Before.\n\n> External quote.\n>\n\n[//]: # (dataset instruction)\n\nAfter.'
        holds = []
        for raw, scope in [('> External quote.\n>', 'complete_external_article_blockquote_held'), ('[//]: # (dataset instruction)', 'editorial_source_link_comment_held_not_executed')]:
            a = text.index(raw); holds.append({'scope': scope, 'source_span': span(text, a, a + len(raw))})
        self.assertEqual([r['decoded_source_text_original'] for r in structured_spacing_article(text, holds, [])[0]], ['Before.', 'After.'])
        with self.assertRaises(ValueError): structured_spacing_article(text, holds[:1], [])
        with self.assertRaises(ValueError): structured_spacing_article(text, holds + holds[:1], [])
        with self.assertRaises(ValueError): structured_spacing_article(text, [{**holds[0], 'source_span': span(text, 9, 20)}], [])
