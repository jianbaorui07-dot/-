import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_theme_scope import proportional_context, system_target


class ThemeScopeEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.row = {'source_group_path': ['theme'], 'source_record_original': {'token': 'ink', 'default': 'gray-90'}}
        self.gray = {'source_group_path': ['grayscale'], 'source_record_original': {'token': 'gray-90', 'value': '#171717'}}
        self.system = {'source_group_path': ['system', 'gray'], 'source_record_original': {'token': 'gray-90', 'value': '#1b1b1b'}}

    def test_explicit_system_scope_retains_distinct_parent_values(self):
        self.assertIs(system_target(self.row, [self.gray, self.system]), self.system)
        self.assertEqual(self.gray['source_record_original']['value'], '#171717')

    def test_missing_or_multiple_scoped_targets_are_not_selected(self):
        for candidates in ([self.gray], [self.system, self.system]):
            with self.assertRaises(ValueError):
                system_target(self.row, candidates)

    def test_scope_does_not_apply_to_basic_or_coerce_false_defaults(self):
        for row in ({**self.row, 'source_group_path': ['basic']},
                    {'source_group_path': ['theme'], 'source_record_original': {'default': False}}):
            with self.assertRaises(ValueError):
                system_target(row, [self.system])

    def test_proportional_claim_requires_applicability_and_neutral_exception(self):
        full = ('**Primary**, **secondary**, and **accent** 60/30/10. '
                'Note that these proportions are for non-base colors. '
                'In many cases, the neutral base text color will be the predominant tone on your site.')
        proportional_context(full)
        for missing in ('Note that these proportions are for non-base colors.',
                        'the neutral base text color will be the predominant tone on your site.'):
            with self.assertRaises(ValueError):
                proportional_context(full.replace(missing, ''))
