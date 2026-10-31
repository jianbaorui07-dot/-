"""Literal textproto fields and Markdown blocks; no source code, directives or assets execute."""
import json
import re
from distill_rico_annotation_metadata import digest
from distill_uswds_type_spacing import span


def literal_fields(body, whole=None, base=0):
    whole = body if whole is None else whole; fields = []; cursor = base; ordinals = {}
    for line in body.splitlines(keepends=True):
        value = line.rstrip('\r\n')
        if value.strip():
            match = re.fullmatch(r'[ \t]*([a-z_][a-z0-9_]*):[ \t]+("(?:[^"\\]|\\.)*")[ \t]*', value)
            if match is None:
                raise ValueError('Only reviewed literal textproto string fields are supported')
            name = match[1]; decoded = json.loads(match[2]); ordinal = ordinals.get(name, 0); ordinals[name] = ordinal + 1
            fields.append({'source_field_original': name, 'source_field_occurrence_ordinal': ordinal,
                'decoded_value_original': decoded, 'source_lexeme_original': match[2], 'source_storage_kind': 'textproto_string',
                'source_value_span': span(whole, cursor + match.start(2), cursor + match.end(2)),
                'source_field_span': span(whole, cursor, cursor + len(value))})
        cursor += len(line)
    return fields


def contributor_blocks(text):
    blocks = []; cursor = 0
    for match in re.finditer(r'(?m)^contributors \{\n([\s\S]*?)^\}(?:\n|$)', text):
        if text[cursor:match.start()].strip():
            raise ValueError('Unreviewed contributor registry structure')
        fields = literal_fields(match[1], text, match.start(1))
        names = [f['decoded_value_original'] for f in fields if f['source_field_original'] == 'name']
        if len(names) != 1 or names[0] == '':
            raise ValueError('A source contributor needs exactly one original nonempty name')
        blocks.append({'source_name_original': names[0], 'source_fields_original': fields,
            'source_block_span': span(text, match.start(), match.end())}); cursor = match.end()
    if text[cursor:].strip() or len({b['source_name_original'] for b in blocks}) != len(blocks):
        raise ValueError('Unreviewed tail or ambiguous repeated source contributor name')
    return blocks


def block_intervals(text):
    """Complete blank-line-delimited source blocks, preserving interior whitespace/newlines."""
    result = []; cursor = 0
    boundaries = [(m.start(), m.end()) for m in re.finditer(r'\n[ \t]*\n', text)] + [(len(text), len(text))]
    for end, following in boundaries:
        a, b = cursor, end
        while a < b and text[a] in '\r\n':
            a += 1
        while b > a and text[b - 1] in '\r\n':
            b -= 1
        if text[a:b].strip():
            result.append((a, b))
        cursor = following
    return result


def article_structure(text, holds):
    figures = list(re.finditer(r'<figure>[\s\S]*?</figure>', text)); headings = []; prose = []; citations = []
    for figure in figures:
        if any(figure.start() < h['unicode_end'] and h['unicode_start'] < figure.end() for h in holds):
            raise ValueError('Source figure and pinned exclusion overlap')
    for a, b in block_intervals(text):
        original = text[a:b]
        if any(a < h['unicode_end'] and h['unicode_start'] < b for h in holds) or any(a < f.end() and f.start() < b for f in figures):
            continue
        heading = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', original)
        if heading:
            headings.append({'level': len(heading[1]), 'title_markup_original': heading[2], 'source_span': span(text, a, b)})
        elif original.startswith('- '):
            if not all(line.startswith('- ') for line in original.splitlines()):
                raise ValueError('Unreviewed source resource-list nesting')
            citations.append({'source_span': span(text, a, b), 'source_list_markup_original': original})
        elif original.startswith(('<', '>', '[//]:', '```', '{%')):
            raise ValueError('Unreviewed HTML/code/quote/comment cannot become original prose')
        else:
            prose.append({'source_span': span(text, a, b), 'decoded_source_text_original': original})
    return prose, headings, figures, citations


def heading_context(headings, position):
    stack = []
    for heading in headings:
        if heading['source_span']['unicode_start'] >= position:
            break
        while stack and stack[-1]['level'] >= heading['level']:
            stack.pop()
        stack.append(heading)
    return stack


def figure_text(text, match):
    raw = match.group(); images = list(re.finditer(r'!\[([^\]\n]*)\]\(([^()\s]+)\)', raw))
    if len(images) != 1:
        raise ValueError('Reviewed figure requires one literal relative image reference and original alt text')
    image = images[0]; captions = list(re.finditer(r'<figcaption>([\s\S]*?)</figcaption>', raw))
    if len(captions) > 1 or raw.count('<figcaption>') != len(captions):
        raise ValueError('Unreviewed figure-caption structure')
    target = image[2]
    if not re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg', target):
        raise ValueError('Only inert source-relative SVG path metadata is reviewed; never open it')
    result = {'source_figure_span': span(text, match.start(), match.end()), 'image_path_original': target,
        'image_path_source_span': span(text, match.start() + image.start(2), match.start() + image.end(2)),
        'source_alt_text_original': image[1], 'source_alt_span': span(text, match.start() + image.start(1), match.start() + image.end(1)),
        'source_caption_text_original': None, 'source_caption_span': None}
    if captions:
        caption = captions[0]; result['source_caption_text_original'] = caption[1]
        result['source_caption_span'] = span(text, match.start() + caption.start(1), match.start() + caption.end(1))
    return result


def paired_heading(text, heading):
    s = heading['source_span']; raw = text[s['unicode_start']:s['unicode_end']]
    links = list(re.finditer(r'\[([^\]\n]+)\]\(([^()\s]+)\)', raw))
    if len(links) != 2:
        return None
    if raw[links[0].end():links[1].start()] != ' & ':
        raise ValueError('Only explicit two-name ampersand example headings are pairing annotations')
    return {'source_heading_span': s, 'source_names_and_urls_original': [{'name_original': h[1], 'url_original': h[2],
        'name_source_span': span(text, s['unicode_start'] + h.start(1), s['unicode_start'] + h.end(1)),
        'url_source_span': span(text, s['unicode_start'] + h.start(2), s['unicode_start'] + h.end(2))} for h in links],
        'attribution_suffix_original': raw[links[-1].end():]}


def source_ref(manifest, file, row, identity='sample_id'):
    from pathlib import Path
    return {'source_manifest': manifest, 'path': str(Path(manifest).parent / file), 'record_id': row[identity], 'record_sha256': digest(row)}


def asset_path(content_path, relative):
    from pathlib import PurePosixPath
    if not content_path.startswith('cc-by-sa/knowledge/modules/') or not content_path.endswith('/content.md') or not re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg', relative):
        raise ValueError('Unreviewed source-relative image locator; never open or execute it')
    return str(PurePosixPath(content_path).parent / relative)
