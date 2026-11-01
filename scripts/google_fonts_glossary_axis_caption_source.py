"""Literal HTML caption anchors; names and URLs remain unnormalized source data."""
import re


def caption_anchors(caption):
    if caption is None or '<a ' not in caption:
        return []
    matches = list(re.finditer(r'<a href="([^"<>]+)">([^<>]+)</a>', caption))
    if not matches or len(matches) != caption.count('<a ') or len(matches) > 8:
        raise ValueError('Unqualified caption anchor syntax or count')
    result = []
    for i, m in enumerate(matches):
        result.append({'source_anchor_ordinal': i, 'source_anchor_original_markup': m.group(), 'anchor_start': m.start(), 'anchor_end': m.end(),
                       'source_caption_prefix_original': caption[:m.start()], 'name_original': m[2], 'name_start': m.start(2), 'name_end': m.end(2),
                       'source_URL_original': m[1], 'URL_start': m.start(1), 'URL_end': m.end(1),
                       'comma_group_or_nested_name_semantics_inferred': False})
    return result
