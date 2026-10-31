"""Bounded source-only Markdown image/list parsing; no asset or source instruction runs."""
import re

from google_fonts_knowledge_source import block_intervals, figure_text
from distill_uswds_type_spacing import span

IMAGE = r'!\[([^\]\n]*)\]\((images/[a-zA-Z0-9._-]+\.svg)\)'
LIST_ROLES = {'literal_source_reliability_checklist', 'literal_internal_article_reference_list'}


def standalone_image(text, a, b):
    match = re.fullmatch(IMAGE, text[a:b])
    if match is None:
        raise ValueError('Only an entire inert relative SVG Markdown image block is reviewed')
    return {'source_figure_span': span(text, a, b), 'source_reference_syntax_original': 'standalone_markdown_image',
        'image_path_original': match[2], 'image_path_source_span': span(text, a + match.start(2), a + match.end(2)),
        'source_alt_text_original': match[1], 'source_alt_span': span(text, a + match.start(1), a + match.end(1)),
        'source_caption_text_original': None, 'source_caption_span': None}


def literal_list(text, a, b, role):
    if role not in LIST_ROLES:
        raise ValueError('Unreviewed source list role; never guess external resources from a bullet')
    original = text[a:b]; cursor = a; items = []
    for ordinal, line in enumerate(original.splitlines(keepends=True)):
        raw = line.rstrip('\r\n')
        if not raw.startswith('- ') or not raw[2:].strip() or raw.startswith('- - '):
            raise ValueError('Only complete nonempty top-level source list items are reviewed')
        items.append({'source_item_ordinal': ordinal, 'source_item_markup_original': raw,
            'source_item_span': span(text, cursor, cursor + len(raw)),
            'source_item_text_span': span(text, cursor + 2, cursor + len(raw))})
        cursor += len(line)
    if not items or cursor != b:
        raise ValueError('Unreviewed list boundary')
    return {'source_list_role': role, 'source_span': span(text, a, b),
        'source_list_markup_original': original, 'source_items_original_in_order': items}


def article_structure_mixed(text, holds, reviewed_boundaries):
    blocks = block_intervals(text); block_set = set(blocks); consumed = set()
    for h in holds:
        a, b = h['unicode_start'], h['unicode_end']
        if (a, b) not in block_set or span(text, a, b) != h:
            raise ValueError('Quote/comment exclusion must preserve its complete original paragraph block')
    boundaries = {}
    for item in reviewed_boundaries:
        s = item['source_span']; key = (s['unicode_start'], s['unicode_end'])
        if key not in block_set or span(text, *key) != s or key in boundaries:
            raise ValueError('Reviewed standalone-image/list source boundary differs or repeats')
        boundaries[key] = item['kind']
    figures = list(re.finditer(r'<figure>[\s\S]*?</figure>', text)); images = []; prose = []; headings = []; lists = []
    for f in figures:
        if any(f.start() < h['unicode_end'] and h['unicode_start'] < f.end() for h in holds):
            raise ValueError('A source figure cannot overlap a held complete paragraph')
        images.append({**figure_text(text, f), 'source_reference_syntax_original': 'html_figure'})
    for a, b in blocks:
        raw = text[a:b]
        if any(a < h['unicode_end'] and h['unicode_start'] < b for h in holds) or any(a < f.end() and f.start() < b for f in figures):
            continue
        role = boundaries.get((a, b)); heading = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', raw)
        if raw.startswith('!['):
            if role != 'standalone_markdown_image_only_not_original_prose':
                raise ValueError('Unreviewed standalone source image must not enter original prose')
            images.append(standalone_image(text, a, b)); consumed.add((a, b))
        elif raw.startswith('- '):
            lists.append(literal_list(text, a, b, role)); consumed.add((a, b))
        elif role is not None:
            raise ValueError('Reviewed image/list is not present at its exact source interval')
        elif heading:
            headings.append({'level': len(heading[1]), 'title_markup_original': heading[2], 'source_span': span(text, a, b)})
        elif raw.startswith(('<', '>', '[//]:', '```', '{%')) or '![' in raw:
            raise ValueError('Unsupported markup/quote/comment/image cannot become original prose')
        else:
            prose.append({'source_span': span(text, a, b), 'decoded_source_text_original': raw})
    if consumed != set(boundaries):
        raise ValueError('All reviewed additional grammar intervals must be consumed exactly once')
    return prose, headings, sorted(images, key=lambda r: r['source_figure_span']['unicode_start']), lists
