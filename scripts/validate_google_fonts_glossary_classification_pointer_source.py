"""Independent final-line reading pointer and whole original body reconstruction."""
import hashlib
import re

from validate_uswds_font_metadata import span


def original_pointer(text, specification):
    pointer = 'For a detailed look at classifications broken down by genre and historical period, please read our article [“Making sense of typographic classifications.”](/lesson/making_sense_of_typographic_classifications)'
    lines = text.splitlines(keepends=True); assert lines[-1] == pointer+'\n' and lines[-2] == '\n' and sum(pointer in line for line in lines) == 1
    a = sum(len(line) for line in lines[:-1]); b = a+len(pointer)
    expected = {'term_id_original': 'classification', 'source_path': 'cc-by-sa/knowledge/glossary/terms/classification/content.md', 'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
                'scope': 'complete_original_internal_lesson_resource_pointer_inert_and_outside_standalone_knowledge_targets',
                'source_span': span(text, a, b), 'original_source_markup': pointer, 'source_resource_URL_original': '/lesson/making_sense_of_typographic_classifications',
                'source_resource_pointer_promoted_to_standalone_knowledge_or_new_guide': False, 'source_resource_instructions_executed_or_URL_navigated': False}
    assert expected == specification
    return expected


def body_parts(text, tables, pointers):
    assert not tables and len(pointers) <= 1
    holds = [original_pointer(text, row)['source_span'] for row in pointers]
    figure_matches = list(re.finditer(r'<figure>.*?</figure>', text, re.S))
    for position in holds:
        assert all(not (position['unicode_start'] < figure.end() and figure.start() < position['unicode_end']) for figure in figure_matches)
    cursor = 0; start = None; intervals = []
    for line in text.splitlines(keepends=True):
        if line.strip():
            if start is None: start = cursor
        elif start is not None:
            end = cursor
            while end > start and text[end-1] in '\r\n': end -= 1
            intervals.append((start, end)); start = None
        cursor += len(line)
    if start is not None:
        end = len(text)
        while end > start and text[end-1] in '\r\n': end -= 1
        intervals.append((start, end))
    prose = []
    for a, b in intervals:
        if any(a < figure.end() and figure.start() < b for figure in figure_matches): continue
        overlapping = [position for position in holds if a < position['unicode_end'] and position['unicode_start'] < b]
        if overlapping:
            assert len(overlapping) == 1 and overlapping[0]['unicode_start'] <= a and b <= overlapping[0]['unicode_end']; continue
        original = text[a:b]
        assert not original.startswith(('<', '>', '- ', '```', '[//]:', '{%', '|', '#', 'For a detailed look at classifications'))
        assert re.search(r'(?m)^(?:[0-9]+[.)] |```|\|)', original) is None
        prose.append((original, span(text, a, b)))
    figures = []
    for match in figure_matches:
        a, b = match.span(); inside = text[a:b]
        svg = re.search(r'!\[([^\]]*)\]\(([^)]+\.svg)\)', inside); assert svg
        assert re.fullmatch(r'<figure>\s*!\[[^\]]*\]\([^)]+\.svg\)\s*(?:<figcaption>.*?</figcaption>\s*)?</figure>', inside, re.S)
        caption = re.search(r'<figcaption>(.*?)</figcaption>', inside, re.S)
        assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg', svg[2])
        figures.append({'source_figure_span': span(text, a, b), 'source_alt_text_original': svg[1], 'image_path_original': svg[2],
                        'source_alt_span': span(text, a+svg.start(1), a+svg.end(1)), 'image_path_source_span': span(text, a+svg.start(2), a+svg.end(2)),
                        'source_caption_text_original': caption[1] if caption else None,
                        'source_caption_span': span(text, a+caption.start(1), a+caption.end(1)) if caption else None})
    return prose, figures
