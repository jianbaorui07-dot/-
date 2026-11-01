"""Original axis API tables retain unequal separator lengths, cell padding and qualified figure adjacency."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

API_LEAD = 'The [Google Fonts CSS v2 API](https://developers.google.com/fonts/docs/css2) defines the axis as:'
FILL_LEAD = 'This is currently implemented in Google’s Material icons:'
API_SCOPE = 'complete_original_API_attributed_lead_and_parameter_table_not_native_font_axis_measurements_or_current_spec_certification'
CSS_SCOPE = 'complete_original_CSS_example_lead_and_fence_inert_reference_not_standalone_prose_or_native_font_measurements'
COMMENT_SCOPE = 'complete_original_editorial_TODO_comment_inert_not_an_agent_instruction'
PAIR_SCOPE = 'complete_original_Fill_implementation_lead_and_following_figure_source_claim'


def source_contexts(text, term):
    if not re.fullmatch('[a-z][a-z0-9_]*_axis', term):
        raise ValueError('Only qualified native axis IDs')
    def base(kind, a, b):
        return {'term_id_original': term, 'source_path': 'cc-by-sa/knowledge/glossary/terms/' + term + '/content.md',
                'source_file_sha256': sha(text.encode()), 'scope': kind, 'source_span': span(text, a, b),
                'original_source_markup': text[a:b], 'source_instructions_URLs_CSS_or_font_features_executed': False,
                'source_claims_promoted_to_current_API_native_parameters_or_visual_measurements': False}
    result = []
    pattern = re.compile(r'^' + re.escape(API_LEAD) + r'\n\n(?P<table>\| Default: \| Min: \| Max: \| Step: \|\n\| -{3,} \| -{3,} \| -{3,} \| -{3,} \|\n\| [^\n]+\|\n)', re.M)
    for match in pattern.finditer(text):
        a, b = match.span(); assert text[a - 2:a] == '\n\n' and (text[b:b + 1] == '\n' or (term == 'ytfi_axis' and text[b:].startswith('<figure>\n')))
        rows = []; cursor = match.start('table')
        for ordinal, line in enumerate(match['table'].splitlines(keepends=True)):
            pipes = [m.start() for m in re.finditer(r'\|', line)]; assert len(pipes) == 5
            cells = []
            for column in range(4):
                x, y = cursor + pipes[column] + 1, cursor + pipes[column + 1]
                cells.append({'source_column_ordinal': column, 'source_cell_lexeme_original': text[x:y], 'source_cell_span': span(text, x, y)})
            rows.append({'source_row_ordinal': ordinal, 'source_row_kind': ['header', 'separator', 'data'][ordinal],
                         'source_row_lexeme_original': line, 'source_row_span': span(text, cursor, cursor + len(line)), 'source_cells_original_in_order': cells})
            cursor += len(line)
        values = [c['source_cell_lexeme_original'].strip(' ') for c in rows[2]['source_cells_original_in_order']]
        assert all(re.fullmatch(r'[+-]?[0-9]+(?:\.[0-9]+)?', v) for v in values)
        result.append({**base(API_SCOPE, a, b), 'source_lead_original': API_LEAD, 'source_lead_span': span(text, a, a + len(API_LEAD)),
                       'source_lead_table_gap_original': '\n\n', 'source_table_original_markup': match['table'], 'source_table_span': span(text, *match.span('table')),
                       'source_rows_original_in_order': rows, 'source_header_columns_original': ['Default:', 'Min:', 'Max:', 'Step:'],
                       'source_data_values_original': values, 'source_data_cell_count': 4,
                       'original_dependent_API_lead_paragraph_not_standalone_target': True,
                       'source_values_units_or_qualifications_rewritten_or_native_defaults_inferred': False})
    for match in re.finditer(r'(?ms)^```css\n.*?^```(?:\n|$)', text):
        end_lead = match.start() - 2; assert text[end_lead:match.start()] == '\n\n'
        boundary = text.rfind('\n\n', 0, end_lead)
        a = boundary + 2 if boundary >= 0 else 0
        while a < end_lead and text[a] in '\r\n':
            a += 1
        lead = text[a:end_lead]; assert lead and not lead.startswith(('<', '[//]:', '```', '|'))
        result.append({**base(CSS_SCOPE, a, match.end()), 'source_lead_original': lead, 'source_lead_span': span(text, a, end_lead),
                       'source_lead_fence_gap_original': '\n\n', 'source_fence_original_markup': match.group(), 'source_fence_span': span(text, *match.span()),
                       'original_source_language_label': 'css', 'original_dependent_CSS_lead_paragraph_not_standalone_target': True,
                       'source_code_qualifications_values_or_comments_rewritten': False})
    for match in re.finditer(r'(?m)^\[//\]: # \([^\n]*\)$', text):
        result.append({**base(COMMENT_SCOPE, *match.span()), 'editorial_comment_applied_to_repository_or_promoted_to_knowledge': False})
    if FILL_LEAD in text:
        assert term == 'fill_axis' and text.count(FILL_LEAD) == 1
        a = text.index(FILL_LEAD); end_lead = a + len(FILL_LEAD); fs = end_lead + 2
        assert text[end_lead:fs] == '\n\n'
        figure = re.match(r'<figure>.*?</figure>', text[fs:], re.S); assert figure
        b = fs + figure.end()
        result.append({**base(PAIR_SCOPE, a, b), 'source_lead_original': FILL_LEAD, 'source_lead_span': span(text, a, end_lead),
                       'source_training_block_span': span(text, a, end_lead), 'source_lead_figure_gap_original': '\n\n',
                       'source_following_figure_original_markup': figure.group(), 'source_following_figure_span': span(text, fs, b),
                       'following_figure_kept_in_separate_original_figure_row_and_training_block': True,
                       'original_dependent_figure_lead_not_standalone_target': True})
    pointer = 'For font developers, Google Fonts has commissioned a reference implementation of the Spacing axis, and tools to implement it, at [github.com/googlefonts/roboto-flex-spacing-axis-demo](https://github.com/googlefonts/roboto-flex-spacing-axis-demo).'
    if pointer in text:
        assert term == 'spac_axis' and text.count(pointer) == 1
        a = text.index(pointer); b = a + len(pointer)
        assert text[a - 2:a] == '\n\n' and not text[b:].strip()
        result.append({**base('complete_original_spacing_developer_implementation_resource_pointer_inert_not_standalone_aesthetic_knowledge', a, b),
                       'developer_resource_pointer_promoted_to_standalone_knowledge_or_source_candidate': False,
                       'external_reference_implementation_or_tools_downloaded_or_executed': False})
    return sorted(result, key=lambda r: r['source_span']['unicode_start'])


def checked_body_parts(text, contexts, term):
    if contexts != source_contexts(text, term):
        raise ValueError('Changed or incomplete source axis contexts')
    holds = [c.get('source_training_block_span', c['source_span']) for c in contexts]
    result = article_structure(text, holds)
    if result[1] or result[3] or any(re.search(r'(?m)^(?:\||[0-9]+[.)] |[-*] |```|\[//\]:)', r['decoded_source_text_original']) for r in result[0]):
        raise ValueError('Unqualified tables, code, comments or lists cannot become standalone prose')
    return result
