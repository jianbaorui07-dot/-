#!/usr/bin/env python3
"""Versioned independent typed audit with one pinned original-quality prefix scope; frozen auditors stay unchanged."""
import argparse
import ast
import collections
import hashlib
import json
import re
from pathlib import Path

from validate_cooperhewitt_metadata import (SELECTED, KNOWLEDGE, canonical, digest, json_values, pointer, provenance,
    sha, validate as validate_base)
from validate_govuk_colours import rgb
from validate_uswds_colours import frozen

ROOT = Path(__file__).resolve().parents[1]



PREFIX_QUALIFICATION = 'intake/discovery/20261102-cooperhewitt-original-field-prefix-qualification.json'
PREFIX_QUALIFICATION_SHA256 = '2447715efed3f94d4ea9f769132202656a4f74b7e946e79d624f1a93cebb89d6'
PREFIX_METADATA_PLAN = 'intake/discovery/20261101-cooperhewitt-poster-metadata-026-plan.json'


def decoded_strings(value, parts=()):
    if type(value) is str:
        yield parts, value
    elif type(value) is dict:
        for key, child in value.items():
            yield parts + ('dictionary_key', key), key
            yield from decoded_strings(child, parts + (key,))
    elif type(value) is list:
        for index, child in enumerate(value):
            yield from decoded_strings(child, parts + (index,))


def prefix_qualification(m, p, originals):
    raw = (ROOT / PREFIX_QUALIFICATION).read_bytes()
    assert sha(raw) == PREFIX_QUALIFICATION_SHA256
    if m['plan'] != PREFIX_METADATA_PLAN:
        return {}, None
    q = json.loads(raw)
    assert (q['repo'], q['revision'], q['data_license']) == (p['repo'], p['revision'], p['data_license'])
    assert q['state'] == 'exact_fixed_original_truncation_prefix_and_independent_complete_field_qualified'
    assert q['metadata_plan'] == m['plan'] and q['metadata_plan_sha256'] == m['input_fingerprint']['plan_sha256']
    assert q['strict_prefix_only'] is True
    assert all(q[k] is False for k in ('source_values_rewritten', 'new_text_synthesized', 'metadata_grant_changed'))
    full = q['independent_complete_field']; path = full['source_path']; field = full['source_field_original']
    assert path.startswith('objects/') and field == 'justification' and path in originals
    full_value = originals[path][field]
    assert type(full_value) is str and digest(full_value) == full['decoded_value_sha256'] and len(full_value) == full['unicode_length']
    held = {(h['source_path'], h['json_pointer'][1:]): h for h in p['source_field_holds']}
    assert (path, field) not in held
    cases = {}
    for entry in q['held_fields']:
        key = entry['source_path'], entry['source_field_original']
        assert key not in cases and key in held and key[0] != path and key[0].startswith('objects/') and key[1] == field
        assert entry['source_quality_class'] == 'original_truncated_value' and entry['held_field_has_no_knowledge_target'] is True
        value = originals[key[0]][key[1]]
        assert type(value) is str and len(value) == entry['unicode_length'] and digest(value) == entry['decoded_value_sha256'] == held[key]['decoded_value_sha256']
        assert value.endswith('comes close t') and 512 <= len(value) < len(full_value) and full_value.startswith(value)
        cases[key] = {'complete_source_path': path, 'complete_source_field_original': field, 'complete_decoded_value_sha256': digest(full_value),
            'complete_value': full_value, 'knowledge_sample_id': 'cooperhewitt-original-knowledge-' + digest([p['repo'], p['revision'], sha(full_value.encode())])[:24]}
    assert set(cases) == set(held) and len(cases) == 5
    return cases, q


