"""Complete original subsetting scenarios context."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

LEAD = 'There are numerous scenarios where subsetting may be desirable:'
LABELS = ['When a [font delivery service](/lesson/using_web_fonts_from_a_font_delivery_service) wishes to optimize the [file size](/glossary/file_size) of a [web font](/glossary/web_font).', 'When a [foundry](/glossary/type_foundry) wishes to offer a limited [character](/glossary/character) set as a trial font.', 'When a developer wishes to strip unrequired languages from a web font.', 'When a foundry (or [designer](/glossary/type_designer)) wishes to distribute a collection of glyphs for a specifics use, as was the way with [small caps](/glossary/small_caps) or [stylistic sets](/glossary/stylistic_sets) prior to the arrival of [OpenType](/glossary/open_type).', 'When a foundry wishes to create a customized collection of glyphs (perhaps with modifications) for a client.']


def checked_scenarios(text, specification):
    pattern = re.compile(r'^' + re.escape(LEAD) + r'\n\n(?P<list>(?:[1-5]\. [^\n]+\n){5})(?=\nThere are many online services)', re.M)
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError('Require the complete original lead and five-item conditional scenario list')
    match = matches[0]
    if match.start() and text[match.start() - 2:match.start()] != '\n\n':
        raise ValueError('Require the whole original conditional scenario lead paragraph')
    items = []
    cursor = match.start('list')
    for ordinal, line in enumerate(match['list'].splitlines(keepends=True)):
        marker = str(ordinal + 1) + '.'
        prefix = marker + ' '
        if line != prefix + LABELS[ordinal] + '\n':
            raise ValueError('Original scenario order, numbered markers or labels changed')
        items.append({'source_item_ordinal': ordinal, 'source_item_marker_original': marker,
                      'source_item_lexeme_original': line, 'source_item_span': span(text, cursor, cursor + len(line)),
                      'source_item_content_original': line[len(prefix):-1],
                      'source_item_content_span': span(text, cursor + len(prefix), cursor + len(line) - 1)})
        cursor += len(line)
    expected = {
        'term_id_original': 'subsetting', 'source_path': 'cc-by-sa/knowledge/glossary/terms/subsetting/content.md',
        'source_file_sha256': sha(text.encode()),
        'scope': 'complete_original_subsetting_scenarios_lead_and_ordered_list_not_independent_preference_votes',
        'source_span': span(text, match.start(), match.end()), 'original_source_markup': match.group(),
        'source_lead_original': LEAD, 'source_lead_span': span(text, match.start(), match.start() + len(LEAD)),
        'source_lead_list_gap_original': text[match.start() + len(LEAD):match.start('list')],
        'source_list_original_markup': match['list'], 'source_list_span': span(text, *match.span('list')),
        'source_items_original_in_order': items, 'source_item_count': 5,
        'original_dependent_lead_paragraph_not_standalone_target': True,
        'source_qualifications_examples_or_preference_wording_rewritten_or_promoted_to_independent_votes': False,
        'source_instructions_font_feature_controls_or_URLs_executed': False,
        'exact_prior_complete_context_markup_string_reuses': 0, 'exact_prior_list_markup_string_reuses': 0,
    }
    if expected != specification:
        raise ValueError('Partial/rewritten scenario context, item, gap, span or claim scope')
    return expected


def checked_body_parts(text, contexts):
    if len(contexts) > 1:
        raise ValueError('Only one explicitly qualified complete conditional scenario context')
    positions = [checked_scenarios(text, item)['source_span'] for item in contexts]
    result = article_structure(text, positions)
    if result[1] or result[3] or any(re.search(r'(?m)^(?:[0-9]+[.)] |```)', row['decoded_source_text_original']) for row in result[0]):
        raise ValueError('Unqualified list/headings/fences cannot become standalone prose')
    return result
