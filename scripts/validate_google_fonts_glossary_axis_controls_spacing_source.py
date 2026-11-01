"""Independent API separator widths, literal padded cells and qualified figure adjacency reconstruction."""
import hashlib
import re
from validate_uswds_font_metadata import span

API_LEAD = 'The [Google Fonts CSS v2 API](https://developers.google.com/fonts/docs/css2) defines the axis as:'
FILL_LEAD = 'This is currently implemented in Google’s Material icons:'
API_SCOPE = 'complete_original_API_attributed_lead_and_parameter_table_not_native_font_axis_measurements_or_current_spec_certification'
CSS_SCOPE = 'complete_original_CSS_example_lead_and_fence_inert_reference_not_standalone_prose_or_native_font_measurements'
COMMENT_SCOPE = 'complete_original_editorial_TODO_comment_inert_not_an_agent_instruction'
PAIR_SCOPE = 'complete_original_Fill_implementation_lead_and_following_figure_source_claim'


def source_contexts(text, term):
    assert re.fullmatch('[a-z][a-z0-9_]*_axis', term)
    lines = text.splitlines(keepends=True); starts = []; cursor = 0
    for line in lines: starts.append(cursor); cursor += len(line)
    def base(kind, a, b):
        return {'term_id_original': term, 'source_path': 'cc-by-sa/knowledge/glossary/terms/' + term + '/content.md',
                'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(), 'scope': kind, 'source_span': span(text, a, b),
                'original_source_markup': text[a:b], 'source_instructions_URLs_CSS_or_font_features_executed': False,
                'source_claims_promoted_to_current_API_native_parameters_or_visual_measurements': False}
    result = []
    for i, line in enumerate(lines):
        if line == API_LEAD + '\n':
            assert i > 0 and lines[i - 1] == lines[i + 1] == '\n'
            assert lines[i + 2] == '| Default: | Min: | Max: | Step: |\n'
            assert re.fullmatch(r'\| -{3,} \| -{3,} \| -{3,} \| -{3,} \|\n', lines[i + 3])
            assert lines[i + 5] == '\n' or (term == 'ytfi_axis' and lines[i + 5] == '<figure>\n')
            a = starts[i]; table_start = starts[i + 2]; b = starts[i + 5]; rows = []
            for ordinal in range(3):
                x = starts[i + 2 + ordinal]; rawline = lines[i + 2 + ordinal]
                pipes = [j for j, ch in enumerate(rawline) if ch == '|']; assert len(pipes) == 5
                cells = []
                for column, (left, right) in enumerate(zip(pipes, pipes[1:])):
                    p, q = x + left + 1, x + right
                    cells.append({'source_column_ordinal': column, 'source_cell_lexeme_original': text[p:q], 'source_cell_span': span(text, p, q)})
                rows.append({'source_row_ordinal': ordinal, 'source_row_kind': ('header', 'separator', 'data')[ordinal],
                             'source_row_lexeme_original': rawline, 'source_row_span': span(text, x, x + len(rawline)), 'source_cells_original_in_order': cells})
            values = [c['source_cell_lexeme_original'].strip(' ') for c in rows[2]['source_cells_original_in_order']]
            assert len(values) == 4 and all(re.fullmatch(r'[+-]?[0-9]+(?:\.[0-9]+)?', v) for v in values)
            result.append({**base(API_SCOPE, a, b), 'source_lead_original': API_LEAD, 'source_lead_span': span(text, a, a + len(API_LEAD)),
                           'source_lead_table_gap_original': text[a + len(API_LEAD):table_start], 'source_table_original_markup': text[table_start:b],
                           'source_table_span': span(text, table_start, b), 'source_rows_original_in_order': rows,
                           'source_header_columns_original': ['Default:', 'Min:', 'Max:', 'Step:'], 'source_data_values_original': values,
                           'source_data_cell_count': 4, 'original_dependent_API_lead_paragraph_not_standalone_target': True,
                           'source_values_units_or_qualifications_rewritten_or_native_defaults_inferred': False})
        elif line == '```css\n':
            assert i >= 2 and lines[i - 1] == '\n'
            k = i - 2
            while k > 0 and lines[k - 1].strip(): k -= 1
            a = starts[k]; lead = ''.join(lines[k:i - 1]).rstrip('\r\n'); end_lead = a + len(lead)
            j = i + 1
            while lines[j] not in ('```\n', '```'): j += 1
            b = starts[j] + len(lines[j]); fs = starts[i]
            result.append({**base(CSS_SCOPE, a, b), 'source_lead_original': lead, 'source_lead_span': span(text, a, end_lead),
                           'source_lead_fence_gap_original': text[end_lead:fs], 'source_fence_original_markup': text[fs:b],
                           'source_fence_span': span(text, fs, b), 'original_source_language_label': 'css',
                           'original_dependent_CSS_lead_paragraph_not_standalone_target': True,
                           'source_code_qualifications_values_or_comments_rewritten': False})
        elif line.startswith('[//]: # ('):
            original = line.rstrip('\r\n'); assert original.endswith(')')
            result.append({**base(COMMENT_SCOPE, starts[i], starts[i] + len(original)), 'editorial_comment_applied_to_repository_or_promoted_to_knowledge': False})
        elif line == FILL_LEAD + '\n':
            assert term == 'fill_axis' and lines[i + 1] == '\n' and lines[i + 2] == '<figure>\n'
            j = i + 3
            while lines[j] not in ('</figure>\n', '</figure>'): j += 1
            a = starts[i]; end_lead = a + len(FILL_LEAD); fs = starts[i + 2]; b = starts[j] + len('</figure>')
            result.append({**base(PAIR_SCOPE, a, b), 'source_lead_original': FILL_LEAD, 'source_lead_span': span(text, a, end_lead),
                           'source_training_block_span': span(text, a, end_lead), 'source_lead_figure_gap_original': text[end_lead:fs],
                           'source_following_figure_original_markup': text[fs:b], 'source_following_figure_span': span(text, fs, b),
                           'following_figure_kept_in_separate_original_figure_row_and_training_block': True,
                           'original_dependent_figure_lead_not_standalone_target': True})
    pointer = 'For font developers, Google Fonts has commissioned a reference implementation of the Spacing axis, and tools to implement it, at [github.com/googlefonts/roboto-flex-spacing-axis-demo](https://github.com/googlefonts/roboto-flex-spacing-axis-demo).'
    occurrences = [i for i, line in enumerate(lines) if line.rstrip('\r\n') == pointer]
    if occurrences:
        assert term == 'spac_axis' and len(occurrences) == 1
        i = occurrences[0]; assert lines[i - 1] == '\n' and all(not line.strip() for line in lines[i + 1:])
        a = starts[i]; b = a + len(pointer)
        result.append({**base('complete_original_spacing_developer_implementation_resource_pointer_inert_not_standalone_aesthetic_knowledge', a, b),
                       'developer_resource_pointer_promoted_to_standalone_knowledge_or_source_candidate': False,
                       'external_reference_implementation_or_tools_downloaded_or_executed': False})
    return sorted(result, key=lambda r: r['source_span']['unicode_start'])

