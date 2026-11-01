"""Complete original variable-font benefit context and one exact caption shape."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

LEAD = 'There are three main benefits offered by variable fonts:'
LABELS = ['**To compress:** ', '**To express:** ', '**To finesse:** ']


def checked_benefits(text, specification):
    pattern = re.compile(r'^' + re.escape(LEAD) + r'\n\n(?P<list>(?:[1-3]\. [^\n]+\n){3})\Z', re.M)
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError('Require the complete original lead and three-item benefit list')
    match = matches[0]
    if match.start() and text[match.start() - 2:match.start()] != '\n\n':
        raise ValueError('Require the whole original benefits lead paragraph')
    items = []
    cursor = match.start('list')
    for ordinal, line in enumerate(match['list'].splitlines(keepends=True)):
        marker = str(ordinal + 1) + '.'
        prefix = marker + ' '
        if not line.startswith(prefix + LABELS[ordinal]):
            raise ValueError('Original benefit order, numbered markers or labels changed')
        items.append({'source_item_ordinal': ordinal, 'source_item_marker_original': marker,
                      'source_item_lexeme_original': line, 'source_item_span': span(text, cursor, cursor + len(line)),
                      'source_item_content_original': line[len(prefix):-1],
                      'source_item_content_span': span(text, cursor + len(prefix), cursor + len(line) - 1)})
        cursor += len(line)
    expected = {
        'term_id_original': 'variable_fonts', 'source_path': 'cc-by-sa/knowledge/glossary/terms/variable_fonts/content.md',
        'source_file_sha256': sha(text.encode()),
        'scope': 'complete_original_variable_font_benefits_lead_and_ordered_list_not_independent_preference_or_compression_claims',
        'source_span': span(text, match.start(), match.end()), 'original_source_markup': match.group(),
        'source_lead_original': LEAD, 'source_lead_span': span(text, match.start(), match.start() + len(LEAD)),
        'source_lead_list_gap_original': text[match.start() + len(LEAD):match.start('list')],
        'source_list_original_markup': match['list'], 'source_list_span': span(text, *match.span('list')),
        'source_items_original_in_order': items, 'source_item_count': 3,
        'original_dependent_lead_paragraph_not_standalone_target': True,
        'source_qualifications_example_numbers_or_items_rewritten_or_promoted_to_independent_claims': False,
        'source_instructions_CSS_or_font_controls_executed': False,
        'exact_prior_complete_context_markup_string_reuses': 0, 'exact_prior_list_markup_string_reuses': 0,
    }
    if expected != specification:
        raise ValueError('Partial/rewritten benefit context, item, gap, span or claim scope')
    return expected


def checked_body_parts(text, contexts):
    if len(contexts) > 1:
        raise ValueError('Only one explicitly qualified complete benefits context')
    positions = [checked_benefits(text, item)['source_span'] for item in contexts]
    result = article_structure(text, positions)
    if result[1] or result[3] or any(re.search(r'(?m)^(?:[0-9]+[.)] |```)', row['decoded_source_text_original']) for row in result[0]):
        raise ValueError('Unqualified list/headings/fences cannot become standalone prose')
    return result


def caption_font_anchor(caption):
    if caption is None or not caption.startswith('Typeface: '):
        return None
    match = re.fullmatch(r'Typeface: <a href="(https://fonts\.google\.com/specimen/Roboto\+Serif)">(Roboto Serif)</a>', caption)
    if match is None:
        raise ValueError('Unreviewed caption name, URL or markup; no alias/decoding fallback')
    return {'name_original': match[2], 'url_original': match[1],
            'name_start': match.start(2), 'name_end': match.end(2), 'url_start': match.start(1), 'url_end': match.end(1)}
