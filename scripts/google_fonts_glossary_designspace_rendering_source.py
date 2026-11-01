"""Two complete original reading/plugin pointers, without navigating or invoking resources."""
import re
from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

POINTERS = {'complete_original_internal_parametric_font_reading_pointer': ('parametric_font', 'For more information, please read our article, [“Introducing parametric axes.”](/lesson/introducing_parametric_axes)', '/lesson/introducing_parametric_axes'), 'complete_original_external_material_symbols_plugin_pointer': ('material_symbols', 'Material Symbols can also be incorporated into working design files thanks to [the official Figma plugin](https://www.figma.com/community/plugin/1088610476491668236/Material-Symbols).', 'https://www.figma.com/community/plugin/1088610476491668236/Material-Symbols')}


def source_context(text, kind):
    term, original, url = POINTERS[kind]
    assert text.count(original) == 1
    a = text.index(original); b = a + len(original); u = a + original.index(url)
    assert (a == 0 or text[a - 2:a] == '\n\n') and text[b:] == '\n'
    return {'term_id_original': term, 'source_path': 'cc-by-sa/knowledge/glossary/terms/' + term + '/content.md',
            'source_file_sha256': sha(text.encode()), 'scope': kind, 'source_span': span(text, a, b), 'original_source_markup': original,
            'source_resource_URL_original': url, 'source_resource_URL_span': span(text, u, u + len(url)),
            'resource_pointer_promoted_to_standalone_knowledge_new_guide_or_plugin_installation': False,
            'source_URL_navigated_or_plugin_font_feature_or_instructions_executed': False,
            'external_resource_license_native_availability_or_current_integration_verified': False}


def checked_context(text, specification):
    if specification['scope'] not in POINTERS or source_context(text, specification['scope']) != specification:
        raise ValueError('Partial/changed original resource pointer, scope, URL, span or action claim')
    return specification


def checked_body_parts(text, contexts):
    assert len(contexts) <= 2
    result = article_structure(text, [checked_context(text, c)['source_span'] for c in contexts])
    if result[1] or result[3] or any(re.search(r'(?m)^(?:[0-9]+[.)] |[-*] |```)', r['decoded_source_text_original']) for r in result[0]):
        raise ValueError('Unqualified list/headings/code cannot be standalone prose')
    return result