def verify_held_text_scope(m, p, originals, groups):
    cases, q = prefix_qualification(m, p, originals); checked = []
    for h in p['source_field_holds']:
        key = h['source_path'], h['json_pointer'][1:]; value = originals[key[0]][key[1]]
        assert type(value) is str and value and digest(value) == h['decoded_value_sha256']
        found = []
        for file, rows in {'manifest.json': [m], **groups}.items():
            for row in rows:
                for parts, text in decoded_strings(row):
                    if value not in text:
                        continue
                    assert key in cases, 'Held text appeared outside a pinned independent complete source'
                    c = cases[key]
                    assert file == 'original-knowledge.jsonl' and parts == ('decoded_source_text_original',)
                    assert row['sample_id'] == c['knowledge_sample_id'] and text == c['complete_value']
                    found.append(row['sample_id'])
        if key in cases:
            c = cases[key]; assert found == [c['knowledge_sample_id']]
            matching = [r for r in groups['knowledge-occurrences.jsonl'] if r['knowledge_sample_id'] == c['knowledge_sample_id']]
            assert len(matching) == 1 and matching[0]['source_path'] == c['complete_source_path'] and matching[0]['source_field_original'] == c['complete_source_field_original']
            assert matching[0]['source_provenance']['decoded_value_sha256'] == c['complete_decoded_value_sha256']
            checked.append({'held_source_path': key[0], 'held_field_original': key[1], 'held_decoded_value_sha256': digest(value),
                'eligible_complete_source_path': c['complete_source_path'], 'eligible_complete_field_original': c['complete_source_field_original'],
                'eligible_complete_decoded_value_sha256': c['complete_decoded_value_sha256'], 'eligible_complete_knowledge_sample_id': c['knowledge_sample_id'],
                'held_occurrence_has_no_knowledge_target': True, 'source_value_completed_or_rewritten': False})
        else:
            assert not found
    return {'held_field_knowledge_targets': 0, 'all_other_held_values_absent_from_all_decoded_output_strings': True,
        'strict_original_quality_prefix_reuses_checked': checked, 'qualification': PREFIX_QUALIFICATION if q else None,
        'qualification_sha256': PREFIX_QUALIFICATION_SHA256 if q else None,
        'frozen_qualification_fingerprint_verified': PREFIX_QUALIFICATION_SHA256,
        'source_scope_changed_or_synthesized': False}


def ref(mf, file, row, key='sample_id'):
    return {'source_manifest': mf, 'path': str(Path(mf).parent / file), 'record_id': row[key], 'record_sha256': digest(row)}


