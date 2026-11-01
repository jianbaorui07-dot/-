"""Closed original API-attributed tables and complete internal resource pointer."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

LEAD = 'The [Google Fonts CSS v2 API](https://developers.google.com/fonts/docs/css2) defines the axis as:'
POINTER = 'Explore more in our article, [“Introducing parametric axes.”](/lesson/introducing_parametric_axes)'


def checked_table(text, specification):
    term = specification['term_id_original']
    if term not in ('xopq_axis', 'yopq_axis'):
        raise ValueError('Only the explicitly qualified XOPQ/YOPQ table shapes')
    default = '88' if term == 'xopq_axis' else '116'
    pattern = re.compile(r'^'+re.escape(LEAD)+r'\n\n(?P<table>\| Default: \| Min: \| Max: \| Step: \|\n\| --- \| --- \| --- \| --- \|\n\| '+default+r' \| -1000 \| 2000 \| 0 \|\n)', re.M)
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError('Require the whole original API lead and exact parameter table')
    match = matches[0]
    if text[match.start()-2:match.start()] != '\n\n' or text[match.end():match.end()+1] != '\n':
        raise ValueError('Partial lead or table paragraph boundary')
    rows = []; cursor = match.start('table')
    for ordinal, line in enumerate(match['table'].splitlines(keepends=True)):
        pipes = [item.start() for item in re.finditer(r'\|', line)]
        if len(pipes) != 5:
            raise ValueError('Require four original columns')
        cells = []
        for column in range(4):
            a, b = cursor+pipes[column]+1, cursor+pipes[column+1]
            cells.append({'source_column_ordinal': column, 'source_cell_lexeme_original': text[a:b], 'source_cell_span': span(text, a, b)})
        rows.append({'source_row_ordinal': ordinal, 'source_row_kind': ['header', 'separator', 'data'][ordinal],
                     'source_row_lexeme_original': line, 'source_row_span': span(text, cursor, cursor+len(line)),
                     'source_cells_original_in_order': cells})
        cursor += len(line)
    expected = {'term_id_original': term, 'source_path': 'cc-by-sa/knowledge/glossary/terms/'+term+'/content.md', 'source_file_sha256': sha(text.encode()),
                'scope': 'complete_original_API_attributed_lead_and_parameter_table_not_native_font_axis_measurements_or_current_spec_certification',
                'source_span': span(text, match.start(), match.end()), 'original_source_markup': match.group(),
                'source_lead_original': LEAD, 'source_lead_span': span(text, match.start(), match.start()+len(LEAD)),
                'source_lead_table_gap_original': '\n\n', 'source_table_original_markup': match['table'], 'source_table_span': span(text, *match.span('table')),
                'source_rows_original_in_order': rows, 'source_header_columns_original': ['Default:', 'Min:', 'Max:', 'Step:'],
                'source_data_values_original': [default, '-1000', '2000', '0'], 'source_data_cell_count': 4,
                'original_dependent_API_lead_paragraph_not_standalone_target': True,
                'source_values_units_or_qualifications_rewritten_or_native_defaults_inferred': False,
                'source_API_URL_CSS_font_controls_or_table_data_executed': False}
    if expected != specification:
        raise ValueError('Changed table cell, sign, header, whitespace, span, attribution or claim scope')
    return expected


def checked_pointer(text, specification):
    if text.count(POINTER) != 1:
        raise ValueError('Require the complete qualified internal pointer')
    a = text.index(POINTER); b = a+len(POINTER)
    if text[a-2:a] != '\n\n' or text[b:] != '\n':
        raise ValueError('Require the whole original pointer paragraph')
    expected = {'term_id_original': 'parametric_axis', 'source_path': 'cc-by-sa/knowledge/glossary/terms/parametric_axis/content.md', 'source_file_sha256': sha(text.encode()),
                'scope': 'complete_original_internal_lesson_resource_pointer_inert_and_outside_standalone_knowledge_targets',
                'source_span': span(text, a, b), 'original_source_markup': POINTER, 'source_resource_URL_original': '/lesson/introducing_parametric_axes',
                'source_resource_pointer_promoted_to_standalone_knowledge_or_new_guide': False, 'source_resource_instructions_executed_or_URL_navigated': False}
    if expected != specification:
        raise ValueError('Partial/rewritten pointer or invented guide/navigation scope')
    return expected


def checked_body_parts(text, tables, pointers):
    if len(tables) > 1 or len(pointers) > 1 or (tables and pointers):
        raise ValueError('Only explicitly qualified table/pointer boundaries')
    positions = [checked_table(text, row)['source_span'] for row in tables] + [checked_pointer(text, row)['source_span'] for row in pointers]
    result = article_structure(text, positions)
    if result[1] or result[3] or any(re.search(r'(?m)^(?:\||[0-9]+[.)] |```|Explore more in our article,)', row['decoded_source_text_original']) for row in result[0]):
        raise ValueError('Unqualified tables, pointers, lists or code cannot become standalone prose')
    return result
