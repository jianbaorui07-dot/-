"""Independent exact caption cursor and work-credit boundaries, without producer imports."""
from validate_google_fonts_glossary_increment_source import body_parts

LOGO_CAPTION = '1 shows the full logo: a unique lockup of the logomark and logotype for a fictional brand, created using a customized version of <a href="https://fonts.google.com/specimen/Anybody">Anybody</a>. 2 shows the isolated logomark, suitable for use on social media avatars. 3 shows a logotype with a different arrangement to the one in the main logo, intended to be used when the logomark is absent. Note that the customized diacritics remain—this is not merely the brand name typed out in that font.'


def named_caption_anchors(caption):
    if caption is None or '<a ' not in caption:
        return []
    assert caption == LOGO_CAPTION
    url = 'https://fonts.google.com/specimen/Anybody'
    name = 'Anybody'
    markup = '<a href="' + url + '">' + name + '</a>'
    assert caption.count(markup) == 1
    start = caption.index(markup)
    url_start = start + len('<a href="')
    name_start = url_start + len(url) + len('">')
    name_end = name_start + len(name)
    end = name_end + len('</a>')
    assert caption[start:end] == markup
    return [{'source_caption_prefix_original': caption[:start], 'source_anchor_ordinal': 0,
             'source_anchor_original_markup': markup, 'anchor_start': start, 'anchor_end': end,
             'source_group_label_original': name, 'group_label_start': name_start, 'group_label_end': name_end,
             'source_URL_original': url, 'URL_start': url_start, 'URL_end': url_start + len(url),
             'source_declared_names_original_in_order': [{'source_declared_name_ordinal': 0, 'name_original': name, 'name_start': name_start, 'name_end': name_end}],
             'source_name_separators_original': [], 'explicit_comma_list_parsed_without_URL_guess_or_fuzzy_name_alias': False}]


def original_work_credit(caption):
    if caption is None or ' by [' not in caption:
        return None
    if caption.startswith('\n\nCalligraphy by '):
        work, name, url, tail = 'Calligraphy', 'Mara Zepeda', 'http://www.neithersnow.com', '\n\n'
    else:
        work, name, url, tail = 'Lettering', 'Jessica Hische', 'https://www.jessicahische.is', '\n'
    markup = work + ' by [' + name + '](' + url + ')'
    assert caption == '\n\n' + markup + tail
    start = 2
    name_start = start + len(work) + len(' by [')
    name_end = name_start + len(name)
    url_start = name_end + len('](')
    assert caption[name_start:name_end] == name and caption[url_start:url_start + len(url)] == url
    return {'original_credit_markup': markup, 'credit_start': start, 'credit_end': start + len(markup),
            'work_kind_original': work, 'person_name_original': name, 'person_name_start': name_start, 'person_name_end': name_end,
            'person_URL_original': url, 'person_URL_start': url_start, 'person_URL_end': url_start + len(url)}
