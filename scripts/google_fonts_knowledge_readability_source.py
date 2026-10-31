"""Module-aware source selection and literal lists/PNG figures; source examples never execute."""
import re

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE = 'cc-by-sa/knowledge/modules/readability_and_accessibility/'
LIST_ROLES = {'original_pre_reading_prerequisites', 'original_reader_context_observation_list',
    'original_legibility_readability_definitions', 'original_character_disambiguation_examples',
    'original_wcag20_linked_contrast_recommendations_with_size_conditions',
    'original_hyperlink_guidance_with_lead_and_nested_examples', 'original_external_resource_list_metadata_only'}
HOLD_SCOPES = {'inert_original_html_example_not_executed_or_training_prose',
    'editorial_caption_placeholder_complete_paragraph_held_not_silently_repaired'}


def select_new_module(module_path, fields, prior_module_paths, prior_lesson_ids, selected, available):
    if module_path != BASE + 'module.textproto' or module_path in set(prior_module_paths):
        raise ValueError('A new module must have its reviewed original source path, absent from accepted modules')
    native = [f['decoded_value_original'] for f in fields if f['source_field_original'] == 'lessons']
    if native != selected or len(native) != 2:
        raise ValueError('Preserve the complete two-lesson source module order')
    return selected_new_lessons(native, prior_lesson_ids, selected, available)


def source_list(text, a, b, boundary):
    role = boundary['kind']; raw = text[a:b]; lead = boundary['source_lead_original']
    if role not in LIST_ROLES or span(text, a, b) != boundary['source_span']:
        raise ValueError('Unreviewed literal source list role or interval')
    lines = raw.splitlines(keepends=True); cursor = a; lead_span = None
    if lead is not None:
        if role != 'original_hyperlink_guidance_with_lead_and_nested_examples' or lines[0].rstrip('\r\n') != lead:
            raise ValueError('Preserve the exact reviewed mixed-list lead')
        lead_span = span(text, cursor, cursor + len(lead)); cursor += len(lines[0]); lines = lines[1:]
    items = []; parent = None
    for ordinal, line in enumerate(lines):
        value = line.rstrip('\r\n'); match = re.fullmatch(r'( *)([-*]) ([^\r\n]+)', value)
        if match is None or not match[3].strip():
            raise ValueError('Only complete original star/dash item lines are reviewed')
        indentation = len(match[1]); marker = match[2]
        if indentation == 0:
            parent_id = None; parent = ordinal
        elif indentation == 4 and marker == '-' and parent is not None and role == 'original_hyperlink_guidance_with_lead_and_nested_examples':
            parent_id = parent
        else:
            raise ValueError('Only the two source-indented hyperlink examples may nest')
        items.append({'source_item_ordinal': ordinal, 'source_item_markup_original': value, 'source_item_text_original': match[3],
            'source_indentation_spaces_original': indentation, 'source_marker_lexeme_original': marker,
            'source_parent_item_ordinal_from_indentation': parent_id, 'source_item_span': span(text, cursor, cursor + len(value)),
            'source_item_text_span': span(text, cursor + match.start(3), cursor + match.end(3)),
            'source_following_line_ending_original': line[len(value):]})
        cursor += len(line)
    if cursor != b or not items:
        raise ValueError('Incomplete original list or source line ending')
    return {'source_list_role': role, 'source_span': span(text, a, b), 'source_list_markup_original': raw,
        'source_lead_original': lead, 'source_lead_span': lead_span, 'source_items_original_in_order': items,
        'source_nesting_is_indentation_only_not_inferred_semantics': True}


def source_figure(text, figure):
    raw = figure.group(); images = list(re.finditer(r'!\[([^\]\r\n]*)\]\((images/[a-zA-Z0-9._-]+\.(?:svg|png))\)', raw))
    captions = list(re.finditer(r'<figcaption>([\s\S]*?)</figcaption>', raw))
    if len(images) != 1 or len(captions) > 1 or raw.count('<figcaption>') != len(captions):
        raise ValueError('One inert source-relative SVG/PNG and at most one original caption are reviewed')
    image = images[0]; start = figure.start()
    row = {'source_figure_span': span(text, figure.start(), figure.end()), 'source_reference_syntax_original': 'html_figure',
        'image_path_original': image[2], 'image_path_source_span': span(text, start + image.start(2), start + image.end(2)),
        'source_alt_text_original': image[1], 'source_alt_span': span(text, start + image.start(1), start + image.end(1)),
        'source_caption_text_original': None, 'source_caption_span': None}
    if captions:
        cap = captions[0]; row['source_caption_text_original'] = cap[1]; row['source_caption_span'] = span(text, start + cap.start(1), start + cap.end(1))
    return row


def asset_path(path, relative):
    from pathlib import PurePosixPath
    if not path.startswith(BASE + 'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[a-zA-Z0-9._-]+\.(?:svg|png)', relative):
        raise ValueError('Keep an inert path within the exact original module/article; no asset fetch')
    return str(PurePosixPath(path).parent / relative)


def structured_readability_article(text, holds, boundaries):
    blocks = original_blocks(text); block_set = set(blocks); approved = {}; consumed = set()
    for h in holds:
        s = h['source_span']; key = (s['unicode_start'], s['unicode_end'])
        if key not in block_set or span(text, *key) != s or h['scope'] not in HOLD_SCOPES:
            raise ValueError('The complete source HTML/editorial block remains an explicit inert gap')
    for boundary in boundaries:
        s = boundary['source_span']; key = (s['unicode_start'], s['unicode_end'])
        if key in approved or key not in block_set or span(text, *key) != s or boundary['kind'] not in LIST_ROLES:
            raise ValueError('Reviewed original list source boundary differs or repeats')
        approved[key] = boundary
    figures = list(re.finditer(r'<figure>[\s\S]*?</figure>', text)); prose = []; headings = []; lists = []
    for f in figures:
        if any(f.start() < h['source_span']['unicode_end'] and h['source_span']['unicode_start'] < f.end() for h in holds):
            raise ValueError('HTML/editorial exclusion cannot consume a source figure')
    for a, b in blocks:
        raw = text[a:b]
        if any(a < h['source_span']['unicode_end'] and h['source_span']['unicode_start'] < b for h in holds) or any(a < f.end() and f.start() < b for f in figures): continue
        heading = re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)', raw)
        if (a, b) in approved:
            lists.append(source_list(text, a, b, approved[a, b])); consumed.add((a, b))
        elif heading:
            headings.append({'level': len(heading[1]), 'title_markup_original': heading[2], 'source_span': span(text, a, b)})
        elif raw.startswith(('<', '>', '[//]:', '```', '{%', '![')) or re.match(r'(?:[0-9]+\. |[-*] )', raw) or '![' in raw or '[CAPTION:' in raw:
            raise ValueError('Unreviewed source code/editorial/list/media cannot enter original prose')
        else:
            prose.append({'source_span': span(text, a, b), 'decoded_source_text_original': raw})
    if consumed != set(approved):
        raise ValueError('Every reviewed complete original source list must be consumed once')
    return prose, headings, [source_figure(text, f) for f in figures], lists
