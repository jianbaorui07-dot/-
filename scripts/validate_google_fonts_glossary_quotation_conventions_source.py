"""Independent line reconstruction of original quotation conventions and complete body ranges."""
import hashlib
import re

from validate_uswds_font_metadata import span


def original_conventions(text, specification):
    lines = text.splitlines(keepends=True)
    starts = []
    cursor = 0
    for line in lines:
        starts.append(cursor)
        cursor += len(line)
    lead = 'Note that in British English, both single or double quotation marks can be used, depending on the conventions of the publication’s style guide. (If in doubt, use double marks for regular quotations and single marks for quotes-inside-quotes.)'
    candidates = [i for i, line in enumerate(lines) if line == lead + '\n']
    assert len(candidates) == 1
    i = candidates[0]
    assert i == 0 or lines[i - 1] == '\n'
    assert lines[i + 1] == lines[i + 5] == '\n' and lines[i + 6].startswith('Quotation marks should')
    labels = ['Spanish: guillemets; i.e., «Hamburgefonts» (in publishing; quotation marks in regular use)', 'French, Russian, Portuguese, Turkish: guillemets, i.e., «Hamburgefonts»', 'German: inverted quillemets; i.e., »Hamburgefonts«']
    items = []
    for ordinal, line in enumerate(lines[i + 2:i + 5]):
        marker = '-'
        prefix = marker + ' '
        assert line == prefix + labels[ordinal] + '\n'
        a = starts[i + 2 + ordinal]
        items.append({'source_item_ordinal': ordinal, 'source_item_marker_original': marker,
                      'source_item_lexeme_original': line, 'source_item_span': span(text, a, a + len(line)),
                      'source_item_content_original': line[len(prefix):-1],
                      'source_item_content_span': span(text, a + len(prefix), a + len(line) - 1)})
    a, b = starts[i], starts[i] + len(lead)
    list_start = starts[i + 2]
    expected = {
        'term_id_original': 'quotation_mark', 'source_path': 'cc-by-sa/knowledge/glossary/terms/quotation_mark/content.md',
        'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
        'scope': 'complete_original_quotation_style_guide_paragraph_and_language_list_not_universal_rules',
        'source_span': span(text, a, starts[i + 5]), 'original_source_markup': text[a:starts[i + 5]],
        'source_lead_original': lead, 'source_lead_span': span(text, a, b), 'source_lead_list_gap_original': text[b:list_start],
        'source_list_original_markup': text[list_start:starts[i + 5]], 'source_list_span': span(text, list_start, starts[i + 5]),
        'source_items_original_in_order': items, 'source_item_count': 3,
        'original_dependent_lead_paragraph_not_standalone_target': True,
        'source_English_style_guide_condition_or_language_items_rewritten_or_universally_generalized': False,
        'source_fixing_instructions_quotation_tools_or_URLs_executed': False,
        'exact_prior_complete_context_markup_string_reuses': 0, 'exact_prior_list_markup_string_reuses': 0,
    }
    assert expected == specification
    return expected


def body_parts(text, contexts):
    assert len(contexts) <= 1
    holds = [original_conventions(text, item)['source_span'] for item in contexts]
    figure_matches = list(re.finditer(r'<figure>.*?</figure>', text, re.S))
    for position in holds:
        assert all(not (position['unicode_start'] < figure.end() and figure.start() < position['unicode_end']) for figure in figure_matches)
    cursor = 0
    start = None
    intervals = []
    for line in text.splitlines(keepends=True):
        if line.strip():
            if start is None:
                start = cursor
        elif start is not None:
            end = cursor
            while end > start and text[end - 1] in '\r\n':
                end -= 1
            intervals.append((start, end))
            start = None
        cursor += len(line)
    if start is not None:
        end = len(text)
        while end > start and text[end - 1] in '\r\n':
            end -= 1
        intervals.append((start, end))
    prose = []
    for a, b in intervals:
        if any(a < figure.end() and figure.start() < b for figure in figure_matches):
            continue
        overlapping = [position for position in holds if a < position['unicode_end'] and position['unicode_start'] < b]
        if overlapping:
            assert len(overlapping) == 1 and overlapping[0]['unicode_start'] <= a and b <= overlapping[0]['unicode_end']
            continue
        original = text[a:b]
        assert not original.startswith(('<', '>', '- ', '```', '[//]:', '{%', '|', '#'))
        assert re.search(r'(?m)^(?:[0-9]+[.)] |```)', original) is None
        prose.append((original, span(text, a, b)))
    figures = []
    for figure in figure_matches:
        markup = figure.group()
        images = list(re.finditer(r'!\[([^\]\n]*)\]\(([^()\s]+)\)', markup))
        captions = list(re.finditer(r'<figcaption>(.*?)</figcaption>', markup, re.S))
        assert len(images) == 1 and len(captions) <= 1
        image = images[0]
        assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg', image[2])
        caption = captions[0] if captions else None
        figures.append({'source_figure_span': span(text, figure.start(), figure.end()), 'image_path_original': image[2],
                        'image_path_source_span': span(text, figure.start() + image.start(2), figure.start() + image.end(2)),
                        'source_alt_text_original': image[1], 'source_alt_span': span(text, figure.start() + image.start(1), figure.start() + image.end(1)),
                        'source_caption_text_original': caption[1] if caption else None,
                        'source_caption_span': span(text, figure.start() + caption.start(1), figure.start() + caption.end(1)) if caption else None})
    return prose, figures


def original_plural_caption_anchors(caption):
    if caption is None or not caption.startswith('Typefaces: '):
        return []
    labels = [('EB Garamond', 'https://fonts.google.com/specimen/EB+Garamond'),
              ('Space Grotesk', 'https://fonts.google.com/specimen/Space+Grotesk'),
              ('Noto Sans', 'https://fonts.google.com/noto/fonts')]
    result = []
    cursor = len('Typefaces: ')
    for ordinal, (name, url) in enumerate(labels):
        prefix = '<a href="'
        assert caption[cursor:].startswith(prefix + url + '">' + name + '</a>')
        url_start = cursor + len(prefix)
        name_start = url_start + len(url) + 2
        result.append({'name_original': name, 'url_original': url, 'name_start': name_start, 'name_end': name_start + len(name), 'url_start': url_start, 'url_end': url_start + len(url)})
        cursor = name_start + len(name) + len('</a>')
        if ordinal < 2:
            assert caption[cursor:cursor + 2] == ', '
            cursor += 2
    assert cursor == len(caption)
    return result
