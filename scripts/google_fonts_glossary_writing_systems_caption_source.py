"""Closed literal caption anchors and explicit comma-list name spans, without URL inference."""
import re

from google_fonts_glossary_increment_source import checked_body_parts

CAPTIONS = [
    ('Typefaces: ', [('EB Garamond', 'https://fonts.google.com/specimen/EB+Garamond'),
                    ('Roboto Slab', 'https://fonts.google.com/specimen/Roboto+Slab'),
                    ('Comfortaa', 'https://fonts.google.com/specimen/Comfortaa'),
                    ('Open Sans', 'https://fonts.google.com/specimen/Open+Sans'),
                    ('Noto Serif, Noto Sans', 'https://fonts.google.com/noto/fonts')]),
    ('Typeface: ', [('Fira Sans', 'https://fonts.google.com/specimen/Fira+Sans'),
                   ('EB Garamond', 'https://fonts.google.com/specimen/EB+Garamond'),
                   ('Roboto Slab', 'https://fonts.google.com/specimen/Roboto+Slab'),
                   ('Comfortaa', 'https://fonts.google.com/specimen/Comfortaa')]),
]


def named_caption_anchors(caption):
    if caption is None or not caption.startswith(('Typeface: ', 'Typefaces: ')):
        return []
    matches = [(prefix, labels) for prefix, labels in CAPTIONS
               if caption == prefix + ', '.join('<a href="' + url + '">' + label + '</a>' for label, url in labels)]
    if len(matches) != 1:
        raise ValueError('Unreviewed literal named caption, prefix, grouping, order or URL')
    prefix, labels = matches[0]
    anchors = []
    for ordinal, match in enumerate(re.finditer(r'<a href="([^"]+)">([^<>]+)</a>', caption)):
        names = match[2].split(', ') if match[2] == 'Noto Serif, Noto Sans' else [match[2]]
        parts = []
        separators = []
        cursor = match.start(2)
        for index, name in enumerate(names):
            parts.append({'source_declared_name_ordinal': index, 'name_original': name, 'name_start': cursor, 'name_end': cursor + len(name)})
            cursor += len(name)
            if index < len(names) - 1:
                separators.append({'source_separator_original': ', ', 'separator_start': cursor, 'separator_end': cursor + 2})
                cursor += 2
        if cursor != match.end(2) or (match[2], match[1]) != labels[ordinal]:
            raise ValueError('Name-group parsing changed original text')
        anchors.append({'source_caption_prefix_original': prefix, 'source_anchor_ordinal': ordinal,
                        'source_anchor_original_markup': match.group(), 'anchor_start': match.start(), 'anchor_end': match.end(),
                        'source_group_label_original': match[2], 'group_label_start': match.start(2), 'group_label_end': match.end(2),
                        'source_URL_original': match[1], 'URL_start': match.start(1), 'URL_end': match.end(1),
                        'source_declared_names_original_in_order': parts, 'source_name_separators_original': separators,
                        'explicit_comma_list_parsed_without_URL_guess_or_fuzzy_name_alias': len(names) == 2})
    return anchors
