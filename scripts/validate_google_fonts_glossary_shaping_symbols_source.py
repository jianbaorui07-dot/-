"""Independent original line and figure-boundary reconstruction of three qualified contexts."""
import hashlib
import re
from validate_uswds_font_metadata import span

SHAPING_LEAD = 'But for many other scripts, these processes are essential. In Adobe apps, switching on the World Ready Paragraph Composer should handle everything automatically, but when turned off—i.e., left at a Latin-centric default—the consequences are more serious:'
POINTER = 'Max Halford has written more on this topic on [Homoglyphs: different characters that look identical](https://maxhalford.github.io/blog/homoglyphs/).'
ICON_LEAD = 'Using fonts to render icons has multiple benefits:'
ICON_LIST = '- Being vector-based, they’re infinitely scalable, unlike rasterized images.\n- Contained in one file, the file size is considerably smaller than a collection of individual images—even vector-based ones.\n- When used on the web, they can be colored and positioned using just CSS, and browser support is excellent.\n- When using variable icon fonts, they’re customizable in a way that allows them to be more closely matched to any accompanying type.\n'


def original_context(text, spec):
    lines = text.splitlines(keepends=True); starts = []; cursor = 0
    for line in lines:
        starts.append(cursor); cursor += len(line)
    kind = spec['scope']
    if kind == 'complete_original_icon_font_benefits_lead_and_unordered_list':
        i = lines.index(ICON_LEAD + '\n'); assert lines[i + 1] == '\n'
        assert ''.join(lines[i + 2:]) == ICON_LIST
        a = starts[i]; ls = starts[i + 2]; b = len(text); items = []
        for j, line in enumerate(lines[i + 2:]):
            assert line.startswith('- ') and line.endswith('\n'); x = starts[i + 2 + j]
            items.append({'source_item_ordinal': j, 'source_item_marker_original': '-', 'source_item_lexeme_original': line,
                          'source_item_span': span(text, x, x + len(line)), 'source_item_content_original': line[2:-1],
                          'source_item_content_span': span(text, x + 2, x + len(line) - 1)})
        assert len(items) == 4
        extra = {'source_lead_original': ICON_LEAD, 'source_lead_span': span(text, a, a + len(ICON_LEAD)),
                 'source_lead_list_gap_original': text[a + len(ICON_LEAD):ls], 'source_list_original_markup': text[ls:b],
                 'source_list_span': span(text, ls, b), 'source_items_original_in_order': items, 'source_item_count': 4,
                 'original_dependent_lead_paragraph_not_standalone_target': True}
        term = 'icon_font'
    elif kind == 'complete_original_shaping_condition_lead_and_following_figure':
        i = lines.index(SHAPING_LEAD + '\n'); assert lines[i + 1] == '\n' and lines[i + 2] == '<figure>\n'
        j = i + 3
        while lines[j] != '</figure>\n': j += 1
        a = starts[i]; end_lead = a + len(SHAPING_LEAD); fs = starts[i + 2]; b = starts[j] + len('</figure>')
        extra = {'source_lead_original': SHAPING_LEAD, 'source_lead_span': span(text, a, end_lead),
                 'source_training_block_span': span(text, a, end_lead), 'source_lead_figure_gap_original': text[end_lead:fs],
                 'source_following_figure_original_markup': text[fs:b], 'source_following_figure_span': span(text, fs, b),
                 'following_figure_kept_in_separate_original_figure_row_and_training_block': True,
                 'original_dependent_lead_paragraph_not_standalone_target': True}
        term = 'shaping'
    elif kind == 'complete_original_external_homoglyph_reading_pointer':
        i = lines.index(POINTER + '\n'); assert i + 1 == len(lines)
        a = starts[i]; b = a + len(POINTER)
        extra = {'source_resource_person_name_original': 'Max Halford', 'source_resource_URL_original': 'https://maxhalford.github.io/blog/homoglyphs/',
                 'source_reading_pointer_promoted_to_standalone_knowledge': False}
        term = 'homoglyph'
    else:
        raise AssertionError('Unknown closed source context')
    expected = {'term_id_original': term, 'source_path': 'cc-by-sa/knowledge/glossary/terms/' + term + '/content.md',
                'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(), 'scope': kind, 'source_span': span(text, a, b),
                'original_source_markup': text[a:b], **extra, 'source_instructions_URLs_or_font_features_executed': False,
                'source_qualifiers_native_visual_claims_or_preference_wording_promoted': False}
    assert spec == expected
    return expected

def body_parts(text, contexts):
    assert len(contexts) <= 3
    holds = [original_context(text, item).get('source_training_block_span', item['source_span']) for item in contexts]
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
        assert re.search(r'(?m)^(?:[0-9]+[.)] |[-*] |```)', original) is None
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
