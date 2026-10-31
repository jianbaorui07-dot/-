#!/usr/bin/env python3
"""Independent whole-reference graph and literal complete accession interval audit."""
import argparse
import collections
import json
import re
from pathlib import Path
from validate_cooperhewitt_increment import validate as validate_latest_source
from validate_cooperhewitt_metadata import canonical, digest, sha, span
from validate_uswds_colours import frozen

ROOT = Path(__file__).resolve().parents[1]


def ref(mf, file, row):
    rid = next((row[k] for k in ('sample_id', 'relationship_id', 'occurrence_id', 'resolution_id', 'hold_id', 'context_id') if k in row), None)
    return {'source_manifest': mf, 'path': str(Path(mf).parent / file), 'record_id': rid, 'record_sha256': digest(row)}


def strings(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)
    elif isinstance(value, str):
        yield value


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, g = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; pp = ROOT / m['plan']; assert sha(pp.read_bytes()) == fp['plan_sha256']; p = json.loads(pp.read_text())
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0')
    assert p['maximum_new_download_bytes'] == 0 and fp['parent_manifests'] == p['parent_manifests'] and len(fp['parent_manifests']) == 3
    for file, h in fp['scripts'].items():
        assert Path(file).name == file and sha((ROOT / 'scripts' / file).read_bytes()) == h
    entries = collections.defaultdict(list)
    for parent, h in fp['parent_manifests'].items():
        pmf = ROOT / parent; assert sha(pmf.read_bytes()) == h; pm, pg = frozen(pmf)
        assert (pm['source_repo'], pm['source_revision'], pm['license']) == (m['source_repo'], m['source_revision'], m['license'])
        for script, value in pm['input_fingerprint']['scripts'].items():
            assert Path(script).name == script and sha((ROOT / 'scripts' / script).read_bytes()) == value
        for file, rows in pg.items():
            entries[file].extend((r, ref(parent, file, r)) for r in rows)
    last_parent = next(reversed(fp['parent_manifests']))
    assert validate_latest_source((ROOT / last_parent).parent)['all_parent_output_source_plan_script_license_and_current_output_hashes_verified']
    entities = {}; by_id = {}; knowledge = {}; bindings = collections.defaultdict(list); deltas = {}
    for e, er in entries['entity-metadata.jsonl']:
        identity = (e['source_entity_kind'], e['source_id_original'])
        assert identity not in by_id and e['sample_id'] not in entities
        entities[e['sample_id']] = (e, er); by_id[identity] = (e, er)
    for k, kr in entries['original-knowledge.jsonl']:
        assert k['sample_id'] not in knowledge; knowledge[k['sample_id']] = (k, kr)
    for o, oref in entries['knowledge-occurrences.jsonl']:
        _, kref = knowledge[o['knowledge_sample_id']]
        bindings[o['source_entity_id']].append({'original_occurrence_ref': oref, 'knowledge_sample_ref': kref,
            'source_field_original': o['source_field_original'], 'source_provenance': o['source_provenance']})
    for d, dr in entries['participant-endpoint-deltas.jsonl']:
        identity = (d['old_relationship_id'], d['endpoint_field']); assert identity not in deltas; deltas[identity] = (d, dr)
    roles = g['role-contexts.jsonl']; assert len(roles) == len(entries['participant-links.jsonl']); role_groups = collections.defaultdict(list)
    for out, (original, original_ref) in zip(roles, entries['participant-links.jsonl']):
        raw = original['source_participant_original']; endpoints = {}
        assert out['context_id'] == 'cooperhewitt-role-context-' + digest(original_ref)[:24]
        assert out['original_participant_ref'] == original_ref and out['object_entity_id'] == original['object_entity_id']
        for key in ('person_id', 'role_id', 'role_name', 'role_display_name'):
            assert out['source_' + key + '_original'] == raw[key]
        for field, kind, sid_key, name_key in [('selected_person_entity_id', 'people', 'person_id', 'person_name'),
                                                ('selected_role_entity_id', 'roles', 'role_id', 'role_name')]:
            target, tr = by_id.get((kind, raw[sid_key]), (None, None)); delta = deltas.get((original['relationship_id'], field))
            if original[field] is not None:
                assert target and original[field] == target['sample_id'] and delta is None
            elif target:
                assert delta and delta[0]['resolved_entity_id'] == target['sample_id'] and delta[0]['old_relationship_ref'] == original_ref
                assert delta[0]['resolved_entity_ref'] == tr and delta[0]['old_record_or_original_role_rewritten'] is False
            else:
                assert delta is None
            endpoints[kind] = {'original_selected_entity_id': original[field], 'effective_entity_ref': tr,
                'separate_endpoint_delta_ref': delta[1] if delta else None,
                'exact_source_name_agrees': raw[name_key] == target['selected_metadata_original']['name'] if target else None,
                'source_role_or_name_rewritten': False}
        assert out['endpoints'] == endpoints
        person = by_id.get(('people', raw['person_id'])); role = by_id.get(('roles', raw['role_id']))
        assert out['profile_original_knowledge_binding_refs'] == (bindings[person[0]['sample_id']] if person else [])
        assert out['profile_provenance_only_field_hold_refs'] == [hr for h, hr in entries['field-scope-holds.jsonl'] if person and h['source_entity_id'] == person[0]['sample_id']]
        assert out['role_definition_display_label_agrees'] == (raw['role_display_name'] == role[0]['selected_metadata_original']['display_name'] if role else None)
        assert out['independent_human_authorship_or_role_equivalence_verified'] is False
        role_groups[(raw['role_id'], raw['role_name'], raw['role_display_name'])].append(ref(mf, 'role-contexts.jsonl', out))
    objects = [(e, er) for e, er in entries['entity-metadata.jsonl'] if e['source_entity_kind'] == 'objects']
    contexts = g['object-training-contexts.jsonl']; assert len(contexts) == len(objects)
    for c, (e, er) in zip(contexts, objects):
        assert c['sample_id'] == 'cooperhewitt-grounded-context-' + digest(er)[:24]
        assert c['original_object_entity_ref'] == er and c['object_id_original'] == e['source_id_original']
        assert c['original_object_knowledge_binding_refs'] == bindings[e['sample_id']]
        assert c['participant_context_ids_in_source_order'] == [r['context_id'] for r in roles if r['object_entity_id'] == e['sample_id']]
        assert c['original_object_type_link_refs'] == [r for t, r in entries['object-type-links.jsonl'] if t['object_entity_id'] == e['sample_id']]
        assert c['official_train_test_split_original'] is None and c['context_kind'] == 'reference_only_metadata_grounded_original_knowledge'
        assert all(c[k] is False for k in ('image_bytes_available_or_pixel_training_ready', 'new_original_text_or_independent_source_fact',
            'synthetic_question_answer_or_human_preference_target_created', 'source_instructions_executed'))
    expected_role_index = [{'source_role_id_original': key[0], 'source_role_name_original': key[1], 'source_role_display_name_original': key[2],
        'role_context_refs_in_source_order': refs, 'source_labels_casefolded_or_relabelled': False} for key, refs in role_groups.items()]
    assert g['role-index.jsonl'] == expected_role_index
    targets = collections.defaultdict(list)
    for e, er in objects:
        v = e['selected_metadata_original']['accession_number']; assert type(v) is str and v; targets[v].append(er)
    expected_mentions = []
    for k, kr in entries['original-knowledge.jsonl']:
        text = k['decoded_source_text_original']; matches = []
        # Independent literal find and adjacent-character checks; do not use the producer's regex helper.
        for accession in targets:
            start = 0
            while True:
                a = text.find(accession, start)
                if a < 0:
                    break
                b = a + len(accession); start = b
                if re.match(r'[\w/-]', text[a - 1:a] if a else '') or re.match(r'[\w/-]', text[b:b + 1]):
                    continue
                if text[b:b + 1] == '.' and re.match(r'\w', text[b + 1:b + 2]):
                    continue
                matches.append({'accession_original': accession, 'decoded_text_match_span': span(text, a, b)})
        for match in sorted(matches, key=lambda r: (r['decoded_text_match_span']['unicode_start'], r['accession_original'])):
            refs = [oref for o, oref in entries['knowledge-occurrences.jsonl'] if o['knowledge_sample_id'] == k['sample_id']]
            expected_mentions.append({'relationship_id': 'cooperhewitt-literal-accession-' + digest([kr, match])[:24],
                'source_knowledge_ref': kr, 'source_occurrence_refs': refs, **match,
                'all_exact_accession_target_entity_refs': targets[match['accession_original']],
                'association_type': 'literal_complete_source_accession_mention_only',
                'visual_influence_equivalence_or_authorship_independently_verified': False})
    assert g['literal-accession-references.jsonl'] == expected_mentions
    assert not ({k['decoded_source_text_original'] for k, _ in entries['original-knowledge.jsonl']} & set(strings(g)))
    counts = {'reference_only_object_training_contexts': len(contexts), 'original_participant_role_contexts': len(roles),
        'distinct_original_role_id_label_display_triples': len(role_groups), 'literal_accession_reference_records': len(expected_mentions),
        'object_original_knowledge_binding_refs': sum(len(r['original_object_knowledge_binding_refs']) for r in contexts),
        'participant_profile_knowledge_binding_refs': sum(len(r['profile_original_knowledge_binding_refs']) for r in roles),
        'participant_profile_field_hold_refs': sum(len(r['profile_provenance_only_field_hold_refs']) for r in roles),
        'separate_existing_endpoint_delta_refs': sum(ep['separate_endpoint_delta_ref'] is not None for r in roles for ep in r['endpoints'].values()),
        'frozen_original_entities_referenced': len(entities), 'frozen_original_knowledge_samples_checked': len(knowledge)}
    assert counts == m['counts']
    assert all(m[k] == 0 for k in ('new_unique_original_knowledge_samples', 'new_source_candidates', 'new_source_download_bytes',
        'new_original_images_archived', 'new_independent_designs', 'new_human_preference_votes'))
    assert m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    return {'counts_checked': counts, 'all_object_knowledge_person_role_and_exact_endpoint_references_verified': True,
        'full_source_order_role_id_label_and_display_triples_retained': True,
        'complete_literal_accession_mentions_all_targets_and_unicode_utf8_intervals_independently_checked': True,
        'no_original_knowledge_text_copied_and_field_holds_kept_provenance_only': True,
        'all_parent_source_license_script_and_current_output_hashes_verified': True,
        'new_original_source_facts_or_images_or_preference_votes': 0, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); r = validate(args.output)
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(r, indent=2) + '\n'); print(json.dumps(r))
