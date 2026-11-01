"""Independent line scanner for the complete conditional optical comparison."""
import hashlib
import re

from validate_uswds_font_metadata import span
from validate_google_fonts_glossary_increment_source import body_parts as ordinary_parts


def original_comparison(text, specification):
    lines = text.splitlines(keepends=True)
    starts = []
    cursor = 0
    for line in lines:
        starts.append(cursor)
        cursor += len(line)
    lead = 'Small (or [body](/glossary/body)) optical sizes tend to have:'
    candidates = [i for i, line in enumerate(lines) if line == lead + '\n']
    assert len(candidates) == 1
    first = candidates[0]
    assert lines[first + 1] == '\n'
    index = first + 2
    items = []
    while index < len(lines) and lines[index].startswith('- '):
        line = lines[index]
        assert line.endswith('\n') and not line.endswith('\r\n')
        a, b = starts[index], starts[index] + len(line)
        items.append({
            'source_item_ordinal': len(items), 'source_item_marker_original': '-',
            'source_item_lexeme_original': line, 'source_item_span': span(text, a, b),
            'source_item_content_original': line[2:-1],
            'source_item_content_span': span(text, a + 2, b - 1),
        })
        index += 1
    assert len(items) == 3 and lines[index] == '\n'
    list_start, list_end = starts[first + 2], starts[index]
    index += 1
    continuation_start = starts[index]
    assert lines[index].startswith('than those of their large (or [display](/glossary/display)) counterparts. ')
    while index < len(lines) and lines[index].strip():
        assert not lines[index].startswith(('<', '#', '- ', '```', '>'))
        index += 1
    end = starts[index] if index < len(lines) else len(text)
    while text[end - 1:end] in ('\r', '\n'):
        end -= 1
    start = starts[first]
    expected = {
        'term_id_original': 'optical_sizes',
        'source_path': 'cc-by-sa/knowledge/glossary/terms/optical_sizes/content.md',
        'source_file_sha256': hashlib.sha256(text.encode()).hexdigest(),
        'scope': 'complete_original_conditional_optical_size_comparison_not_independent_list_claims',
        'source_span': span(text, start, end), 'original_source_markup': text[start:end],
        'source_lead_original': lead, 'source_lead_span': span(text, start, start + len(lead)),
        'source_list_original_markup': text[list_start:list_end],
        'source_list_span': span(text, list_start, list_end),
        'source_items_original_in_order': items, 'source_item_count': len(items),
        'source_following_continuation_original': text[continuation_start:end],
        'source_following_continuation_span': span(text, continuation_start, end),
        'source_lead_list_gap_original': text[start + len(lead):list_start],
        'source_list_continuation_gap_original': text[list_end:continuation_start],
        'original_lead_and_continuation_paragraphs_inside_comparison_not_standalone_targets': 2,
        'source_qualifier_or_comparison_rewritten_or_items_promoted_to_independent_claims': False,
        'source_markup_or_instructions_executed': False,
    }
    assert expected == specification
    return expected


def body_parts(text, comparisons):
    assert len(comparisons) <= 1
    if not comparisons:
        return ordinary_parts(text, [])
    comparison = original_comparison(text, comparisons[0])
    position = comparison['source_span']
    a, b = position['unicode_start'], position['unicode_end']
    # A whitespace mask lets the existing independent figure scanner keep every
    # absolute Unicode/UTF-8 position. The qualified block contains ASCII only.
    assert text[a:b].isascii()
    masked = text[:a] + ''.join('\n' if c == '\n' else ' ' for c in text[a:b]) + text[b:]
    prose, figures = ordinary_parts(masked, [])
    for original, source_position in prose:
        x, y = source_position['unicode_start'], source_position['unicode_end']
        assert text[x:y] == original and span(text, x, y) == source_position
    for figure in figures:
        source_position = figure['source_figure_span']
        x, y = source_position['unicode_start'], source_position['unicode_end']
        assert span(text, x, y) == source_position
    return prose, figures
