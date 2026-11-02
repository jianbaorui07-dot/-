#!/usr/bin/env python3
"""Versioned complete-prefix reference audit with independently scoped original-quality prefix validation."""
import argparse
import collections
import fcntl
import json
import re
from pathlib import Path

from validate_cooperhewitt_reference_endpoint_increment import validate as validate_sixth_view
from validate_cooperhewitt_typed_field_scopes import validate as validate_metadata
from validate_cooperhewitt_metadata import digest, sha, span
from validate_cooperhewitt_reference_contexts import ref, strings
from validate_uswds_colours import frozen

ROOT = Path(__file__).resolve().parents[1]


def independent_null_biography(target):
    assert target['source_entity_kind'] == 'people'
    fields = target['source_knowledge_field_refs']; assert len(fields) == 1
    field = fields[0]; p = field['source_provenance']
    assert field['source_field_original'] == 'biography' and field['null_or_empty_value_original'] is None
    assert field['knowledge_sample_id'] is None and field['field_scope_hold_id'] is None
    assert p['json_pointer'] == '/biography' and p['decoded_value_kind'] == 'null'
    assert p['decoded_value_sha256'] == digest(None) == p['source_value_span']['exact_source_sha256']


def independent_endpoint_state(views, lookup):
    state = {}; originals = {}; prior_views = set()
    for mf, groups in views:
        assert mf not in prior_views and not groups.get('literal-accession-deltas.jsonl')
        for row in groups.get('role-contexts.jsonl', []):
            cid = row['context_id']; assert cid not in originals
            originals[cid] = (row, ref(mf, 'role-contexts.jsonl', row))
            source = lookup(row['original_participant_ref']); raw = source['source_participant_original']
            for kind, idfield, field in [('people','person_id','selected_person_entity_id'),('roles','role_id','selected_role_entity_id')]:
                e = row['endpoints'][kind]; assert e['original_selected_entity_id'] == source[field]
                target_ref = e['effective_entity_ref']; delta_ref = e['separate_endpoint_delta_ref']
                if target_ref is None:
                    assert source[field] is None and delta_ref is None
                else:
                    target = lookup(target_ref); assert (target['source_entity_kind'],target['source_id_original']) == (kind,raw[idfield])
                    if source[field] is not None: assert source[field] == target['sample_id'] and delta_ref is None
                    else:
                        assert delta_ref is not None; delta = lookup(delta_ref)
                        assert delta['old_relationship_ref'] == row['original_participant_ref'] and delta['resolved_entity_ref'] == target_ref and delta['endpoint_field'] == field
                state[(cid,kind)] = {'effective_entity_ref':target_ref,'applied_context_overlay_refs_in_order':[]}
        for delta in groups.get('prior-context-endpoint-deltas.jsonl', []):
            rr = delta['old_role_context_ref']; kind = delta['endpoint_kind']; assert kind in ('people', 'roles') and rr['source_manifest'] in prior_views
            old, old_ref = originals[rr['record_id']]; assert rr == old_ref and lookup(rr) == old
            prior = state[(old['context_id'],kind)]; assert prior['effective_entity_ref'] is None and prior['applied_context_overlay_refs_in_order'] == []
            source = lookup(old['original_participant_ref']); raw = source['source_participant_original']; target_ref = delta['new_effective_entity_ref']; target = lookup(target_ref)
            field, idfield, label = ('selected_person_entity_id','person_id','person_name') if kind == 'people' else ('selected_role_entity_id','role_id','role_name')
            assert source[field] is None and old['endpoints'][kind]['effective_entity_ref'] is None
            assert (target['source_entity_kind'],target['source_id_original']) == (kind,raw[idfield])
            if kind == 'people': independent_null_biography(target)
            dr = delta['separate_source_endpoint_delta_ref']; d = lookup(dr)
            assert d['old_relationship_ref'] == old['original_participant_ref'] and d['resolved_entity_ref'] == target_ref and d['endpoint_field'] == field
            expected = {'overlay_id':'cooperhewitt-context-endpoint-'+digest([rr,kind,target_ref,dr])[:24],
                'old_role_context_ref':rr,'endpoint_kind':kind,'new_effective_entity_ref':target_ref,'separate_source_endpoint_delta_ref':dr,
                'exact_source_name_agrees':raw[label]==target['selected_metadata_original']['name'],
                'profile_original_knowledge_binding_refs':[],'profile_provenance_only_field_hold_refs':[],
                'old_context_record_rewritten':False,'source_role_or_authorship_reinterpreted':False}
            assert delta == expected and type(delta['exact_source_name_agrees']) is bool
            assert delta['old_context_record_rewritten'] is False and delta['source_role_or_authorship_reinterpreted'] is False
            prior['effective_entity_ref'] = target_ref
            prior['applied_context_overlay_refs_in_order'].append(ref(mf,'prior-context-endpoint-deltas.jsonl',delta))
        prior_views.add(mf)
    return state


