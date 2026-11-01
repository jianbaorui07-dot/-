"""Independent exact pointer-line and absolute URL span reconstruction."""
import hashlib
import re
from validate_uswds_font_metadata import span

POINTERS = {'complete_original_internal_parametric_font_reading_pointer': ('parametric_font', 'For more information, please read our article, [“Introducing parametric axes.”](/lesson/introducing_parametric_axes)', '/lesson/introducing_parametric_axes'), 'complete_original_external_material_symbols_plugin_pointer': ('material_symbols', 'Material Symbols can also be incorporated into working design files thanks to [the official Figma plugin](https://www.figma.com/community/plugin/1088610476491668236/Material-Symbols).', 'https://www.figma.com/community/plugin/1088610476491668236/Material-Symbols')}


def original_context(text, specification):
    term, original, url = POINTERS[specification['scope']]
    lines = text.splitlines(keepends=True); cursor = 0; matches = []
    for j, line in enumerate(lines):
        if line == original + '\n': matches.append((j, cursor))
        cursor += len(line)
    assert len(matches) == 1
    j, a = matches[0]; assert j == len(lines) - 1 and (j == 0 or lines[j - 1] == '\n')
    b = a + len(original); u = text.index(url, a, b)
    expected = {'term_id_original': term, 'source_path': 'cc-by-sa/knowledge/glossary/terms/' + term + '/content.md',
                'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(), 'scope': specification['scope'],
                'source_span': span(text, a, b), 'original_source_markup': text[a:b], 'source_resource_URL_original': url,
                'source_resource_URL_span': span(text, u, u + len(url)),
                'resource_pointer_promoted_to_standalone_knowledge_new_guide_or_plugin_installation': False,
                'source_URL_navigated_or_plugin_font_feature_or_instructions_executed': False,
                'external_resource_license_native_availability_or_current_integration_verified': False}
    assert expected == specification
    return expected

def body_parts(text, contexts):
    assert len(contexts) <= 2
    holds = [original_context(text, item)['source_span'] for item in contexts]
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
