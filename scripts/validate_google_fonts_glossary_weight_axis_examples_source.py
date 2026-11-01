"""Independent line/cell/fence reconstruction without producer parser imports."""
import hashlib
import re

from validate_uswds_font_metadata import span


def original_table(text, specification):
    lines = text.splitlines(keepends=True)
    starts = []
    cursor = 0
    for line in lines:
        starts.append(cursor)
        cursor += len(line)
    lead = 'The [Google Fonts CSS v2 API](https://developers.google.com/fonts/docs/css2) defines the axis as:'
    indexes = [i for i, line in enumerate(lines) if line == lead + '\n']
    assert len(indexes) == 1
    i = indexes[0]
    assert i > 0 and lines[i - 1] == lines[i + 1] == lines[i + 5] == '\n' and lines[i + 6] == '<figure>\n'
    assert lines[i + 2:i + 5] == ['| Default: | Min: | Max: | Step: |\n', '| --- | --- | --- | --- |\n', '| 400 | 1 | 1000 | 1 |\n']
    rows = []
    for ordinal, line in enumerate(lines[i + 2:i + 5]):
        start = starts[i + 2 + ordinal]
        parts = line.split('|')
        assert parts[0] == '' and parts[-1] == '\n' and len(parts) == 6
        cells = []
        offset = start + 1
        for column, lexeme in enumerate(parts[1:-1]):
            cells.append({'source_column_ordinal': column, 'source_cell_lexeme_original': lexeme, 'source_cell_span': span(text, offset, offset + len(lexeme))})
            offset += len(lexeme) + 1
        rows.append({'source_row_ordinal': ordinal, 'source_row_kind': ['header', 'separator', 'data'][ordinal],
                     'source_row_lexeme_original': line, 'source_row_span': span(text, start, start + len(line)), 'source_cells_original_in_order': cells})
    a, table_start, end = starts[i], starts[i + 2], starts[i + 5]
    expected = {'term_id_original': 'weight_axis', 'source_path': 'cc-by-sa/knowledge/glossary/terms/weight_axis/content.md', 'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
                'scope': 'complete_original_API_attributed_lead_and_parameter_table_not_native_font_axis_measurements_or_current_spec_certification',
                'source_span': span(text, a, end), 'original_source_markup': text[a:end], 'source_lead_original': lead, 'source_lead_span': span(text, a, a + len(lead)),
                'source_lead_table_gap_original': text[a + len(lead):table_start], 'source_table_original_markup': text[table_start:end], 'source_table_span': span(text, table_start, end),
                'source_rows_original_in_order': rows, 'source_header_columns_original': ['Default:', 'Min:', 'Max:', 'Step:'],
                'source_data_values_original': ['400', '1', '1000', '1'], 'source_data_cell_count': 4,
                'original_dependent_API_lead_paragraph_not_standalone_target': True,
                'source_values_units_or_qualifications_rewritten_or_native_defaults_inferred': False, 'source_API_URL_CSS_font_controls_or_table_data_executed': False}
    assert expected == specification
    return expected


def original_css_example(text, specification):
    lines = text.splitlines(keepends=True)
    lead = 'In CSS, we can assign a variable weight property to an element of our choosing:'
    candidates = [i for i, line in enumerate(lines) if line == lead + '\n']
    assert len(candidates) == 1
    i = candidates[0]
    assert lines[i - 1] == lines[i + 1] == lines[i + 10] == '\n'
    assert lines[i + 2:i + 10] == ['```css\n', 'p {\n', '  font-weight: 350;\n', '}\n', 'strong {\n', '  font-weight: 780;\n', '}\n', '```\n']
    assert lines[i + 11].startswith('Unlike in non-variable fonts,')
    a = sum(map(len, lines[:i]))
    fence_start = sum(map(len, lines[:i + 2]))
    b = sum(map(len, lines[:i + 10]))
    expected = {'term_id_original': 'weight_axis', 'source_path': 'cc-by-sa/knowledge/glossary/terms/weight_axis/content.md', 'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
                'scope': 'complete_original_CSS_example_lead_and_fence_inert_reference_not_standalone_prose_or_native_font_measurements',
                'source_span': span(text, a, b), 'original_source_markup': text[a:b],
                'source_lead_original': lead, 'source_lead_span': span(text, a, a + len(lead)), 'source_lead_fence_gap_original': text[a + len(lead):fence_start],
                'source_fence_original_markup': text[fence_start:b], 'source_fence_span': span(text, fence_start, b), 'original_source_language_label': 'css',
                'original_dependent_CSS_lead_paragraph_not_standalone_target': True,
                'source_code_qualifications_values_or_comments_rewritten': False, 'source_CSS_font_controls_or_example_code_executed': False,
                'native_font_parameters_or_rendered_behavior_inferred': False}
    assert expected == specification
    return expected


def body_parts(text, tables, css_examples):
    assert len(tables) <= 1 and len(css_examples) <= 1 and bool(tables) == bool(css_examples)
    holds = [original_table(text, row)['source_span'] for row in tables] + [original_css_example(text, row)['source_span'] for row in css_examples]
    figure_matches = list(re.finditer(r'<figure>.*?</figure>', text, re.S))
    for position in holds:
        assert all(not (position['unicode_start'] < figure.end() and figure.start() < position['unicode_end']) for figure in figure_matches)
    cursor = 0
    start = None
    intervals = []
    for line in text.splitlines(keepends=True):
        if line.strip():
            if start is None:
                start = cursor
        elif start is not None:
            end = cursor
            while end > start and text[end - 1] in '\r\n':
                end -= 1
            intervals.append((start, end))
            start = None
        cursor += len(line)
    if start is not None:
        end = len(text)
        while end > start and text[end - 1] in '\r\n':
            end -= 1
        intervals.append((start, end))
    prose = []
    for a, b in intervals:
        if any(a < figure.end() and figure.start() < b for figure in figure_matches):
            continue
        overlapping = [position for position in holds if a < position['unicode_end'] and position['unicode_start'] < b]
        if overlapping:
            assert len(overlapping) == 1 and overlapping[0]['unicode_start'] <= a and b <= overlapping[0]['unicode_end']
            continue
        original = text[a:b]
        assert not original.startswith(('<', '>', '- ', '```', '[//]:', '{%', '|', '#', 'In CSS, we can assign'))
        assert re.search(r'(?m)^(?:[0-9]+[.)] |```|\|)', original) is None
        prose.append((original, span(text, a, b)))
    figures = []
    for match in figure_matches:
        a, b = match.span()
        inside = text[a:b]
        svg = re.search(r'!\[([^\]]*)\]\(([^)]+\.svg)\)', inside)
        assert svg
        assert re.fullmatch(r'<figure>\s*!\[[^\]]*\]\([^)]+\.svg\)\s*(?:<figcaption>.*?</figcaption>\s*)?</figure>', inside, re.S)
        caption = re.search(r'<figcaption>(.*?)</figcaption>', inside, re.S)
        assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg', svg[2])
        figures.append({'source_figure_span': span(text, a, b), 'source_alt_text_original': svg[1], 'image_path_original': svg[2],
                        'source_alt_span': span(text, a + svg.start(1), a + svg.end(1)), 'image_path_source_span': span(text, a + svg.start(2), a + svg.end(2)),
                        'source_caption_text_original': caption[1] if caption else None,
                        'source_caption_span': span(text, a + caption.start(1), a + caption.end(1)) if caption else None})
    return prose, figures
