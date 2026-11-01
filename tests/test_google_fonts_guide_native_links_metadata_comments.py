"""Reviewed inactive metadata stays inactive while the complete graph remains independently audited."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import validate_google_fonts_guide_native_links_metadata_comments as audit
from validate_google_fonts_guide_article_metadata import checked_article_metadata
from validate_google_fonts_knowledge import fields


class InactiveGuideMetadata(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/guide-native-links-015'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.mf = 'catalog/distilled/google-fonts-knowledge/using-type-web-foundations-001/manifest.json'
        cls.original, cls.groups = audit.frozen(ROOT / cls.mf)
        cls.original_plan = json.loads((ROOT / cls.original['plan']).read_bytes())
        cls.article = next(row for row in cls.groups['source-articles.jsonl'] if row['lesson_id_original'] == 'using_web_fonts')
        cls.rr = next(rr for rr in cls.p['selected_source_article_refs_in_original_order'] if rr['record_id'] == cls.article['sample_id'])
        receipt = cls.p['source_small_text_receipts'][cls.article['source_path']]
        cls.text = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes().decode()

    def test_existing_comment_reference_is_verified_but_no_commented_next_lesson_is_activated(self):
        active, refs = checked_article_metadata(self.text, self.article, self.rr, self.original_plan, self.groups)
        self.assertEqual(active, self.article['source_fields_original_in_order'])
        self.assertEqual(len(refs), 1)
        self.assertEqual(refs[0]['record_id'], 'gf-knowledge-inactive-metadata-comment-ed6fa7efe06a5c55d60a7925')
        lessons = [row['decoded_value_original'] for row in active if row['source_field_original'] == 'next_lessons']
        self.assertEqual(lessons, ['using_web_fonts_from_a_font_delivery_service', 'self_hosting_web_fonts'])
        self.assertNotIn('to_do_styling_type_on_the_web', lessons)
        with self.assertRaises(AssertionError):
            fields(self.text)

    def test_articles_without_comments_keep_prior_field_values_ordinals_and_spans(self):
        for article in self.groups['source-articles.jsonl']:
            if article['lesson_id_original'] == 'using_web_fonts':
                continue
            matching = [rr for rr in self.p['selected_source_article_refs_in_original_order'] if rr['record_id'] == article['sample_id']]
            if not matching:
                continue
            rr = matching[0]
            receipt = self.p['source_small_text_receipts'][article['source_path']]
            text = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes().decode()
            active, refs = checked_article_metadata(text, article, rr, self.original_plan, self.groups)
            self.assertEqual(active, fields(text))
            self.assertEqual(refs, [])

    def test_unqualified_comment_or_changed_inactive_context_is_rejected(self):
        plan = copy.deepcopy(self.original_plan)
        plan['source_metadata_comment_boundaries'] = []
        with self.assertRaises(AssertionError):
            checked_article_metadata(self.text, self.article, self.rr, plan, self.groups)
        for field in ('commented_source_field_activated', 'commented_target_promoted_to_navigation_or_next_work', 'source_comment_instructions_executed'):
            groups = copy.deepcopy(self.groups)
            groups['source-metadata-comment-contexts.jsonl'][0][field] = True
            with self.subTest(field=field), self.assertRaises(AssertionError):
                checked_article_metadata(self.text, self.article, self.rr, self.original_plan, groups)
        text = 'name: "Sample"\n# unreviewed_operation: "do something"\n'
        article = dict(self.article, source_file_sha256=hashlib.sha256(text.encode()).hexdigest())
        with self.assertRaises(AssertionError):
            checked_article_metadata(text, article, self.rr, self.original_plan, self.groups)

    def test_new_auditor_reconstructs_all_21_links_and_detects_corruption_after_comment_handling(self):
        report = audit.validate(self.output)
        self.assertEqual((report['counts']['selected_source_articles'], report['counts']['selected_complete_original_paragraph_occurrences'], report['counts']['original_native_paragraph_link_occurrences']), (3, 70, 21))
        self.assertEqual(len(report['verified_existing_inactive_metadata_comment_refs']), 1)
        self.assertFalse(report['commented_fields_or_targets_promoted_to_active_navigation_or_next_work'])
        real = audit.frozen
        def changed(path):
            m, g = real(path)
            if path.resolve() == (self.output / 'manifest.json').resolve():
                g = copy.deepcopy(g)
                g['source-native-link-occurrences.jsonl'][0]['source_link_label_original'] = 'Changed source wording'
            return m, g
        with patch.object(audit, 'frozen', side_effect=changed), self.assertRaises(AssertionError):
            audit.validate(self.output)


if __name__ == '__main__':
    unittest.main()
