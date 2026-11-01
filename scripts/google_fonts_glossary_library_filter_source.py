"""Complete inert library pointer linked to an existing original guide sample."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

ORIGINAL = 'Google Fonts now supports a growing number of color fonts in its library. To narrow the library selection to color fonts, visit [fonts.google.com/?coloronly=true](https://fonts.google.com/?coloronly=true) or press the “Show only color fonts” toggle.'
KNOWN = {'source_manifest': 'catalog/distilled/google-fonts-knowledge/punctuation-variable-colour-001/manifest.json',
         'path': 'catalog/distilled/google-fonts-knowledge/punctuation-variable-colour-001/original-knowledge.jsonl',
         'record_id': 'gf-original-typography-knowledge-b0b9dace03bba6a7db546ba7',
         'record_sha256': '229e027c1fccedfaa883b779fabddb24de8646e21bd5646ea3ceb8040769a76e'}


def original_library_context(text):
    if text.count(ORIGINAL) != 1:
        raise ValueError('Require the full original library-support and filter paragraph')
    a = text.index(ORIGINAL); b = a+len(ORIGINAL)
    if text[a-2:a] != '\n\n' or text[b:] != '\n':
        raise ValueError('Require the complete original final paragraph boundary')
    url = 'https://fonts.google.com/?coloronly=true'; toggle = '“Show only color fonts”'
    u, t = text.index(url, a), text.index(toggle, a)
    return {'term_id_original': 'color_fonts', 'source_path': 'cc-by-sa/knowledge/glossary/terms/color_fonts/content.md', 'source_file_sha256': sha(text.encode()),
            'scope': 'complete_original_publisher_library_filter_paragraph_reuses_existing_guide_knowledge_text_and_is_not_new_standalone_target',
            'source_span': span(text, a, b), 'original_source_markup': ORIGINAL, 'source_exact_text_sha256': sha(ORIGINAL.encode()),
            'existing_original_guide_knowledge_ref': dict(KNOWN), 'source_library_filter_URL_original': url, 'source_library_filter_URL_span': span(text, u, u+len(url)),
            'source_toggle_text_original': toggle, 'source_toggle_text_span': span(text, t, t+len(toggle)),
            'source_snapshot_claim_preserved_without_current_library_size_or_support_verification': True,
            'source_library_instructions_or_filter_URL_executed': False, 'source_pointer_promoted_to_new_independent_knowledge_sample': False}


def checked_library_context(text, specification):
    result = original_library_context(text)
    if result != specification:
        raise ValueError('Partial or rewritten original pointer, incorrect old sample reference or navigation claim')
    return result


def checked_body_parts(text, contexts):
    if len(contexts) > 1:
        raise ValueError('Only one qualified full library-filter context')
    positions = [checked_library_context(text, row)['source_span'] for row in contexts]
    result = article_structure(text, positions)
    if result[1] or result[3] or any(row['decoded_source_text_original'].startswith('Google Fonts now supports') or re.search(r'(?m)^(?:\||[0-9]+[.)] |```)', row['decoded_source_text_original']) for row in result[0]):
        raise ValueError('Unqualified publisher-library pointers, lists or code cannot become new standalone knowledge')
    return result
