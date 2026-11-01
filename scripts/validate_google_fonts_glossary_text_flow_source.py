"""Independent line reconstruction of complete original language examples/pointer."""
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
    leads = [
        'Using a hyphen to *connect* separate words can be contentious, so it’s always best to refer to the style guide we’re using. Generally, they can be used to create compound modifiers:',
        'Or compound words:',
    ]
    words = ['Is this a dog-friendly park?', 'Sister-in-law']
    result = []
    for ordinal, (lead, example, specification) in enumerate(zip(leads, words, specifications)):
        candidates = [i for i, line in enumerate(lines) if line == lead + '\n']
        assert len(candidates) == 1
        i = candidates[0]
        assert i == 0 or lines[i - 1] == '\n'
        assert lines[i + 1:i + 5] == ['\n', '```\n', example + '\n', '```\n']
        assert i + 5 == len(lines) or lines[i + 5] == '\n'
        a, lead_end = starts[i], starts[i] + len(lead)
        fence_start, end = starts[i + 2], starts[i + 4] + 3
        expected = {
            'term_id_original': 'hyphenation', 'source_path': 'cc-by-sa/knowledge/glossary/terms/hyphenation/content.md',
            'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
            'scope': 'complete_original_hyphenation_lead_and_unlabelled_fence_example_not_separate_code_or_lead_claim',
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


def pointer_from_lines(text, specification):
    url = 'https://material.io/design/communication/writing.html'
    original = 'Writing for the web and need guidance? Check out [the Material IO Guidelines](' + url + ').'
    lines, starts = source_lines(text)
    candidates = [i for i, line in enumerate(lines) if line == original + '\n' or line == original]
    assert len(candidates) == 1
    i = candidates[0]
    assert i == 0 or lines[i - 1] == '\n'
    assert i + 1 == len(lines) or lines[i + 1] == '\n'
    start, end = starts[i], starts[i] + len(original)
    u = start + original.index(url)
    expected = {
        'term_id_original': 'hyphenation', 'source_path': 'cc-by-sa/knowledge/glossary/terms/hyphenation/content.md',
        'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
        'scope': 'complete_original_external_resource_pointer_inert_not_author_knowledge_target',
        'original_source_markup': text[start:end], 'source_span': span(text, start, end),
        'source_external_resource_URL_original': url, 'source_external_resource_URL_span': span(text, u, u + len(url)),
        'external_source_downloaded_embedded_or_license_inferred': False, 'source_resource_instructions_executed': False,
    }
    assert expected == specification
    return expected


def body_parts(text, examples, pointers):
    holds = []
    if examples or pointers:
        assert len(examples) == 2 and len(pointers) == 1
        holds.extend(row['source_span'] for row in examples_from_lines(text, examples))
        holds.append(pointer_from_lines(text, pointers[0])['source_span'])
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
