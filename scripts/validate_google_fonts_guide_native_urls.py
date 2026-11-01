"""Locate the two original URL forms independently with a URL cursor and exact label spans."""
import re

from validate_uswds_font_metadata import span


def source_links(original, body, paragraph_position):
    start, end = paragraph_position['unicode_start'], paragraph_position['unicode_end']
    assert body[start:end] == original and span(body, start, end) == paragraph_position
    urls = list(re.finditer(r'\]\(((/glossary/|https://fonts\.google\.com/knowledge/glossary/)([a-z0-9_]+))\)', original))
    assert len(urls) == original.count('/glossary/')
    result = []
    for url in urls:
        opening = original.rfind('[', 0, url.start())
        assert opening >= 0
        label = original[opening + 1:url.start()]
        assert label and not any(character in label for character in '[]\n')
        kind = 'literal_relative_glossary_URL' if url[2] == '/glossary/' else 'literal_absolute_official_knowledge_glossary_URL'
        result.append({'original_source_link_markup': original[opening:url.end()],
                       'source_link_label_original': label, 'source_link_URL_original': url[1],
                       'source_link_native_term_id_original': url[3], 'source_literal_glossary_URI_format': kind,
                       'source_link_span': span(body, start + opening, start + url.end()),
                       'source_link_label_span': span(body, start + opening + 1, start + url.start()),
                       'source_link_URL_span': span(body, start + url.start(1), start + url.end(1)),
                       'source_link_native_term_id_span': span(body, start + url.start(3), start + url.end(3))})
    return result
