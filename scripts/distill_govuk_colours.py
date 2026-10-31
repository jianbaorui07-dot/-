#!/usr/bin/env python3
"""Offline original colour roles with exact source occurrences and RGB equality links."""
import argparse
import collections
import contextlib
import fcntl
import io
import json
import re
import shutil
from pathlib import Path

from collect_govuk_guidance_metadata import ROOT
from distill_govuk_tables import build as verify_tables, parent_inputs, source_span
from distill_rico_annotation_metadata import digest, encode, sha
from literal_design_tables import LiteralReader

PLAN = ROOT / 'intake/discovery/20261031-govuk-functional-palette-plan.json'
PRIORS = ['radix-colors', 'auric-contrast/knowledge-001', 'colour-dictionary/metadata-001', 'colour-website/metadata-001']
SCRIPTS = ['distill_govuk_colours.py', 'distill_govuk_tables.py', 'literal_design_tables.py',
           'distill_govuk_guidance.py', 'collect_govuk_guidance_metadata.py', 'distill_rico_annotation_metadata.py']


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value: raise ValueError('Duplicate source JSON key')
        value[key] = item
    return value


def colour_source(text):
    if len(text.encode()) > 65536: raise ValueError('Source JSON exceeds reviewed size bound')
    def reject(value): raise ValueError('Non-finite source JSON value: ' + value)
    data = json.loads(text, object_pairs_hook=unique_object, parse_constant=reject)
    reader = LiteralReader(text); node = reader.value(); reader.space()
    if reader.pos != len(text) or node.value != data: raise ValueError('Source JSON/literal span parsing differs')
    if not isinstance(data, dict) or list(data) != ['functional', 'palette']: raise ValueError('Unreviewed source colour sets')
    for kind, groups in data.items():
        if not isinstance(groups, dict): raise ValueError('Source groups must be named objects')
        for group, rows in groups.items():
            if not isinstance(group, str) or not isinstance(rows, list): raise ValueError('Unreviewed colour group schema')
            for row in rows:
                if not isinstance(row, dict) or not {'name', 'colour'} <= set(row) <= {'name', 'colour', 'notes'}:
                    raise ValueError('Unreviewed colour row fields')
                if any(not isinstance(v, str) for v in row.values()) or not re.fullmatch(r'#[0-9a-fA-F]{6}', row['colour']):
                    raise ValueError('Original fields must be strings with an opaque six-digit hex colour')
    return data, node