def validate(output):
    output = output.resolve(); current_mf = str((output / 'manifest.json').relative_to(ROOT)); m, g = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; pp = ROOT / m['plan']; assert sha(pp.read_bytes()) == fp['plan_sha256']; p = json.loads(pp.read_text())
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0')
    assert m['sources'] == p['files'] and p['maximum_new_download_bytes'] == 0
    assert m['state'] == 'fixed_cc0_design_metadata_increment_with_frozen_reuse_source_types_and_field_scope_holds'
    assert m['historical_artifact_family_prefix_is_not_source_type_classification'] == p['historical_artifact_family_prefix_is_not_source_type_classification']
    assert 'distill_cooperhewitt_typed_increment.py' in fp['scripts']
    assert len(p['selected_new_type_ids']) <= 8 and len(set(p['selected_new_type_ids'])) == len(p['selected_new_type_ids'])
    assert m['parent_manifest'] == p['parent_manifest'] and fp['parent_manifest_sha256'] == p['parent_manifest_sha256']
    assert {x.name for x in output.iterdir()} == {'manifest.json'} | {e['path'] for e in m['outputs']}
    assert len({e['path'] for e in m['outputs']}) == len(m['outputs'])
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    parents = []; seen = set()
    def load_parent(path, h):
        assert path not in seen and path.startswith('catalog/distilled/cooperhewitt/'); seen.add(path)
        mf = ROOT / path; assert sha(mf.read_bytes()) == h; pm, pg = frozen(mf)
        assert (pm['source_repo'], pm['source_revision'], pm['license']) == (m['source_repo'], m['source_revision'], m['license'])
        assert {x.name for x in mf.parent.iterdir()} == {'manifest.json'} | {e['path'] for e in pm['outputs']}
        assert sha((ROOT / pm['plan']).read_bytes()) == pm['input_fingerprint']['plan_sha256']
        for script, h in pm['input_fingerprint']['scripts'].items():
            assert Path(script).name == script and sha((ROOT / 'scripts' / script).read_bytes()) == h
        plan = json.loads((ROOT / pm['plan']).read_text())
        for sp, e in pm['sources'].items():
            raw = (ROOT / plan['cache'] / e['git_blob_sha']).read_bytes()
            assert len(raw) == e['bytes'] and sha(raw) == e['sha256'] == pm['input_fingerprint']['source_file_sha256'][sp]
            assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        if 'parent_manifest' in pm:
            load_parent(pm['parent_manifest'], pm['input_fingerprint']['parent_manifest_sha256'])
        parents.append((path, pm, pg))
    load_parent(m['parent_manifest'], p['parent_manifest_sha256'])
    base_path, bm, bg = parents[0]; assert validate_base((ROOT / base_path).parent)['all_source_git_blobs_script_prior_license_and_output_sha_verified']
    assert fp['frozen_ancestor_manifests'] == {path: sha((ROOT / path).read_bytes()) for path, _, _ in parents}
    assert fp['prior_colour_manifests'] == bm['input_fingerprint']['prior_colour_manifests']
    bp = json.loads((ROOT / bm['plan']).read_text())
    assert p['metadata_grant_source_git_blob_sha'] == bp['files']['README.md']['git_blob_sha']
    assert m['publisher_scale_claims'] == bm['publisher_scale_claims']
    old = {}; prior_entities = {}; prior_knowledge = {}; prior_rgb = {}; old_participants = []; already_resolved = set(); old_paths = set()
    for mf, pm, pg in parents:
        old_paths.update(r['source_path'] for r in pg['source-documents.jsonl'])
        for file, index, key, identity in [
            ('entity-metadata.jsonl', prior_entities, 'sample_id', lambda r: (r['source_entity_kind'], r['source_id_original'])),
            ('original-knowledge.jsonl', prior_knowledge, 'sample_id', lambda r: r['sample_id']),
            ('rgb-aliases.jsonl', prior_rgb, 'rgb_value_id', lambda r: r['rgb_value_id'])]:
            for row in pg[file]:
                assert identity(row) not in index; index[identity(row)] = (row, ref(mf, file, row, key))
        old_participants += [(r, ref(mf, 'participant-links.jsonl', r, 'relationship_id')) for r in pg['participant-links.jsonl']]
        already_resolved.update((r['old_relationship_id'], r['endpoint_field']) for r in pg.get('participant-endpoint-deltas.jsonl', []))
        old[mf] = pg
    for r in p['reuse_parent_entity_refs']:
        e, _ = prior_entities[(r['source_entity_kind'], r['source_id_original'])]
        assert e['sample_id'] == r['entity_id'] and digest(e) == r['record_sha256']
    sources = {}; originals = {}; positions = {}
    for path, e in p['files'].items():
        assert path not in old_paths; raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes()
        assert len(raw) == e['bytes'] <= 32768 and sha(raw) == e['sha256'] == fp['source_file_sha256'][path]
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        t = raw.decode(); r, v = json_values(t); kind = path.split('/')[0]; sid = r['id']
        assert kind in SELECTED and type(sid) is str and re.fullmatch(r'[0-9]+', sid)
        assert path == kind + '/' + '/'.join(sid[i:i + 3] for i in range(0, len(sid), 3)) + '/' + sid + '.json'
        assert (kind, sid) not in prior_entities
        sources[path] = t; originals[path] = r; positions[path] = v
    assert 1 <= len(sources) <= 64 and sum(len(t.encode()) for t in sources.values()) <= 262144
    actual_scope = {(path.split('/')[0], r['id']) for path, r in originals.items()}
    assert actual_scope == {('objects', sid) for sid in p['selected_object_ids']} | {('people', sid) for sid in p['selected_person_ids']} | {('roles', sid) for sid in p['selected_new_role_ids']} | {('types', sid) for sid in p['selected_new_type_ids']}
    entities = g['entity-metadata.jsonl']; entity_index = dict(prior_entities); by_path = {e['source_path']: e for e in entities}
    assert len(entities) == len(by_path) == len(originals) and set(by_path) == set(originals)
    hold_specs = {(h['source_path'], h['json_pointer']): h for h in p['source_field_holds']}
    assert len(hold_specs) == len(p['source_field_holds']); expected_holds = []; expected_occ = []; expected_knowledge = {}; docs = []
    for path, r in originals.items():
        e = by_path[path]; kind = path.split('/')[0]; sid = r['id']; t = sources[path]; pos = positions[path]
        eid = 'cooperhewitt-source-entity-' + digest([p['repo'], p['revision'], path, sid, digest(r)])[:24]
        fields = {k: v for k, v in r.items() if k in SELECTED[kind]}; field_refs = []
        assert e['sample_id'] == eid and e['source_entity_kind'] == kind and e['source_id_original'] == sid
        assert e['source_file_git_blob_sha'] == p['files'][path]['git_blob_sha'] and e['source_file_sha256'] == sha(t.encode())
        assert e['source_full_record_sha256'] == digest(r) and e['source_key_order_original'] == list(r)
        assert canonical(e['selected_metadata_original']) == canonical(fields)
        # Canonical JSON object serialization sorts keys; the explicit provenance list retains source order.
        assert e['selected_field_provenance'] == [dict(provenance(t, pos, [k]), source_field_name_original=k) for k in fields]
        for field in KNOWLEDGE[kind]:
            if field not in r:
                continue
            value = r[field]; pv = provenance(t, pos, [field]); kid = None; hid = None
            assert value is None or type(value) is str; h = hold_specs.get((path, pointer([field])))
            if h:
                assert type(value) is str and h['decoded_value_sha256'] == digest(value) and h['minimal_origin_evidence'] in value
                assert h['source_text_or_original_field_rewritten'] is False
                hid = 'cooperhewitt-field-hold-' + digest([p['repo'], p['revision'], path, pv])[:24]
                expected_holds.append({'hold_id': hid, 'source_entity_id': eid, 'source_path': path, 'source_field_original': field,
                    'source_provenance': pv, 'source_file_git_blob_sha': p['files'][path]['git_blob_sha'],
                    'minimal_origin_evidence': h['minimal_origin_evidence'], 'reason': h['reason'],
                    'full_field_text_materialized_as_training_knowledge': False, 'original_source_rewritten': False})
            elif value:
                kid = 'cooperhewitt-original-knowledge-' + digest([p['repo'], p['revision'], sha(value.encode())])[:24]
                oid = 'cooperhewitt-knowledge-occurrence-' + digest([p['repo'], p['revision'], path, pv])[:24]
                expected_occ.append({'occurrence_id': oid, 'knowledge_sample_id': kid, 'source_entity_id': eid,
                    'source_path': path, 'source_field_original': field, 'source_provenance': pv})
                if kid in prior_knowledge:
                    assert prior_knowledge[kid][0]['decoded_source_text_original'] == value
                else:
                    if kid not in expected_knowledge:
                        expected_knowledge[kid] = {'sample_id': kid, 'decoded_source_text_original': value, 'exact_decoded_text_sha256': sha(value.encode()),
                            'source_occurrence_ids': [], 'knowledge_kind': 'original_attributed_museum_statement', 'original_text_rewritten': False,
                            'universal_aesthetic_rule': False, 'independent_human_authorship_or_visual_verification': False,
                            'human_preference_vote': False, 'source_instructions_executed': False}
                    expected_knowledge[kid]['source_occurrence_ids'].append(oid)
            field_refs.append({'source_field_original': field, 'knowledge_sample_id': kid, 'field_scope_hold_id': hid,
                'null_or_empty_value_original': value if value is None or value == '' else None, 'source_provenance': pv})
        assert e['source_knowledge_field_refs'] == field_refs
        assert e['source_metadata_not_projected_field_names'] == [k for k in r if k not in fields and k not in KNOWLEDGE[kind]]
        assert e['metadata_license'] == 'CC0-1.0' and all(e[k] is False for k in (
            'image_rights_inferred_from_metadata_grant', 'source_values_or_roles_rewritten', 'independent_physical_design_identity_or_visual_review'))
        entity_index[(kind, sid)] = (e, ref(current_mf, 'entity-metadata.jsonl', e))
        docs.append({'source_path': path, 'source_entity_id': eid, 'source_id_original': sid, 'source_git_blob_sha': p['files'][path]['git_blob_sha'],
            'source_sha256': sha(t.encode()), 'source_record_sha256': digest(r), 'selected_entity_kind': kind})
    assert expected_holds == g['field-scope-holds.jsonl'] and len(expected_holds) == len(hold_specs)
    assert expected_occ == g['knowledge-occurrences.jsonl'] and list(expected_knowledge.values()) == g['original-knowledge.jsonl']
    prefix_scope = verify_held_text_scope(m, p, originals, g)
    assert g['source-documents.jsonl'] == docs
    kl = []
    for o in expected_occ:
        kid = o['knowledge_sample_id']; prior = kid in prior_knowledge
        target = prior_knowledge[kid][1] if prior else ref(current_mf, 'original-knowledge.jsonl', expected_knowledge[kid])
        kl.append({'occurrence_id': o['occurrence_id'], 'knowledge_sample_id': kid, 'knowledge_record_ref': target,
            'reused_frozen_knowledge': prior, 'previous_occurrence_list_rewritten': False})
    assert kl == g['knowledge-value-links.jsonl']
    object_types = []; participants = []; images = []; colors = []; alias_sources = collections.defaultdict(list); counters = []
    for e in entities:
        for k, value in e['selected_metadata_original'].items():
            if k in ('count_objects', 'count_people'):
                counters.append({'source_entity_id': e['sample_id'], 'counter_field_original': k, 'counter_value_original': value,
                    'scope': 'Original publisher snapshot counter; not observed corpus coverage, collected designs, votes or archived originals.'})
    for path, r in originals.items():
        if not path.startswith('objects/'):
            continue
        t = sources[path]; v = positions[path]; e = by_path[path]; target, tr = entity_index[('types', r['type_id'])]
        assert type(r['type']) is str and r['type'] and r['type'] == target['selected_metadata_original']['name']
        object_types.append({'object_entity_id': e['sample_id'], 'type_entity_id': target['sample_id'], 'type_entity_ref': tr,
            'source_type_id_original': r['type_id'], 'association_type': 'exact_original_source_type_id', 'independent_design_or_image_identity_inferred': False})
        for i, row in enumerate(r['participants']):
            assert set(row) == {'person_id', 'role_id', 'person_name', 'person_date', 'role_name', 'role_display_name', 'person_url', 'role_url'}
            person, pr = entity_index.get(('people', row['person_id']), (None, None)); role, rr = entity_index.get(('roles', row['role_id']), (None, None))
            participants.append({'relationship_id': 'cooperhewitt-participant-' + digest([p['repo'], p['revision'], path, i, digest(row)])[:24],
                'object_entity_id': e['sample_id'], 'source_participant_index': i, 'source_participant_original': row,
                'source_provenance': provenance(t, v, ['participants', i]),
                'selected_person_entity_id': person['sample_id'] if person else None, 'person_entity_ref': pr,
                'selected_role_entity_id': role['sample_id'] if role else None, 'role_entity_ref': rr,
                'person_profile_exact_name_agrees': row['person_name'] == person['selected_metadata_original']['name'] if person else None,
                'role_definition_exact_name_agrees': row['role_name'] == role['selected_metadata_original']['name'] if role else None,
                'role_definition_display_label_agrees': row['role_display_name'] == role['selected_metadata_original']['display_name'] if role else None,
                'profile_or_role_reference_not_resolved_in_selected_slice': person is None or role is None,
                'role_relabelled_or_independent_authorship_verified': False})
        for i, group in enumerate(r['images']):
            for variant, row in group.items():
                assert set(row) == {'url', 'width', 'height', 'is_primary', 'image_id'}
                assert all(type(row[k]) is str for k in ('url', 'is_primary', 'image_id'))
                assert all(type(row[k]) is int for k in ('width', 'height'))
                images.append({'object_id_original': r['id'], 'source_image_group_index': i, 'source_variant_key_original': variant,
                    'source_locator_original': row, 'source_provenance': provenance(t, v, ['images', i, variant]),
                    'image_bytes_downloaded': False, 'image_pixels_or_equivalence_verified': False,
                    'image_rights_granted_by_metadata_license': False, 'new_independent_design': False,
                    'source_entity_id': e['sample_id'], 'source_path': path})
        for i, row in enumerate(r['colors']):
            assert set(row) == {'color', 'closest_crayola', 'closest_css3', 'closest_css4'}
            for value in row.values():
                rgb(value)
            channels = rgb(row['color']); aid = 'opaque-srgb8-' + digest(channels)[:24]
            cid = 'cooperhewitt-source-colour-' + digest([p['repo'], p['revision'], path, i, digest(row)])[:24]
            colors.append({'sample_id': cid, 'source_entity_id': e['sample_id'], 'source_color_list_index': i,
                'source_color_original': row, 'source_provenance': provenance(t, v, ['colors', i]),
                'source_field_provenance': [dict(provenance(t, v, ['colors', i, k]), field_name_original=k) for k in row],
                'own_observed_rgb8': channels, 'own_rgb_value_id': aid, 'source_nearest_named_colors_are_separate_fields': True,
                'nearest_color_method_independently_verified': False, 'palette_area_weights_or_harmony_rank_inferred': False, 'human_preference_vote': False})
            alias_sources[tuple(channels)].append(cid)
    for name, expected in [('object-type-links', object_types), ('participant-links', participants), ('image-locators', images),
        ('source-colours', colors), ('publisher-counters', counters)]:
        assert canonical(g[name + '.jsonl']) == canonical(expected)
    # Prior independent audit established the full six-source RGB reference set; select own values only here.
    external = collections.defaultdict(list)
    from validate_govuk_colours import leaves
    for mf, h in fp['prior_colour_manifests'].items():
        assert sha((ROOT / mf).read_bytes()) == h; pm, pg = frozen(ROOT / mf)
        name = mf.removeprefix('catalog/distilled/').removesuffix('/manifest.json')
        files = {'radix-colors': ['color-scales.jsonl'], 'auric-contrast/knowledge-001': ['source-colors.jsonl'],
            'colour-dictionary/metadata-001': ['colors.jsonl'], 'colour-website/metadata-001': ['colors.jsonl', 'palettes.jsonl'],
            'govuk-guidance/colours-001': ['source-colours.jsonl'], 'uswds/colour-metadata-001': ['source-colours.jsonl']}[name]
        for file in files:
            for row in pg[file]:
                if name == 'radix-colors' and (row['alpha_variant'] or row['color_space'] != 'srgb'):
                    continue
                if name == 'uswds/colour-metadata-001' and row['value_kind'] != 'opaque_hex_literal':
                    continue
                for parts, value in leaves(row):
                    if name == 'radix-colors':
                        eligible = len(parts) == 3 and parts[0] == 'steps' and type(parts[1]) is int and parts[2] == 'original_value' and re.fullmatch(r'#[0-9a-fA-F]{6}', value or '')
                    elif name == 'auric-contrast/knowledge-001':
                        eligible = parts == ('source_cells_original', 'hex')
                    elif name == 'govuk-guidance/colours-001':
                        eligible = parts == ('source_record_original', 'colour')
                    elif name == 'uswds/colour-metadata-001':
                        eligible = parts == ('source_record_original', 'value')
                    elif file == 'palettes.jsonl':
                        eligible = len(parts) == 3 and parts[0] == 'members_in_source_slot_order' and type(parts[1]) is int and parts[2] == 'hex_original'
                    else:
                        eligible = parts == ('source_color_original', 'hex')
                    if eligible:
                        external[tuple(rgb(value))].append({'path': str((ROOT / mf).parent.relative_to(ROOT) / file),
                            'record_id': row.get('sample_id', row.get('scale_id', row.get('occurrence_id'))), 'record_sha256': digest(row),
                            'value_json_pointer': pointer(parts), 'hex_original': value, 'source_manifest': mf, 'source_license': pm['license']})
    aliases = g['rgb-aliases.jsonl']; alias_by_id = {r['rgb_value_id']: r for r in aliases}
    expected_new_rgb = {channels: ids for channels, ids in alias_sources.items() if 'opaque-srgb8-' + digest(list(channels))[:24] not in prior_rgb}
    assert len(aliases) == len(alias_by_id) == len(expected_new_rgb)
    for a in aliases:
        channels = a['rgb8']; assert a['rgb_value_id'] == 'opaque-srgb8-' + digest(channels)[:24]
        assert rgb(a['hex_lowercase']) == channels and a['source_color_observation_ids'] == expected_new_rgb[tuple(channels)]
        assert collections.Counter(map(canonical, a['exact_prior_value_refs'])) == collections.Counter(map(canonical, external[tuple(channels)]))
        assert 'nearest-label values, image pixels, palette meaning and aesthetic preference are not equated' in a['equality_scope']
    expected_rgb_links = []
    for c in colors:
        aid = c['own_rgb_value_id']; prior = aid in prior_rgb
        target = prior_rgb[aid][1] if prior else ref(current_mf, 'rgb-aliases.jsonl', alias_by_id[aid], 'rgb_value_id')
        expected_rgb_links.append({'source_colour_observation_id': c['sample_id'], 'rgb_value_id': aid, 'rgb_record_ref': target,
            'reused_frozen_museum_rgb': prior, 'source_role_or_nearest_label_equated': False, 'previous_observation_list_rewritten': False})
    assert g['rgb-value-links.jsonl'] == expected_rgb_links
    expected_deltas = []; new_eids = {e['sample_id'] for e in entities}
    for old_row, old_ref in old_participants:
        for field, kind, sid_field in [('selected_person_entity_id', 'people', 'person_id'), ('selected_role_entity_id', 'roles', 'role_id')]:
            target = entity_index.get((kind, old_row['source_participant_original'][sid_field]))
            if old_row[field] is None and (old_row['relationship_id'], field) not in already_resolved and target and target[0]['sample_id'] in new_eids:
                e, tr = target
                expected_deltas.append({'resolution_id': 'cooperhewitt-endpoint-resolution-' + digest([old_ref, field, tr])[:24],
                    'old_relationship_id': old_row['relationship_id'], 'old_relationship_ref': old_ref, 'endpoint_field': field,
                    'resolved_entity_id': e['sample_id'], 'resolved_entity_ref': tr,
                    'resolution_basis': 'exact_original_source_id_in_same_fixed_repo_revision',
                    'old_record_or_original_role_rewritten': False, 'independent_authorship_verified': False})
    assert expected_deltas == g['participant-endpoint-deltas.jsonl']
    tree = ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text())
    rules = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets)); hits = []
    for row in expected_knowledge.values():
        for topic, label, pattern in rules:
            matches = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()}
                       for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if matches:
                hits.append({'sample_id': row['sample_id'], 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_decoded_source_matches': matches, 'classification_is_independently_verified_semantics': False})
    assert g['topic-index.jsonl'] == hits
    assert g['license-context-ref.jsonl'] == [{'source_manifest': base_path, 'path': str(Path(base_path).parent / 'license-context.jsonl'),
        'record_sha256': digest(bg['license-context.jsonl'][0]), 'metadata_data_license': 'CC0-1.0',
        'image_bytes_rights_reestablished': False, 'held_fields_promoted_into_knowledge': False}]
    counts = {'new_source_entities': len(entities), 'new_selected_metadata_fields': sum(len(e['selected_metadata_original']) for e in entities),
        'new_object_metadata_records': sum(e['source_entity_kind'] == 'objects' for e in entities),
        'new_person_profiles': sum(e['source_entity_kind'] == 'people' for e in entities),
        'new_role_definitions': sum(e['source_entity_kind'] == 'roles' for e in entities),
        'new_type_definitions': sum(e['source_entity_kind'] == 'types' for e in entities),
        'new_object_types_original_counts': dict(collections.Counter(e['selected_metadata_original']['type'] for e in entities if e['source_entity_kind'] == 'objects')),
        'new_unique_original_knowledge_samples': len(expected_knowledge), 'new_original_knowledge_occurrences': len(expected_occ),
        'reused_prior_knowledge_occurrences': sum(k['reused_frozen_knowledge'] for k in kl),
        'provenance_only_field_scope_holds': len(expected_holds), 'new_literal_topic_hits': len(hits),
        'new_object_type_relationships': len(object_types), 'new_participant_relationships': len(participants),
        'new_endpoint_references_resolving_frozen_relationships': len(expected_deltas), 'new_image_variant_locators': len(images),
        'publisher_image_ids_referenced': len({r['source_locator_original']['image_id'] for r in images}),
        'new_source_own_colour_observations': len(colors), 'new_museum_rgb_value_records': len(aliases),
        'own_colour_observations_reusing_museum_rgb': sum(r['reused_frozen_museum_rgb'] for r in expected_rgb_links),
        'source_nearest_name_value_fields': len(colors) * 3, 'exact_prior_external_own_rgb_value_refs': sum(len(r['exact_prior_value_refs']) for r in aliases),
        'new_publisher_counter_fields': len(counters)}
    assert m['counts'] == counts
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_source_candidates', 'new_download_bytes', 'new_original_images_archived', 'new_independent_designs', 'new_human_preference_votes'))
    assert m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    return {'counts_checked': counts, 'all_original_type_namespace_rows_exact_ID_name_joins_and_separate_type_counts_checked': True, 'all_new_entities_selected_fields_types_nulls_key_order_and_standard_json_spans_checked': True,
        'all_novel_original_text_occurrences_topics_and_prior_knowledge_references_checked': True,
        'all_exact_id_participant_type_links_and_prior_endpoint_deltas_checked_without_relabelling': True,
        'held_field_bindings_and_provenance_verified_without_held_training_targets': True,
        'held_text_scope_validation': prefix_scope,
        'all_original_image_uri_flags_own_rgb_separate_nearest_values_and_exact_prior_refs_checked': True,
        'all_parent_output_source_plan_script_license_and_current_output_hashes_verified': True,
        'new_original_images_or_preference_votes': 0, 'raw_material_counters_advanced': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); result = validate(args.output)
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
