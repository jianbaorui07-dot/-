"""Source-boundary checks for the new exact metadata-field association scope."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import prepare_google_fonts_guide_metadata_terms_plan as plan


class MetadataTermQualificationTests(unittest.TestCase):
    def test_full_original_scope_and_endpoint_overlap_are_separate(self):
        result = plan.qualify()
        count = result['preflight_not_yet_materialized']
        self.assertEqual((count['existing_source_articles'], count['original_active_related_terms_field_occurrences']), (85, 288))
        self.assertEqual((count['endpoint_pairs_also_present_in_completed_paragraph_links'],
                          count['endpoint_pairs_also_present_in_reverse_glossary_related_lesson_fields']), (180, 72))
        self.assertEqual(len(result['source_metadata_receipts']), 85)
        self.assertTrue(all(path.endswith('/lesson.textproto') for path in result['source_metadata_receipts']))
        self.assertEqual(result['new_relations_already_materialized'], 0)
        self.assertFalse(result['continuous_task_completed'])

    def test_unknown_case_variant_is_not_normalized_to_canonical_target(self):
        original = plan.checked_article_metadata

        def case_variant(*args):
            fields, comments = original(*args)
            fields = copy.deepcopy(fields)
            next(field for field in fields if field['source_field_original'] == 'related_terms')['decoded_value_original'] = 'Weight'
            return fields, comments

        with patch.object(plan, 'checked_article_metadata', side_effect=case_variant):
            with self.assertRaises(AssertionError):
                plan.qualify()

    def test_unreviewed_repeat_cannot_be_silently_collapsed(self):
        original = plan.checked_article_metadata

        def repeat(*args):
            fields, comments = original(*args)
            return fields + [copy.deepcopy(next(field for field in fields if field['source_field_original'] == 'related_terms'))], comments

        with patch.object(plan, 'checked_article_metadata', side_effect=repeat):
            with self.assertRaises(AssertionError):
                plan.qualify()

    def test_stale_small_source_hash_is_rejected_before_metadata_use(self):
        original = plan.qualified_receipt

        def stale(*args):
            receipt, binding = original(*args)
            return {**receipt, 'sha256': '0' * 64}, binding

        with patch.object(plan, 'qualified_receipt', side_effect=stale):
            with self.assertRaises((AssertionError, ValueError)):
                plan.qualify()


if __name__ == '__main__':
    unittest.main()
