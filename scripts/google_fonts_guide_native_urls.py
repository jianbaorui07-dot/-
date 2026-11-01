"""Two observed literal glossary URL shapes; no URL rewriting, decoding, aliases or requests."""
import re

from distill_uswds_type_spacing import span

PATTERN = r'\[([^\]\n]+)\]\(((/glossary/|https://fonts\.google\.com/knowledge/glossary/)([a-z0-9_]+))\)'
FORMATS = {'/glossary/': 'literal_relative_glossary_URL',
           'https://fonts.google.com/knowledge/glossary/': 'literal_absolute_official_knowledge_glossary_URL'}


def paragraph_links(original, body, paragraph_span):
    start, end = paragraph_span['unicode_start'], paragraph_span['unicode_end']
    if body[start:end] != original or span(body, start, end) != paragraph_span:
        raise ValueError('Changed complete original paragraph/source span')
    matches = list(re.finditer(PATTERN, original))
    if len(matches) != original.count('/glossary/'):
        raise ValueError('Unreviewed literal glossary URL shape; no normalization or repair')
    result = []
    for match in matches:
        if '[' in match[1]:
            raise ValueError('Unreviewed nested original link label')
        result.append({'original_source_link_markup': match[0], 'source_link_label_original': match[1],
                       'source_link_URL_original': match[2], 'source_link_native_term_id_original': match[4],
                       'source_literal_glossary_URI_format': FORMATS[match[3]],
                       'source_link_span': span(body, start + match.start(), start + match.end()),
                       'source_link_label_span': span(body, start + match.start(1), start + match.end(1)),
                       'source_link_URL_span': span(body, start + match.start(2), start + match.end(2)),
                       'source_link_native_term_id_span': span(body, start + match.start(4), start + match.end(4))})
    return result
