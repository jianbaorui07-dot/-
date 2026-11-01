"""Closed original work credits and customized-logo caption anchor, without identity inference."""
import re
from google_fonts_glossary_increment_source import checked_body_parts

LOGO_CAPTION = '1 shows the full logo: a unique lockup of the logomark and logotype for a fictional brand, created using a customized version of <a href="https://fonts.google.com/specimen/Anybody">Anybody</a>. 2 shows the isolated logomark, suitable for use on social media avatars. 3 shows a logotype with a different arrangement to the one in the main logo, intended to be used when the logomark is absent. Note that the customized diacritics remain—this is not merely the brand name typed out in that font.'
CREDITS = [
    ('\n\nCalligraphy by [Mara Zepeda](http://www.neithersnow.com)\n\n', 'Calligraphy', 'Mara Zepeda', 'http://www.neithersnow.com'),
    ('\n\nLettering by [Jessica Hische](https://www.jessicahische.is)\n', 'Lettering', 'Jessica Hische', 'https://www.jessicahische.is'),
]


def named_caption_anchors(caption):
    if caption is None or '<a ' not in caption:
        return []
    if caption != LOGO_CAPTION:
        raise ValueError('Unreviewed embedded font-caption context')
    match = re.search(r'<a href="([^"]+)">([^<>]+)</a>', caption)
    assert match and (match[1], match[2]) == ('https://fonts.google.com/specimen/Anybody', 'Anybody')
    return [{'source_caption_prefix_original': caption[:match.start()], 'source_anchor_ordinal': 0,
             'source_anchor_original_markup': match.group(), 'anchor_start': match.start(), 'anchor_end': match.end(),
             'source_group_label_original': match[2], 'group_label_start': match.start(2), 'group_label_end': match.end(2),
             'source_URL_original': match[1], 'URL_start': match.start(1), 'URL_end': match.end(1),
             'source_declared_names_original_in_order': [{'source_declared_name_ordinal': 0, 'name_original': match[2], 'name_start': match.start(2), 'name_end': match.end(2)}],
             'source_name_separators_original': [], 'explicit_comma_list_parsed_without_URL_guess_or_fuzzy_name_alias': False}]


def original_work_credit(caption):
    if caption is None or ' by [' not in caption:
        return None
    matches = [r for r in CREDITS if r[0] == caption]
    if len(matches) != 1:
        raise ValueError('Unreviewed original work-credit markup or margins')
    original, work, name, url = matches[0]
    match = re.search(r'([^\n]+) by \[([^\]]+)\]\(([^()]+)\)', original)
    assert match and (match[1], match[2], match[3]) == (work, name, url)
    return {'original_credit_markup': match.group(), 'credit_start': match.start(), 'credit_end': match.end(),
            'work_kind_original': work, 'person_name_original': name, 'person_name_start': match.start(2), 'person_name_end': match.end(2),
            'person_URL_original': url, 'person_URL_start': match.start(3), 'person_URL_end': match.end(3)}
