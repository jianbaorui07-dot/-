import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from sac_annotation_records import coverage_selection, source_row, survey_status


class SACOriginalAnnotationTests(unittest.TestCase):
    def test_identical_vote_values_keep_distinct_original_row_observations(self):
        a = source_row('ratings', 1, [2**60, 15, 3, 0]); b = source_row('ratings', 2, [2**60, 15, 3, 0])
        self.assertEqual(a['source_row_content_sha256'], b['source_row_content_sha256'])
        self.assertNotEqual(a['source_row_id'], b['source_row_id'])
        self.assertEqual(json.loads(json.dumps(a))['source_record_original']['sid'], 2**60)

    def test_generation_zero_and_empty_prompt_and_null_are_not_collapsed(self):
        a = source_row('generations', 0, [0, 0, 2, '', 0])
        b = source_row('generations', 0, [0, 0, 2, None, 0])
        self.assertEqual(a['source_locator']['sqlite_rowid'], 0)
        self.assertNotEqual(a['source_row_content_sha256'], b['source_row_content_sha256'])
        with self.assertRaises(ValueError):
            source_row('ratings', 1, [1, 1, True, 0])

    def test_extra_missing_or_duplicate_survey_questions_stay_ineligible_without_trimming(self):
        rows = [(i, 5) for i in range(20)]
        self.assertEqual(survey_status(rows), 'complete_twenty_question_source_profile')
        for malformed in (rows + [(20, 5)], rows[:-1], rows[:-1] + [(0, 5)], rows[:-1] + [(19, '5')]):
            self.assertEqual(survey_status(malformed), 'incomplete_or_malformed_source_profile')
        self.assertEqual(len(rows + [(20, 5)]), 21)
        self.assertEqual(survey_status([]), 'missing_source_survey_group')

    def test_coverage_keeps_contradictions_and_raw_flags_without_selecting_a_latest_vote(self):
        rows = [(1, 0, 9, 3, 0, 2), (2, 0, 9, 8, 1, 2), (3, 1, 4, 7, 0, 3)]
        selected, strata = coverage_selection(rows, {}, maximum=3, per_stratum=1)
        self.assertEqual(selected, [1, 2, 3]); self.assertEqual(sum(s['natural_source_rating_rows'] for s in strata), 3)
        with self.assertRaises(ValueError):
            coverage_selection(rows, {}, maximum=1, per_stratum=1)
