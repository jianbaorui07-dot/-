"""Closed original shaping/figure conditions, complete icon benefits and inert reading pointer."""
import re
from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

SHAPING_LEAD = 'But for many other scripts, these processes are essential. In Adobe apps, switching on the World Ready Paragraph Composer should handle everything automatically, but when turned off—i.e., left at a Latin-centric default—the consequences are more serious:'
POINTER = 'Max Halford has written more on this topic on [Homoglyphs: different characters that look identical](https://maxhalford.github.io/blog/homoglyphs/).'
ICON_LEAD = 'Using fonts to render icons has multiple benefits:'
ICON_LIST = '- Being vector-based, they’re infinitely scalable, unlike rasterized images.\n- Contained in one file, the file size is considerably smaller than a collection of individual images—even vector-based ones.\n- When used on the web, they can be colored and positioned using just CSS, and browser support is excellent.\n- When using variable icon fonts, they’re customizable in a way that allows them to be more closely matched to any accompanying type.\n'


def source_context(text, kind):
    if kind == 'complete_original_icon_font_benefits_lead_and_unordered_list':
        original = ICON_LEAD + '\n\n' + ICON_LIST
        assert text.count(original) == 1 and text.endswith(original)
        a = text.index(original); b = len(text); ls = a + len(ICON_LEAD) + 2; items = []; cursor = ls
        for i, line in enumerate(ICON_LIST.splitlines(keepends=True)):
            assert line.startswith('- ') and line.endswith('\n')
            items.append({'source_item_ordinal': i, 'source_item_marker_original': '-', 'source_item_lexeme_original': line,
                          'source_item_span': span(text, cursor, cursor + len(line)), 'source_item_content_original': line[2:-1],
                          'source_item_content_span': span(text, cursor + 2, cursor + len(line) - 1)})
            cursor += len(line)
        extra = {'source_lead_original': ICON_LEAD, 'source_lead_span': span(text, a, a + len(ICON_LEAD)),
                 'source_lead_list_gap_original': '\n\n', 'source_list_original_markup': ICON_LIST, 'source_list_span': span(text, ls, b),
                 'source_items_original_in_order': items, 'source_item_count': 4, 'original_dependent_lead_paragraph_not_standalone_target': True}
        term = 'icon_font'
    elif kind == 'complete_original_shaping_condition_lead_and_following_figure':
        assert text.count(SHAPING_LEAD) == 1
        a = text.index(SHAPING_LEAD); end_lead = a + len(SHAPING_LEAD); fs = end_lead + 2
        figure = re.match(r'<figure>.*?</figure>', text[fs:], re.S); assert figure
        b = fs + figure.end(); original = text[a:b]
        extra = {'source_lead_original': SHAPING_LEAD, 'source_lead_span': span(text, a, end_lead),
                 'source_training_block_span': span(text, a, end_lead), 'source_lead_figure_gap_original': '\n\n',
                 'source_following_figure_original_markup': figure.group(), 'source_following_figure_span': span(text, fs, b),
                 'following_figure_kept_in_separate_original_figure_row_and_training_block': True,
                 'original_dependent_lead_paragraph_not_standalone_target': True}
        term = 'shaping'
    elif kind == 'complete_original_external_homoglyph_reading_pointer':
        assert text.count(POINTER) == 1 and text.endswith(POINTER + '\n')
        a = text.index(POINTER); b = a + len(POINTER); original = POINTER
        extra = {'source_resource_person_name_original': 'Max Halford', 'source_resource_URL_original': 'https://maxhalford.github.io/blog/homoglyphs/',
                 'source_reading_pointer_promoted_to_standalone_knowledge': False}
        term = 'homoglyph'
    else:
        raise ValueError('Unreviewed original source context kind')
    return {'term_id_original': term, 'source_path': 'cc-by-sa/knowledge/glossary/terms/' + term + '/content.md',
            'source_file_sha256': sha(text.encode()), 'scope': kind, 'source_span': span(text, a, b),
            'original_source_markup': original, **extra,
            'source_instructions_URLs_or_font_features_executed': False,
            'source_qualifiers_native_visual_claims_or_preference_wording_promoted': False}


def checked_context(text, spec):
    expected = source_context(text, spec['scope'])
    if expected != spec:
        raise ValueError('Partial or changed original context, source condition, item, figure, span or action claim')
    return expected


def checked_body_parts(text, contexts):
    positions = [checked_context(text, c).get('source_training_block_span', c['source_span']) for c in contexts]
    result = article_structure(text, positions)
    if result[1] or result[3] or any(re.search(r'(?m)^(?:[0-9]+[.)] |[-*] |```)', r['decoded_source_text_original']) for r in result[0]):
        raise ValueError('Unqualified list/headings/fences cannot become standalone prose')
    return result
