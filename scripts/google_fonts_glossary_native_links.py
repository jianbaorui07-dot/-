"""Literal internal glossary references are inert data, never acquisition instructions."""
import re

from distill_uswds_type_spacing import span

PATTERN = r'\[([^\]\n]+)\]\((/glossary/([a-z0-9_]+))\)'


def paragraph_links(original, body, paragraph_span):
    start, end = paragraph_span['unicode_start'], paragraph_span['unicode_end']
    if body[start:end] != original or span(body, start, end) != paragraph_span:
        raise ValueError('Changed original paragraph/source occurrence span')
    matches = list(re.finditer(PATTERN, original))
    if len(matches) != original.count('/glossary/'):
        raise ValueError('Unreviewed internal native-link shape; no decoding or repair')
    result = []
    for match in matches:
        if '[' in match[1]:
            raise ValueError('Unreviewed nested native-link label')
        result.append({'original_source_link_markup': match[0], 'source_link_label_original': match[1],
                       'source_link_URL_original': match[2], 'source_link_native_term_id_original': match[3],
                       'source_link_span': span(body, start + match.start(), start + match.end()),
                       'source_link_label_span': span(body, start + match.start(1), start + match.end(1)),
                       'source_link_URL_span': span(body, start + match.start(2), start + match.end(2)),
                       'source_link_native_term_id_span': span(body, start + match.start(3), start + match.end(3))})
    return result


def exact_native_target(native_id, canonical_terms):
    return canonical_terms.get(native_id)
