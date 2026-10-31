import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_readability_source import BASE, select_new_module, source_list, source_figure, structured_readability_article


class NewReadabilityModuleAndLiteralSourceBoundaries(unittest.TestCase):
    def test_new_module_is_distinct_and_never_duplicates_a_global_lesson_identity(self):
        fields = [{'source_field_original': 'lessons', 'decoded_value_original': x} for x in ['first', 'second']]
        self.assertEqual(select_new_module(BASE + 'module.textproto', fields, ['other/module.textproto'], {'old'}, ['first', 'second'], {'first', 'second'}), {'first', 'second'})
        for old_paths, old_ids in [([BASE + 'module.textproto'], {'old'}), ([], {'first'})]:
            with self.assertRaises(ValueError): select_new_module(BASE + 'module.textproto', fields, old_paths, old_ids, ['first', 'second'], {'first', 'second'})

    def test_mixed_lead_nested_examples_preserve_each_original_string_and_parent(self):
        raw = 'Follow these guidelines:\n- First\n- Second\n    - Incorrect: “Text.”\n    - Correct: “Text.”'
        boundary = {'kind': 'original_hyperlink_guidance_with_lead_and_nested_examples', 'source_span': span(raw, 0, len(raw)), 'source_lead_original': 'Follow these guidelines:'}
        row = source_list(raw, 0, len(raw), boundary); self.assertEqual(row['source_lead_original'], 'Follow these guidelines:')
        self.assertEqual([x['source_parent_item_ordinal_from_indentation'] for x in row['source_items_original_in_order']], [None, None, 1, 1])
        chars = '- 0O\n- il1I\n- rn, m'; b = {'kind': 'original_character_disambiguation_examples', 'source_span': span(chars, 0, len(chars)), 'source_lead_original': None}
        self.assertEqual([i['source_item_text_original'] for i in source_list(chars, 0, len(chars), b)['source_items_original_in_order']], ['0O', 'il1I', 'rn, m'])

    def test_original_png_caption_typo_and_missing_caption_stay_source_metadata(self):
        text = '<figure>\n\n![Original alt](images/a.png)\n<figcaption>Intern Tights</figcaption>\n\n</figure>'
        row = source_figure(text, re.search(r'<figure>[\s\S]*?</figure>', text)); self.assertEqual(row['source_caption_text_original'], 'Intern Tights')
        raw = '<figure>\n\n![Original alt](images/b.svg)\n\n</figure>'
        self.assertIsNone(source_figure(raw, re.search(r'<figure>[\s\S]*?</figure>', raw))['source_caption_text_original'])

    def test_whole_fenced_html_and_editorial_placeholder_blocks_are_inert_gaps(self):
        text = 'Original.\n\n```html\n<img class=”step-1” />\n```\n\nMeaning [CAPTION: Placeholder.]\n\nNext.'
        code_a = text.index('```'); code_b = text.index('\n\n', code_a); editor_a = text.index('Meaning'); editor_b = text.index('\n\n', editor_a)
        holds = [{'source_span': span(text, code_a, code_b), 'scope': 'inert_original_html_example_not_executed_or_training_prose'},
            {'source_span': span(text, editor_a, editor_b), 'scope': 'editorial_caption_placeholder_complete_paragraph_held_not_silently_repaired'}]
        prose, _, _, _ = structured_readability_article(text, holds, [])
        self.assertEqual([r['decoded_source_text_original'] for r in prose], ['Original.', 'Next.'])
        with self.assertRaises(ValueError): structured_readability_article(text, [], [])


if __name__ == '__main__': unittest.main()
