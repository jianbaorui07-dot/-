"""Closed original classification fields and complete inline-reserved-name notice prefixes."""
import json
import re
from distill_uswds_type_spacing import span
from google_fonts_family_metadata_provenance import select_resolutions
from google_fonts_family_metadata_provenance_extended import FIELDS as PREVIOUS_FIELDS
FIELDS={key:set(value) for key,value in PREVIOUS_FIELDS.items()}
FIELDS[()].update({'stroke','classifications','primary_script'})


def literal_metadata_fields(text):
    fields = []; blocks = []; stack = []; counts = {}; cursor = 0
    for line in text.splitlines(keepends=True):
        raw = line.rstrip('\r\n'); content = raw.strip(); path = tuple(x['name'] for x in stack)
        if not content:
            cursor += len(line); continue
        opening = re.fullmatch(r'[ \t]*([a-z_][a-z0-9_]*) \{[ \t]*', raw)
        if opening:
            name = opening[1]
            if path + (name,) not in FIELDS: raise ValueError('Unreviewed metadata message scope')
            parent = tuple((x['name'], x['ordinal']) for x in stack); key = (parent, name)
            ordinal = counts.get(key, 0); counts[key] = ordinal + 1
            stack.append({'name': name, 'ordinal': ordinal, 'start': cursor}); cursor += len(line); continue
        if content == '}':
            if not stack: raise ValueError('Orphan metadata closing delimiter')
            item = stack[-1]; scope = [{'message_name_original': x['name'], 'message_occurrence_ordinal': x['ordinal']} for x in stack]
            blocks.append({'source_scope_original': scope, 'source_block_span': span(text, item['start'], cursor + len(raw))})
            stack.pop(); cursor += len(line); continue
        match = re.fullmatch(r'[ \t]*([a-z_][a-z0-9_]*):[ \t]+("(?:[^"\\]|\\.)*"|[-+]?[0-9]+(?:\.[0-9]+)?)[ \t]*', raw)
        if match is None or match[1] not in FIELDS[path]: raise ValueError('Unreviewed metadata scalar syntax or scope')
        name, token = match[1], match[2]; parent = tuple((x['name'], x['ordinal']) for x in stack); key = (parent, name)
        ordinal = counts.get(key, 0); counts[key] = ordinal + 1
        value = json.loads(token) if token.startswith('"') else float(token) if '.' in token else int(token)
        numeric = (path, name) in {(('fonts',), 'weight'), (('axes',), 'min_value'), (('axes',), 'max_value'), (('registry_default_overrides',), 'value')}
        if numeric == isinstance(value, str) or (path == ('fonts',) and name == 'weight' and type(value) is not int):
            raise ValueError('Metadata scalar type differs from reviewed field')
        fields.append({'source_scope_original': [{'message_name_original': x['name'], 'message_occurrence_ordinal': x['ordinal']} for x in stack],
            'source_field_original': name, 'source_field_occurrence_ordinal': ordinal,
            'source_storage_kind': 'textproto_string' if isinstance(value, str) else 'textproto_numeric_literal',
            'decoded_value_original': value, 'source_lexeme_original': token,
            'source_value_span': span(text, cursor + match.start(2), cursor + match.end(2)),
            'source_field_span': span(text, cursor, cursor + len(raw))})
        cursor += len(line)
    if stack: raise ValueError('Unclosed metadata message scope')
    blocks.sort(key=lambda r: r['source_block_span']['unicode_start'])
    return {'literal_scalar_fields_original': fields, 'message_blocks_original': blocks}


def complete_copyright_prefix(text):
    match=re.search(r'\r?\n[ \t]*\r?\n',text)
    if match is None:raise ValueError('Require the complete copyright paragraph before the OFL grant')
    prefix=text[:match.start()];lines=prefix.splitlines()
    if not lines or not lines[0].startswith('Copyright') or any(not line.startswith(('Copyright','with Reserved Font Name ')) for line in lines):
        raise ValueError('Unreviewed complete original notice copyright/reserved-name prefix')
    if any('Reserved Font Name' in line for line in lines) and len(lines)>1 and not lines[-1].startswith('with Reserved Font Name '):
        raise ValueError('Keep the exact original reserved-name line as part of the copyright prefix')
    return {'notice_copyright_prefix_original':prefix,'notice_copyright_prefix_span':span(text,0,match.start()),
        'notice_original_line_ending_counts':{'crlf':text.count('\r\n'),'bare_lf':text.count('\n')-text.count('\r\n'),'bare_cr':text.count('\r')-text.count('\r\n')}}
