"""Original CRLF/LF paragraph boundaries, source-indented lists and inert image references."""
import re

from distill_uswds_type_spacing import span

LIST_MARKERS = {
    'four_section_nested_typeface_checklist': ['1.', '2.', '3.', '4.'],
    'three_layer_font_construction_framework': ['*'] * 3,
    'three_original_form_model_names': ['*'] * 3,
    'seven_step_author_pairing_procedure': [str(i) + '.' for i in range(1, 8)],
}


def original_blocks(text):
    """Never normalize source newlines before computing Unicode and UTF-8 source spans."""
    if '\r' in text.replace('\r\n', ''):
        raise ValueError('Unreviewed bare carriage return')
    result = []; cursor = 0
    for match in list(re.finditer(r'\r?\n[ \t]*\r?\n', text)) + [None]:
        end = match.start() if match else len(text); a, b = cursor, end
        while a < b and text[a] in '\r\n': a += 1
        while b > a and text[b - 1] in '\r\n': b -= 1
        if text[a:b].strip(): result.append((a, b))
        cursor = match.end() if match else len(text)
    return result


def original_list(text, a, b, role):
    if role not in LIST_MARKERS:
        raise ValueError('Unreviewed original checklist/framework/procedure list')
    raw = text[a:b]; items = []; cursor = a; parent = None; top_markers = []
    for ordinal, line in enumerate(raw.splitlines(keepends=True)):
        value = line.rstrip('\r\n'); match = re.fullmatch(r'( *)([0-9]+\.|[-*]) ([^\r\n]+)', value)
        if match is None or not match[3].strip():
            raise ValueError('Unreviewed original item grammar or empty source item')
        indentation = len(match[1]); marker = match[2]
        if indentation == 0:
            parent_id = None; parent = ordinal; top_markers.append(marker)
        elif indentation == 4 and marker == '-' and parent is not None and role == 'four_section_nested_typeface_checklist':
            parent_id = parent
        else:
            raise ValueError('Only the reviewed one-level source indentation hierarchy is supported')
        items.append({'source_item_ordinal': ordinal, 'source_item_markup_original': value,
            'source_indentation_spaces_original': indentation, 'source_marker_lexeme_original': marker,
            'source_explicit_number_original': marker[:-1] if marker.endswith('.') else None,
            'source_parent_item_ordinal_from_indentation': parent_id,
            'source_item_span': span(text, cursor, cursor + len(value)),
            'source_item_text_span': span(text, cursor + match.start(3), cursor + match.end(3)),
            'source_following_line_ending_original': line[len(value):]})
        cursor += len(line)
    if cursor != b or top_markers != LIST_MARKERS[role]:
        raise ValueError('Preserve the exact reviewed source list order and explicit marker sequence')
    return {'source_list_role': role, 'source_span': span(text, a, b), 'source_list_markup_original': raw,
        'source_items_original_in_order': items, 'source_nesting_is_indentation_only_not_inferred_semantics': True}


def original_figure(text, figure):
    raw = figure.group(); images = list(re.finditer(r'!\[([^\]\r\n]*)\]\((images/[a-zA-Z0-9._-]+\.(?:svg|jpg))\)', raw))
    captions = list(re.finditer(r'<figcaption>([\s\S]*?)</figcaption>', raw))
    if len(images) != 1 or len(captions) > 1 or raw.count('<figcaption>') != len(captions):
        raise ValueError('Reviewed figure requires one inert relative SVG/JPG reference and at most one literal caption')
    image = images[0]; start = figure.start()
    row = {'source_figure_span': span(text, figure.start(), figure.end()), 'source_reference_syntax_original': 'html_figure',
        'image_path_original': image[2], 'image_path_source_span': span(text, start + image.start(2), start + image.end(2)),
        'source_alt_text_original': image[1], 'source_alt_span': span(text, start + image.start(1), start + image.end(1)),
        'source_caption_text_original': None, 'source_caption_span': None}
    if captions:
        cap = captions[0]; row['source_caption_text_original'] = cap[1]
        row['source_caption_span'] = span(text, start + cap.start(1), start + cap.end(1))
    return row


def source_asset_path(content_path, relative):
    from pathlib import PurePosixPath
    if not content_path.startswith('cc-by-sa/knowledge/modules/') or not content_path.endswith('/content.md') or not re.fullmatch(r'images/[a-zA-Z0-9._-]+\.(?:svg|jpg)', relative):
        raise ValueError('Only an inert full source-relative SVG/JPG path is reviewed')
    return str(PurePosixPath(content_path).parent / relative)


def structured_article(text, holds, reviewed_boundaries):
    blocks = original_blocks(text); block_set = set(blocks); approved = {}; consumed = set()
    for h in holds:
        key = (h['unicode_start'], h['unicode_end'])
        if key not in block_set or span(text, *key) != h:
            raise ValueError('Book quote is an exact complete original source block')
    for boundary in reviewed_boundaries:
        s = boundary['source_span']; key = (s['unicode_start'], s['unicode_end'])
        if key in approved or key not in block_set or span(text, *key) != s or boundary['kind'] not in LIST_MARKERS:
            raise ValueError('Reviewed original list source interval differs or repeats')
        approved[key] = boundary['kind']
    figures = list(re.finditer(r'<figure>[\s\S]*?</figure>', text)); prose = []; headings = []; lists = []
    for figure in figures:
        if any(figure.start() < h['unicode_end'] and h['unicode_start'] < figure.end() for h in holds):
            raise ValueError('Source quote exclusion cannot overlap a figure')
    for a, b in blocks:
        raw = text[a:b]
        if any(a < h['unicode_end'] and h['unicode_start'] < b for h in holds) or any(a < f.end() and f.start() < b for f in figures): continue
        heading = re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)', raw)
        if (a, b) in approved:
            lists.append(original_list(text, a, b, approved[a, b])); consumed.add((a, b))
        elif heading:
            headings.append({'level': len(heading[1]), 'title_markup_original': heading[2], 'source_span': span(text, a, b)})
        elif raw.startswith(('<', '>', '[//]:', '```', '{%', '![')) or re.match(r'(?:[0-9]+\. |[-*] )', raw) or '![' in raw:
            raise ValueError('Unreviewed code/quote/markup/image/list must not become original prose')
        else:
            prose.append({'source_span': span(text, a, b), 'decoded_source_text_original': raw})
    if consumed != set(approved): raise ValueError('Every reviewed list interval must be consumed exactly once')
    return prose, headings, [original_figure(text, f) for f in figures], lists
