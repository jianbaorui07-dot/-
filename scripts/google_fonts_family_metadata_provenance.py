"""Closed literal publisher textproto provenance and immutable exact-name resolution guards."""
import json
import re
from distill_uswds_type_spacing import span
from distill_rico_annotation_metadata import digest

FIELDS = {
    (): {'name', 'designer', 'license', 'category', 'date_added', 'subsets', 'minisite_url'},
    ('fonts',): {'name', 'style', 'weight', 'filename', 'post_script_name', 'full_name', 'copyright'},
    ('axes',): {'tag', 'min_value', 'max_value'},
    ('registry_default_overrides',): {'key', 'value'},
    ('source',): {'repository_url', 'commit', 'branch'},
    ('source', 'files'): {'source_file', 'dest_file'},
}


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


def select_resolutions(unresolved_mentions, profile_descriptors, old_linked_mention_refs=()):
    names = {}; identities = set()
    for p in profile_descriptors:
        row = p['row']; identity = (p['namespace'], row['profile_id'])
        if identity in identities: raise ValueError('Repeated typed source profile identity')
        identities.add(identity)
        if p['namespace'] != 'source_only' or not row['profile_id'].startswith('source-font-family-'):
            raise ValueError('New resolution requires the declared source-only namespace')
        if row['native_font_availability_rechecked'] is not False or row['native_variant_or_visual_verification_performed'] is not False:
            raise ValueError('Native readiness is outside source-only resolution')
        source = row['metadata_reference']
        if (source['repo'], source['revision']) != ('google/fonts', p['revision']): raise ValueError('Source profile revision differs')
        names.setdefault(row['name'], []).append(p)
    result = []; seen = set(); seen_mentions = set(); old = {digest(rr) for rr in old_linked_mention_refs}
    for item in unresolved_mentions:
        row, mention = item['unresolved'], item['mention']; identity = digest(item['unresolved_ref']); mid = digest(item['mention_ref'])
        if identity in seen or mid in seen_mentions or mid in old: raise ValueError('Repeated resolution or already-linked original mention')
        seen.add(identity); seen_mentions.add(mid)
        if row['original_source_font_mention_ref'] != item['mention_ref'] or row['source_name_original'] != mention['source_name_original']:
            raise ValueError('Unresolved original mention identity/name differs')
        if mention['source_repo'] != 'google/fonts' or mention['source_content_license'] != 'CC-BY-SA-4.0': raise ValueError('Original guide provenance differs')
        if 'source_display_label_is_url_shaped' not in mention:
            if item['mention_ref']['source_manifest'] != 'catalog/distilled/google-fonts-knowledge/explicit-name-profiles-001/manifest.json':
                raise ValueError('Only the exact frozen first-overlay schema lacks the later URL-label flag')
            shaped = mention['source_name_original'].startswith(('fonts.google.com/specimen/', 'https://fonts.google.com/specimen/'))
        else:
            shaped = mention['source_display_label_is_url_shaped']
            if type(shaped) is not bool: raise ValueError('Preserve the explicit original URL-label boolean')
        if shaped: continue
        matches = [p for p in names.get(mention['source_name_original'], []) if p['revision'] == mention['source_revision']]
        if len(matches) > 1: raise ValueError('Ambiguous exact same-revision metadata identity')
        if matches: result.append((item, matches[0]))
    return result
