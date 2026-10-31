"""New using_type subset, complete inert source fences and original numbered tracking rules."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks, original_figure
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE = 'cc-by-sa/knowledge/modules/using_type/'
HOLD_SCOPES = {'inert_original_pseudocode_fence_not_executed_or_training_prose', 'editorial_source_link_comment_held_not_executed',
    'complete_paragraph_with_external_book_and_guideline_quotations_held', 'complete_paragraph_with_external_book_attribution_held',
    'complete_paragraph_with_external_article_quotation_held', 'complete_external_article_blockquote_held'}


def select_new_module(module_path, fields, old_module_paths, old_lesson_ids, selected, available):
    native = [f['decoded_value_original'] for f in fields if f['source_field_original'] == 'lessons']
    if module_path != BASE + 'module.textproto' or module_path in set(old_module_paths) or len(native) != 24 or len(native) != len(set(native)):
        raise ValueError('Keep one absent exact module path and all 24 unique original lesson fields')
    return selected_new_lessons(native, old_lesson_ids, selected, available)


def asset_path(path, relative):
    if not path.startswith(BASE + 'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg', relative):
        raise ValueError('Only inert full source-relative SVG metadata within this original module is reviewed')
    return str(PurePosixPath(path).parent / relative)


def numbered_tracking_list(text, a, b, boundary):
    raw = text[a:b]
    if boundary['kind'] != 'original_three_tracking_rules_numbered_list' or boundary['source_span'] != span(text, a, b) or boundary['source_item_count'] != 3:
        raise ValueError('Only the complete original three-rule source list is reviewed')
    items = []; cursor = a
    for ordinal, line in enumerate(raw.splitlines(keepends=True)):
        value = line.rstrip('\r\n'); prefix = str(ordinal + 1) + '. '
        if not value.startswith(prefix) or not value[len(prefix):].strip(): raise ValueError('Original numbered tracking rule order differs')
        items.append({'source_item_ordinal': ordinal, 'source_item_markup_original': value, 'source_item_text_original': value[len(prefix):],
            'source_indentation_spaces_original': 0, 'source_marker_lexeme_original': prefix[:-1], 'source_explicit_number_original': str(ordinal + 1),
            'source_parent_item_ordinal_from_indentation': None, 'source_item_span': span(text, cursor, cursor + len(value)),
            'source_item_text_span': span(text, cursor + len(prefix), cursor + len(value)), 'source_following_line_ending_original': line[len(value):]})
        cursor += len(line)
    if len(items) != 3 or cursor != b: raise ValueError('Do not truncate or extend the literal original list')
    return {'source_list_role': boundary['kind'], 'source_span': span(text, a, b), 'source_list_markup_original': raw,
        'source_items_original_in_order': items, 'source_nesting_is_indentation_only_not_inferred_semantics': True}


def structured_spacing_article(text, holds, boundaries):
    blocks = original_blocks(text); block_set = set(blocks)
    fences = {(m.start(), m.end()) for m in re.finditer(r'(?m)^```[^\r\n]*\r?\n[\s\S]*?^```[ \t]*(?=\r?\n|$)', text)}
    held = set(); held_fences = set()
    for hold in holds:
        s = hold['source_span']; interval = (s['unicode_start'], s['unicode_end']); scope = hold['scope']
        if scope not in HOLD_SCOPES or span(text, *interval) != s or interval in held: raise ValueError('Unknown, duplicate or changed complete source hold')
        if scope == 'inert_original_pseudocode_fence_not_executed_or_training_prose':
            if interval not in fences: raise ValueError('The entire multi-paragraph pseudocode fence must be held, not just opening or closing blocks')
            held_fences.add(interval)
        elif interval not in block_set:
            raise ValueError('Keep the complete source quote/comment paragraph, never a repaired substring')
        held.add(interval)
    if held_fences != fences: raise ValueError('Every complete source fence must remain inert and outside original author prose')
    ordered_holds = sorted(held)
    if any(a < prior_b for (_, prior_b), (a, _) in zip(ordered_holds, ordered_holds[1:])): raise ValueError('Source hold intervals cannot overlap')
    approved = {}
    for boundary in boundaries:
        s = boundary['source_span']; interval = (s['unicode_start'], s['unicode_end'])
        if interval not in block_set or interval in approved or span(text, *interval) != s: raise ValueError('Literal list requires a unique whole source block')
        approved[interval] = boundary
    figures = list(re.finditer(r'<figure>[\s\S]*?</figure>', text)); prose = []; headings = []; lists = []; consumed = set()
    if any(f.start() < b and a < f.end() for f in figures for a, b in held): raise ValueError('A source hold cannot consume a figure')
    for a, b in blocks:
        raw = text[a:b]
        if any(a < hb and ha < b for ha, hb in held) or any(a < f.end() and f.start() < b for f in figures): continue
        heading = re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)', raw)
        if (a, b) in approved:
            lists.append(numbered_tracking_list(text, a, b, approved[a, b])); consumed.add((a, b))
        elif heading:
            headings.append({'level': len(heading[1]), 'title_markup_original': heading[2], 'source_span': span(text, a, b)})
        elif raw.startswith(('<', '>', '[//]:', '```', '{%', '![')) or re.match(r'(?:[0-9]+\. |[-*] )', raw) or '![' in raw:
            raise ValueError('Unreviewed list, quote, code, comment or markup cannot become author prose')
        else:
            prose.append({'source_span': span(text, a, b), 'decoded_source_text_original': raw})
    if set(approved) != consumed: raise ValueError('All reviewed literal lists must be consumed exactly once')
    return prose, headings, [original_figure(text, f) for f in figures], lists
