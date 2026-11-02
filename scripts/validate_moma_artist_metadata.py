#!/usr/bin/env python3
"""Independent standard-JSON audit of fixed MoMA artist metadata; never import the producer."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re

from validate_cooperhewitt_metadata import json_values
from validate_uswds_colours import frozen

ROOT = Path(__file__).resolve().parents[1]


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(canonical(value).encode())


def source_kind(value):
    return {type(None): 'null', bool: 'boolean', int: 'integer', str: 'string'}[type(value)]


def source_span(text, a, b):
    return {'unicode_start': a, 'unicode_end': b, 'utf8_byte_start': len(text[:a].encode()),
        'utf8_byte_end': len(text[:b].encode()), 'exact_source_sha256': sha(text[a:b].encode())}


def unique_object(pairs):
    keys = [key for key, _ in pairs]
    assert len(keys) == len(set(keys))
    return dict(pairs)


def validate(output):
    output = output.resolve(); mf = output / 'manifest.json'; m, g = frozen(mf)
    assert {p.name for p in output.iterdir()} == {'manifest.json', 'artist-profiles.jsonl', 'field-facts.jsonl',
        'typed-value-aliases.jsonl', 'identifier-assertions.jsonl', 'license-context.jsonl'}
    assert len(m['outputs']) == 5 and len(g) == 5
    assert m['state'] == 'fixed_CC0_artist_metadata_profiles_with_original_field_and_literal_identifier_provenance_prepared'
    assert (m['source_repo'], m['source_revision'], m['license']) == (
        'MuseumofModernArt/collection', '51a140dae6e6d9bc91f6d711f662df60c80b4f8a', 'CC0-1.0')
    plan_path = ROOT / m['plan']; raw_plan = plan_path.read_bytes()
    assert sha(raw_plan) == m['input_fingerprint']['plan_sha256'] == 'e13dc2a8e88cb170b284b56930e97d438fac226de58987b7d9be661720589384'
    p = json.loads(raw_plan); fp = m['input_fingerprint']
    assert (p['repo'], p['revision'], p['data_license']) == (m['source_repo'], m['source_revision'], m['license'])
    assert type(p['maximum_new_download_bytes']) is int and p['maximum_new_download_bytes'] == 0
    assert p['maximum_source_file_bytes'] == 4194304 and p['minimum_free_bytes'] == 6442450944 and p['pending_archive_limit_bytes'] == 8589934592
    assert type(p['maximum_new_payload_bytes']) is int and 0 < p['maximum_new_payload_bytes'] <= 262144
    assert sum(path.stat().st_size for path in output.iterdir()) <= p['maximum_new_payload_bytes']
    assert set(fp) == {'plan_sha256', 'source_payload_sha256', 'git_document_sha256', 'execution_anchor_manifest_sha256', 'scripts'}
    assert set(fp['scripts']) == {'distill_moma_artist_metadata.py', 'literal_design_tables.py'}
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    assert p['cache'] == '.collection-work/source-checks/moma-qualification-001'
    assert set(p['files']) == {'README.md', 'LICENSE.md', '.gitattributes', 'Artists.json', 'Artists.csv', 'Artworks.json', 'Artworks.csv'}
    docs = {}
    for name, entry in p['files'].items():
        raw = (ROOT / p['cache'] / entry['git_blob_sha']).read_bytes()
        assert len(raw) == entry['bytes'] <= 32768 and sha(raw) == entry['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == entry['git_blob_sha']
        docs[name] = raw
    assert sum(map(len, docs.values())) <= 65536
    assert fp['git_document_sha256'] == {name: sha(raw) for name, raw in docs.items()}
    assert 'This datasets are placed in the public domain using a [CC0 License]' in docs['README.md'].decode()
    assert 'Images are not included and are not part of the dataset.' in docs['README.md'].decode()
    assert 'CC0 1.0 Universal' in docs['LICENSE.md'].decode()
    payload = p['metadata_payload']; expected_hash = 'bc6a0f649e9c4befca2d4220d0c63d34f78b027ae931953b4b45374248da4f8d'
    assert payload['source_path'] == 'Artists.json' and payload['payload_bytes'] == 3613344
    assert payload['payload_sha256'] == fp['source_payload_sha256'] == expected_hash
    assert payload['pointer_git_blob_sha'] == p['files']['Artists.json']['git_blob_sha']
    assert payload['payload_cache'] == '.collection-work/metadata-cache/moma-artists/' + expected_hash
    assert docs['Artists.json'].decode() == f'version https://git-lfs.github.com/spec/v1\noid sha256:{expected_hash}\nsize 3613344\n'
    raw = (ROOT / payload['payload_cache']).read_bytes()
    assert len(raw) == 3613344 and sha(raw) == expected_hash
    text = raw.decode(); rows = json.loads(text, object_pairs_hook=unique_object)
    fields = ['ConstituentID', 'DisplayName', 'ArtistBio', 'Nationality', 'Gender', 'BeginDate', 'EndDate', 'Wiki QID', 'ULAN']
    assert type(rows) is list and len(rows) == 15999
    assert all(type(r) is dict and list(r) == fields for r in rows)
    assert all(type(r['ConstituentID']) is int and r['ConstituentID'] > 0 for r in rows)
    assert len({r['ConstituentID'] for r in rows}) == len(rows)
    selectors = p['selected_artist_source_records']; assert type(p['maximum_selected_artist_records']) is int
    assert len(selectors) == p['maximum_selected_artist_records'] == 26
    indices = [s['source_row_index'] for s in selectors]
    assert all(type(i) is int and 0 <= i < len(rows) for i in indices) and indices == sorted(set(indices))
    for s in selectors:
        r = rows[s['source_row_index']]
        assert type(s['ConstituentID_original']) is int and s['ConstituentID_original'] == r['ConstituentID']
        assert s['DisplayName_original'] == r['DisplayName'] and s['source_record_sha256'] == digest(r)
        assert all(type(r[k]) is int for k in ('ConstituentID', 'BeginDate', 'EndDate'))
        assert all(r[k] is None or type(r[k]) is str for k in fields if k not in ('ConstituentID', 'BeginDate', 'EndDate'))
    assert len({s['ConstituentID_original'] for s in selectors}) == 26
    seed = p['literal_name_candidate_selection_not_identity_join']
    assert [r['ConstituentID'] for r in rows if r['DisplayName'] in seed['candidate_DisplayName_literals']] == [s['ConstituentID_original'] for s in selectors]
    assert sorted(set(seed['candidate_DisplayName_literals']) - {rows[i]['DisplayName'] for i in indices}) == seed['unmatched_literals']
    anchor = ROOT / p['execution_anchor_context_manifest']; assert sha(anchor.read_bytes()) == fp['execution_anchor_manifest_sha256'] == p['execution_anchor_context_manifest_sha256']
    am, _ = frozen(anchor)
    assert {path.name for path in anchor.parent.iterdir()} == {'manifest.json'} | {e['path'] for e in am['outputs']}
    for name, value in am['input_fingerprint']['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == value
    # Walk the source array with the stdlib decoder; tokenize each selected object with
    # the frozen independent punctuation walker rather than the producer's LiteralReader.
    decoder = json.JSONDecoder(); whitespace = re.compile(r'\s*'); cursor = whitespace.match(text).end()
    assert text[cursor] == '['; cursor = whitespace.match(text, cursor + 1).end()
    selected = set(indices); profiles = []; facts = []; aliases = {}; identifiers = []
    for index, source in enumerate(rows):
        start = cursor; decoded, end = decoder.raw_decode(text, cursor); assert canonical(decoded) == canonical(source)
        if index in selected:
            original, positions = json_values(text[start:end]); assert canonical(original) == canonical(source)
            sid = source['ConstituentID']; pid = 'moma-artist-profile-' + digest([p['repo'], p['revision'], 'Artists.json', sid, digest(source)])[:24]
            fact_ids = []
            for field in source:
                a, b, value = positions[(field,)]; assert canonical(value) == canonical(source[field]); typ = source_kind(value)
                prov = {'json_pointer': '/' + str(index) + '/' + field.replace('~', '~0').replace('/', '~1'),
                    'source_value_span': source_span(text, start + a, start + b), 'decoded_value_sha256': digest(value), 'decoded_value_kind': typ}
                fid = 'moma-field-occurrence-' + digest([p['repo'], p['revision'], 'Artists.json', index, sid, field, prov])[:24]
                vid = 'moma-json-value-' + digest([typ, value])[:24]
                facts.append({'fact_id': fid, 'profile_id': pid, 'source_field_original': field, 'typed_value_id': vid, 'source_provenance': prov}); fact_ids.append(fid)
                if vid not in aliases:
                    aliases[vid] = {'value_id': vid, 'json_value_kind': typ, 'value_original': value, 'source_fact_ids_in_order': [],
                        'equality_scope': 'Exact JSON type and value only; field roles, dates, people, professions, artwork identity and preference are not equated.'}
                aliases[vid]['source_fact_ids_in_order'].append(fid)
                if field in ('Wiki QID', 'ULAN') and type(value) is str and value:
                    identifiers.append({'assertion_id': 'moma-identifier-assertion-' + digest([fid, field, value])[:24], 'profile_id': pid,
                        'source_field_fact_id': fid, 'source_namespace_original': field, 'identifier_original': value,
                        'external_target_fetched': False, 'cross_source_identity_or_alias_verified': False})
            profiles.append({'sample_id': pid, 'source_repo': p['repo'], 'source_revision': p['revision'], 'source_path': 'Artists.json',
                'source_payload_sha256': expected_hash, 'source_row_index': index, 'source_ConstituentID_original': sid,
                'source_record_sha256': digest(source), 'source_record_span': source_span(text, start, end), 'source_key_order_original': list(source),
                'source_fields_original': source, 'field_fact_ids_in_original_order': fact_ids, 'metadata_license': 'CC0-1.0',
                'source_values_or_nulls_or_zero_dates_rewritten': False, 'profession_individual_status_or_external_identity_inferred': False,
                'source_instructions_executed': False})
        cursor = whitespace.match(text, end).end()
        if index != len(rows) - 1:
            assert text[cursor] == ','; cursor = whitespace.match(text, cursor + 1).end()
        else:
            assert text[cursor] == ']' and whitespace.match(text, cursor + 1).end() == len(text)
    licence = [{'source_repo': p['repo'], 'source_revision': p['revision'], 'metadata_data_license': 'CC0-1.0',
        'source_git_documents': p['files'], 'source_LFS_payload': p['metadata_payload'], 'dataset_specific_waiver_and_image_exclusion_checked': True,
        'images_fonts_artwork_and_external_web_essays_licensed_by_this_grant': False, 'existing_external_quote_holds_cleared': False,
        'source_contact_or_README_instructions_executed': False}]
    expected = {'artist-profiles.jsonl': profiles, 'field-facts.jsonl': facts, 'typed-value-aliases.jsonl': list(aliases.values()),
        'identifier-assertions.jsonl': identifiers, 'license-context.jsonl': licence}
    assert set(g) == set(expected)
    for name, records in expected.items():
        assert canonical(g[name]) == canonical(records), name
    counts = {'new_source_artist_metadata_profiles': len(profiles), 'original_field_occurrences': len(facts), 'exact_typed_json_values': len(aliases),
        'original_null_field_occurrences': sum(f['source_provenance']['decoded_value_kind'] == 'null' for f in facts),
        'original_zero_EndDate_values': sum(r['source_fields_original']['EndDate'] == 0 for r in profiles),
        'original_Wiki_QID_assertions': sum(r['source_namespace_original'] == 'Wiki QID' for r in identifiers),
        'original_ULAN_assertions': sum(r['source_namespace_original'] == 'ULAN' for r in identifiers),
        'full_source_artist_rows_verified_not_all_delivered': len(rows), 'new_aesthetic_essays_or_human_preference_votes': 0}
    assert canonical(m['counts']) == canonical(counts) and all(type(v) is int for v in m['counts'].values())
    assert m['publisher_claims_original_separate_from_observation'] == p['publisher_claims_original_separate_from_observation']
    assert m['source_instructions_executed'] is False and m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_independent_source_candidates', 'new_independent_designs',
        'new_original_images_archived', 'new_human_preference_votes', 'new_network_bytes'))
    return {'state': 'independent_fixed_CC0_MoMA_artist_metadata_and_original_JSON_field_provenance_verified',
        'manifest': str(mf.relative_to(ROOT)), 'manifest_sha256': sha(mf.read_bytes()), 'counts_checked': counts,
        'complete_LFS_payload_all_original_source_IDs_selected_rows_values_and_global_standard_JSON_spans_verified': True,
        'exact_typed_values_nulls_integer_zero_dates_source_key_order_and_literal_identifier_assertions_verified': True,
        'no_external_person_alias_profession_or_group_individual_inference': True,
        'dataset_specific_CC0_and_image_exclusion_not_external_essay_or_native_permission_verified': True,
        'source_Git_blobs_licence_pointer_payload_plan_anchor_producer_helper_and_output_hashes_verified': True,
        'source_network_calls': 0, 'source_instructions_executed': False, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'validator_sha256': sha(Path(__file__).read_bytes()),
        'independent_helper_fingerprints': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in
            ('validate_cooperhewitt_metadata.py', 'validate_uswds_colours.py')}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args(); result = validate(args.output); raw = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode()
    if args.report.exists():
        assert args.report.read_bytes() == raw, 'Preserve a different existing independent audit'
    else:
        args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_bytes(raw)
    print(json.dumps(result))
