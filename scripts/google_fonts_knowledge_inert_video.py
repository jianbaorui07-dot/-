"""Literal inert MP4 tag/caption metadata and explicit quote holds; no media is requested or run."""
import re

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks

BODY_HOLD = 'provenance_only_complete_paragraph_containing_external_attributed_inline_quotation'
CAPTION_HOLD = 'provenance_only_attributed_interview_caption_inside_inert_video_figure'


def video_attributes(text, tag):
    raw = tag.group(); open_end = raw.index('>')
    if raw[open_end:] != '></video>':
        raise ValueError('Only an empty source video tag is supported as inert metadata')
    attributes = raw[len('<video'):open_end]; cursor = 0; result = []
    pattern = re.compile(r'[ \t]+([a-z][a-z0-9_-]*)(?:=("[^"\r\n]*"))?')
    for match in pattern.finditer(attributes):
        if match.start() != cursor:
            raise ValueError('Unreviewed source HTML attribute lexeme')
        name = match[1]; quoted = match[2]; value = None if quoted is None else quoted[1:-1]
        offset = tag.start() + len('<video')
        result.append({'source_attribute_name_original': name, 'source_attribute_occurrence_ordinal': 0,
            'decoded_value_original': value, 'source_value_lexeme_original': quoted,
            'source_lexeme_original': attributes[match.start(1):match.end()],
            'source_storage_kind': 'html_boolean_attribute_presence' if quoted is None else 'html_quoted_attribute',
            'source_attribute_span': span(text, offset + match.start(1), offset + match.end()),
            'source_value_span': None if quoted is None else span(text, offset + match.start(2), offset + match.end(2))})
        cursor = match.end()
    if cursor != len(attributes) or [r['source_attribute_name_original'] for r in result] != ['autoplay', 'muted', 'src', 'type']:
        raise ValueError('Preserve exactly the reviewed four original attribute names/order without execution')
    if result[0]['decoded_value_original'] is not None or result[1]['decoded_value_original'] is not None or result[3]['decoded_value_original'] != 'video/mp4':
        raise ValueError('Source boolean attributes and MIME declaration differ')
    if not re.fullmatch(r'images/web-fonts[2-5]\.mp4', result[2]['decoded_value_original'] or ''):
        raise ValueError('Only the four reviewed relative MP4 source paths are metadata; never open them')
    return result


def video_figure(text, match, boundary, caption_holds):
    s = boundary['source_span']
    if span(text, match.start(), match.end()) != s:
        raise ValueError('Reviewed inert video figure source boundary differs')
    raw = match.group(); tags = list(re.finditer(r'<video\b[^>]*></video>', raw))
    if len(tags) != 1 or '<figcaption' in raw or '![' in raw:
        raise ValueError('One reviewed video tag and emphasized source caption are required')
    local = tags[0]
    # Re-match on the full source so attribute offsets preserve exact Unicode/UTF-8 positions.
    tag = next(t for t in re.finditer(r'<video\b[^>]*></video>', text) if t.start() == match.start() + local.start())
    attributes = video_attributes(text, tag); cs = boundary['source_caption_block_span']; a, b = cs['unicode_start'], cs['unicode_end']
    caption = text[a:b]
    if not (match.start() < a < b < match.end()) or span(text, a, b) != cs or not (caption.startswith('*') and caption.endswith('*')):
        raise ValueError('Original complete emphasized video caption block differs or is absent')
    allowed_blocks = [raw[x:y] for x, y in original_blocks(raw)]
    if len(allowed_blocks) != 4 or allowed_blocks[0] != '<figure>' or allowed_blocks[1] != tag.group() or allowed_blocks[2] != caption or allowed_blocks[3] != '</figure>':
        raise ValueError('Unreviewed text inside the inert source video figure')
    held = [h for h in caption_holds if h['source_span'] == cs]
    if len(held) > 1 or bool(held) != boundary['source_caption_quoted_attribution_held']:
        raise ValueError('Caption presence and source quote withholding are distinct')
    if boundary['source_video_tag_span'] != span(text, tag.start(), tag.end()) or boundary['source_video_path_original'] != attributes[2]['decoded_value_original']:
        raise ValueError('Original source tag/path differs from the pinned review boundary')
    return {'source_figure_span': s, 'source_video_tag_span': span(text, tag.start(), tag.end()),
        'source_video_attributes_original_in_order': attributes, 'source_video_path_original': attributes[2]['decoded_value_original'],
        'source_caption_presence_original': True, 'source_caption_block_span': cs,
        'source_caption_status': 'present_external_attribution_text_held' if held else 'present_original_text_kept',
        'source_caption_markup_original': None if held else caption,
        'source_caption_hold_scope': CAPTION_HOLD if held else None,
        'source_video_requested_played_or_transcribed': False, 'source_html_or_caption_links_executed': False}