def pointer(*parts): return '/' + '/'.join(str(p).replace('~', '~0').replace('/', '~1') for p in parts)
def rgb8(value):
    if not isinstance(value, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', value): raise ValueError('Expected opaque source RGB hex')
    return [int(value[i:i + 2], 16) for i in (1, 3, 5)]


def frozen(folder):
    path = folder / 'manifest.json'; m = json.loads(path.read_text()); groups = {}
    for entry in m['outputs']:
        if Path(entry['path']).name != entry['path']: raise ValueError('Frozen output path leaves its folder')
        raw = (folder / entry['path']).read_bytes()
        if len(raw) != entry['bytes'] or sha(raw) != entry['sha256']: raise ValueError('Frozen prior output differs')
        if entry['path'].endswith('.jsonl'): groups[entry['path']] = [json.loads(line) for line in raw.splitlines()]
    return m, groups


def prior_colors(name, groups):
    if name == 'radix-colors':
        for row in groups['color-scales.jsonl']:
            if row['color_space'] != 'srgb' or row['alpha_variant']: continue
            for i, step in enumerate(row['steps']):
                if re.fullmatch(r'#[0-9a-fA-F]{6}', step['original_value']):
                    yield 'color-scales.jsonl', row, row['scale_id'], pointer('steps', i, 'original_value'), step['original_value']
    elif name == 'auric-contrast/knowledge-001':
        for row in groups['source-colors.jsonl']:
            yield 'source-colors.jsonl', row, row['sample_id'], '/source_cells_original/hex', row['source_cells_original']['hex']
    elif name == 'colour-dictionary/metadata-001':
        for row in groups['colors.jsonl']:
            yield 'colors.jsonl', row, row['sample_id'], '/source_color_original/hex', row['source_color_original']['hex']
    elif name == 'colour-website/metadata-001':
        for row in groups['colors.jsonl']:
            yield 'colors.jsonl', row, row['sample_id'], '/source_color_original/hex', row['source_color_original']['hex']
        for row in groups['palettes.jsonl']:
            for i, member in enumerate(row['members_in_source_slot_order']):
                yield 'palettes.jsonl', row, row['sample_id'], pointer('members_in_source_slot_order', i, 'hex_original'), member['hex_original']
    else: raise ValueError('Unreviewed prior colour index')


def inputs():
    plan = json.loads(PLAN.read_text())
    if (plan['repo'], plan['revision'], plan['data_license'], plan['maximum_new_download_bytes']) != (
            'alphagov/govuk-design-system', 'cafbeeac22fcbaadd0112d90c777322e31cd439c', 'OGL-UK-3.0', 0):
        raise ValueError('Expected fixed original content data and offline plan')
    if plan['parent_tables_manifest'] != 'catalog/distilled/govuk-guidance/tables-001/manifest.json':
        raise ValueError('Unreviewed parent table manifest')
    with contextlib.redirect_stdout(io.StringIO()): verify_tables((ROOT / plan['parent_tables_manifest']).parent)
    _, parent, m, contents, parent_groups = parent_inputs()
    if str(parent.relative_to(ROOT)) != plan['parent_prose_manifest']: raise ValueError('Original prose parent differs')
    expected = {'data/colours.json': '0bb59cf751b9e422dc63dfb74d34feee1885f8ec',
                'views/macros/_colour-table.njk': '01b8b746ecf3c7d51b0aa4ffa18ef8a8e6835ca4'}
    if set(plan['files']) != set(expected): raise ValueError('Unreviewed source paths')
    import hashlib
    for path, blob in expected.items():
        e = plan['files'][path]; raw = (ROOT / plan['cache'] / blob).read_bytes()
        if (e['git_blob_sha'], len(raw), sha(raw)) != (blob, e['bytes'], e['sha256']): raise ValueError('Cached source differs')
        if hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() != blob: raise ValueError('Git blob differs')
        contents[path] = raw
    page = contents['src/styles/colour/index.md'].decode(); macro = contents['views/macros/_colour-table.njk'].decode()
    if 'colours is defined in ./data/colours.json' not in macro or not all(s in page for s in ['colourSet: colours.functional', 'colourSet: colours.palette', 'hiddenGroups: ["Print"]']):
        raise ValueError('Original data-to-guidance relationship evidence differs')
    if plan['association_evidence']['functional_hidden_groups_original'] != ['Print']: raise ValueError('Unreviewed source visibility rule')
    priors = {}; references = collections.defaultdict(list)
    for name in PRIORS:
        folder = ROOT / 'catalog/distilled' / name; prior_m, groups = frozen(folder)
        priors[str((folder / 'manifest.json').relative_to(ROOT))] = sha((folder / 'manifest.json').read_bytes())
        for file, row, rid, ptr, value in prior_colors(name, groups):
            references[tuple(rgb8(value))].append({'path': str((folder / file).relative_to(ROOT)),
                'record_id': rid, 'record_sha256': digest(row), 'value_json_pointer': ptr, 'hex_original': value,
                'source_manifest': str((folder / 'manifest.json').relative_to(ROOT)), 'source_license': prior_m['license']})
    return plan, parent, m, contents, parent_groups, priors, references


def build(output):
    plan, parent, pm, contents, pg, priors, refs = inputs()
    fingerprint = {'plan_sha256': sha(PLAN.read_bytes()), 'parent_prose_manifest_sha256': sha(parent.read_bytes()),
        'parent_tables_manifest_sha256': sha((ROOT / plan['parent_tables_manifest']).read_bytes()), 'prior_manifests': priors,
        'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output)
        if old['input_fingerprint'] != fingerprint: raise ValueError('Changed inputs need a new output version')
        if {p.name for p in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}: raise ValueError('Unexpected existing output file')
        print(json.dumps({'state': 'unchanged_after_source_parent_prior_script_and_output_sha_verification', 'counts': old['counts']})); return
    text = contents['data/colours.json'].decode(); data, node = colour_source(text)
    page = next(r for r in pg['source-pages'] if r['source_path'] == 'src/styles/colour/index.md')
    context_id = 'govuk-colour-context-' + digest([plan['repo'], plan['revision'], page['source_sha256']])[:24]
    context = {'context_id': context_id, 'source_page': page,
        'source_data_path': 'data/colours.json', 'source_template_path': 'views/macros/_colour-table.njk',
        'source_colour_template_locators': [r for r in pg['excluded-source-blocks'] if r['source_path'] == page['source_path'] and 'colourTable(' in contents[page['source_path']].decode()[r['start']:r['end']]],
        'functional_hidden_groups_original': ['Print'], 'template_rendered_or_executed': False,
        'title_caption_mismatch_not_repaired': True, 'source_variable_usage_conditions_required': True,
        'brand_or_organisation_rights_inferred': False, 'universal_palette_or_accessibility_judgment': False}
    rows, groups, aliases = [], [], {}
    for kind, source_groups in data.items():
        for group_index, (group, entries) in enumerate(source_groups.items()):
            gid = 'govuk-colour-group-' + digest([plan['repo'], plan['revision'], kind, group])[:24]; ids = []
            visible = not (kind == 'functional' and group == 'Print')
            for i, original in enumerate(entries):
                n = node.children[kind].children[group].children[i]; key = rgb8(original['colour']); rgb_hash = digest(key)
                ptr = pointer(kind, group, i); rid = 'govuk-colour-occurrence-' + digest([plan['repo'], plan['revision'], ptr, original])[:24]
                aid = 'opaque-srgb8-' + rgb_hash[:24]; ids.append(rid)
                rows.append({'occurrence_id': rid, 'source_set': kind, 'group_id': gid, 'source_group_original': group,
                    'source_row_index': i, 'source_json_pointer': ptr, 'source_record_original': original,
                    'source_field_order': list(original), 'source_record_sha256': digest(original),
                    'source_span': source_span(text, n.start, n.end), 'notes_field_present': 'notes' in original,
                    'rgb8_from_source_hex': key, 'rgb_value_id': aid, 'source_page_visible': visible,
                    'source_context_id': context_id, 'source_specific_usage_relation': True, 'human_preference_vote': False})
                if aid not in aliases:
                    aliases[aid] = {'rgb_value_id': aid, 'rgb8': key, 'exact_srgb8_sha256': rgb_hash,
                        'hex_lowercase': original['colour'].lower(), 'source_occurrence_ids': [],
                        'exact_prior_value_refs': refs.get(tuple(key), []), 'equality_scope': 'Opaque numeric 8-bit sRGB value only; role, licence, brand, pixel, aesthetic and accessibility equivalence are not inferred.'}
                aliases[aid]['source_occurrence_ids'].append(rid)
            groups.append({'group_id': gid, 'source_set': kind, 'source_group_original': group, 'source_group_index': group_index,
                'source_json_pointer': pointer(kind, group), 'source_occurrence_ids': ids, 'source_page_visible': visible, 'source_context_id': context_id})
    counts = {'source_sets': len(data), 'source_groups': len(groups), 'source_colour_occurrences': len(rows),
        'functional_role_occurrences': sum(r['source_set'] == 'functional' for r in rows),
        'palette_variant_occurrences': sum(r['source_set'] == 'palette' for r in rows), 'unique_opaque_rgb8_values': len(aliases),
        'source_notes_fields_present': sum(r['notes_field_present'] for r in rows),
        'source_occurrences_hidden_in_page': sum(not r['source_page_visible'] for r in rows),
        'exact_prior_value_reference_links': sum(len(r['exact_prior_value_refs']) for r in aliases.values()),
        'rgb_values_matching_prior_indexes': sum(bool(r['exact_prior_value_refs']) for r in aliases.values())}
    manifest = {'state': 'traceable_original_functional_colour_and_palette_relationships_prepared_offline',
        'source_repo': plan['repo'], 'source_revision': plan['revision'], 'source_data_path': 'data/colours.json',
        'plan': str(PLAN.relative_to(ROOT)), 'sources': plan['files'], 'input_fingerprint': fingerprint,
        'license': 'OGL-UK-3.0', 'attribution': pm['attribution'], 'counts': counts,
        'new_source_candidates': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0,
        'new_download_bytes': 0, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': ['The 89 original relationships are source-specific role/variant occurrences, not independent designs or votes.',
            'All source names, notes, absent fields and group order remain original. Source instructions are quoted data, not actions.',
            'Print is retained from the source but explicitly hidden in the original colour-page argument. No rendered caption is invented.',
            'Original web guidance prefers semantic Sass variables for live services; fixed hexadecimal values describe this revision only.',
            'No Sass/Nunjucks execution, tint formula generation, contrast/accessibility certification, human preference or universal harmony rule.',
            'The original content grant does not confer brand/logo/third-party organisation rights; no native assets or organisation palette data are collected.',
            'Exact RGB aliases retain original role relationships and each prior source licence; no pixel or source-reuse claim follows from an RGB match.']}
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in records).encode() for name, records in [
        ('source-colours', rows), ('source-groups', groups), ('rgb-aliases', list(aliases.values())), ('guidance-context', [context])]}
    for name in ['OGL-UK-3.0.txt', 'ATTRIBUTION.txt']: files[name] = (parent.parent / name).read_bytes()
    if any(len(b) > 2 * 1024**2 for b in files.values()): raise ValueError('Derived output exceeds partition bound')
    manifest['outputs'] = [{'path': n, 'bytes': len(b), 'sha256': sha(b)} for n, b in files.items()]
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())): raise RuntimeError('Disk reserve reached')
    output.mkdir(parents=True)
    for name, raw in files.items(): (output / name).write_bytes(raw)
    print(json.dumps({'state': manifest['state'], 'counts': counts}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True)
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(p.parse_args().output)
