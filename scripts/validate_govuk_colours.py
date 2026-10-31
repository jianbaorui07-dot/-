#!/usr/bin/env python3
"""Independently audit original colour JSON with AST spans and recursive prior-value lookup."""
import argparse
import ast
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def sha(b): return hashlib.sha256(b).hexdigest()
def digest(v): return sha(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())
def ptr(*parts): return '/' + '/'.join(str(p).replace('~', '~0').replace('/', '~1') for p in parts)
def rgb(value):
    assert re.fullmatch(r'#[0-9A-Fa-f]{6}', value)
    n = int(value[1:], 16)
    return [n >> 16, (n >> 8) & 255, n & 255]


def literal(n):
    if isinstance(n, ast.Dict):
        keys = [literal(k) for k in n.keys]
        assert all(isinstance(k, str) for k in keys) and len(keys) == len(set(keys))
        return dict(zip(keys, [literal(v) for v in n.values]))
    if isinstance(n, ast.List): return [literal(v) for v in n.elts]
    assert isinstance(n, ast.Constant) and isinstance(n.value, str)
    return n.value


def source_span(text, start, end):
    return {'unicode_start': start, 'unicode_end': end, 'utf8_byte_start': len(text[:start].encode()),
        'utf8_byte_end': len(text[:end].encode()), 'exact_source_sha256': sha(text[start:end].encode())}


def frozen(path):
    m = json.loads(path.read_text()); groups = {}
    for e in m['outputs']:
        assert Path(e['path']).name == e['path']; raw = (path.parent / e['path']).read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256']
        if e['path'].endswith('.jsonl'): groups[e['path']] = [json.loads(line) for line in raw.splitlines()]
    return m, groups


def leaves(value, path=()):
    if isinstance(value, dict):
        for k,v in value.items(): yield from leaves(v, path + (k,))
    elif isinstance(value, list):
        for i,v in enumerate(value): yield from leaves(v, path + (i,))
    elif isinstance(value, str) and re.fullmatch(r'#[0-9A-Fa-f]{6}', value): yield path, value


