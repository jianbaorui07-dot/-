"""Closed Weight-axis API table and complete inert CSS lead/fence contexts."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

API_LEAD = 'The [Google Fonts CSS v2 API](https://developers.google.com/fonts/docs/css2) defines the axis as:'
CSS_LEAD = 'In CSS, we can assign a variable weight property to an element of our choosing:'
CSS_FENCE = '```css\np {\n  font-weight: 350;\n}\nstrong {\n  font-weight: 780;\n}\n```\n'


def checked_table(text, specification):
    pattern = re.compile(r'^' + re.escape(API_LEAD) + r'\n\n(?P<table>\| Default: \| Min: \| Max: \| Step: \|\n\| --- \| --- \| --- \| --- \|\n\| 400 \| 1 \| 1000 \| 1 \|\n)', re.M)
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError('Require the complete original Weight-axis API lead and table')
    match = matches[0]
    if text[match.start() - 2:match.start()] != '\n\n' or text[match.end():match.end() + 9] != '\n<figure>':
        raise ValueError('Partial API lead/table or changed following figure boundary')
    rows = []
    cursor = match.start('table')
    for ordinal, line in enumerate(match['table'].splitlines(keepends=True)):
        pipes = [item.start() for item in re.finditer(r'\|', line)]
        if len(pipes) != 5:
            raise ValueError('Require all four original columns')
        cells = []
        for column in range(4):
            a, b = cursor + pipes[column] + 1, cursor + pipes[column + 1]
            cells.append({'source_column_ordinal': column, 'source_cell_lexeme_original': text[a:b], 'source_cell_span': span(text, a, b)})
        rows.append({'source_row_ordinal': ordinal, 'source_row_kind': ['header', 'separator', 'data'][ordinal],
                     'source_row_lexeme_original': line, 'source_row_span': span(text, cursor, cursor + len(line)), 'source_cells_original_in_order': cells})
        cursor += len(line)
    expected = {'term_id_original': 'weight_axis', 'source_path': 'cc-by-sa/knowledge/glossary/terms/weight_axis/content.md', 'source_file_sha256': sha(text.encode()),
                'scope': 'complete_original_API_attributed_lead_and_parameter_table_not_native_font_axis_measurements_or_current_spec_certification',
                'source_span': span(text, match.start(), match.end()), 'original_source_markup': match.group(),
                'source_lead_original': API_LEAD, 'source_lead_span': span(text, match.start(), match.start() + len(API_LEAD)),
                'source_lead_table_gap_original': '\n\n', 'source_table_original_markup': match['table'], 'source_table_span': span(text, *match.span('table')),
                'source_rows_original_in_order': rows, 'source_header_columns_original': ['Default:', 'Min:', 'Max:', 'Step:'],
                'source_data_values_original': ['400', '1', '1000', '1'], 'source_data_cell_count': 4,
                'original_dependent_API_lead_paragraph_not_standalone_target': True,
                'source_values_units_or_qualifications_rewritten_or_native_defaults_inferred': False,
                'source_API_URL_CSS_font_controls_or_table_data_executed': False}
    if expected != specification:
        raise ValueError('Changed table cell, header, whitespace, span, attribution or source-only scope')
    return expected


def checked_css_example(text, specification):
    markup = CSS_LEAD + '\n\n' + CSS_FENCE
    if text.count(markup) != 1:
        raise ValueError('Require the whole original CSS lead and two-selector fence')
    a = text.index(markup)
    b = a + len(markup)
    if text[a - 2:a] != '\n\n' or not text[b:].startswith('\nUnlike in non-variable fonts,'):
        raise ValueError('Partial CSS lead/fence or changed following explanatory paragraph')
    fence_start = a + len(CSS_LEAD) + 2
    expected = {'term_id_original': 'weight_axis', 'source_path': 'cc-by-sa/knowledge/glossary/terms/weight_axis/content.md', 'source_file_sha256': sha(text.encode()),
                'scope': 'complete_original_CSS_example_lead_and_fence_inert_reference_not_standalone_prose_or_native_font_measurements',
                'source_span': span(text, a, b), 'original_source_markup': markup,
                'source_lead_original': CSS_LEAD, 'source_lead_span': span(text, a, a + len(CSS_LEAD)), 'source_lead_fence_gap_original': '\n\n',
                'source_fence_original_markup': CSS_FENCE, 'source_fence_span': span(text, fence_start, b), 'original_source_language_label': 'css',
                'original_dependent_CSS_lead_paragraph_not_standalone_target': True,
                'source_code_qualifications_values_or_comments_rewritten': False, 'source_CSS_font_controls_or_example_code_executed': False,
                'native_font_parameters_or_rendered_behavior_inferred': False}
    if expected != specification:
        raise ValueError('Partial/rewritten CSS example, changed spans or invented execution/measurement claims')
    return expected


def checked_body_parts(text, tables, css_examples):
    if len(tables) > 1 or len(css_examples) > 1 or bool(tables) != bool(css_examples):
        raise ValueError('Only explicitly qualified complete Weight-axis table and CSS contexts')
    holds = [checked_table(text, row)['source_span'] for row in tables] + [checked_css_example(text, row)['source_span'] for row in css_examples]
    result = article_structure(text, holds)
    if result[1] or result[3] or any(re.search(r'(?m)^(?:\||[0-9]+[.)] |```|In CSS, we can assign)', row['decoded_source_text_original']) for row in result[0]):
        raise ValueError('Unqualified table, list, CSS fence or dependent lead cannot become standalone prose')
    return result
