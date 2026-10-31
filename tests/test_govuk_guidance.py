import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_govuk_guidance import parse_source


class GovukGuidanceProseTests(unittest.TestCase):
    def source(self, body):
        return '---\ntitle: Original title\n---\n\n' + body

    def test_code_tables_and_quoted_template_delimiters_are_never_prose(self):
        text = self.source('## Context\n\nUse this only for the named service context.\n\n```python\nraise RuntimeError("source code is data")\n```\n\n{{ table({text: "Not a }} closing token"}) }}\n\n<table><tr><td>5px</td></tr></table>\n')
        parsed = parse_source(text)
        self.assertEqual([text[b['start']:b['end']] for b in parsed['blocks']], ['Use this only for the named service context.\n'])
        self.assertEqual({e['kind'] for e in parsed['excluded']}, {'frontmatter', 'fenced_example_code', 'literal_template_expression', 'static_source_table'})
        self.assertEqual(parsed['blocks'][0]['heading_context'][0]['title_original'], 'Context')

    def test_unicode_whitespace_lists_and_conditional_source_prose_are_exact(self):
        literal = 'If the named service applies, keep café 中文 and trailing spaces.  \n'
        listing = '- preserve this original condition\n- preserve its linked alternative\n'
        text = self.source('## Conditions\n\n' + literal + '\n' + listing)
        p = parse_source(text)
        self.assertEqual([text[b['start']:b['end']] for b in p['blocks']], [literal, listing])
        self.assertEqual(len(text[:p['blocks'][1]['start']].encode()) - p['blocks'][1]['start'], 5)

    def test_presentation_wrapper_preserves_literal_body_and_unreviewed_flow_fails(self):
        body = 'This is literal source guidance inside a presentation wrapper.\n'
        p = parse_source(self.source('{% call govukInsetText() %}\n' + body + '{% endcall %}\n'))
        text = self.source('{% call govukInsetText() %}\n' + body + '{% endcall %}\n')
        self.assertEqual([text[b['start']:b['end']] for b in p['blocks']], [body])
        with self.assertRaises(ValueError): parse_source(self.source('{% if unknown %}\nconditional text\n{% endif %}\n'))
        with self.assertRaises(ValueError): parse_source(self.source('```python\nunclosed source example\n'))
