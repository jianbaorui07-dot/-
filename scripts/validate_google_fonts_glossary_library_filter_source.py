"""Independent final-paragraph and original-reference reconstruction; no producer import."""
import hashlib
import re
from validate_uswds_font_metadata import span


def original_library_context(text, specification):
    original = 'Google Fonts now supports a growing number of color fonts in its library. To narrow the library selection to color fonts, visit [fonts.google.com/?coloronly=true](https://fonts.google.com/?coloronly=true) or press the “Show only color fonts” toggle.'
    lines = text.splitlines(keepends=True); assert lines[-1] == original+'\n' and lines[-2] == '\n'
    assert sum(original in line for line in lines) == 1
    a = sum(len(line) for line in lines[:-1]); b = len(text)-1
    url = 'https://fonts.google.com/?coloronly=true'; toggle = '“Show only color fonts”'
    u = a+original.index(url); t = a+original.index(toggle)
    expected = {'term_id_original': 'color_fonts', 'source_path': 'cc-by-sa/knowledge/glossary/terms/color_fonts/content.md', 'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
                'scope': 'complete_original_publisher_library_filter_paragraph_reuses_existing_guide_knowledge_text_and_is_not_new_standalone_target',
                'source_span': span(text, a, b), 'original_source_markup': original, 'source_exact_text_sha256': hashlib.sha256(original.encode()).hexdigest(),
                'existing_original_guide_knowledge_ref': {'source_manifest': 'catalog/distilled/google-fonts-knowledge/punctuation-variable-colour-001/manifest.json',
                    'path': 'catalog/distilled/google-fonts-knowledge/punctuation-variable-colour-001/original-knowledge.jsonl',
                    'record_id': 'gf-original-typography-knowledge-b0b9dace03bba6a7db546ba7',
                    'record_sha256': '229e027c1fccedfaa883b779fabddb24de8646e21bd5646ea3ceb8040769a76e'},
                'source_library_filter_URL_original': url, 'source_library_filter_URL_span': span(text, u, u+len(url)),
                'source_toggle_text_original': toggle, 'source_toggle_text_span': span(text, t, t+len(toggle)),
                'source_snapshot_claim_preserved_without_current_library_size_or_support_verification': True,
                'source_library_instructions_or_filter_URL_executed': False, 'source_pointer_promoted_to_new_independent_knowledge_sample': False}
    assert expected == specification
    return expected


def body_parts(text, contexts):
    assert len(contexts) <= 1
    holds = [original_library_context(text, row)['source_span'] for row in contexts]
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
        assert not original.startswith('Google Fonts now supports')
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
