"""Independent literal caption cursor reconstruction with grouped-name boundaries."""

from validate_google_fonts_glossary_increment_source import body_parts


def named_caption_anchors(caption):
    if caption is None or not caption.startswith(('Typeface: ', 'Typefaces: ')):
        return []
    if caption.startswith('Typefaces: '):
        prefix = 'Typefaces: '
        labels = [('EB Garamond', 'https://fonts.google.com/specimen/EB+Garamond'),
                  ('Roboto Slab', 'https://fonts.google.com/specimen/Roboto+Slab'),
                  ('Comfortaa', 'https://fonts.google.com/specimen/Comfortaa'),
                  ('Open Sans', 'https://fonts.google.com/specimen/Open+Sans'),
                  ('Noto Serif, Noto Sans', 'https://fonts.google.com/noto/fonts')]
    else:
        prefix = 'Typeface: '
        labels = [('Fira Sans', 'https://fonts.google.com/specimen/Fira+Sans'),
                  ('EB Garamond', 'https://fonts.google.com/specimen/EB+Garamond'),
                  ('Roboto Slab', 'https://fonts.google.com/specimen/Roboto+Slab'),
                  ('Comfortaa', 'https://fonts.google.com/specimen/Comfortaa')]
    cursor = len(prefix)
    result = []
    for ordinal, (label, url) in enumerate(labels):
        start = cursor
        opening = '<a href="'
        assert caption[cursor:].startswith(opening + url + '">' + label + '</a>')
        url_start = cursor + len(opening)
        group_start = url_start + len(url) + 2
        group_end = group_start + len(label)
        end = group_end + len('</a>')
        if label == 'Noto Serif, Noto Sans':
            parts = [{'source_declared_name_ordinal': 0, 'name_original': 'Noto Serif', 'name_start': group_start, 'name_end': group_start + 10},
                     {'source_declared_name_ordinal': 1, 'name_original': 'Noto Sans', 'name_start': group_start + 12, 'name_end': group_end}]
            separators = [{'source_separator_original': ', ', 'separator_start': group_start + 10, 'separator_end': group_start + 12}]
            assert caption[group_start + 10:group_start + 12] == ', '
        else:
            parts = [{'source_declared_name_ordinal': 0, 'name_original': label, 'name_start': group_start, 'name_end': group_end}]
            separators = []
        result.append({'source_caption_prefix_original': prefix, 'source_anchor_ordinal': ordinal,
                       'source_anchor_original_markup': caption[start:end], 'anchor_start': start, 'anchor_end': end,
                       'source_group_label_original': label, 'group_label_start': group_start, 'group_label_end': group_end,
                       'source_URL_original': url, 'URL_start': url_start, 'URL_end': url_start + len(url),
                       'source_declared_names_original_in_order': parts, 'source_name_separators_original': separators,
                       'explicit_comma_list_parsed_without_URL_guess_or_fuzzy_name_alias': len(parts) == 2})
        cursor = end
        if ordinal < len(labels) - 1:
            assert caption[cursor:cursor + 2] == ', '
            cursor += 2
    assert cursor == len(caption)
    return result
