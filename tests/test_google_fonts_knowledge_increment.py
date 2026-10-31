import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_rico_annotation_metadata import digest
from google_fonts_knowledge_increment_refs import resolution_delta, selected_new_lessons
from google_fonts_knowledge_source import article_structure, figure_text, literal_fields
from distill_uswds_type_spacing import span


class NewOriginalGuideIncrementBoundaryTests(unittest.TestCase):
    def test_new_selection_uses_source_order_and_never_repeats_old_article(self):
        self.assertEqual(selected_new_lessons(['first', 'second', 'third'], {'third'}, ['first', 'second'], {'first', 'second'}), {'first', 'second'})
        for selected in [['second', 'first'], ['third'], ['first', 'first']]:
            with self.assertRaises(ValueError):
                selected_new_lessons(['first', 'second', 'third'], {'third'}, selected, set(selected))

    def test_old_null_target_only_gains_one_separate_exact_source_delta(self):
        old = {'source_field_original': {'source_field_original': 'prev_lessons', 'decoded_value_original': 'optical'}, 'selected_target_article_ref': None}
        old_ref = {'record_id': 'old-edge', 'record_sha256': 'frozen'}; target = {'record_id': 'new-article', 'record_sha256': 'new'}
        delta = resolution_delta(old, old_ref, 'navigation', {'optical': target}, {})
        self.assertIsNone(old['selected_target_article_ref']); self.assertEqual(delta['new_selected_article_metadata_ref'], target)
        self.assertIsNone(resolution_delta(old, old_ref, 'navigation', {'optical': target}, {digest(old_ref): delta}))
        with self.assertRaises(ValueError):
            resolution_delta(old, old_ref, 'navigation', {'optical': {'record_id': 'replacement'}}, {digest(old_ref): delta})

    def test_original_resolved_target_and_empty_scope_are_not_overwritten(self):
        old = {'source_field_original': {'source_field_original': 'lessons', 'decoded_value_original': 'x'}, 'selected_article_metadata_ref': {'record_id': 'kept'}}
        self.assertIsNone(resolution_delta(old, {'record_id': 'edge'}, 'module_lesson', {'x': {'record_id': 'kept'}}, {}))
        with self.assertRaises(ValueError):
            resolution_delta(old, {'record_id': 'edge'}, 'module_lesson', {'x': {'record_id': 'changed'}}, {})

    def test_multiline_caption_and_duplicate_left_source_wording_remain_exact(self):
        text = '<figure>\n\n![On the left A; on the left B.](images/2.3.2.svg)\n\n<figcaption>\nOriginal line.\nSecond line.\n</figcaption>\n\n</figure>'
        figure = figure_text(text, re.search(r'<figure>[\s\S]*?</figure>', text))
        self.assertEqual(figure['source_caption_text_original'], '\nOriginal line.\nSecond line.\n')
        self.assertEqual(figure['source_alt_text_original'].lower().count('on the left'), 2)

    def test_absent_reviewer_stays_absent_and_soft_hyphen_quote_stays_held(self):
        self.assertNotIn('reviewers', [r['source_field_original'] for r in literal_fields('name: "Weight"\nauthors: "A"\n')])
        text = 'Original condition.\n\n> Op\u00adtical quote\n\nNext full condition.\n'; a = text.index('>'); b = text.index('\n\n', a) + 1
        prose, _, _, _ = article_structure(text, [span(text, a, b)])
        self.assertEqual([r['decoded_source_text_original'] for r in prose], ['Original condition.', 'Next full condition.'])


if __name__ == '__main__':
    unittest.main()
