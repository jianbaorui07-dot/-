"""Independent line reconstruction of the original numbered alternate-purpose context."""
import hashlib
import re

from validate_uswds_font_metadata import span


def original_purposes(text, specification):
    lines = text.splitlines(keepends=True)
    starts = []
    cursor = 0
    for line in lines:
        starts.append(cursor)
        cursor += len(line)
    lead = 'They usually serve one of two purposes:'
    candidates = [i for i, line in enumerate(lines) if line == lead + '\n']
    assert len(candidates) == 1
    i = candidates[0]
    assert i == 0 or lines[i - 1] == '\n'
    assert lines[i + 1] == lines[i + 4] == '\n' and lines[i + 5] == '<figure>\n'
    labels = ['To add variety to repeated characters ', 'To account for the end user’s preference for different characteristics, ']
    items = []
    for ordinal, line in enumerate(lines[i + 2:i + 4]):
        marker = str(ordinal + 1) + '.'
        prefix = marker + ' '
        assert line.startswith(prefix + labels[ordinal]) and line.endswith('\n')
        a = starts[i + 2 + ordinal]
        items.append({'source_item_ordinal': ordinal, 'source_item_marker_original': marker,
                      'source_item_lexeme_original': line, 'source_item_span': span(text, a, a + len(line)),
                      'source_item_content_original': line[len(prefix):-1],
                      'source_item_content_span': span(text, a + len(prefix), a + len(line) - 1)})
    a, b = starts[i], starts[i] + len(lead)
    list_start = starts[i + 2]
    expected = {
        'term_id_original': 'alternates', 'source_path': 'cc-by-sa/knowledge/glossary/terms/alternates/content.md',
        'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
        'scope': 'complete_original_alternate_purposes_lead_and_ordered_list_not_independent_preference_votes',
        'source_span': span(text, a, starts[i + 4]), 'original_source_markup': text[a:starts[i + 4]],
        'source_lead_original': lead, 'source_lead_span': span(text, a, b), 'source_lead_list_gap_original': text[b:list_start],
        'source_list_original_markup': text[list_start:starts[i + 4]], 'source_list_span': span(text, list_start, starts[i + 4]),
        'source_items_original_in_order': items, 'source_item_count': 2,
        'original_dependent_lead_paragraph_not_standalone_target': True,
        'source_qualifications_examples_or_preference_wording_rewritten_or_promoted_to_independent_votes': False,
        'source_instructions_font_feature_controls_or_URLs_executed': False,
        'exact_prior_complete_context_markup_string_reuses': 0, 'exact_prior_list_markup_string_reuses': 0,
    }
    assert expected == specification
    return expected


def body_parts(text, contexts):
    assert len(contexts) <= 1
    holds = [original_purposes(text, item)['source_span'] for item in contexts]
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