def validate(output):
    m, groups = frozen(output / 'manifest.json'); fp = m['input_fingerprint']
    plan_file = ROOT / m['plan']; assert sha(plan_file.read_bytes()) == fp['plan_sha256']; plan = json.loads(plan_file.read_text())
    assert (m['source_repo'], m['source_revision'], m['license']) == (plan['repo'], plan['revision'], plan['data_license'])
    parent = ROOT / plan['parent_prose_manifest']; assert sha(parent.read_bytes()) == fp['parent_prose_manifest_sha256']
    pm, pg = frozen(parent)
    table_path = ROOT / plan['parent_tables_manifest']; assert sha(table_path.read_bytes()) == fp['parent_tables_manifest_sha256']
    tm, _ = frozen(table_path)
    source_text = {}
    for e in pm['sources']:
        raw = (ROOT / '.collection-work/source-checks/govuk-guidance-001' / e['git_blob_sha']).read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256'] == pm['inputs'][e['path']]
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        source_text[e['path']] = raw.decode()
    for path,e in plan['files'].items():
        raw = (ROOT / plan['cache'] / e['git_blob_sha']).read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        source_text[path] = raw.decode()
    assert m['sources'] == plan['files']
    for scripts in [pm['script_sha256'], tm['input_fingerprint']['scripts'], fp['scripts']]:
        for name,value in scripts.items(): assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == value
    expected_refs = collections.defaultdict(list)
    expected_prior_files = {
        'catalog/distilled/radix-colors/manifest.json': {'color-scales.jsonl'},
        'catalog/distilled/auric-contrast/knowledge-001/manifest.json': {'source-colors.jsonl'},
        'catalog/distilled/colour-dictionary/metadata-001/manifest.json': {'colors.jsonl'},
        'catalog/distilled/colour-website/metadata-001/manifest.json': {'colors.jsonl', 'palettes.jsonl'},
    }
    assert set(fp['prior_manifests']) == set(expected_prior_files)
    for path, expected_sha in fp['prior_manifests'].items():
        mf = ROOT / path; assert sha(mf.read_bytes()) == expected_sha; prior, prior_groups = frozen(mf)
        for name in expected_prior_files[path]:
            for row in prior_groups[name]:
                if 'radix-colors/' in path and (row['alpha_variant'] or row['color_space'] != 'srgb'): continue
                for leaf_path, value in leaves(row):
                    if 'radix-colors/' in path: allowed = len(leaf_path) == 3 and leaf_path[0] == 'steps' and isinstance(leaf_path[1], int) and leaf_path[2] == 'original_value'
                    elif 'auric-contrast/' in path: allowed = leaf_path == ('source_cells_original', 'hex')
                    elif name == 'palettes.jsonl': allowed = len(leaf_path) == 3 and leaf_path[0] == 'members_in_source_slot_order' and isinstance(leaf_path[1], int) and leaf_path[2] == 'hex_original'
                    else: allowed = leaf_path == ('source_color_original', 'hex')
                    if not allowed: continue
                    expected_refs[tuple(rgb(value))].append({'path': str((mf.parent / name).relative_to(ROOT)),
                        'record_id': row.get('sample_id', row.get('scale_id')), 'record_sha256': digest(row),
                        'value_json_pointer': ptr(*leaf_path), 'hex_original': value, 'source_manifest': path, 'source_license': prior['license']})
    text = source_text['data/colours.json']; data = json.loads(text); tree = ast.parse(text, mode='eval').body
    assert literal(tree) == data and list(data) == ['functional', 'palette']
    lines = text.splitlines(keepends=True)
    def bounds(n):
        a = sum(map(len,lines[:n.lineno-1])) + len(lines[n.lineno-1].encode()[:n.col_offset].decode())
        b = sum(map(len,lines[:n.end_lineno-1])) + len(lines[n.end_lineno-1].encode()[:n.end_col_offset].decode())
        return a,b
    contexts = groups['guidance-context.jsonl']; assert len(contexts) == 1; c = contexts[0]
    page = next(p for p in pg['source-pages.jsonl'] if p['source_path'] == 'src/styles/colour/index.md')
    assert c['source_page'] == page
    cid = 'govuk-colour-context-' + digest([plan['repo'], plan['revision'], page['source_sha256']])[:24]
    assert c['context_id'] == cid and c['functional_hidden_groups_original'] == ['Print']
    assert c['source_colour_template_locators'] == [r for r in pg['excluded-source-blocks.jsonl'] if r['source_path'] == page['source_path'] and 'colourTable(' in source_text[page['source_path']][r['start']:r['end']]]
    assert c['title_caption_mismatch_not_repaired'] and c['source_variable_usage_conditions_required']
    assert not c['template_rendered_or_executed'] and not c['brand_or_organisation_rights_inferred'] and not c['universal_palette_or_accessibility_judgment']
    assert c['source_data_path'] == 'data/colours.json' and c['source_template_path'] == 'views/macros/_colour-table.njk'
    assert 'colours is defined in ./data/colours.json' in source_text[c['source_template_path']]
    assert 'hiddenGroups: ["Print"]' in source_text[page['source_path']]
    rows = groups['source-colours.jsonl']; source_groups = groups['source-groups.jsonl']; aliases = groups['rgb-aliases.jsonl']
    assert len({r['occurrence_id'] for r in rows}) == len(rows)
    expected_alias_ids = collections.defaultdict(list); index = group_number = 0
    for kind_node, group_node in zip(tree.keys, tree.values):
        kind = literal(kind_node)
        for gi, (key_node, list_node) in enumerate(zip(group_node.keys, group_node.values)):
            group = literal(key_node); gid = 'govuk-colour-group-' + digest([plan['repo'],plan['revision'],kind,group])[:24]
            ids = []; visible = not (kind == 'functional' and group == 'Print')
            for i,node in enumerate(list_node.elts):
                original = literal(node); assert original == data[kind][group][i]
                rid = 'govuk-colour-occurrence-' + digest([plan['repo'],plan['revision'],ptr(kind,group,i),original])[:24]
                ids.append(rid); rgb_value = rgb(original['colour']); aid = 'opaque-srgb8-' + digest(rgb_value)[:24]
                expected = {'occurrence_id':rid,'source_set':kind,'group_id':gid,'source_group_original':group,'source_row_index':i,
                    'source_json_pointer':ptr(kind,group,i),'source_record_original':original,'source_field_order':list(original),
                    'source_record_sha256':digest(original),'source_span':source_span(text,*bounds(node)),
                    'notes_field_present':'notes' in original,'rgb8_from_source_hex':rgb_value,'rgb_value_id':aid,
                    'source_page_visible':visible,'source_context_id':cid,'source_specific_usage_relation':True,'human_preference_vote':False}
                assert rows[index] == expected; index += 1; expected_alias_ids[tuple(rgb_value)].append(rid)
            assert source_groups[group_number] == {'group_id':gid,'source_set':kind,'source_group_original':group,
                'source_group_index':gi,'source_json_pointer':ptr(kind,group),'source_occurrence_ids':ids,'source_page_visible':visible,'source_context_id':cid}
            group_number += 1
    assert index == len(rows) and group_number == len(source_groups) and len(expected_alias_ids) == len(aliases)
    assert len({tuple(r['rgb8']) for r in aliases}) == len(aliases)
    for a in aliases:
        key = tuple(a['rgb8']); assert a['source_occurrence_ids'] == expected_alias_ids[key]
        assert a['exact_srgb8_sha256'] == digest(list(key)) and a['rgb_value_id'] == 'opaque-srgb8-' + digest(list(key))[:24]
        assert rgb(a['hex_lowercase']) == list(key) and a['hex_lowercase'] == a['hex_lowercase'].lower()
        actual = [digest(r) for r in a['exact_prior_value_refs']]; expected = [digest(r) for r in expected_refs[key]]
        assert len(actual) == len(set(actual)) and sorted(actual) == sorted(expected)
        assert 'value only' in a['equality_scope'] and 'not inferred' in a['equality_scope']
    counts = {'source_sets':len(data),'source_groups':len(source_groups),'source_colour_occurrences':len(rows),
        'functional_role_occurrences':sum(r['source_set']=='functional' for r in rows),
        'palette_variant_occurrences':sum(r['source_set']=='palette' for r in rows),'unique_opaque_rgb8_values':len(aliases),
        'source_notes_fields_present':sum('notes' in r['source_record_original'] for r in rows),
        'source_occurrences_hidden_in_page':sum(not r['source_page_visible'] for r in rows),
        'exact_prior_value_reference_links':sum(len(r['exact_prior_value_refs']) for r in aliases),
        'rgb_values_matching_prior_indexes':sum(bool(r['exact_prior_value_refs']) for r in aliases)}
    assert m['counts'] == counts and m['attribution'] == pm['attribution']
    for name in ['OGL-UK-3.0.txt','ATTRIBUTION.txt']: assert (output/name).read_bytes() == (parent.parent/name).read_bytes()
    assert m['new_source_candidates'] == m['new_independent_designs'] == m['new_human_preference_votes'] == m['new_download_bytes'] == 0
    assert not m['raw_material_counters_advanced'] and m['model_training'] == 'not_performed'
    return {'counts_checked':counts,'every_source_json_field_order_note_presence_and_offset_verified':True,
        'independent_ast_spans_and_json_full_reconstruction_verified':True,
        'all_opaque_rgb_aliases_and_prior_value_links_checked_independently':True,
        'original_page_visibility_and_prose_context_links_preserved':True,
        'all_source_parent_prior_script_license_and_output_hashes_verified':True,
        'network_requests_performed':0,'source_templates_executed':False,
        'raw_material_counters_advanced':False,'model_training':'not_performed'}


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args(); result=validate(a.output); a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
