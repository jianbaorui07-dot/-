#!/usr/bin/env python3
"""Increment only newly available grounded metadata reference contexts and exact deltas."""
import argparse
import collections
import fcntl
import json
import shutil
from pathlib import Path

from collect_rico_train_metadata import checked
from cooperhewitt_context_increment import endpoint_overlay, reviewed_new_ids, role_context
from cooperhewitt_reference_rules import accession_matches, role_key, source_ref
from distill_cooperhewitt_increment import ancestry
from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ['build_cooperhewitt_context_increment.py', 'cooperhewitt_context_increment.py']


def inputs(plan_path):
    p = json.loads(plan_path.read_text()); parents = p['metadata_parent_manifests']; paths = list(parents)
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (
            'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0', 0):
        raise ValueError('Unreviewed fixed reference increment scope')
    chain = ancestry(ROOT / paths[-1], parents[paths[-1]])
    if [path for path, _, _ in chain] != paths or paths[-1] != p['new_metadata_manifest']:
        raise ValueError('Reviewed metadata ancestry differs')
    prior = ROOT / p['prior_reference_manifest']
    if sha(prior.read_bytes()) != p['prior_reference_manifest_sha256']:
        raise ValueError('Frozen prior reference-view manifest differs')
    pm, pg = frozen(prior)
    if list(pm['input_fingerprint']['parent_manifests']) != paths[:-1]:
        raise ValueError('Prior contexts must cover exactly the earlier metadata scope')
    for name, h in pm['input_fingerprint']['scripts'].items():
        if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != h:
            raise ValueError('Frozen prior context producer/helper differs')
    if {x.name for x in prior.parent.iterdir()} != {'manifest.json'} | {e['path'] for e in pm['outputs']}:
        raise ValueError('Unexpected prior context file set')
    entries = collections.defaultdict(list)
    for mf, m, g in chain:
        if sha((ROOT / mf).read_bytes()) != parents[mf]:
            raise ValueError('Frozen metadata manifest differs')
        pp = json.loads((ROOT / m['plan']).read_text())
        for path, e in m['sources'].items():
            raw = (ROOT / pp['cache'] / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
            if sha(raw) != e['sha256'] or sha(raw) != m['input_fingerprint']['source_file_sha256'][path]:
                raise ValueError('Earlier source cache SHA differs')
        for file, rows in g.items():
            entries[file].extend((r, source_ref(mf, file, r)) for r in rows)
    return p, pm, pg, entries


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p, pm, pg, entries = inputs(plan_path)
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'metadata_parent_manifests': p['metadata_parent_manifests'],
        'prior_reference_manifest_sha256': p['prior_reference_manifest_sha256'],
        'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        m, _ = frozen(output / 'manifest.json')
        if m['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
            raise ValueError('Changed reference increment needs a new output version')
        print(json.dumps({'state': 'unchanged_after_source_ancestry_prior_context_script_and_output_sha_verification', 'counts': m['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT)); prior_mf = p['prior_reference_manifest']
    entities = {}; knowledge = {}; bindings = collections.defaultdict(list); deltas = {}
    for e, er in entries['entity-metadata.jsonl']:
        key = (e['source_entity_kind'], e['source_id_original'])
        if key in entities:
            raise ValueError('Repeated source entity identity')
        entities[key] = (e, er)
    all_objects = {sid for kind, sid in entities if kind == 'objects'}
    prior_objects = {r['object_id_original'] for r in pg['object-training-contexts.jsonl']}
    selected = reviewed_new_ids(all_objects, prior_objects, p['selected_new_object_ids'], p['maximum_new_object_contexts'])
    selected_eids = {entities[('objects', sid)][0]['sample_id'] for sid in selected}
    for k, kr in entries['original-knowledge.jsonl']:
        if k['sample_id'] in knowledge:
            raise ValueError('Repeated original knowledge sample')
        knowledge[k['sample_id']] = (k, kr)
    for o, oref in entries['knowledge-occurrences.jsonl']:
        bindings[o['source_entity_id']].append({'original_occurrence_ref': oref, 'knowledge_sample_ref': knowledge[o['knowledge_sample_id']][1],
            'source_field_original': o['source_field_original'], 'source_provenance': o['source_provenance']})
    for d, dr in entries['participant-endpoint-deltas.jsonl']:
        key = (d['old_relationship_id'], d['endpoint_field'])
        if key in deltas:
            raise ValueError('Repeated source endpoint delta')
        deltas[key] = (d, dr)
    roles = []; role_groups = collections.defaultdict(list); overlays = []
    participant_index = {r['relationship_id']: (r, rr) for r, rr in entries['participant-links.jsonl']}
    for row, rr in entries['participant-links.jsonl']:
        if row['object_entity_id'] in selected_eids:
            context = role_context(row, rr, entities, bindings, entries['field-scope-holds.jsonl'], deltas)
            roles.append(context); role_groups[role_key(row['source_participant_original'])].append(source_ref(mf, 'role-contexts.jsonl', context))
    if len(roles) > p['maximum_new_role_contexts']:
        raise ValueError('New participant context bound reached')
    for old in pg['role-contexts.jsonl']:
        row, rr = participant_index[old['original_participant_ref']['record_id']]
        if rr != old['original_participant_ref']:
            raise ValueError('Old participant record differs')
        raw = row['source_participant_original']
        for kind, sid, field, label in [('people', 'person_id', 'selected_person_entity_id', 'person_name'), ('roles', 'role_id', 'selected_role_entity_id', 'role_name')]:
            target, tr = entities.get((kind, raw[sid]), (None, None)); prior_ref = old['endpoints'][kind]['effective_entity_ref']
            if prior_ref is not None:
                if tr != prior_ref:
                    raise ValueError('Do not replace a frozen resolved context endpoint')
            elif target:
                delta = deltas[(row['relationship_id'], field)]; old_ref = source_ref(prior_mf, 'role-contexts.jsonl', old)
                overlays.append(endpoint_overlay(old, old_ref, kind, tr, delta[1], raw[label] == target['selected_metadata_original']['name'],
                    bindings[target['sample_id']] if kind == 'people' else [],
                    [hr for h, hr in entries['field-scope-holds.jsonl'] if kind == 'people' and h['source_entity_id'] == target['sample_id']]))
    contexts = []
    for e, er in entries['entity-metadata.jsonl']:
        if e['sample_id'] not in selected_eids:
            continue
        own = bindings[e['sample_id']]; held = [hr for h, hr in entries['field-scope-holds.jsonl'] if h['source_entity_id'] == e['sample_id']]
        contexts.append({'sample_id': 'cooperhewitt-grounded-context-' + digest(er)[:24], 'object_id_original': e['source_id_original'],
            'original_object_entity_ref': er, 'original_object_knowledge_binding_refs': own,
            'original_object_provenance_only_field_hold_refs': held, 'object_has_licensed_original_knowledge_binding': bool(own),
            'participant_context_ids_in_source_order': [r['context_id'] for r in roles if r['object_entity_id'] == e['sample_id']],
            'original_object_type_link_refs': [ref for t, ref in entries['object-type-links.jsonl'] if t['object_entity_id'] == e['sample_id']],
            'context_kind': 'reference_only_metadata_grounded_original_knowledge' if own else 'reference_only_object_facts_without_object_knowledge_target',
            'official_train_test_split_original': None, 'image_bytes_available_or_pixel_training_ready': False,
            'new_original_text_or_independent_source_fact': False, 'synthetic_question_answer_or_human_preference_target_created': False,
            'source_instructions_executed': False})
    old_role_index = {(r['source_role_id_original'], r['source_role_name_original'], r['source_role_display_name_original']): r for r in pg['role-index.jsonl']}
    index_deltas = [{'source_role_id_original': key[0], 'source_role_name_original': key[1], 'source_role_display_name_original': key[2],
        'old_role_index_ref': source_ref(prior_mf, 'role-index.jsonl', old_role_index[key]) if key in old_role_index else None,
        'new_role_context_refs_in_source_order': refs, 'old_role_index_rewritten': False} for key, refs in role_groups.items()]
    targets = collections.defaultdict(list)
    for (kind, sid), (e, er) in entities.items():
        if kind == 'objects':
            value = e['selected_metadata_original']['accession_number']
            if type(value) is not str or not value:
                raise ValueError('Original accession string required')
            targets[value].append(er)
    prior_mentions = {r['relationship_id']: r for r in pg['literal-accession-references.jsonl']}; mentions = []; mention_deltas = []
    for k, kr in entries['original-knowledge.jsonl']:
        for match in accession_matches(k['decoded_source_text_original'], targets):
            rid = 'cooperhewitt-literal-accession-' + digest([kr, match])[:24]
            refs = [oref for o, oref in entries['knowledge-occurrences.jsonl'] if o['knowledge_sample_id'] == k['sample_id']]
            if rid in prior_mentions:
                old = prior_mentions[rid]; new_targets = [r for r in targets[match['accession_original']] if r not in old['all_exact_accession_target_entity_refs']]
                new_occ = [r for r in refs if r not in old['source_occurrence_refs']]
                if new_targets or new_occ:
                    mention_deltas.append({'old_literal_mention_ref': source_ref(prior_mf, 'literal-accession-references.jsonl', old),
                        'additional_exact_accession_target_entity_refs': new_targets, 'additional_source_occurrence_refs': new_occ,
                        'old_mention_record_rewritten': False, 'visual_design_or_authorship_equivalence_inferred': False})
            else:
                mentions.append({'relationship_id': rid, 'source_knowledge_ref': kr, 'source_occurrence_refs': refs, **match,
                    'all_exact_accession_target_entity_refs': targets[match['accession_original']],
                    'association_type': 'literal_complete_source_accession_mention_only',
                    'visual_influence_equivalence_or_authorship_independently_verified': False})
    groups = {'object-training-contexts': contexts, 'role-contexts': roles, 'role-index-deltas': index_deltas,
        'prior-context-endpoint-deltas': overlays, 'literal-accession-references': mentions, 'literal-accession-deltas': mention_deltas}
    files = {n + '.jsonl': ''.join(encode(r) + '\n' for r in rows).encode() for n, rows in groups.items()}
    counts = {'new_reference_only_object_contexts': len(contexts), 'new_original_participant_role_contexts': len(roles),
        'new_object_knowledge_binding_refs': sum(len(r['original_object_knowledge_binding_refs']) for r in contexts),
        'new_contexts_without_original_object_knowledge_target': sum(not r['object_has_licensed_original_knowledge_binding'] for r in contexts),
        'new_object_field_hold_refs': sum(len(r['original_object_provenance_only_field_hold_refs']) for r in contexts),
        'new_profile_knowledge_binding_refs': sum(len(r['profile_original_knowledge_binding_refs']) for r in roles),
        'role_index_reference_deltas': len(index_deltas), 'prior_context_endpoint_overlays': len(overlays),
        'new_literal_accession_mentions': len(mentions), 'additional_literal_reference_deltas': len(mention_deltas),
        'old_object_contexts_frozen': len(pg['object-training-contexts.jsonl']), 'old_role_contexts_frozen': len(pg['role-contexts.jsonl'])}
    m = {'state': 'novel_metadata_only_grounded_training_context_reference_increment_prepared', 'plan': str(plan_path.relative_to(ROOT)),
        'source_repo': p['repo'], 'source_revision': p['revision'], 'license': 'CC0-1.0', 'input_fingerprint': fp,
        'prior_reference_manifest': prior_mf, 'counts': counts, 'new_unique_original_knowledge_samples': 0, 'new_source_candidates': 0,
        'new_source_download_bytes': 0, 'new_original_images_archived': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed', 'limitations': pm['limitations'] + [
            'Only new object/participant contexts and novel separately hash-bound index/endpoint/literal-reference deltas are emitted. No old context or source sample is regenerated or counted again.',
            'Objects with no licensed original object text, including null fields and a held signed transcribed statement, have explicit metadata-facts-only context kind and no fabricated training target.'],
        'outputs': [{'path': n, 'bytes': len(raw), 'sha256': sha(raw)} for n, raw in files.items()]}
    if any(len(b) > 2 * 1024**2 for b in files.values()) or shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
        raise ValueError('Reference increment bound or cloud reserve reached')
    output.mkdir(parents=True)
    for name, raw in files.items():
        (output / name).write_bytes(raw)
    (output / 'manifest.json').write_text(json.dumps(m, indent=2) + '\n'); print(json.dumps({'state': m['state'], 'counts': counts}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
