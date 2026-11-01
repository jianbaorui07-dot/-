"""Closed original text-flow boundaries for paired examples and an inert pointer."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

PATH = 'cc-by-sa/knowledge/glossary/terms/hyphenation/content.md'
EXAMPLES = [
    ('Using a hyphen to *connect* separate words can be contentious, so it’s always best to refer to the style guide we’re using. Generally, they can be used to create compound modifiers:', 'Is this a dog-friendly park?'),
    ('Or compound words:', 'Sister-in-law'),
]
URL = 'https://material.io/design/communication/writing.html'
POINTER = 'Writing for the web and need guidance? Check out [the Material IO Guidelines](' + URL + ').'


def paragraph_boundary(text, start, end):
    if (start and text[max(0, start - 2):start] != '\n\n') or (end < len(text) and text[end:] != '\n' and not text[end:].startswith('\n\n')):
        raise ValueError('Require complete original paragraph/example boundaries')


def checked_examples(text, specifications):
    if len(specifications) != 2:
        raise ValueError('Both qualified complete hyphenation examples are required')
    result = []
    for ordinal, ((lead, example), specification) in enumerate(zip(EXAMPLES, specifications)):
        pattern = re.compile(r'^' + re.escape(lead) + r'\n\n(?P<fence>```\n(?P<example>' + re.escape(example) + r')\n```)(?=\n|$)', re.M)
        matches = list(pattern.finditer(text))
        if len(matches) != 1:
            raise ValueError('Changed original lead, unlabelled fence or complete language example')
        match = matches[0]
        a, b = match.start(), match.start() + len(lead)
        paragraph_boundary(text, a, match.end())
        expected = {
            'term_id_original': 'hyphenation', 'source_path': PATH, 'source_file_sha256': sha(text.encode()),
            'scope': 'complete_original_hyphenation_lead_and_unlabelled_fence_example_not_separate_code_or_lead_claim',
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


def checked_pointer(text, specification):
    matches = list(re.finditer(r'^' + re.escape(POINTER) + r'(?=\n|$)', text, re.M))
    if len(matches) != 1:
        raise ValueError('Require the complete exact original external resource paragraph')
    match = matches[0]
    paragraph_boundary(text, match.start(), match.end())
    a = text.index(URL, match.start(), match.end())
    expected = {
        'term_id_original': 'hyphenation', 'source_path': PATH, 'source_file_sha256': sha(text.encode()),
        'scope': 'complete_original_external_resource_pointer_inert_not_author_knowledge_target',
        'original_source_markup': match.group(), 'source_span': span(text, match.start(), match.end()),
        'source_external_resource_URL_original': URL, 'source_external_resource_URL_span': span(text, a, a + len(URL)),
        'external_source_downloaded_embedded_or_license_inferred': False, 'source_resource_instructions_executed': False,
    }
    if expected != specification:
        raise ValueError('Changed complete inert pointer, URL, span or external-rights scope')
    return expected


def checked_body_parts(text, examples, pointers):
    positions = []
    if examples or pointers:
        if len(examples) != 2 or len(pointers) != 1:
            raise ValueError('All qualified paired examples and the complete pointer are required')
        positions.extend(item['source_span'] for item in checked_examples(text, examples))
        positions.append(checked_pointer(text, pointers[0])['source_span'])
    result = article_structure(text, positions)
    if result[1] or result[3] or any(re.search(r'(?m)^```', block['decoded_source_text_original']) for block in result[0]):
        raise ValueError('Unqualified headings, resource lists or fences cannot become standalone prose')
    return result
