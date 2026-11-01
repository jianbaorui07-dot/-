"""Closed complete Classification reading pointer, inert and outside knowledge targets."""
import re

from distill_rico_annotation_metadata import sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import article_structure

POINTER = 'For a detailed look at classifications broken down by genre and historical period, please read our article [“Making sense of typographic classifications.”](/lesson/making_sense_of_typographic_classifications)'


def checked_pointer(text, specification):
    if text.count(POINTER) != 1:
        raise ValueError('Require the complete qualified internal pointer')
    a = text.index(POINTER); b = a+len(POINTER)
    if text[a-2:a] != '\n\n' or text[b:] != '\n':
        raise ValueError('Require the whole original pointer paragraph')
    expected = {'term_id_original': 'classification', 'source_path': 'cc-by-sa/knowledge/glossary/terms/classification/content.md', 'source_file_sha256': sha(text.encode()),
                'scope': 'complete_original_internal_lesson_resource_pointer_inert_and_outside_standalone_knowledge_targets',
                'source_span': span(text, a, b), 'original_source_markup': POINTER, 'source_resource_URL_original': '/lesson/making_sense_of_typographic_classifications',
                'source_resource_pointer_promoted_to_standalone_knowledge_or_new_guide': False, 'source_resource_instructions_executed_or_URL_navigated': False}
    if expected != specification:
        raise ValueError('Partial/rewritten pointer or invented guide/navigation scope')
    return expected


def checked_body_parts(text, tables, pointers):
    if tables or len(pointers) > 1:
        raise ValueError('Only the reviewed Classification pointer is qualified')
    positions = [checked_pointer(text, row)['source_span'] for row in pointers]
    result = article_structure(text, positions)
    if result[1] or result[3] or any(re.search(r'(?m)^(?:\||[0-9]+[.)] |```|For a detailed look at classifications)', row['decoded_source_text_original']) for row in result[0]):
        raise ValueError('Unqualified tables, pointers, lists or code cannot become standalone prose')
    return result
