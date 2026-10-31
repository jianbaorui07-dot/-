#!/usr/bin/env python3
"""Independent five-source-slice/two-old-view graph and exact original-role reference audit."""
import argparse
import collections
import fcntl
import json
import re
from pathlib import Path

from validate_cooperhewitt_context_increment import validate as validate_second_view
from validate_cooperhewitt_increment import validate as validate_metadata
from validate_cooperhewitt_metadata import digest, sha, span
from validate_cooperhewitt_reference_contexts import ref, strings
from validate_uswds_colours import frozen

ROOT = Path(__file__).resolve().parents[1]


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, g = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; pp = ROOT / m['plan']; p = json.loads(pp.read_text()); assert sha(pp.read_bytes()) == fp['plan_sha256']
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0')
    assert p['maximum_new_download_bytes'] == 0
    assert fp['metadata_parent_manifests'] == p['metadata_parent_manifests'] and fp['reference_parent_manifests'] == p['reference_parent_manifests']
    assert len(p['metadata_parent_manifests']) == 5 and len(p['reference_parent_manifests']) == 2
    assert {x.name for x in output.iterdir()} == {'manifest.json'} | {e['path'] for e in m['outputs']}
    assert sum(x.stat().st_size for x in output.iterdir()) <= p['maximum_new_payload_bytes'] == 1024**2
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    latest = ROOT / p['new_metadata_manifest']; assert str(latest.relative_to(ROOT)) == next(reversed(p['metadata_parent_manifests']))
    assert validate_metadata(latest.parent)['all_parent_output_source_plan_script_license_and_current_output_hashes_verified']
    views = []
    for view, h in p['reference_parent_manifests'].items():
        path = ROOT / view; assert sha(path.read_bytes()) == h; vm, vg = frozen(path); vf = vm['input_fingerprint']
        assert sha((ROOT / vm['plan']).read_bytes()) == vf['plan_sha256']
        assert {x.name for x in path.parent.iterdir()} == {'manifest.json'} | {e['path'] for e in vm['outputs']}
        for script, value in vf['scripts'].items():
            assert Path(script).name == script and sha((ROOT / 'scripts' / script).read_bytes()) == value
        assert not vg.get('prior-context-endpoint-deltas.jsonl') and not vg.get('literal-accession-deltas.jsonl')
        views.append((view, vm, vg))
    assert validate_second_view((ROOT / views[-1][0]).parent)['no_original_text_duplicated_all_source_prior_producer_and_output_hashes_verified']
    entries = collections.defaultdict(list)
    for parent, h in p['metadata_parent_manifests'].items():
        assert sha((ROOT / parent).read_bytes()) == h; _, groups = frozen(ROOT / parent)
        for file, rows in groups.items():
            entries[file].extend((row, ref(parent, file, row)) for row in rows)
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
    assert len(selected) == len(p['selected_new_object_ids']) <= p['maximum_new_object_contexts'] == 12
    assert selected == all_objects - set(old_objects) and len(old_objects) == 25 and len(old_roles) == 91
    eids = {by_id[('objects', sid)][0]['sample_id'] for sid in selected}
    new_participants = [(row, rr) for row, rr in entries['participant-links.jsonl'] if row['object_entity_id'] in eids]
    roles = g['role-contexts.jsonl']; assert len(roles) == len(new_participants) <= p['maximum_new_role_contexts'] == 30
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
        person = by_id.get(('people', raw['person_id'])); role = by_id.get(('roles', raw['role_id']))
        assert row['profile_original_knowledge_binding_refs'] == (bindings[person[0]['sample_id']] if person else [])
        assert row['profile_provenance_only_field_hold_refs'] == [hr for h, hr in entries['field-scope-holds.jsonl'] if person and h['source_entity_id'] == person[0]['sample_id']]
        assert row['role_definition_display_label_agrees'] == (raw['role_display_name'] == role[0]['selected_metadata_original']['display_name'] if role else None)
        assert row['independent_human_authorship_or_role_equivalence_verified'] is False
        role_groups[(raw['role_id'], raw['role_name'], raw['role_display_name'])].append(ref(mf, 'role-contexts.jsonl', row))
    objects = [(row, rr) for row, rr in entries['entity-metadata.jsonl'] if row['sample_id'] in eids]
    contexts = g['object-training-contexts.jsonl']; assert len(contexts) == len(objects) == 12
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
    # Verify absence by resolving every endpoint in both old views against all five source slices.
    participants = {row['relationship_id']: (row, rr) for row, rr in entries['participant-links.jsonl']}; overlays = []
    for old, old_ref in old_roles:
        row, rr = participants[old['original_participant_ref']['record_id']]; assert rr == old['original_participant_ref']; raw = row['source_participant_original']
        for kind, sid, field, label in [('people', 'person_id', 'selected_person_entity_id', 'person_name'), ('roles', 'role_id', 'selected_role_entity_id', 'role_name')]:
            target, tr = by_id.get((kind, raw[sid]), (None, None)); before = old['endpoints'][kind]['effective_entity_ref']
            if before is not None:
                assert before == tr
            elif target:
                delta, dr = source_deltas[(row['relationship_id'], field)]; assert delta['old_relationship_ref'] == rr and delta['resolved_entity_ref'] == tr
                overlays.append({'overlay_id': 'cooperhewitt-context-endpoint-' + digest([old_ref, kind, tr, dr])[:24], 'old_role_context_ref': old_ref,
                    'endpoint_kind': kind, 'new_effective_entity_ref': tr, 'separate_source_endpoint_delta_ref': dr,
                    'exact_source_name_agrees': raw[label] == target['selected_metadata_original']['name'],
                    'profile_original_knowledge_binding_refs': bindings[target['sample_id']] if kind == 'people' else [],
                    'profile_provenance_only_field_hold_refs': [hr for h, hr in entries['field-scope-holds.jsonl'] if kind == 'people' and h['source_entity_id'] == target['sample_id']],
                    'old_context_record_rewritten': False, 'source_role_or_authorship_reinterpreted': False})
    assert g['prior-context-endpoint-deltas.jsonl'] == overlays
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
        'role_index_reference_deltas': len(role_groups), 'prior_context_endpoint_overlays': len(overlays), 'new_literal_accession_mentions': len(mentions),
        'additional_literal_reference_deltas': len(mention_deltas), 'old_object_contexts_frozen': len(old_objects), 'old_role_contexts_frozen': len(old_roles)}
    assert m['counts'] == counts
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_unique_original_knowledge_samples', 'new_source_candidates', 'new_source_download_bytes',
        'new_original_images_archived', 'new_independent_designs', 'new_human_preference_votes'))
    assert m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    return {'state': 'independent_all_source_fields_and_both_frozen_view_union_new_reference_graph_verified', 'manifest': mf,
        'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts_checked': counts,
        'all_12_new_objects_30_roles_and_25_old_objects_91_old_roles_disjoint_and_complete': True,
        'all_original_text_knowledge_occurrence_profile_hold_role_type_and_prior_index_refs_verified': True,
        'all_prior_endpoint_and_complete_accession_availability_checked_without_duplicate_emission': True,
        'all_source_licence_metadata_ancestry_both_old_view_plans_scripts_outputs_and_current_hashes_verified': True,
        'original_text_copied_or_new_source_facts_images_votes_created': False, 'source_network_calls': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', required=True, type=Path); parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output); raw = (json.dumps(result, indent=2) + '\n').encode()
        if args.report.exists():
            assert args.report.read_bytes() == raw, 'Preserve a different existing audit'
        else:
            args.report.write_bytes(raw)
        print(json.dumps(result))