def structured_web_guide(text, holds, boundaries, publication_alias):
    blocks = original_blocks(text); block_set = set(blocks); body_holds = []; caption_holds = []
    for h in holds:
        s = h['source_span']; key = (s['unicode_start'], s['unicode_end'])
        if key not in block_set or span(text, *key) != s or h['scope'] not in (BODY_HOLD, CAPTION_HOLD):
            raise ValueError('Every reviewed quote hold preserves a complete source block and explicit use scope')
        (body_holds if h['scope'] == BODY_HOLD else caption_holds).append(h)
    figures = list(re.finditer(r'<figure>[\s\S]*?</figure>', text)); media = []; used = set(); used_caption_holds = []
    for f in figures:
        selected = [x for x in boundaries if x['source_span'] == span(text, f.start(), f.end())]
        if len(selected) != 1 or selected[0]['kind'] != 'inert_relative_mp4_video_figure_with_original_emphasized_markdown_caption':
            raise ValueError('Every video source figure has one reviewed exact metadata boundary')
        if any(f.start() < h['source_span']['unicode_end'] and h['source_span']['unicode_start'] < f.end() for h in body_holds):
            raise ValueError('Body-quote exclusion cannot overlap a video figure')
        media.append(video_figure(text, f, selected[0], caption_holds)); used.add(selected[0]['source_span']['unicode_start'])
        used_caption_holds.extend(h for h in caption_holds if h['source_span'] == selected[0]['source_caption_block_span'])
    if len(used) != len(boundaries) or len(used_caption_holds) != len(caption_holds):
        raise ValueError('All reviewed video/caption quote intervals must be accounted for exactly once')
    prose = []; headings = []; publications = []
    for a, b in blocks:
        raw = text[a:b]
        if any(a < h['source_span']['unicode_end'] and h['source_span']['unicode_start'] < b for h in body_holds) or any(a < f.end() and f.start() < b for f in figures): continue
        heading = re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)', raw)
        alias = re.fullmatch(r'This guide was originally published on \[([^\]]+)\]\((https://[^()\s]+)\)\.', raw)
        if alias:
            if alias[1] != 'Google Design' or alias[2] != publication_alias:
                raise ValueError('Only the explicitly stated original publication alias is reviewed')
            publications.append({'source_span': span(text, a, b), 'source_publication_notice_markup_original': raw,
                'source_publication_name_original': alias[1], 'source_publication_url_original': alias[2],
                'source_publication_url_span': span(text, a + alias.start(2), a + alias.end(2))})
        elif heading:
            headings.append({'level': len(heading[1]), 'title_markup_original': heading[2], 'source_span': span(text, a, b)})
        elif raw.startswith(('<', '>', '[//]:', '```', '{%', '![')) or re.match(r'(?:[0-9]+\. |[-*] )', raw) or '![' in raw:
            raise ValueError('Unreviewed media/quote/markup/list cannot enter original author prose')
        else:
            prose.append({'source_span': span(text, a, b), 'decoded_source_text_original': raw})
    if len(publications) != 1:
        raise ValueError('Keep the one original publication notice as provenance rather than aesthetic prose')
    return prose, headings, media, publications
