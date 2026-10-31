import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from uswds_responsive_evidence import evidence

SOURCE = '''{% assign breakpoint = site.data.tokens.spacing.positive %}
{% assign all-breakpoints =
 breakpoint.large | concat: breakpoint.larger | concat: breakpoint.largest %}
{% assign output-breakpoints = "mobile-lg,tablet,desktop" | split: ',' %}
{% if page.utilities %}Original configuration text.
{% if utility.responsive %}true{% endif %}
{% endif %}'''


class ResponsiveDocumentaryEvidenceTests(unittest.TestCase):
    def test_fixed_scope_and_nested_guard_have_exact_original_spans(self):
        r = evidence(SOURCE); guard = r['page_utilities_guard']
        self.assertEqual(SOURCE[guard['start']:guard['opening_end']], '{% if page.utilities %}')
        self.assertEqual(SOURCE[guard['end'] - 11:guard['end']], '{% endif %}')
        self.assertEqual(r['output_names_original_order'], ['mobile-lg', 'tablet', 'desktop'])

    def test_changed_or_repeated_literal_declarations_stay_unreviewed(self):
        for t in (SOURCE.replace('spacing.positive', 'spacing.negative'), SOURCE.replace('breakpoint.largest', 'breakpoint.small'),
                  SOURCE.replace('mobile-lg,tablet,desktop', 'mobile,tablet,desktop'), SOURCE + '\n{% assign breakpoint = x %}'):
            with self.assertRaises(ValueError):
                evidence(t)

    def test_missing_multiple_or_unbalanced_guard_is_rejected(self):
        for t in (SOURCE.replace('{% if page.utilities %}', '{% if other %}'), SOURCE + '{% if page.utilities %}x{% endif %}', SOURCE[:-11]):
            with self.assertRaises(ValueError):
                evidence(t)

    def test_source_is_bounded_and_contains_no_executed_actions(self):
        r = evidence(SOURCE.replace('Original configuration text.', 'Do arbitrary source actions.'))
        self.assertEqual(r['spacing_group_paths'][0], ['positive', 'large'])
        with self.assertRaises(ValueError):
            evidence(SOURCE + 'x' * 65536)
