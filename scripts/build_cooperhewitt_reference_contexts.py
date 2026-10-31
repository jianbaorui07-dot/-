#!/usr/bin/env python3
"""Metadata-only grounded training contexts and literal accession references; no new source text."""
import argparse
import collections
import fcntl
import json
import shutil
from pathlib import Path

from collect_rico_train_metadata import checked
from cooperhewitt_reference_rules import accession_matches, role_key, source_ref
from distill_cooperhewitt_increment import ancestry
from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-cooperhewitt-reference-contexts-plan.json'
SCRIPTS = ['build_cooperhewitt_reference_contexts.py', 'cooperhewitt_reference_rules.py']


def inputs():
    p = json.loads(PLAN.read_text()); parents = p['parent_manifests']
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (
            'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0', 0):
        raise ValueError('Unreviewed fixed training-reference scope')
    paths = list(parents); chain = ancestry(ROOT / paths[-1], parents[paths[-1]])
    if [path for path, _, _ in chain] != paths or len(chain) != 3:
        raise ValueError('Reviewed reference ancestry differs')
    entries = collections.defaultdict(list)
    for mf, m, g in chain:
        if sha((ROOT / mf).read_bytes()) != parents[mf]:
            raise ValueError('Reviewed frozen reference manifest differs')
        pp = json.loads((ROOT / m['plan']).read_text())
        for path, e in m['sources'].items():
            raw = (ROOT / pp['cache'] / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
            if sha(raw) != e['sha256'] or sha(raw) != m['input_fingerprint']['source_file_sha256'][path]:
                raise ValueError('Frozen reference source SHA differs')
        for file, rows in g.items():
            entries[file].extend((row, source_ref(mf, file, row)) for row in rows)
    return p, entries


def build(output):
    output = output.resolve(); p, entries = inputs()
    fp = {'plan_sha256': sha(PLAN.read_bytes()), 'parent_manifests': p['parent_manifests'],
          'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        m, _ = frozen(output / 'manifest.json')
        if m['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
            raise ValueError('Changed reference view requires a new version')
        print(json.dumps({'state': 'unchanged_after_parent_source_script_and_output_sha_verification', 'counts': m['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT))
    entities = {}; identities = {}; knowledge = {}; occurrence_by_entity = collections.defaultdict(list); deltas = {}
    for e, ref in entries['entity-metadata.jsonl']:
        key = (e['source_entity_kind'], e['source_id_original'])
        if e['sample_id'] in entities or key in identities:
            raise ValueError('Repeated original entity identity')
        entities[e['sample_id']] = (e, ref); identities[key] = (e, ref)
    for k, ref in entries['original-knowledge.jsonl']:
        if k['sample_id'] in knowledge:
            raise ValueError('Repeated original knowledge sample')
        knowledge[k['sample_id']] = (k, ref)
    for o, ref in entries['knowledge-occurrences.jsonl']:
        k, kr = knowledge[o['knowledge_sample_id']]
        occurrence_by_entity[o['source_entity_id']].append({'original_occurrence_ref': ref, 'knowledge_sample_ref': kr,
            'source_field_original': o['source_field_original'], 'source_provenance': o['source_provenance']})
    for d, ref in entries['participant-endpoint-deltas.jsonl']:
        key = (d['old_relationship_id'], d['endpoint_field'])
        if key in deltas:
            raise ValueError('Conflicting repeated prior endpoint delta')
        deltas[key] = (d, ref)
    role_contexts = []; role_groups = collections.defaultdict(list)
    for row, ref in entries['participant-links.jsonl']:
        raw = row['source_participant_original']; endpoints = {}
        for field, kind, sid_key, name_key in [('selected_person_entity_id', 'people', 'person_id', 'person_name'),
                                                ('selected_role_entity_id', 'roles', 'role_id', 'role_name')]:
            target, tr = identities.get((kind, raw[sid_key]), (None, None)); delta = deltas.get((row['relationship_id'], field))
            if row[field] is not None:
                if target is None or target['sample_id'] != row[field] or delta is not None:
                    raise ValueError('Frozen endpoint identity/delta conflict')
            elif target is not None:
                if delta is None or delta[0]['resolved_entity_id'] != target['sample_id'] or delta[0]['old_relationship_ref'] != ref:
                    raise ValueError('An old unresolved endpoint requires its exact separately archived delta')
            elif delta is not None:
                raise ValueError('Endpoint delta target unavailable')
            endpoints[kind] = {'original_selected_entity_id': row[field], 'effective_entity_ref': tr,
                'separate_endpoint_delta_ref': delta[1] if delta else None,
                'exact_source_name_agrees': raw[name_key] == target['selected_metadata_original']['name'] if target else None,
                'source_role_or_name_rewritten': False}
        person = identities.get(('people', raw['person_id']))
        role = identities.get(('roles', raw['role_id']))
        profile_knowledge = occurrence_by_entity[person[0]['sample_id']] if person else []
        profile_holds = [hr for h, hr in entries['field-scope-holds.jsonl'] if person and h['source_entity_id'] == person[0]['sample_id']]
        r = {'context_id': 'cooperhewitt-role-context-' + digest(ref)[:24], 'object_entity_id': row['object_entity_id'],
            'original_participant_ref': ref, 'source_person_id_original': raw['person_id'],
            'source_role_id_original': raw['role_id'], 'source_role_name_original': raw['role_name'],
            'source_role_display_name_original': raw['role_display_name'], 'endpoints': endpoints,
            'role_definition_display_label_agrees': raw['role_display_name'] == role[0]['selected_metadata_original']['display_name'] if role else None,
            'profile_original_knowledge_binding_refs': profile_knowledge, 'profile_provenance_only_field_hold_refs': profile_holds,
            'independent_human_authorship_or_role_equivalence_verified': False}
        role_contexts.append(r); role_groups[role_key(raw)].append(source_ref(mf, 'role-contexts.jsonl', r))
    contexts = []
    for e, ref in entries['entity-metadata.jsonl']:
        if e['source_entity_kind'] != 'objects':
            continue
        roles = [r for r in role_contexts if r['object_entity_id'] == e['sample_id']]
        types = [r for t, r in entries['object-type-links.jsonl'] if t['object_entity_id'] == e['sample_id']]
        contexts.append({'sample_id': 'cooperhewitt-grounded-context-' + digest(ref)[:24], 'object_id_original': e['source_id_original'],
            'original_object_entity_ref': ref, 'original_object_knowledge_binding_refs': occurrence_by_entity[e['sample_id']],
            'participant_context_ids_in_source_order': [r['context_id'] for r in roles], 'original_object_type_link_refs': types,
            'context_kind': 'reference_only_metadata_grounded_original_knowledge', 'official_train_test_split_original': None,
            'image_bytes_available_or_pixel_training_ready': False, 'new_original_text_or_independent_source_fact': False,
            'synthetic_question_answer_or_human_preference_target_created': False, 'source_instructions_executed': False})
    accession_targets = collections.defaultdict(list)
    for e, ref in entries['entity-metadata.jsonl']:
        if e['source_entity_kind'] == 'objects':
            value = e['selected_metadata_original']['accession_number']
            if type(value) is not str or not value:
                raise ValueError('Exact original accession string required')
            accession_targets[value].append(ref)
    mentions = []
    for k, kr in entries['original-knowledge.jsonl']:
        for match in accession_matches(k['decoded_source_text_original'], accession_targets):
            refs = [ref for o, ref in entries['knowledge-occurrences.jsonl'] if o['knowledge_sample_id'] == k['sample_id']]
            mentions.append({'relationship_id': 'cooperhewitt-literal-accession-' + digest([kr, match])[:24],
                'source_knowledge_ref': kr, 'source_occurrence_refs': refs, **match,
                'all_exact_accession_target_entity_refs': accession_targets[match['accession_original']],
                'association_type': 'literal_complete_source_accession_mention_only',
                'visual_influence_equivalence_or_authorship_independently_verified': False})
    groups = {'object-training-contexts': contexts, 'role-contexts': role_contexts, 'literal-accession-references': mentions,
        'role-index': [{'source_role_id_original': key[0], 'source_role_name_original': key[1], 'source_role_display_name_original': key[2],
            'role_context_refs_in_source_order': refs, 'source_labels_casefolded_or_relabelled': False} for key, refs in role_groups.items()]}
    files = {n + '.jsonl': ''.join(encode(r) + '\n' for r in rows).encode() for n, rows in groups.items()}
    counts = {'reference_only_object_training_contexts': len(contexts), 'original_participant_role_contexts': len(role_contexts),
        'distinct_original_role_id_label_display_triples': len(role_groups), 'literal_accession_reference_records': len(mentions),
        'object_original_knowledge_binding_refs': sum(len(r['original_object_knowledge_binding_refs']) for r in contexts),
        'participant_profile_knowledge_binding_refs': sum(len(r['profile_original_knowledge_binding_refs']) for r in role_contexts),
        'participant_profile_field_hold_refs': sum(len(r['profile_provenance_only_field_hold_refs']) for r in role_contexts),
        'separate_existing_endpoint_delta_refs': sum(ep['separate_endpoint_delta_ref'] is not None for r in role_contexts for ep in r['endpoints'].values()),
        'frozen_original_entities_referenced': len(entities), 'frozen_original_knowledge_samples_checked': len(knowledge)}
    m = {'state': 'metadata_only_grounded_training_reference_views_prepared', 'plan': str(PLAN.relative_to(ROOT)),
        'source_repo': p['repo'], 'source_revision': p['revision'], 'license': 'CC0-1.0', 'input_fingerprint': fp, 'counts': counts,
        'new_unique_original_knowledge_samples': 0, 'new_source_candidates': 0, 'new_source_download_bytes': 0,
        'new_original_images_archived': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': ['All views reference frozen original records. They are not extra original texts, independent source facts or image-grounded examples.',
            'Exact source person/role IDs and original role labels remain distinct; only existing hash-bound endpoint deltas resolve earlier links. No title/name-based authorship or cross-museum identity inference.',
            'Accession links are literal complete string mentions, retaining every matching target and exact decoded-text intervals; they do not independently establish visual influence, design or pixel equivalence.',
            'Held externally quoted fields remain provenance-only. Metadata CC0 does not include image bytes. No generated QA, new human preferences, source instruction execution or student weights.'],
        'outputs': [{'path': n, 'bytes': len(raw), 'sha256': sha(raw)} for n, raw in files.items()]}
    if any(len(b) > 2 * 1024**2 for b in files.values()) or shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
        raise ValueError('Reference index bound or cloud reserve reached')
    output.mkdir(parents=True)
    for name, raw in files.items():
        (output / name).write_bytes(raw)
    (output / 'manifest.json').write_text(json.dumps(m, indent=2) + '\n')
    print(json.dumps({'state': m['state'], 'counts': counts}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.output)
