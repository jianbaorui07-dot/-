"""Keep a qualified optical-size comparison whole, including its dependent list."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure


PATH = 'cc-by-sa/knowledge/glossary/terms/optical_sizes/content.md'
SCOPE = 'complete_original_conditional_optical_size_comparison_not_independent_list_claims'
LEAD = 'Small (or [body](/glossary/body)) optical sizes tend to have:'
TAIL = 'than those of their large (or [display](/glossary/display)) counterparts. '


def checked_comparison(text, specification):
    """Reconstruct every original component; reject partial/rewritten qualifications."""
    pattern = re.compile(
        r'^' + re.escape(LEAD) + r'\n\n(?P<items>(?:- [^\n]+\n){3})\n'
        + r'(?P<tail>' + re.escape(TAIL) + r'[^\n]+)(?=\n(?:\n|$)|$)', re.M)
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError('Require one complete original qualified optical comparison')
    match = matches[0]
    a, b = match.span('items')
    items = []
    for ordinal, item in enumerate(re.finditer(r'- ([^\n]+)\n', text[a:b])):
        start, end = a + item.start(), a + item.end()
        items.append({
            'source_item_ordinal': ordinal, 'source_item_marker_original': '-',
            'source_item_lexeme_original': text[start:end],
            'source_item_span': span(text, start, end),
            'source_item_content_original': item[1],
            'source_item_content_span': span(text, a + item.start(1), a + item.end(1)),
        })
    start, end = match.span()
    expected = {
        'term_id_original': 'optical_sizes', 'source_path': PATH,
        'source_file_sha256': sha(text.encode()), 'scope': SCOPE,
        'source_span': span(text, start, end), 'original_source_markup': match.group(),
        'source_lead_original': LEAD, 'source_lead_span': span(text, start, start + len(LEAD)),
        'source_list_original_markup': text[a:b], 'source_list_span': span(text, a, b),
        'source_items_original_in_order': items, 'source_item_count': len(items),
        'source_following_continuation_original': match['tail'],
        'source_following_continuation_span': span(text, *match.span('tail')),
        'source_lead_list_gap_original': text[start + len(LEAD):a],
        'source_list_continuation_gap_original': text[b:match.start('tail')],
        'original_lead_and_continuation_paragraphs_inside_comparison_not_standalone_targets': 2,
        'source_qualifier_or_comparison_rewritten_or_items_promoted_to_independent_claims': False,
        'source_markup_or_instructions_executed': False,
    }
    if expected != specification:
        raise ValueError('Original lead/list/continuation/order/spans or inert scope changed')
    return expected


def checked_body_parts(text, comparisons):
    if len(comparisons) > 1:
        raise ValueError('Only one explicitly qualified complete comparison is allowed')
    positions = [checked_comparison(text, item)['source_span'] for item in comparisons]
    result = article_structure(text, positions)
    if result[1] or result[3]:
        raise ValueError('Unqualified headings or lists cannot bypass the complete comparison boundary')
    return result
