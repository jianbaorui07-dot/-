"""Closed original sample text, classifications/minisite fields and inert language comment provenance."""
import re

from distill_uswds_type_spacing import span
from google_fonts_family_metadata_C_strings import FIELDS as PREVIOUS_FIELDS, decoded_C_string, select_resolutions
from google_fonts_family_notice_plural import complete_copyright_prefix

FIELDS = {key: set(value) for key, value in PREVIOUS_FIELDS.items()}
FIELDS[()].update({'languages', 'is_noto', 'minisite_url', 'classifications'})
FIELDS[('sample_text',)] = {'masthead_full', 'masthead_partial', 'styles', 'tester', 'poster_sm', 'poster_md', 'poster_lg'}


def literal_metadata_fields(text):
    fields = []; blocks = []; comments = []; stack = []; counts = {}; cursor = 0
    for line in text.splitlines(keepends=True):
        raw = line.rstrip('\r\n'); content = raw.strip(); path = tuple(item['name'] for item in stack)
        if not content:
            cursor += len(line)
            continue
        opening = re.fullmatch(r'[ \t]*([a-z_][a-z0-9_]*) \{[ \t]*', raw)
        if opening:
            name = opening[1]
            if path + (name,) not in FIELDS:
                raise ValueError('Unreviewed metadata message scope')
            parent = tuple((item['name'], item['ordinal']) for item in stack); key = (parent, name)
            ordinal = counts.get(key, 0); counts[key] = ordinal + 1
            stack.append({'name': name, 'ordinal': ordinal, 'start': cursor})
            cursor += len(line)
            continue
        if content == '}':
            if not stack:
                raise ValueError('Orphan metadata closing delimiter')
            scope = [{'message_name_original': item['name'], 'message_occurrence_ordinal': item['ordinal']} for item in stack]
            blocks.append({'source_scope_original': scope, 'source_block_span': span(text, stack[-1]['start'], cursor + len(raw))})
            stack.pop(); cursor += len(line)
            continue
        match = re.fullmatch(r'[ \t]*([a-z_][a-z0-9_]*):[ \t]+("(?:[^"\\]|\\.)*"|[-+]?[0-9]+(?:\.[0-9]+)?|true|false)([ \t]*)(#[^\r\n]*)?', raw)
        if match is None or match[1] not in FIELDS[path]:
            raise ValueError('Unreviewed metadata scalar syntax or scope')
        name, token = match[1], match[2]
        if match[4] is not None and (path, name) != ((), 'languages'):
            raise ValueError('Only reviewed root language inline comments are accepted')
        parent = tuple((item['name'], item['ordinal']) for item in stack); key = (parent, name)
        ordinal = counts.get(key, 0); counts[key] = ordinal + 1
        boolean = (path, name) == ((), 'is_noto')
        numeric = (path, name) in {(('fonts',), 'weight'), (('axes',), 'min_value'), (('axes',), 'max_value'), (('registry_default_overrides',), 'value')}
        if boolean:
            if token not in ('true', 'false'):
                raise ValueError('Explicit is_noto requires an original boolean literal')
            value = token == 'true'; kind = 'textproto_boolean_literal'
        elif numeric:
            if token.startswith('"') or token in ('true', 'false'):
                raise ValueError('Numeric metadata cannot be a string or boolean')
            value = float(token) if '.' in token else int(token); kind = 'textproto_numeric_literal'
            if path == ('fonts',) and name == 'weight' and type(value) is not int:
                raise ValueError('Original font weight requires an integer')
        else:
            if not token.startswith('"'):
                raise ValueError('Reviewed textual metadata requires a C string')
            value = decoded_C_string(token); kind = 'textproto_string'
        scope = [{'message_name_original': item['name'], 'message_occurrence_ordinal': item['ordinal']} for item in stack]
        position = len(fields)
        fields.append({'source_scope_original': scope, 'source_field_original': name, 'source_field_occurrence_ordinal': ordinal,
            'source_storage_kind': kind, 'decoded_value_original': value, 'source_lexeme_original': token,
            'source_value_span': span(text, cursor + match.start(2), cursor + match.end(2)),
            'source_field_span': span(text, cursor, cursor + len(raw))})
        if match[4] is not None:
            comments.append({'source_scalar_field_position': position, 'source_scope_original': scope,
                'source_field_original': name, 'source_field_occurrence_ordinal': ordinal,
                'comment_original': match[4], 'source_comment_span': span(text, cursor + match.start(4), cursor + match.end(4)),
                'source_value_to_comment_gap_span': span(text, cursor + match.start(3), cursor + match.end(3))})
        cursor += len(line)
    if stack:
        raise ValueError('Unclosed metadata message scope')
    blocks.sort(key=lambda row: row['source_block_span']['unicode_start'])
    return {'literal_scalar_fields_original': fields, 'message_blocks_original': blocks, 'literal_inline_comments_original': comments}