def state_digest(state):
    return digest([[cid,kind,value] for (cid,kind),value in sorted(state.items())])


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, g = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; pp = ROOT / m['plan']; p = json.loads(pp.read_text()); assert sha(pp.read_bytes()) == fp['plan_sha256']
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0')
    assert p['maximum_new_download_bytes'] == 0
    assert fp['metadata_parent_manifests'] == p['metadata_parent_manifests'] and fp['reference_parent_manifests'] == p['reference_parent_manifests']
    assert 9 <= len(p['metadata_parent_manifests']) <= 32 and len(p['reference_parent_manifests']) == len(p['metadata_parent_manifests']) - 3
    assert list(p['metadata_parent_manifests']) == [f'catalog/distilled/cooperhewitt/poster-metadata-{i:03d}/manifest.json' for i in range(1,len(p['metadata_parent_manifests'])+1)]
    assert list(p['reference_parent_manifests']) == [f'catalog/distilled/cooperhewitt/reference-contexts-{i:03d}/manifest.json' for i in range(1,len(p['metadata_parent_manifests'])-2)]
    assert m['state'] == 'bounded_reference_completion_with_exact_null_profile_endpoints_prepared'
    assert m['context_increment_mode'] == p['context_increment_mode'] in ('novel_objects', 'endpoint_only_original_null_profiles')
    assert type(p['maximum_new_endpoint_overlays']) is int and 0 <= p['maximum_new_endpoint_overlays'] <= 256
    assert set(fp) == {'plan_sha256','metadata_parent_manifests','reference_parent_manifests','scripts','effective_prior_endpoint_state_sha256'}
    assert set(fp['scripts']) == {'build_cooperhewitt_reference_completion_increment.py', 'cooperhewitt_reference_people_endpoint_union.py', 'cooperhewitt_context_increment.py', 'cooperhewitt_reference_rules.py', 'distill_cooperhewitt_increment.py', 'distill_rico_annotation_metadata.py', 'distill_uswds_font_metadata.py', 'collect_rico_train_metadata.py'}
    assert {x.name for x in output.iterdir()} == {'manifest.json'} | {e['path'] for e in m['outputs']}
    assert sum(x.stat().st_size for x in output.iterdir()) <= p['maximum_new_payload_bytes'] <= 1024**2
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    latest = ROOT / p['new_metadata_manifest']; assert str(latest.relative_to(ROOT)) == next(reversed(p['metadata_parent_manifests']))
    if len(p['metadata_parent_manifests']) >= 26:
        required = p['required_independent_field_scope_auditors']
        assert required == {
            'scripts/validate_cooperhewitt_typed_field_scopes.py': sha((ROOT / 'scripts/validate_cooperhewitt_typed_field_scopes.py').read_bytes()),
            'scripts/validate_cooperhewitt_reference_field_scopes.py': sha(Path(__file__).read_bytes())}
        from validate_cooperhewitt_typed_field_scopes import PREFIX_QUALIFICATION, PREFIX_QUALIFICATION_SHA256
        assert p['independent_original_field_prefix_qualification'] == {
            'path': PREFIX_QUALIFICATION, 'sha256': PREFIX_QUALIFICATION_SHA256}
    metadata_report = validate_metadata(latest.parent)
    assert metadata_report['all_parent_output_source_plan_script_license_and_current_output_hashes_verified']
    views = []
    for i, (view, h) in enumerate(p['reference_parent_manifests'].items()):
        path = ROOT / view; assert sha(path.read_bytes()) == h; vm, vg = frozen(path); vf = vm['input_fingerprint']
        assert sha((ROOT / vm['plan']).read_bytes()) == vf['plan_sha256']
        assert {x.name for x in path.parent.iterdir()} == {'manifest.json'} | {e['path'] for e in vm['outputs']}
        for script, value in vf['scripts'].items():
            assert Path(script).name == script and sha((ROOT / 'scripts' / script).read_bytes()) == value
        assert (vm['source_repo'], vm['source_revision'], vm['license']) == (p['repo'], p['revision'], p['data_license'])
        assert vf.get('parent_manifests', vf.get('metadata_parent_manifests')) == dict(list(p['metadata_parent_manifests'].items())[:3+i])
        if i == 1:
            first = next(iter(p['reference_parent_manifests']))
            assert vm['prior_reference_manifest'] == first and vf['prior_reference_manifest_sha256'] == p['reference_parent_manifests'][first]
        if i >= 2:
            assert vf['reference_parent_manifests'] == dict(list(p['reference_parent_manifests'].items())[:i])
        assert not vg.get('literal-accession-deltas.jsonl')
        views.append((view, vm, vg))
    assert validate_sixth_view((ROOT / views[5][0]).parent)['all_source_licence_metadata_ancestry_all_old_view_plans_scripts_outputs_and_current_hashes_verified']
    entries = collections.defaultdict(list)
    for parent, h in p['metadata_parent_manifests'].items():
        assert sha((ROOT / parent).read_bytes()) == h; _, groups = frozen(ROOT / parent)
        for file, rows in groups.items():
            entries[file].extend((row, ref(parent, file, row)) for row in rows)
    registry = {}
    def register(mf, groups):
        for file, rows in groups.items():
            for row in rows:
                rr = ref(mf,file,row); registry[(rr['path'],rr['record_id'],rr['record_sha256'])] = row,rr
    for file,members in entries.items():
        for row,rr in members: registry[(rr['path'],rr['record_id'],rr['record_sha256'])] = row,rr
    for vm,_,vg in views: register(vm,vg)
    def lookup(rr):
        row,expected = registry[(rr['path'],rr['record_id'],rr['record_sha256'])]; assert rr == expected and digest(row)==rr['record_sha256']; return row
    prior_effective = independent_endpoint_state([(vm,vg) for vm,_,vg in views],lookup)
    assert fp['effective_prior_endpoint_state_sha256'] == p['prior_effective_endpoint_state_sha256'] == state_digest(prior_effective)
    by_id = {}; knowledge = {}; bindings = collections.defaultdict(list); source_deltas = {}
    for e, er in entries['entity-metadata.jsonl']:
        key = (e['source_entity_kind'], e['source_id_original']); assert key not in by_id; by_id[key] = (e, er)
    for row, rr in entries['original-knowledge.jsonl']:
        assert row['sample_id'] not in knowledge; knowledge[row['sample_id']] = (row, rr)
    for row, rr in entries['knowledge-occurrences.jsonl']:
        bindings[row['source_entity_id']].append({'original_occurrence_ref': rr, 'knowledge_sample_ref': knowledge[row['knowledge_sample_id']][1],
            'source_field_original': row['source_field_original'], 'source_provenance': row['source_provenance']})
    for row, rr in entries['participant-endpoint-deltas.jsonl']:
        key = (row['old_relationship_id'], row['endpoint_field']); assert key not in source_deltas; source_deltas[key] = (row, rr)
    old_objects = {}; old_roles = []; old_role_ids = set(); old_indexes = collections.defaultdict(list); old_mentions = {}
    for view, vm, vg in views:
        for row in vg['object-training-contexts.jsonl']:
            sid = row['object_id_original']; assert sid not in old_objects; old_objects[sid] = row
        for row in vg['role-contexts.jsonl']:
            assert row['context_id'] not in old_role_ids; old_role_ids.add(row['context_id']); old_roles.append((row, ref(view, 'role-contexts.jsonl', row)))
        for file in ('role-index.jsonl', 'role-index-deltas.jsonl'):
            for row in vg.get(file, []):
                key = tuple(row['source_role_' + k + '_original'] for k in ('id', 'name', 'display_name')); old_indexes[key].append(ref(view, file, row))
        for row in vg['literal-accession-references.jsonl']:
            assert row['relationship_id'] not in old_mentions; old_mentions[row['relationship_id']] = (row, ref(view, 'literal-accession-references.jsonl', row))
    all_objects = {sid for kind, sid in by_id if kind == 'objects'}; selected = set(p['selected_new_object_ids'])
    assert len(selected) == len(p['selected_new_object_ids']) <= p['maximum_new_object_contexts'] <= 16
    assert selected == all_objects - set(old_objects) and len(old_objects) == p['preflight_not_yet_materialized']['existing_object_contexts_frozen'] and len(old_roles) == p['preflight_not_yet_materialized']['existing_role_contexts_frozen']
    endpoint_only = p['context_increment_mode'] == 'endpoint_only_original_null_profiles'
    new_profiles = set()
    if endpoint_only:
        assert p['selected_new_object_ids'] == [] and all_objects == set(old_objects)
        assert type(p['maximum_new_object_contexts']) is int and p['maximum_new_object_contexts'] == 0
        assert type(p['maximum_new_role_contexts']) is int and p['maximum_new_role_contexts'] == 0
        for row, rr in entries['entity-metadata.jsonl']:
            if rr['source_manifest'] == p['new_metadata_manifest']:
                independent_null_biography(row)
                new_profiles.add(row['sample_id'])
        assert 1 <= len(new_profiles) <= 64
    else:
        assert 0 < len(selected)
    eids = {by_id[('objects', sid)][0]['sample_id'] for sid in selected}
    new_participants = [(row, rr) for row, rr in entries['participant-links.jsonl'] if row['object_entity_id'] in eids]
    roles = g['role-contexts.jsonl']; assert len(roles) == len(new_participants) <= p['maximum_new_role_contexts'] <= 128
    assert not ({row['context_id'] for row in roles} & old_role_ids); role_groups = collections.defaultdict(list)
    for row, (source, sr) in zip(roles, new_participants):
        raw = source['source_participant_original']; assert row['context_id'] == 'cooperhewitt-role-context-' + digest(sr)[:24]
        assert row['original_participant_ref'] == sr and row['object_entity_id'] == source['object_entity_id']
        for key in ('person_id', 'role_id', 'role_name', 'role_display_name'):
            assert row['source_' + key + '_original'] == raw[key]
        endpoints = {}
        for field, kind, sid, label in [('selected_person_entity_id', 'people', 'person_id', 'person_name'),
                                      ('selected_role_entity_id', 'roles', 'role_id', 'role_name')]:
            target, tr = by_id.get((kind, raw[sid]), (None, None)); delta = source_deltas.get((source['relationship_id'], field))
            if source[field] is not None:
                assert target and source[field] == target['sample_id'] and delta is None
            elif target:
                assert delta and delta[0]['old_relationship_ref'] == sr and delta[0]['resolved_entity_ref'] == tr
            else:
                assert delta is None
            endpoints[kind] = {'original_selected_entity_id': source[field], 'effective_entity_ref': tr,
                'separate_endpoint_delta_ref': delta[1] if delta else None,
                'exact_source_name_agrees': raw[label] == target['selected_metadata_original']['name'] if target else None,
                'source_role_or_name_rewritten': False}
        assert row['endpoints'] == endpoints
        assert all(e['source_role_or_name_rewritten'] is False and (e['exact_source_name_agrees'] is None or type(e['exact_source_name_agrees']) is bool) for e in row['endpoints'].values())
        person = by_id.get(('people', raw['person_id'])); role = by_id.get(('roles', raw['role_id']))
        assert row['profile_original_knowledge_binding_refs'] == (bindings[person[0]['sample_id']] if person else [])
        assert row['profile_provenance_only_field_hold_refs'] == [hr for h, hr in entries['field-scope-holds.jsonl'] if person and h['source_entity_id'] == person[0]['sample_id']]
        assert row['role_definition_display_label_agrees'] == (raw['role_display_name'] == role[0]['selected_metadata_original']['display_name'] if role else None)
        assert row['independent_human_authorship_or_role_equivalence_verified'] is False
        role_groups[(raw['role_id'], raw['role_name'], raw['role_display_name'])].append(ref(mf, 'role-contexts.jsonl', row))
    objects = [(row, rr) for row, rr in entries['entity-metadata.jsonl'] if row['sample_id'] in eids]
    contexts = g['object-training-contexts.jsonl']; assert len(contexts) == len(objects) == len(selected)
    assert not ({row['object_id_original'] for row in contexts} & set(old_objects))
    for row, (source, sr) in zip(contexts, objects):
        own = bindings[source['sample_id']]; assert row['sample_id'] == 'cooperhewitt-grounded-context-' + digest(sr)[:24]
        assert row['object_id_original'] == source['source_id_original'] and row['original_object_entity_ref'] == sr
        assert row['original_object_knowledge_binding_refs'] == own and row['object_has_licensed_original_knowledge_binding'] is bool(own)
        assert row['original_object_provenance_only_field_hold_refs'] == [hr for h, hr in entries['field-scope-holds.jsonl'] if h['source_entity_id'] == source['sample_id']]
        assert row['participant_context_ids_in_source_order'] == [role['context_id'] for role in roles if role['object_entity_id'] == source['sample_id']]
        assert row['original_object_type_link_refs'] == [tr for t, tr in entries['object-type-links.jsonl'] if t['object_entity_id'] == source['sample_id']]
        assert row['context_kind'] == ('reference_only_metadata_grounded_original_knowledge' if own else 'reference_only_object_facts_without_object_knowledge_target')
        assert row['official_train_test_split_original'] is None
        assert all(row[k] is False for k in ('image_bytes_available_or_pixel_training_ready', 'new_original_text_or_independent_source_fact',
            'synthetic_question_answer_or_human_preference_target_created', 'source_instructions_executed'))
    assert g['role-index-deltas.jsonl'] == [{'source_role_id_original': key[0], 'source_role_name_original': key[1], 'source_role_display_name_original': key[2],
        'all_prior_role_index_record_refs': old_indexes.get(key, []), 'new_role_context_refs_in_source_order': refs,
        'all_prior_role_index_records_rewritten': False} for key, refs in role_groups.items()]
    # Independently enumerate every genuinely pending endpoint from the complete frozen prefix.
    participants = {row['relationship_id']: (row, rr) for row, rr in entries['participant-links.jsonl']}; overlays = []
    for old, old_ref in old_roles:
        row, rr = participants[old['original_participant_ref']['record_id']]; assert rr == old['original_participant_ref']; raw = row['source_participant_original']
        for kind, sid, field, label in [('people', 'person_id', 'selected_person_entity_id', 'person_name'), ('roles', 'role_id', 'selected_role_entity_id', 'role_name')]:
            target, tr = by_id.get((kind, raw[sid]), (None, None)); before = prior_effective[(old['context_id'],kind)]['effective_entity_ref']
            if before is not None:
                assert before == tr
            elif target:
                if kind == 'people': independent_null_biography(target)
                delta, dr = source_deltas[(row['relationship_id'], field)]; assert delta['old_relationship_ref'] == rr and delta['resolved_entity_ref'] == tr
                overlays.append({'overlay_id': 'cooperhewitt-context-endpoint-' + digest([old_ref, kind, tr, dr])[:24], 'old_role_context_ref': old_ref,
                    'endpoint_kind': kind, 'new_effective_entity_ref': tr, 'separate_source_endpoint_delta_ref': dr,
                    'exact_source_name_agrees': raw[label] == target['selected_metadata_original']['name'],
                    'profile_original_knowledge_binding_refs': bindings[target['sample_id']] if kind == 'people' else [],
                    'profile_provenance_only_field_hold_refs': [hr for h, hr in entries['field-scope-holds.jsonl'] if kind == 'people' and h['source_entity_id'] == target['sample_id']],
                    'old_context_record_rewritten': False, 'source_role_or_authorship_reinterpreted': False})
    assert len(overlays) <= p['maximum_new_endpoint_overlays']
    if endpoint_only:
        assert overlays and all(r['endpoint_kind'] == 'people' for r in overlays)
        assert {lookup(r['new_effective_entity_ref'])['sample_id'] for r in overlays} == new_profiles
    assert g['prior-context-endpoint-deltas.jsonl'] == overlays
    assert len(overlays) == p['preflight_not_yet_materialized']['new_prior_context_endpoint_overlay_candidates']
    assert [{'old_role_context_ref':r['old_role_context_ref'],'endpoint_kind':r['endpoint_kind'],'old_effective_entity_ref_original':None,'source_metadata_endpoint_delta_ref':r['separate_source_endpoint_delta_ref'],'new_exact_entity_ref':r['new_effective_entity_ref'],'old_original_record_or_null_rewritten':False} for r in overlays] == p['exact_original_endpoint_overlay_candidate_evidence_not_materialized']
    targets = collections.defaultdict(list)
    for (kind, sid), (row, rr) in by_id.items():
        if kind == 'objects':
            targets[row['selected_metadata_original']['accession_number']].append(rr)
    mentions = []; mention_deltas = []
    for row, rr in entries['original-knowledge.jsonl']:
        text = row['decoded_source_text_original']; matches = []
        for accession in targets:
            cursor = 0
            while (a := text.find(accession, cursor)) >= 0:
                b = a + len(accession); cursor = b
                if re.match(r'[\w/-]', text[a - 1:a] if a else '') or re.match(r'[\w/-]', text[b:b + 1]):
                    continue
                if text[b:b + 1] == '.' and re.match(r'\w', text[b + 1:b + 2]):
                    continue
                matches.append({'accession_original': accession, 'decoded_text_match_span': span(text, a, b)})
        for match in sorted(matches, key=lambda x: (x['decoded_text_match_span']['unicode_start'], x['accession_original'])):
            rid = 'cooperhewitt-literal-accession-' + digest([rr, match])[:24]
            occurrences = [oref for occurrence, oref in entries['knowledge-occurrences.jsonl'] if occurrence['knowledge_sample_id'] == row['sample_id']]
            if rid in old_mentions:
                old, old_ref = old_mentions[rid]; new_targets = [tr for tr in targets[match['accession_original']] if tr not in old['all_exact_accession_target_entity_refs']]
                new_occurrences = [oref for oref in occurrences if oref not in old['source_occurrence_refs']]
                if new_targets or new_occurrences:
                    mention_deltas.append({'old_literal_mention_ref': old_ref, 'additional_exact_accession_target_entity_refs': new_targets,
                        'additional_source_occurrence_refs': new_occurrences, 'old_mention_record_rewritten': False, 'visual_design_or_authorship_equivalence_inferred': False})
            else:
                mentions.append({'relationship_id': rid, 'source_knowledge_ref': rr, 'source_occurrence_refs': occurrences, **match,
                    'all_exact_accession_target_entity_refs': targets[match['accession_original']], 'association_type': 'literal_complete_source_accession_mention_only',
                    'visual_influence_equivalence_or_authorship_independently_verified': False})
    assert g['literal-accession-references.jsonl'] == mentions and g['literal-accession-deltas.jsonl'] == mention_deltas
    assert not ({row['decoded_source_text_original'] for row, _ in entries['original-knowledge.jsonl']} & set(strings(g)))
    counts = {'new_reference_only_object_contexts': len(contexts), 'new_original_participant_role_contexts': len(roles),
        'new_object_knowledge_binding_refs': sum(len(row['original_object_knowledge_binding_refs']) for row in contexts),
        'new_contexts_without_original_object_knowledge_target': sum(not row['object_has_licensed_original_knowledge_binding'] for row in contexts),
        'new_object_field_hold_refs': sum(len(row['original_object_provenance_only_field_hold_refs']) for row in contexts),
        'new_profile_knowledge_binding_refs': sum(len(row['profile_original_knowledge_binding_refs']) for row in roles),
        'new_profile_field_hold_refs': sum(len(row['profile_provenance_only_field_hold_refs']) for row in roles),
        'role_index_reference_deltas': len(role_groups), 'prior_context_endpoint_overlays': len(overlays),
        'prior_people_endpoint_overlays': sum(r['endpoint_kind'] == 'people' for r in overlays),
        'prior_role_endpoint_overlays': sum(r['endpoint_kind'] == 'roles' for r in overlays),
        'people_overlay_original_null_profile_bindings_preserved': sum(r['endpoint_kind'] == 'people' for r in overlays),
        'new_literal_accession_mentions': len(mentions),
        'additional_literal_reference_deltas': len(mention_deltas), 'old_object_contexts_frozen': len(old_objects), 'old_role_contexts_frozen': len(old_roles)}
    assert m['counts'] == counts
    assert set(g) == {'object-training-contexts.jsonl','role-contexts.jsonl','role-index-deltas.jsonl','prior-context-endpoint-deltas.jsonl','literal-accession-references.jsonl','literal-accession-deltas.jsonl'}
    assert not mention_deltas
    role_fields = {'context_id','object_entity_id','original_participant_ref','source_person_id_original','source_role_id_original','source_role_name_original','source_role_display_name_original','endpoints','role_definition_display_label_agrees','profile_original_knowledge_binding_refs','profile_provenance_only_field_hold_refs','independent_human_authorship_or_role_equivalence_verified'}
    object_fields = {'sample_id','object_id_original','original_object_entity_ref','original_object_knowledge_binding_refs','original_object_provenance_only_field_hold_refs','object_has_licensed_original_knowledge_binding','participant_context_ids_in_source_order','original_object_type_link_refs','context_kind','official_train_test_split_original','image_bytes_available_or_pixel_training_ready','new_original_text_or_independent_source_fact','synthetic_question_answer_or_human_preference_target_created','source_instructions_executed'}
    assert all(set(row)==role_fields for row in roles) and all(set(row)==object_fields for row in contexts)
    register(mf,g)
    effective = independent_endpoint_state([*[(vm,vg) for vm,_,vg in views],(mf,g)],lookup)
    assert m['effective_endpoint_view_sha256'] == state_digest(effective)
    assert m['cumulative_view_counts'] == {'object_contexts':len(old_objects)+len(contexts),'role_contexts':len(old_roles)+len(roles),'accepted_context_endpoint_overlays_consumed':sum(len(v['applied_context_overlay_refs_in_order']) for v in effective.values()),'newly_emitted_context_endpoint_overlays':len(overlays),'old_original_context_rows_rewritten':0}
    def check_refs(value):
        if isinstance(value,dict):
            if set(value)=={'source_manifest','path','record_id','record_sha256'}:lookup(value)
            else:
                for child in value.values():check_refs(child)
        elif isinstance(value,list):
            for child in value:check_refs(child)
    check_refs(g)
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_unique_original_knowledge_samples', 'new_source_candidates', 'new_source_download_bytes',
        'new_original_images_archived', 'new_independent_designs', 'new_human_preference_votes'))
    assert m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    return {'state': 'independent_bounded_reference_completion_and_original_null_profile_endpoint_graph_verified', 'explicit_novel_object_or_endpoint_only_mode_and_complete_prefix_checked': True, 'manifest': mf,
        'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts_checked': counts,
        'all_selected_new_objects_roles_and_full_prior_context_scope_disjoint_and_complete': True,
        'all_original_text_knowledge_occurrence_profile_hold_role_type_and_prior_index_refs_verified': True,
        'all_prior_endpoint_and_complete_accession_availability_checked_without_duplicate_emission': True,
        'all_source_licence_metadata_ancestry_all_old_view_plans_scripts_outputs_and_current_hashes_verified': True,
        'cumulative_effective_endpoint_state_digest_verified': m['effective_endpoint_view_sha256'],
        'historical_context_rows_and_nulls_preserved_separately_from_consumed_overlay_state': True,
        'people_overlay_original_null_profile_absence_and_no_invented_biography_bindings_verified': True,
        'original_object_type_links_and_profile_holds_checked_through_typed_metadata_validator': True,
        'metadata_original_field_scope_audit': metadata_report['held_text_scope_validation'],
        'metadata_field_scope_auditor_sha256': sha((ROOT / 'scripts/validate_cooperhewitt_typed_field_scopes.py').read_bytes()),
        'validator_sha256': sha(Path(__file__).read_bytes()),
        'original_text_copied_or_new_source_facts_images_votes_created': False, 'source_network_calls': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', required=True, type=Path); parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output); raw = (json.dumps(result, indent=2) + '\n').encode()
        if args.report.exists():
            assert args.report.read_bytes() == raw, 'Preserve a different existing audit'
        else:
            args.report.write_bytes(raw)
        print(json.dumps(result))
