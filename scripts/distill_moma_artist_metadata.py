#!/usr/bin/env python3
"""Bounded offline MoMA source profiles; preserve original fields, nulls and literal identifier assertions."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

from literal_design_tables import LiteralReader

ROOT = Path(__file__).resolve().parents[1]
REPO = 'MuseumofModernArt/collection'
REVISION = '51a140dae6e6d9bc91f6d711f662df60c80b4f8a'
SOURCE = 'Artists.json'
PAYLOAD_SHA256 = 'bc6a0f649e9c4befca2d4220d0c63d34f78b027ae931953b4b45374248da4f8d'
PAYLOAD_BYTES = 3613344
QUALIFIED_PLAN_SHA256 = 'e13dc2a8e88cb170b284b56930e97d438fac226de58987b7d9be661720589384'
FIELDS = ['ConstituentID', 'DisplayName', 'ArtistBio', 'Nationality', 'Gender', 'BeginDate', 'EndDate', 'Wiki QID', 'ULAN']
SCRIPTS = ['distill_moma_artist_metadata.py', 'literal_design_tables.py']
OUTPUT = 'catalog/distilled/moma/artist-metadata-001'


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(encode(value).encode())


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Repeated source JSON key')
        result[key] = value
    return result


def frozen(path):
    m = json.loads(path.read_bytes()); groups = {}
    if {p.name for p in path.parent.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
        raise ValueError('Unexpected frozen output member')
    for entry in m['outputs']:
        if Path(entry['path']).name != entry['path'] or entry['path'] in groups:
            raise ValueError('Repeated or nonlocal output member')
        raw = (path.parent / entry['path']).read_bytes()
        if len(raw) != entry['bytes'] or sha(raw) != entry['sha256']:
            raise ValueError('Frozen output bytes differ')
        groups[entry['path']] = [json.loads(line) for line in raw.decode().splitlines()]
    return m, groups


def kind(value):
    try:
        return {type(None): 'null', str: 'string', int: 'integer', bool: 'boolean'}[type(value)]
    except KeyError as error:
        raise ValueError('Unreviewed source metadata value type') from error


def value_id(value):
    return 'moma-json-value-' + digest([kind(value), value])[:24]


def span(text, start, end):
    return {'unicode_start': start, 'unicode_end': end, 'utf8_byte_start': len(text[:start].encode()),
            'utf8_byte_end': len(text[:end].encode()), 'exact_source_sha256': sha(text[start:end].encode())}


def inputs(plan_path):
    if sha(plan_path.read_bytes()) != QUALIFIED_PLAN_SHA256:
        raise ValueError('Use the exact accepted source qualification; a different slice needs its own version')
    p = json.loads(plan_path.read_bytes())
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC0-1.0', 0):
        raise ValueError('Unqualified fixed source or metadata licence')
    if p['maximum_source_file_bytes'] != 4 * 1024**2 or p['minimum_free_bytes'] != 6442450944 or p['pending_archive_limit_bytes'] != 8589934592:
        raise ValueError('Reviewed source and cloud bounds differ')
    if type(p['maximum_new_payload_bytes']) is not int or not 0 < p['maximum_new_payload_bytes'] <= 262144:
        raise ValueError('Selected output byte bound differs')
    if p['cache'] != '.collection-work/source-checks/moma-qualification-001':
        raise ValueError('Unexpected fixed Git metadata cache')
    expected_files = {'README.md', 'LICENSE.md', '.gitattributes', 'Artists.json', 'Artists.csv', 'Artworks.json', 'Artworks.csv'}
    if set(p['files']) != expected_files:
        raise ValueError('Fixed grant/attribute/LFS pointer member set differs')
    docs = {}
    for path, e in p['files'].items():
        raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes()
        if len(raw) != e['bytes'] or len(raw) > 32768 or sha(raw) != e['sha256']:
            raise ValueError('Fixed Git document size or SHA differs')
        if hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() != e['git_blob_sha']:
            raise ValueError('Fixed Git blob identity differs')
        docs[path] = raw
    if sum(map(len, docs.values())) > 65536:
        raise ValueError('Fixed Git metadata documents exceed bound')
    if ('This datasets are placed in the public domain using a [CC0 License]' not in docs['README.md'].decode()
        or 'Images are not included and are not part of the dataset.' not in docs['README.md'].decode()
        or b'CC0 1.0 Universal' not in docs['LICENSE.md']):
        raise ValueError('Dataset-specific waiver or image exclusion changed')
    spec = p['metadata_payload']
    if (spec['source_path'], spec['payload_sha256'], spec['payload_bytes'], spec['pointer_git_blob_sha']) != (
        SOURCE, PAYLOAD_SHA256, PAYLOAD_BYTES, p['files'][SOURCE]['git_blob_sha']):
        raise ValueError('Fixed LFS payload identity differs')
    if spec['payload_cache'] != '.collection-work/metadata-cache/moma-artists/' + PAYLOAD_SHA256:
        raise ValueError('Unexpected fixed payload cache')
    if docs[SOURCE].decode() != f'version https://git-lfs.github.com/spec/v1\noid sha256:{PAYLOAD_SHA256}\nsize {PAYLOAD_BYTES}\n':
        raise ValueError('Source Git LFS pointer differs')
    raw = (ROOT / spec['payload_cache']).read_bytes()
    if len(raw) != PAYLOAD_BYTES or sha(raw) != PAYLOAD_SHA256 or len(raw) > p['maximum_source_file_bytes']:
        raise ValueError('Complete cached LFS metadata bytes differ; no network fallback')
    text = raw.decode(); rows = json.loads(text, object_pairs_hook=no_duplicate_keys)
    if type(rows) is not list or len(rows) != 15999 or any(type(r) is not dict or list(r) != FIELDS for r in rows):
        raise ValueError('Actual complete source schema/count/order differs')
    ids = [r['ConstituentID'] for r in rows]
    if any(type(i) is not int or i <= 0 for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Original ConstituentIDs must remain unique positive integers')
    selectors = p['selected_artist_source_records']; maximum = p['maximum_selected_artist_records']
    if type(maximum) is not int or not 1 <= len(selectors) == maximum <= 32:
        raise ValueError('Bounded selected profile count differs')
    selected_ids = []; indices = []
    for s in selectors:
        index, sid = s['source_row_index'], s['ConstituentID_original']
        if type(index) is not int or not 0 <= index < len(rows) or type(sid) is not int:
            raise ValueError('Original row/ID types differ')
        row = rows[index]
        if row['ConstituentID'] != sid or row['DisplayName'] != s['DisplayName_original'] or digest(row) != s['source_record_sha256']:
            raise ValueError('Exact source row/ID/name/hash selection differs')
        if any(type(row[k]) is not int for k in ('ConstituentID', 'BeginDate', 'EndDate')):
            raise ValueError('Original integer fields must not be normalized')
        if any(row[k] is not None and type(row[k]) is not str for k in FIELDS if k not in ('ConstituentID', 'BeginDate', 'EndDate')):
            raise ValueError('Original nullable source strings differ')
        selected_ids.append(sid); indices.append(index)
    if len(set(selected_ids)) != len(selectors) or indices != sorted(set(indices)):
        raise ValueError('Repeated or reordered selected source identity')
    seed = p['literal_name_candidate_selection_not_identity_join']
    if [r['ConstituentID'] for r in rows if r['DisplayName'] in seed['candidate_DisplayName_literals']] != selected_ids:
        raise ValueError('Literal source candidate selection differs; no fuzzy identity joins')
    if sorted(set(seed['candidate_DisplayName_literals']) - {rows[i]['DisplayName'] for i in indices}) != seed['unmatched_literals']:
        raise ValueError('Unmatched candidate literals changed')
    anchor = ROOT / p['execution_anchor_context_manifest']
    if sha(anchor.read_bytes()) != p['execution_anchor_context_manifest_sha256']:
        raise ValueError('Accepted execution anchor differs')
    am, _ = frozen(anchor)
    for script, h in am['input_fingerprint']['scripts'].items():
        if Path(script).name != script or sha((ROOT / 'scripts' / script).read_bytes()) != h:
            raise ValueError('Accepted anchor producer/helper fingerprint differs')
    return p, text, rows, docs


def array_records(text):
    decoder = json.JSONDecoder(); i = 0
    def space(pos):
        while pos < len(text) and text[pos].isspace(): pos += 1
        return pos
    i = space(i)
    if text[i] != '[': raise ValueError('Expected original JSON array')
    i = space(i + 1); index = 0
    while text[i] != ']':
        start = i; row, end = decoder.raw_decode(text, i)
        yield index, start, end, row
        index += 1; i = space(end)
        if text[i] == ',': i = space(i + 1)
        elif text[i] != ']': raise ValueError('Unexpected source array separator')
    if space(i + 1) != len(text): raise ValueError('Unexpected trailing source data')


def build(plan_path, output):
    plan_path, output = plan_path.resolve(), output.resolve()
    if output != ROOT / OUTPUT:
        raise ValueError('Keep this bounded source slice in its exact version path')
    p, text, rows, docs = inputs(plan_path)
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'source_payload_sha256': PAYLOAD_SHA256,
        'git_document_sha256': {s: sha(raw) for s, raw in docs.items()},
        'execution_anchor_manifest_sha256': p['execution_anchor_context_manifest_sha256'],
        'scripts': {s: sha((ROOT / 'scripts' / s).read_bytes()) for s in SCRIPTS}}
    if output.exists():
        m, _ = frozen(output / 'manifest.json')
        if m['input_fingerprint'] != fp:
            raise ValueError('Changed source/plan/scripts need a new output version')
        print(json.dumps({'state': 'unchanged_after_exact_LFS_grant_selected_rows_plan_scripts_anchor_and_output_sha_verification', 'counts': m['counts']})); return
    profiles = []; facts = []; aliases = {}; identifiers = []
    selected = {s['source_row_index']: s for s in p['selected_artist_source_records']}
    for index, start, end, row in array_records(text):
        if index not in selected: continue
        node = LiteralReader(text[start:end], base=start).value()
        if node.value != row or row != rows[index]: raise ValueError('Independent original record readers disagree')
        sid = row['ConstituentID']; pid = 'moma-artist-profile-' + digest([REPO, REVISION, SOURCE, sid, digest(row)])[:24]; field_ids = []
        for field, child in node.children.items():
            value = row[field]; prov = {'json_pointer': '/' + str(index) + '/' + field.replace('~', '~0').replace('/', '~1'),
                'source_value_span': span(text, child.start, child.end), 'decoded_value_sha256': digest(value), 'decoded_value_kind': kind(value)}
            fid = 'moma-field-occurrence-' + digest([REPO, REVISION, SOURCE, index, sid, field, prov])[:24]; vid = value_id(value)
            facts.append({'fact_id': fid, 'profile_id': pid, 'source_field_original': field, 'typed_value_id': vid, 'source_provenance': prov})
            field_ids.append(fid)
            if vid not in aliases:
                aliases[vid] = {'value_id': vid, 'json_value_kind': kind(value), 'value_original': value,
                    'source_fact_ids_in_order': [], 'equality_scope': 'Exact JSON type and value only; field roles, dates, people, professions, artwork identity and preference are not equated.'}
            aliases[vid]['source_fact_ids_in_order'].append(fid)
            if field in ('Wiki QID', 'ULAN') and type(value) is str and value:
                identifiers.append({'assertion_id': 'moma-identifier-assertion-' + digest([fid, field, value])[:24], 'profile_id': pid,
                    'source_field_fact_id': fid, 'source_namespace_original': field, 'identifier_original': value,
                    'external_target_fetched': False, 'cross_source_identity_or_alias_verified': False})
        profiles.append({'sample_id': pid, 'source_repo': REPO, 'source_revision': REVISION, 'source_path': SOURCE,
            'source_payload_sha256': PAYLOAD_SHA256, 'source_row_index': index, 'source_ConstituentID_original': sid,
            'source_record_sha256': digest(row), 'source_record_span': span(text, start, end), 'source_key_order_original': list(row),
            'source_fields_original': row, 'field_fact_ids_in_original_order': field_ids, 'metadata_license': 'CC0-1.0',
            'source_values_or_nulls_or_zero_dates_rewritten': False, 'profession_individual_status_or_external_identity_inferred': False,
            'source_instructions_executed': False})
    if len(profiles) != len(selected): raise ValueError('Selected source profiles are incomplete')
    licence = [{'source_repo': REPO, 'source_revision': REVISION, 'metadata_data_license': 'CC0-1.0',
        'source_git_documents': p['files'], 'source_LFS_payload': p['metadata_payload'],
        'dataset_specific_waiver_and_image_exclusion_checked': True, 'images_fonts_artwork_and_external_web_essays_licensed_by_this_grant': False,
        'existing_external_quote_holds_cleared': False, 'source_contact_or_README_instructions_executed': False}]
    groups = {'artist-profiles.jsonl': profiles, 'field-facts.jsonl': facts, 'typed-value-aliases.jsonl': list(aliases.values()),
        'identifier-assertions.jsonl': identifiers, 'license-context.jsonl': licence}
    counts = {'new_source_artist_metadata_profiles': len(profiles), 'original_field_occurrences': len(facts),
        'exact_typed_json_values': len(aliases), 'original_null_field_occurrences': sum(f['source_provenance']['decoded_value_kind'] == 'null' for f in facts),
        'original_zero_EndDate_values': sum(r['source_fields_original']['EndDate'] == 0 for r in profiles),
        'original_Wiki_QID_assertions': sum(r['source_namespace_original'] == 'Wiki QID' for r in identifiers),
        'original_ULAN_assertions': sum(r['source_namespace_original'] == 'ULAN' for r in identifiers),
        'full_source_artist_rows_verified_not_all_delivered': len(rows), 'new_aesthetic_essays_or_human_preference_votes': 0}
    encoded = {name: ''.join(encode(r) + '\n' for r in records).encode() for name, records in groups.items()}
    m = {'state': 'fixed_CC0_artist_metadata_profiles_with_original_field_and_literal_identifier_provenance_prepared',
        'source_repo': REPO, 'source_revision': REVISION, 'license': 'CC0-1.0', 'plan': str(plan_path.relative_to(ROOT)),
        'input_fingerprint': fp, 'counts': counts, 'publisher_claims_original_separate_from_observation': p['publisher_claims_original_separate_from_observation'],
        'source_instructions_executed': False, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'new_independent_source_candidates': 0, 'new_independent_designs': 0, 'new_original_images_archived': 0,
        'new_human_preference_votes': 0, 'new_network_bytes': 0,
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in encoded.items()]}
    encoded['manifest.json'] = (json.dumps(m, ensure_ascii=False, indent=2) + '\n').encode(); size = sum(map(len, encoded.values()))
    if size > p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free < p['minimum_free_bytes'] + size:
        raise ValueError('Bounded selected metadata payload or cloud reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.' + output.name + '-', dir=output.parent) as folder:
        temp = Path(folder) / 'verified'; temp.mkdir()
        for name, raw in encoded.items(): (temp / name).write_bytes(raw)
        temp.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'derived_payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', required=True, type=Path); parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--offline', action='store_true', required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
