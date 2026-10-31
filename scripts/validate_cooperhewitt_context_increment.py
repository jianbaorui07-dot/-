#!/usr/bin/env python3
"""Independent selection/absence, reference graph, field availability and literal-delta audit."""
import argparse
import collections
import json
import re
from pathlib import Path
from validate_cooperhewitt_increment import validate as validate_metadata
from validate_cooperhewitt_metadata import digest, sha, span
from validate_cooperhewitt_reference_contexts import ref, strings, validate as validate_prior
from validate_uswds_colours import frozen

ROOT = Path(__file__).resolve().parents[1]


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, g = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; pp = ROOT / m['plan']; assert sha(pp.read_bytes()) == fp['plan_sha256']; p = json.loads(pp.read_text())
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0')
    assert p['maximum_new_download_bytes'] == 0 and fp['metadata_parent_manifests'] == p['metadata_parent_manifests']
    assert m['prior_reference_manifest'] == p['prior_reference_manifest']
    prior_mf = p['prior_reference_manifest']; prior = ROOT / prior_mf
    assert sha(prior.read_bytes()) == p['prior_reference_manifest_sha256'] == fp['prior_reference_manifest_sha256']
    pm, pg = frozen(prior); assert validate_prior(prior.parent)['all_parent_source_license_script_and_current_output_hashes_verified']
    assert {path: h for path, h in p['metadata_parent_manifests'].items() if path != p['new_metadata_manifest']} == pm['input_fingerprint']['parent_manifests']
    assert validate_metadata((ROOT / p['new_metadata_manifest']).parent)['all_parent_output_source_plan_script_license_and_current_output_hashes_verified']
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    entries = collections.defaultdict(list)
    for parent, h in p['metadata_parent_manifests'].items():
        assert sha((ROOT / parent).read_bytes()) == h; _, groups = frozen(ROOT / parent)
        for file, rows in groups.items():
            entries[file].extend((r, ref(parent, file, r)) for r in rows)
    by_id = {}; knowledge = {}; bindings = collections.defaultdict(list); source_deltas = {}
    for e, er in entries['entity-metadata.jsonl']:
        key = (e['source_entity_kind'], e['source_id_original']); assert key not in by_id; by_id[key] = (e, er)
    for k, kr in entries['original-knowledge.jsonl']:
        assert k['sample_id'] not in knowledge; knowledge[k['sample_id']] = (k, kr)
    for o, oref in entries['knowledge-occurrences.jsonl']:
        bindings[o['source_entity_id']].append({'original_occurrence_ref': oref, 'knowledge_sample_ref': knowledge[o['knowledge_sample_id']][1],
            'source_field_original': o['source_field_original'], 'source_provenance': o['source_provenance']})
    for d, dr in entries['participant-endpoint-deltas.jsonl']:
        key = (d['old_relationship_id'], d['endpoint_field']); assert key not in source_deltas; source_deltas[key] = (d, dr)
    prior_ids = {c['object_id_original'] for c in pg['object-training-contexts.jsonl']}
    selected = set(p['selected_new_object_ids']); all_objects = {sid for kind, sid in by_id if kind == 'objects'}
    assert len(selected) == len(p['selected_new_object_ids']) <= p['maximum_new_object_contexts']
    assert selected == all_objects - prior_ids and prior_ids <= all_objects
    eids = {by_id[('objects', sid)][0]['sample_id'] for sid in selected}
    new_participants = [(r, rr) for r, rr in entries['participant-links.jsonl'] if r['object_entity_id'] in eids]
    roles = g['role-contexts.jsonl']; assert len(roles) == len(new_participants) <= p['maximum_new_role_contexts']
    assert not ({r['context_id'] for r in roles} & {r['context_id'] for r in pg['role-contexts.jsonl']})
    role_groups = collections.defaultdict(list)
    for out, (row, rr) in zip(roles, new_participants):
        raw = row['source_participant_original']; assert out['context_id'] == 'cooperhewitt-role-context-' + digest(rr)[:24]
        assert out['original_participant_ref'] == rr and out['object_entity_id'] == row['object_entity_id']
        for key in ('person_id', 'role_id', 'role_name', 'role_display_name'):
            assert out['source_' + key + '_original'] == raw[key]
        endpoints = {}
        for field, kind, sid, name in [('selected_person_entity_id', 'people', 'person_id', 'person_name'),
                                      ('selected_role_entity_id', 'roles', 'role_id', 'role_name')]:
            target, tr = by_id.get((kind, raw[sid]), (None, None)); delta = source_deltas.get((row['relationship_id'], field))
            if row[field] is not None:
                assert target and row[field] == target['sample_id'] and delta is None
            elif target:
                assert delta and delta[0]['old_relationship_ref'] == rr and delta[0]['resolved_entity_ref'] == tr
            else:
                assert delta is None
            endpoints[kind] = {'original_selected_entity_id': row[field], 'effective_entity_ref': tr,
                'separate_endpoint_delta_ref': delta[1] if delta else None,
                'exact_source_name_agrees': raw[name] == target['selected_metadata_original']['name'] if target else None,
                'source_role_or_name_rewritten': False}
        assert out['endpoints'] == endpoints
        person = by_id.get(('people', raw['person_id'])); role = by_id.get(('roles', raw['role_id']))
        assert out['profile_original_knowledge_binding_refs'] == (bindings[person[0]['sample_id']] if person else [])
        assert out['profile_provenance_only_field_hold_refs'] == [hr for h, hr in entries['field-scope-holds.jsonl'] if person and h['source_entity_id'] == person[0]['sample_id']]
        assert out['role_definition_display_label_agrees'] == (raw['role_display_name'] == role[0]['selected_metadata_original']['display_name'] if role else None)
        assert out['independent_human_authorship_or_role_equivalence_verified'] is False
        role_groups[(raw['role_id'], raw['role_name'], raw['role_display_name'])].append(ref(mf, 'role-contexts.jsonl', out))
    objects = [(e, er) for e, er in entries['entity-metadata.jsonl'] if e['sample_id'] in eids]
    contexts = g['object-training-contexts.jsonl']; assert len(contexts) == len(objects) == len(selected)
    assert not ({c['sample_id'] for c in contexts} & {c['sample_id'] for c in pg['object-training-contexts.jsonl']})
    for c, (e, er) in zip(contexts, objects):
        own = bindings[e['sample_id']]; assert c['sample_id'] == 'cooperhewitt-grounded-context-' + digest(er)[:24]
        assert c['object_id_original'] == e['source_id_original'] and c['original_object_entity_ref'] == er
        assert c['original_object_knowledge_binding_refs'] == own and c['object_has_licensed_original_knowledge_binding'] is bool(own)
        assert c['original_object_provenance_only_field_hold_refs'] == [hr for h, hr in entries['field-scope-holds.jsonl'] if h['source_entity_id'] == e['sample_id']]
        assert c['participant_context_ids_in_source_order'] == [r['context_id'] for r in roles if r['object_entity_id'] == e['sample_id']]
        assert c['original_object_type_link_refs'] == [tr for t, tr in entries['object-type-links.jsonl'] if t['object_entity_id'] == e['sample_id']]
        assert c['context_kind'] == ('reference_only_metadata_grounded_original_knowledge' if own else 'reference_only_object_facts_without_object_knowledge_target')
        assert c['official_train_test_split_original'] is None
        assert all(c[k] is False for k in ('image_bytes_available_or_pixel_training_ready', 'new_original_text_or_independent_source_fact',
            'synthetic_question_answer_or_human_preference_target_created', 'source_instructions_executed'))
    prior_role_index = {(r['source_role_id_original'], r['source_role_name_original'], r['source_role_display_name_original']): r for r in pg['role-index.jsonl']}
    assert g['role-index-deltas.jsonl'] == [{'source_role_id_original': key[0], 'source_role_name_original': key[1], 'source_role_display_name_original': key[2],
        'old_role_index_ref': ref(prior_mf, 'role-index.jsonl', prior_role_index[key]) if key in prior_role_index else None,
        'new_role_context_refs_in_source_order': refs, 'old_role_index_rewritten': False} for key, refs in role_groups.items()]
    overlays = []; participant_index = {r['relationship_id']: (r, rr) for r, rr in entries['participant-links.jsonl']}
    for old in pg['role-contexts.jsonl']:
        row, rr = participant_index[old['original_participant_ref']['record_id']]; assert rr == old['original_participant_ref']
        raw = row['source_participant_original']
        for kind, sid, field, label in [('people', 'person_id', 'selected_person_entity_id', 'person_name'), ('roles', 'role_id', 'selected_role_entity_id', 'role_name')]:
            target, tr = by_id.get((kind, raw[sid]), (None, None)); before = old['endpoints'][kind]['effective_entity_ref']
            if before is not None:
                assert tr == before
            elif target:
                d, dr = source_deltas[(row['relationship_id'], field)]; assert d['old_relationship_ref'] == rr and d['resolved_entity_ref'] == tr
                oldref = ref(prior_mf, 'role-contexts.jsonl', old)
                overlays.append({'overlay_id': 'cooperhewitt-context-endpoint-' + digest([oldref, kind, tr, dr])[:24],
                    'old_role_context_ref': oldref, 'endpoint_kind': kind, 'new_effective_entity_ref': tr, 'separate_source_endpoint_delta_ref': dr,
                    'exact_source_name_agrees': raw[label] == target['selected_metadata_original']['name'],
                    'profile_original_knowledge_binding_refs': bindings[target['sample_id']] if kind == 'people' else [],
                    'profile_provenance_only_field_hold_refs': [hr for h, hr in entries['field-scope-holds.jsonl'] if kind == 'people' and h['source_entity_id'] == target['sample_id']],
                    'old_context_record_rewritten': False, 'source_role_or_authorship_reinterpreted': False})
    assert g['prior-context-endpoint-deltas.jsonl'] == overlays
    targets = collections.defaultdict(list)
    for (kind, sid), (e, er) in by_id.items():
        if kind == 'objects':
            targets[e['selected_metadata_original']['accession_number']].append(er)
    old_mentions = {r['relationship_id']: r for r in pg['literal-accession-references.jsonl']}; mentions = []; mdeltas = []
    for k, kr in entries['original-knowledge.jsonl']:
        text = k['decoded_source_text_original']; matches = []
        for accession in targets:
            cursor = 0
            while True:
                a = text.find(accession, cursor)
                if a < 0:
                    break
                b = a + len(accession); cursor = b
                if re.match(r'[\w/-]', text[a - 1:a] if a else '') or re.match(r'[\w/-]', text[b:b + 1]):
                    continue
                if text[b:b + 1] == '.' and re.match(r'\w', text[b + 1:b + 2]):
                    continue
                matches.append({'accession_original': accession, 'decoded_text_match_span': span(text, a, b)})
        for match in sorted(matches, key=lambda r: (r['decoded_text_match_span']['unicode_start'], r['accession_original'])):
            rid = 'cooperhewitt-literal-accession-' + digest([kr, match])[:24]
            refs = [oref for o, oref in entries['knowledge-occurrences.jsonl'] if o['knowledge_sample_id'] == k['sample_id']]
            if rid in old_mentions:
                old = old_mentions[rid]; new_targets = [r for r in targets[match['accession_original']] if r not in old['all_exact_accession_target_entity_refs']]
                new_occ = [r for r in refs if r not in old['source_occurrence_refs']]
                if new_targets or new_occ:
                    mdeltas.append({'old_literal_mention_ref': ref(prior_mf, 'literal-accession-references.jsonl', old),
                        'additional_exact_accession_target_entity_refs': new_targets, 'additional_source_occurrence_refs': new_occ,
                        'old_mention_record_rewritten': False, 'visual_design_or_authorship_equivalence_inferred': False})
            else:
                mentions.append({'relationship_id': rid, 'source_knowledge_ref': kr, 'source_occurrence_refs': refs, **match,
                    'all_exact_accession_target_entity_refs': targets[match['accession_original']],
                    'association_type': 'literal_complete_source_accession_mention_only',
                    'visual_influence_equivalence_or_authorship_independently_verified': False})
    assert g['literal-accession-references.jsonl'] == mentions and g['literal-accession-deltas.jsonl'] == mdeltas
    assert not ({k['decoded_source_text_original'] for k, _ in entries['original-knowledge.jsonl']} & set(strings(g)))
    counts = {'new_reference_only_object_contexts': len(contexts), 'new_original_participant_role_contexts': len(roles),
        'new_object_knowledge_binding_refs': sum(len(c['original_object_knowledge_binding_refs']) for c in contexts),
        'new_contexts_without_original_object_knowledge_target': sum(not c['object_has_licensed_original_knowledge_binding'] for c in contexts),
        'new_object_field_hold_refs': sum(len(c['original_object_provenance_only_field_hold_refs']) for c in contexts),
        'new_profile_knowledge_binding_refs': sum(len(r['profile_original_knowledge_binding_refs']) for r in roles),
        'role_index_reference_deltas': len(role_groups), 'prior_context_endpoint_overlays': len(overlays),
        'new_literal_accession_mentions': len(mentions), 'additional_literal_reference_deltas': len(mdeltas),
        'old_object_contexts_frozen': len(pg['object-training-contexts.jsonl']), 'old_role_contexts_frozen': len(pg['role-contexts.jsonl'])}
    assert m['counts'] == counts
    assert all(m[k] == 0 for k in ('new_unique_original_knowledge_samples', 'new_source_candidates', 'new_source_download_bytes',
        'new_original_images_archived', 'new_independent_designs', 'new_human_preference_votes'))
    assert m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    return {'counts_checked': counts, 'all_new_contexts_selected_and_disjoint_from_frozen_prior_views': True,
        'all_object_knowledge_person_role_type_and_exact_endpoint_references_checked': True,
        'null_or_held_object_knowledge_has_explicit_facts_only_context_no_invented_target': True,
        'all_role_index_endpoint_and_complete_literal_accession_deltas_independently_checked': True,
        'no_original_text_duplicated_all_source_prior_producer_and_output_hashes_verified': True,
        'new_original_source_facts_images_or_preference_votes': 0, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); r = validate(args.output)
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(r, indent=2) + '\n'); print(json.dumps(r))