def body_parts(text, contexts, term):
    assert contexts == source_contexts(text, term)
    holds = [item.get('source_training_block_span', item['source_span']) for item in contexts]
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
        assert not original.startswith(('<', '>', '- ', '```', '[//]:', '{%', '|', '#'))
        assert re.search(r'(?m)^(?:[0-9]+[.)] |[-*] |```)', original) is None
        prose.append((original, span(text, a, b)))
    figures = []
    for figure in figure_matches:
        markup = figure.group()
        images = list(re.finditer(r'!\[([^\]\n]*)\]\(([^()\s]+)\)', markup))
        captions = list(re.finditer(r'<figcaption>(.*?)</figcaption>', markup, re.S))
        assert len(images) == 1 and len(captions) <= 1
        image = images[0]
        assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg', image[2])
        caption = captions[0] if captions else None
        figures.append({'source_figure_span': span(text, figure.start(), figure.end()), 'image_path_original': image[2],
                        'image_path_source_span': span(text, figure.start() + image.start(2), figure.start() + image.end(2)),
                        'source_alt_text_original': image[1], 'source_alt_span': span(text, figure.start() + image.start(1), figure.start() + image.end(1)),
                        'source_caption_text_original': caption[1] if caption else None,
                        'source_caption_span': span(text, figure.start() + caption.start(1), figure.start() + caption.end(1)) if caption else None})
    return prose, figures
