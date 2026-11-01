"""Complete original English style-guide paragraph and three language-convention items."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

LEAD = 'Note that in British English, both single or double quotation marks can be used, depending on the conventions of the publication’s style guide. (If in doubt, use double marks for regular quotations and single marks for quotes-inside-quotes.)'
LABELS = ['Spanish: guillemets; i.e., «Hamburgefonts» (in publishing; quotation marks in regular use)', 'French, Russian, Portuguese, Turkish: guillemets, i.e., «Hamburgefonts»', 'German: inverted quillemets; i.e., »Hamburgefonts«']


def checked_conventions(text, specification):
    pattern = re.compile(r'^' + re.escape(LEAD) + r'\n\n(?P<list>(?:- [^\n]+\n){3})(?=\nQuotation marks should)', re.M)
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError('Require the complete original conditional paragraph and three language items')
    match = matches[0]
    if match.start() and text[match.start() - 2:match.start()] != '\n\n':
        raise ValueError('Require the whole original conditional paragraph')
    items = []
    cursor = match.start('list')
    for ordinal, line in enumerate(match['list'].splitlines(keepends=True)):
        marker = '-'
        prefix = marker + ' '
        if line != prefix + LABELS[ordinal] + '\n':
            raise ValueError('Original convention order, bullet markers or language text changed')
        items.append({'source_item_ordinal': ordinal, 'source_item_marker_original': marker,
                      'source_item_lexeme_original': line, 'source_item_span': span(text, cursor, cursor + len(line)),
                      'source_item_content_original': line[len(prefix):-1],
                      'source_item_content_span': span(text, cursor + len(prefix), cursor + len(line) - 1)})
        cursor += len(line)
    expected = {
        'term_id_original': 'quotation_mark', 'source_path': 'cc-by-sa/knowledge/glossary/terms/quotation_mark/content.md',
        'source_file_sha256': sha(text.encode()),
        'scope': 'complete_original_quotation_style_guide_paragraph_and_language_list_not_universal_rules',
        'source_span': span(text, match.start(), match.end()), 'original_source_markup': match.group(),
        'source_lead_original': LEAD, 'source_lead_span': span(text, match.start(), match.start() + len(LEAD)),
        'source_lead_list_gap_original': text[match.start() + len(LEAD):match.start('list')],
        'source_list_original_markup': match['list'], 'source_list_span': span(text, *match.span('list')),
        'source_items_original_in_order': items, 'source_item_count': 3,
        'original_dependent_lead_paragraph_not_standalone_target': True,
        'source_English_style_guide_condition_or_language_items_rewritten_or_universally_generalized': False,
        'source_fixing_instructions_quotation_tools_or_URLs_executed': False,
        'exact_prior_complete_context_markup_string_reuses': 0, 'exact_prior_list_markup_string_reuses': 0,
    }
    if expected != specification:
        raise ValueError('Partial/rewritten convention context, item, gap, span or claim scope')
    return expected


def checked_body_parts(text, contexts):
    if len(contexts) > 1:
        raise ValueError('Only one explicitly qualified complete quotation context')
    positions = [checked_conventions(text, item)['source_span'] for item in contexts]
    result = article_structure(text, positions)
    if result[1] or result[3] or any(re.search(r'(?m)^(?:[0-9]+[.)] |```)', row['decoded_source_text_original']) for row in result[0]):
        raise ValueError('Unqualified list/headings/fences cannot become standalone prose')
    return result


def plural_caption_anchors(caption):
    if caption is None or not caption.startswith('Typefaces: '):
        return []
    expected = 'Typefaces: <a href="https://fonts.google.com/specimen/EB+Garamond">EB Garamond</a>, <a href="https://fonts.google.com/specimen/Space+Grotesk">Space Grotesk</a>, <a href="https://fonts.google.com/noto/fonts">Noto Sans</a>'
    if caption != expected:
        raise ValueError('Unreviewed plural caption shape, label, order or literal URL')
    return [{'name_original': m[2], 'url_original': m[1], 'name_start': m.start(2), 'name_end': m.end(2), 'url_start': m.start(1), 'url_end': m.end(1)}
            for m in re.finditer(r'<a href="([^"]+)">([^<>]+)</a>', caption)]
