"""Original designer/system/language source blocks, mixed lists and literal table syntax."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks, original_figure

BASE = 'cc-by-sa/knowledge/modules/using_type/'


def asset_path(path, relative):
    if not path.startswith(BASE + 'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[a-zA-Z0-9._-]+\.(?:svg|jpg)', relative):
        raise ValueError('Only inert original SVG/JPG paths within this exact module/article are reviewed')
    return str(PurePosixPath(path).parent / relative)


def original_mixed_list(text, a, b, boundary):
    if boundary['source_span'] != span(text, a, b): raise ValueError('Original complete list source span differs')
    raw = text[a:b]; lines = raw.splitlines(keepends=True); role = boundary['kind']; lead = boundary['source_lead_original']; cursor = a; lead_span = None
    if role == 'original_designer_sketch_goals_with_source_lead':
        if lead != 'When I’m sketching, I’m aiming for a few things:' or lines[0].rstrip('\r\n') != lead or boundary['source_item_count'] != 3:
            raise ValueError('Retain the exact unblanked original designer-goal lead and three items')
        lead_span = span(text, a, a + len(lead)); cursor += len(lines[0]); lines = lines[1:]; markers = ['-'] * 3
    elif role == 'original_four_stylistic_set_clash_observations':
        if lead is not None or boundary['source_item_count'] != 4: raise ValueError('Four original clash observations have no in-block lead')
        markers = ['1.', '2.', '3.', '4.']
    else:
        raise ValueError('Unreviewed original list role')
    if len(lines) != len(markers): raise ValueError('Preserve every original list item and source order')
    items = []
    for ordinal, (line, marker) in enumerate(zip(lines, markers)):
        value = line.rstrip('\r\n'); prefix = marker + ' '
        if not value.startswith(prefix) or not value[len(prefix):].strip(): raise ValueError('Keep source list markers/order without renumbering')
        items.append({'source_item_ordinal': ordinal, 'source_item_markup_original': value, 'source_item_text_original': value[len(prefix):],
            'source_indentation_spaces_original': 0, 'source_marker_lexeme_original': marker,
            'source_explicit_number_original': marker[:-1] if marker.endswith('.') else None, 'source_parent_item_ordinal_from_indentation': None,
            'source_item_span': span(text, cursor, cursor + len(value)), 'source_item_text_span': span(text, cursor + len(prefix), cursor + len(value)),
            'source_following_line_ending_original': line[len(value):]}); cursor += len(line)
    if cursor != b: raise ValueError('Do not truncate original list source bytes')
    return {'source_list_role': role, 'source_span': span(text, a, b), 'source_list_markup_original': raw, 'source_lead_original': lead,
        'source_lead_span': lead_span, 'source_items_original_in_order': items, 'source_nesting_is_indentation_only_not_inferred_semantics': True}


def original_language_table(text, boundary):
    s = boundary['source_span']; a, b = s['unicode_start'], s['unicode_end']
    if boundary['kind'] != 'original_language_code_description_category_reference_table' or span(text, a, b) != s or boundary['original_columns'] != 3:
        raise ValueError('Unreviewed original three-column source table interval')
    rows = []; cursor = a; seen_codes = set()
    for ordinal, line in enumerate(text[a:b].splitlines(keepends=True)):
        raw = line.rstrip('\r\n'); trailing = raw.endswith('|')
        if not raw.startswith('|'): raise ValueError('Keep original leading table delimiter')
        pipes = [i for i, c in enumerate(raw) if c == '|']; ends = pipes[1:] + ([] if trailing else [len(raw)])
        intervals = [(lo + 1, hi) for lo, hi in zip(pipes, ends)]
        if len(intervals) != 3: raise ValueError('Preserve exactly three original cells; optional trailing pipe is syntax, not a missing cell')
        cells = []
        for column, (lo, hi) in enumerate(intervals):
            lexeme = raw[lo:hi]; ca, cb = lo, hi
            while ca < cb and raw[ca] == ' ': ca += 1
            while cb > ca and raw[cb - 1] == ' ': cb -= 1
            if ca == cb or '\t' in lexeme: raise ValueError('Unreviewed empty or tab-padded original table cell')
            cells.append({'source_cell_column_ordinal': column, 'source_cell_lexeme_between_pipes_original': lexeme,
                'source_cell_content_without_ascii_delimiter_padding': raw[ca:cb], 'source_cell_span': span(text, cursor + lo, cursor + hi),
                'source_cell_content_span': span(text, cursor + ca, cursor + cb), 'only_ascii_delimiter_padding_removed_for_content_field': True})
        values = [c['source_cell_content_without_ascii_delimiter_padding'] for c in cells]
        if ordinal == 0:
            if values != ['Code', 'Description', 'Category']: raise ValueError('Keep the three original source header labels')
            role = 'original_header_row'
        elif ordinal == 1:
            if values != ['---'] * 3: raise ValueError('Preserve original separator as table syntax, not a language data row')
            role = 'original_separator_syntax_only'
        else:
            if values[0] in seen_codes: raise ValueError('Duplicate exact original source code cannot be silently collapsed')
            seen_codes.add(values[0]); role = 'original_language_reference_data_row'
        rows.append({'source_row_ordinal_including_header_separator': ordinal, 'source_row_role': role,
            'source_row_markup_original': raw, 'source_row_span': span(text, cursor, cursor + len(raw)), 'source_row_has_trailing_pipe_original': trailing,
            'source_following_line_ending_original': line[len(raw):], 'source_cells_original_in_order': cells}); cursor += len(line)
    if cursor != b or len(rows) != boundary['original_data_rows'] + 2:
        raise ValueError('Retain all original data rows, header, separator and source line endings')
    return {'source_table_role': boundary['kind'], 'source_table_span': s, 'source_rows_original_in_order': rows}


def structured_system_article(text, holds, boundaries, table_boundaries, heading_boundaries=()):
    if holds: raise ValueError('No quote/code/comment exclusion was reviewed in this exact source subset')
    blocks = original_blocks(text); available = set(blocks); lists = {}; tables = {}; consumed_lists = set(); consumed_tables = set()
    for boundary in boundaries:
        s = boundary['source_span']; key = (s['unicode_start'], s['unicode_end'])
        if key not in available or key in lists or span(text, *key) != s: raise ValueError('Keep each complete reviewed original list once')
        lists[key] = boundary
    for boundary in table_boundaries:
        s = boundary['source_span']; key = (s['unicode_start'], s['unicode_end'])
        if key not in available or key in tables or key in lists: raise ValueError('Keep a distinct complete original language table block')
        tables[key] = boundary
    adjacent = {}; consumed_headings = set()
    for boundary in heading_boundaries:
        s = boundary['source_block_span']; key = (s['unicode_start'], s['unicode_end'])
        if key not in available or key in adjacent or span(text,*key) != s: raise ValueError('Keep one complete original adjacent heading/body block')
        hs = boundary['source_heading_span']; ps = boundary['source_following_unblanked_complete_prose_span']
        ha,hb,pa,pb = hs['unicode_start'],hs['unicode_end'],ps['unicode_start'],ps['unicode_end']
        if ha != key[0] or pb != key[1] or text[hb:pa] not in ('\n','\r\n') or span(text,ha,hb) != hs or span(text,pa,pb) != ps:
            raise ValueError('Adjacent source heading and complete prose require exact contiguous original spans')
        if text[ha:hb] != '#' * boundary['source_heading_level'] + ' ' + boundary['source_heading_title_markup_original'] or not text[pa:pb].strip() or '\n' in text[pa:pb]:
            raise ValueError('Only the pinned single-line original heading/paragraph boundary is reviewed')
        adjacent[key] = boundary
    figures = list(re.finditer(r'<figure>[\s\S]*?</figure>', text)); prose = []; headings = []; original_lists = []; original_tables = []
    for a, b in blocks:
        raw = text[a:b]
        if any(a < f.end() and f.start() < b for f in figures): continue
        h = re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)', raw)
        if (a,b) in adjacent:
            row = adjacent[a,b]; hs = row['source_heading_span']; ps = row['source_following_unblanked_complete_prose_span']
            headings.append({'level':row['source_heading_level'],'title_markup_original':row['source_heading_title_markup_original'],'source_span':hs})
            prose.append({'source_span':ps,'decoded_source_text_original':text[ps['unicode_start']:ps['unicode_end']]}); consumed_headings.add((a,b))
        elif (a, b) in lists:
            original_lists.append(original_mixed_list(text, a, b, lists[a,b])); consumed_lists.add((a,b))
        elif (a,b) in tables:
            original_tables.append(original_language_table(text, tables[a,b])); consumed_tables.add((a,b))
        elif h:
            headings.append({'level': len(h[1]), 'title_markup_original': h[2], 'source_span': span(text, a,b)})
        elif raw.startswith(('<', '>', '[//]:', '```', '{%', '![', '|', '#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )', raw) or '![' in raw:
            raise ValueError('Unreviewed list/table/quote/code/comment/media cannot become original prose')
        else:
            prose.append({'source_span': span(text, a,b), 'decoded_source_text_original': raw})
    if set(lists) != consumed_lists or set(tables) != consumed_tables or set(adjacent) != consumed_headings: raise ValueError('Every reviewed original source structure must be consumed exactly once')
    return prose, headings, [original_figure(text, f) for f in figures], original_lists, original_tables
