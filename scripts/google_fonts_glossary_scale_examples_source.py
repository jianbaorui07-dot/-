"""Closed original Scale leads and two complete unlabelled numeric examples."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

PATH = 'cc-by-sa/knowledge/glossary/terms/scale/content.md'
EXAMPLES = [('Default font sizes found on most software are:', '6, 7, 8, 9, 10, 11, 12, 14, 16, 18, 21, 24, 36, 48, 60, 72, 96'), ('In practice, however, a scale can be made up of any interval. And, if those intervals between each size have a relationship with each other, the scale is much more likely to be harmonious. Consider the following:', 'Body font size  = 1rem\nHeading level 3 = 2rem\nHeading level 2 = 4rem\nHeading level 1 = 8rem')]


def paragraph_boundary(text, start, end):
    if (start and text[max(0, start - 2):start] != '\n\n') or (end < len(text) and text[end:] != '\n' and not text[end:].startswith('\n\n')):
        raise ValueError('Require complete original paragraph/example boundaries')


def checked_examples(text, specifications):
    if len(specifications) != 2:
        raise ValueError('Both qualified complete scale examples are required')
    result = []
    for ordinal, ((lead, example), specification) in enumerate(zip(EXAMPLES, specifications)):
        pattern = re.compile(r'^' + re.escape(lead) + r'\n\n(?P<fence>```\n(?P<example>' + re.escape(example) + r')\n```)(?=\n|$)', re.M)
        matches = list(pattern.finditer(text))
        if len(matches) != 1:
            raise ValueError('Changed original lead, unlabelled fence or complete scale example')
        match = matches[0]
        a, b = match.start(), match.start() + len(lead)
        paragraph_boundary(text, a, match.end())
        expected = {
            'term_id_original': 'scale', 'source_path': PATH, 'source_file_sha256': sha(text.encode()),
            'scope': 'complete_original_scale_lead_and_unlabelled_fence_example_not_separate_code_or_lead_claim',
            'source_example_ordinal': ordinal, 'source_span': span(text, a, match.end()), 'original_source_markup': match.group(),
            'source_lead_original': lead, 'source_lead_span': span(text, a, b),
            'source_lead_example_gap_original': text[b:match.start('fence')],
            'source_example_fence_original_markup': match['fence'], 'source_example_fence_span': span(text, *match.span('fence')),
            'source_language_label_original': None, 'source_example_text_original': match['example'],
            'source_example_text_span': span(text, *match.span('example')),
            'source_unlabelled_fence_executed_or_relabelled': False,
            'source_lead_qualifications_or_example_rewritten_or_promoted_to_independent_claims': False,
        }
        if expected != specification:
            raise ValueError('Partial/rewritten example, lead, gap, original span or inert scope')
        result.append(expected)
    return result


def checked_body_parts(text, examples, pointers):
    if pointers:
        raise ValueError('No separate external pointer is qualified in this scale batch')
    positions = [item['source_span'] for item in checked_examples(text, examples)] if examples else []
    result = article_structure(text, positions)
    if result[1] or result[3] or any(re.search(r'(?m)^```', block['decoded_source_text_original']) for block in result[0]):
        raise ValueError('Unqualified headings, resource lists or fences cannot become standalone prose')
    return result
