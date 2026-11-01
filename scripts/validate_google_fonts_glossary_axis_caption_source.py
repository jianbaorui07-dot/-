"""Independent exact cursor reconstruction of raw caption HTML anchors."""


def caption_anchors(caption):
    if caption is None or '<a ' not in caption:
        return []
    cursor = 0; result = []
    while True:
        a = caption.find('<a ', cursor)
        if a < 0:
            break
        opening = '<a href="'; assert caption[a:].startswith(opening)
        u = a + len(opening); v = caption.index('">', u); n = v + 2; end_name = caption.index('</a>', n); b = end_name + 4
        url, name = caption[u:v], caption[n:end_name]
        assert url and name and not any(c in url for c in '"<>') and '<' not in name and '>' not in name
        result.append({'source_anchor_ordinal': len(result), 'source_anchor_original_markup': caption[a:b], 'anchor_start': a, 'anchor_end': b,
                       'source_caption_prefix_original': caption[:a], 'name_original': name, 'name_start': n, 'name_end': end_name,
                       'source_URL_original': url, 'URL_start': u, 'URL_end': v, 'comma_group_or_nested_name_semantics_inferred': False})
        cursor = b
    assert 1 <= len(result) <= 8
    return result
