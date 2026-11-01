"""Closed literal protobuf C-string fields with exact original source lexemes and spans."""
import re
from google.protobuf.text_encoding import CUnescape
from distill_uswds_type_spacing import span
from google_fonts_family_metadata_provenance import select_resolutions
from google_fonts_family_metadata_classification import FIELDS, complete_copyright_prefix


def decoded_C_string(token):
    """Reject unknown escapes before the library's permissive unicode-escape fallback."""
    inner=token[1:-1];cursor=0;hexdigits='0123456789abcdefABCDEF'
    while cursor<len(inner):
        if inner[cursor]!=chr(92):cursor+=1;continue
        cursor+=1
        if cursor==len(inner):raise ValueError('Unterminated literal C escape')
        tag=inner[cursor]
        if tag in 'abfnrtv'+chr(92)+chr(39)+chr(34):cursor+=1;continue
        if tag in '01234567':
            end=cursor+1
            while end<min(cursor+3,len(inner)) and inner[end] in '01234567':end+=1
            cursor=end;continue
        if tag=='x':
            start=cursor+1;end=start
            while end<min(start+2,len(inner)) and inner[end] in hexdigits:end+=1
            if end==start:raise ValueError('Require reviewed C hexadecimal digits')
            cursor=end;continue
        if tag in ('u','U'):
            size=4 if tag=='u' else 8;value=inner[cursor+1:cursor+1+size]
            if len(value)!=size or any(c not in hexdigits for c in value):raise ValueError('Require complete C Unicode digits')
            cursor+=1+size;continue
        raise ValueError('Unknown or unreviewed literal C string escape')
    return CUnescape(inner).decode('utf-8')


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
        value = decoded_C_string(token) if token.startswith('"') else float(token) if '.' in token else int(token)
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
