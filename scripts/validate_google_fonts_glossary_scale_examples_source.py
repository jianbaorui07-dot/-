"""Independent line reconstruction of complete original scale examples/pointer."""
import hashlib
import re

from validate_uswds_font_metadata import span


def source_lines(text):
    lines = text.splitlines(keepends=True)
    starts = []
    cursor = 0
    for line in lines:
        starts.append(cursor)
        cursor += len(line)
    return lines, starts


def examples_from_lines(text, specifications):
    assert len(specifications) == 2
    lines, starts = source_lines(text)
    assert sum(line.startswith('```') for line in lines) == 4
    leads = ['Default font sizes found on most software are:', 'In practice, however, a scale can be made up of any interval. And, if those intervals between each size have a relationship with each other, the scale is much more likely to be harmonious. Consider the following:']
    words = ['6, 7, 8, 9, 10, 11, 12, 14, 16, 18, 21, 24, 36, 48, 60, 72, 96', 'Body font size  = 1rem\nHeading level 3 = 2rem\nHeading level 2 = 4rem\nHeading level 1 = 8rem']
    result = []
    for ordinal, (lead, example, specification) in enumerate(zip(leads, words, specifications)):
        candidates = [i for i, line in enumerate(lines) if line == lead + '\n']
        assert len(candidates) == 1
        i = candidates[0]
        assert i == 0 or lines[i - 1] == '\n'
        payload_lines = example.split('\n')
        close = i + 3 + len(payload_lines)
        assert lines[i + 1:i + 3] == ['\n', '```\n']
        assert lines[i + 3:close] == [line + '\n' for line in payload_lines]
        assert lines[close] == '```\n' and lines[close + 1] == '\n'
        a, lead_end = starts[i], starts[i] + len(lead)
        fence_start, end = starts[i + 2], starts[close] + 3
        expected = {
            'term_id_original': 'scale', 'source_path': 'cc-by-sa/knowledge/glossary/terms/scale/content.md',
            'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
            'scope': 'complete_original_scale_lead_and_unlabelled_fence_example_not_separate_code_or_lead_claim',
            'source_example_ordinal': ordinal, 'source_span': span(text, a, end), 'original_source_markup': text[a:end],
            'source_lead_original': lead, 'source_lead_span': span(text, a, lead_end),
            'source_lead_example_gap_original': text[lead_end:fence_start],
            'source_example_fence_original_markup': text[fence_start:end], 'source_example_fence_span': span(text, fence_start, end),
            'source_language_label_original': None, 'source_example_text_original': example,
            'source_example_text_span': span(text, starts[i + 3], starts[i + 3] + len(example)),
            'source_unlabelled_fence_executed_or_relabelled': False,
            'source_lead_qualifications_or_example_rewritten_or_promoted_to_independent_claims': False,
        }
        assert expected == specification
        result.append(expected)
    return result


def body_parts(text, examples, pointers):
    assert not pointers
    holds = [row['source_span'] for row in examples_from_lines(text, examples)] if examples else []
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
        assert re.search(r'(?m)^```', original) is None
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
        figures.append({
            'source_figure_span': span(text, figure.start(), figure.end()), 'image_path_original': image[2],
            'image_path_source_span': span(text, figure.start() + image.start(2), figure.start() + image.end(2)),
            'source_alt_text_original': image[1], 'source_alt_span': span(text, figure.start() + image.start(1), figure.start() + image.end(1)),
            'source_caption_text_original': caption[1] if caption else None,
            'source_caption_span': span(text, figure.start() + caption.start(1), figure.start() + caption.end(1)) if caption else None,
        })
    return prose, figures
