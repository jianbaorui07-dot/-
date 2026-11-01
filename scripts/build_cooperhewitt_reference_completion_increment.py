#!/usr/bin/env python3
"""Bounded novel-object or endpoint-only reference completion; all accepted rows and helpers stay frozen."""
import argparse
import collections
import fcntl
import json
import shutil
import tempfile
from pathlib import Path

from collect_rico_train_metadata import checked
from cooperhewitt_context_increment import endpoint_overlay, reviewed_new_ids, role_context
from cooperhewitt_reference_rules import accession_matches, role_key, source_ref
from cooperhewitt_reference_people_endpoint_union import reference_union, pending_endpoint_resolutions, endpoint_state_sha256, require_original_null_profile
from distill_cooperhewitt_increment import ancestry
from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ['build_cooperhewitt_reference_completion_increment.py', 'cooperhewitt_reference_people_endpoint_union.py', 'cooperhewitt_context_increment.py',
    'cooperhewitt_reference_rules.py', 'distill_cooperhewitt_increment.py', 'distill_rico_annotation_metadata.py',
    'distill_uswds_font_metadata.py', 'collect_rico_train_metadata.py']


def inputs(plan_path):
    p = json.loads(plan_path.read_text()); parents = p['metadata_parent_manifests']; paths = list(parents)
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (
            'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0', 0):
        raise ValueError('Unreviewed fixed museum metadata-only scope')
    if not 9 <= len(paths) <= 32 or len(p['reference_parent_manifests']) != len(paths) - 3 or p['new_metadata_manifest'] != paths[-1]:
        raise ValueError('Require a bounded complete metadata prefix and every earlier disjoint reference view')
    if paths != [f'catalog/distilled/cooperhewitt/poster-metadata-{i:03d}/manifest.json' for i in range(1, len(paths) + 1)]:
        raise ValueError('Do not skip or reorder metadata ancestors')
    if list(p['reference_parent_manifests']) != [f'catalog/distilled/cooperhewitt/reference-contexts-{i:03d}/manifest.json' for i in range(1, len(paths) - 2)]:
        raise ValueError('Do not skip or reorder reference views')
    if p.get('context_increment_mode') not in ('novel_objects', 'endpoint_only_original_null_profiles'):
        raise ValueError('Require an explicitly qualified novel-object or endpoint-only mode')
    maximum = p.get('maximum_new_endpoint_overlays')
    if type(maximum) is not int or not 0 <= maximum <= 256:
        raise ValueError('Endpoint completion must keep its reviewed finite overlay bound')
    chain = ancestry(ROOT / paths[-1], parents[paths[-1]])
    if [path for path, _, _ in chain] != paths:
        raise ValueError('Frozen metadata ancestor scope differs')
    entries = collections.defaultdict(list); views = []
    for mf, m, g in chain:
        if sha((ROOT / mf).read_bytes()) != parents[mf]:
            raise ValueError('Frozen metadata manifest SHA differs')
        pp = json.loads((ROOT / m['plan']).read_text())
        for path, e in m['sources'].items():
            raw = (ROOT / pp['cache'] / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
            if sha(raw) != e['sha256'] or sha(raw) != m['input_fingerprint']['source_file_sha256'][path]:
                raise ValueError('Fixed metadata source/cache fingerprint differs')
        for file, rows in g.items():
            entries[file].extend((row, source_ref(mf, file, row)) for row in rows)
    for i, (mf, h) in enumerate(p['reference_parent_manifests'].items()):
        path = ROOT / mf
        if sha(path.read_bytes()) != h:
            raise ValueError('Frozen reference parent differs')
        pm, pg = frozen(path); fp = pm['input_fingerprint']
        if (pm['source_repo'], pm['source_revision'], pm['license']) != (p['repo'], p['revision'], p['data_license']):
            raise ValueError('Frozen reference source/license differs')
        if {x.name for x in path.parent.iterdir()} != {'manifest.json'} | {e['path'] for e in pm['outputs']}:
            raise ValueError('Unexpected earlier reference-view file set')
        if sha((ROOT / pm['plan']).read_bytes()) != fp['plan_sha256']:
            raise ValueError('Frozen reference selection plan differs')
        scope = fp.get('parent_manifests', fp.get('metadata_parent_manifests'))
        if scope != {key: parents[key] for key in paths[:3 + i]}:
            raise ValueError('Each frozen reference scope must match its original metadata ancestry')
        if i == 1:
            prior = next(iter(p['reference_parent_manifests']))
            if pm['prior_reference_manifest'] != prior or fp['prior_reference_manifest_sha256'] != p['reference_parent_manifests'][prior]:
                raise ValueError('Earlier increment must preserve the accepted first reference view')
        if i >= 2 and fp['reference_parent_manifests'] != dict(list(p['reference_parent_manifests'].items())[:i]):
            raise ValueError('Every earlier cumulative view retains the full ordered prior-view prefix')
        for name, value in fp['scripts'].items():
            if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != value:
                raise ValueError('Frozen prior view producer/helper differs')
        views.append((mf, pg))
    return p, entries, views


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p, entries, views = inputs(plan_path)
    expected_output = ROOT / f"catalog/distilled/cooperhewitt/reference-contexts-{len(views) + 1:03d}"
    if output != expected_output:
        raise ValueError('Keep each reviewed view increment in its exact next version path')
    registry = {}
    def register(mf, groups):
        for file, rows in groups.items():
            for row in rows:
                rr = source_ref(mf, file, row); key = (rr['path'], rr['record_id'], rr['record_sha256'])
                if key in registry and registry[key] != (row, rr): raise ValueError('Ambiguous original reference')
                registry[key] = row, rr
    for file, members in entries.items():
        for row, rr in members:
            registry[(rr['path'], rr['record_id'], rr['record_sha256'])] = row, rr
    for mf, groups in views: register(mf, groups)
    def resolve(rr):
        row, expected = registry[(rr['path'], rr['record_id'], rr['record_sha256'])]
        if rr != expected or digest(row) != rr['record_sha256']: raise ValueError('Reference SHA differs')
        return row
    old_objects, old_roles, old_indexes, old_mentions, effective = reference_union(views, resolve)
    if endpoint_state_sha256(effective) != p['prior_effective_endpoint_state_sha256']:
        raise ValueError('Qualified effective prior state differs')
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'metadata_parent_manifests': p['metadata_parent_manifests'],
        'reference_parent_manifests': p['reference_parent_manifests'], 'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    fp['effective_prior_endpoint_state_sha256'] = endpoint_state_sha256(effective)
    if output.exists():
        m, _ = frozen(output / 'manifest.json')
        if m['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
            raise ValueError('Changed reference inputs require a new output version')
        print(json.dumps({'state': 'unchanged_after_source_all_parent_views_scripts_and_output_sha_verification', 'counts': m['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT)); entities = {}; knowledge = {}; bindings = collections.defaultdict(list); deltas = {}
    for row, rr in entries['entity-metadata.jsonl']:
        key = (row['source_entity_kind'], row['source_id_original'])
        if key in entities:
            raise ValueError('Repeated original metadata identity')
        entities[key] = (row, rr)
    all_objects = {sid for kind, sid in entities if kind == 'objects'}
    endpoint_only = p['context_increment_mode'] == 'endpoint_only_original_null_profiles'
    new_profiles = set()
    if endpoint_only:
        if (p['selected_new_object_ids'] != [] or type(p['maximum_new_object_contexts']) is not int
                or p['maximum_new_object_contexts'] != 0 or type(p['maximum_new_role_contexts']) is not int
                or p['maximum_new_role_contexts'] != 0 or all_objects != set(old_objects)):
            raise ValueError('Endpoint-only completion cannot fabricate or skip an object or role context')
        for row, rr in entries['entity-metadata.jsonl']:
            if rr['source_manifest'] == p['new_metadata_manifest']:
                require_original_null_profile(row)
                new_profiles.add(row['sample_id'])
        if not 1 <= len(new_profiles) <= 64:
            raise ValueError('Endpoint-only completion requires bounded novel original-null profiles')
        selected = set()
    else:
        selected = reviewed_new_ids(all_objects, old_objects, p['selected_new_object_ids'], p['maximum_new_object_contexts'])
    selected_eids = {entities[('objects', sid)][0]['sample_id'] for sid in selected}
    for row, rr in entries['original-knowledge.jsonl']:
        if row['sample_id'] in knowledge:
            raise ValueError('Repeated original knowledge identity')
        knowledge[row['sample_id']] = (row, rr)
    for row, rr in entries['knowledge-occurrences.jsonl']:
        bindings[row['source_entity_id']].append({'original_occurrence_ref': rr, 'knowledge_sample_ref': knowledge[row['knowledge_sample_id']][1],
            'source_field_original': row['source_field_original'], 'source_provenance': row['source_provenance']})
    for row, rr in entries['participant-endpoint-deltas.jsonl']:
        key = (row['old_relationship_id'], row['endpoint_field'])
        if key in deltas:
            raise ValueError('Repeated original endpoint delta')
        deltas[key] = (row, rr)
    roles = []; role_groups = collections.defaultdict(list); overlays = []
    participant_index = {row['relationship_id']: (row, rr) for row, rr in entries['participant-links.jsonl']}
    if len(participant_index) != len(entries['participant-links.jsonl']):
        raise ValueError('Repeated original participant identity')
    for row, rr in entries['participant-links.jsonl']:
        if row['object_entity_id'] in selected_eids:
            role = role_context(row, rr, entities, bindings, entries['field-scope-holds.jsonl'], deltas)
            if role['context_id'] in old_roles:
                raise ValueError('Do not regenerate an accepted role context')
            roles.append(role); role_groups[role_key(row['source_participant_original'])].append(source_ref(mf, 'role-contexts.jsonl', role))
    if len(roles) > p['maximum_new_role_contexts']:
        raise ValueError('Role-context metadata bound reached')
    for old, old_ref, kind, target_ref, delta_ref, name_agrees in pending_endpoint_resolutions(old_roles, effective, entities, participant_index, deltas):
        overlays.append(endpoint_overlay(old, old_ref, kind, target_ref, delta_ref, name_agrees, [], []))
    if len(overlays) > p['maximum_new_endpoint_overlays']:
        raise ValueError('Novel source-backed endpoint overlay bound reached')
    if endpoint_only and (not overlays or any(r['endpoint_kind'] != 'people' for r in overlays)
            or {resolve(r['new_effective_entity_ref'])['sample_id'] for r in overlays} != new_profiles):
        raise ValueError('Endpoint-only completion must resolve real old nulls using every new null profile')
    candidates = [{'old_role_context_ref': row['old_role_context_ref'], 'endpoint_kind': row['endpoint_kind'],
        'old_effective_entity_ref_original': None, 'source_metadata_endpoint_delta_ref': row['separate_source_endpoint_delta_ref'],
        'new_exact_entity_ref': row['new_effective_entity_ref'], 'old_original_record_or_null_rewritten': False} for row in overlays]
    if candidates != p['exact_original_endpoint_overlay_candidate_evidence_not_materialized']:
        raise ValueError('Only the exact source-qualified old-null endpoint candidates may be emitted')
    contexts = []
    for row, rr in entries['entity-metadata.jsonl']:
        if row['sample_id'] not in selected_eids:
            continue
        own = bindings[row['sample_id']]; holds = [hr for h, hr in entries['field-scope-holds.jsonl'] if h['source_entity_id'] == row['sample_id']]
        contexts.append({'sample_id': 'cooperhewitt-grounded-context-' + digest(rr)[:24], 'object_id_original': row['source_id_original'],
            'original_object_entity_ref': rr, 'original_object_knowledge_binding_refs': own, 'original_object_provenance_only_field_hold_refs': holds,
            'object_has_licensed_original_knowledge_binding': bool(own),
            'participant_context_ids_in_source_order': [role['context_id'] for role in roles if role['object_entity_id'] == row['sample_id']],
            'original_object_type_link_refs': [tr for t, tr in entries['object-type-links.jsonl'] if t['object_entity_id'] == row['sample_id']],
            'context_kind': 'reference_only_metadata_grounded_original_knowledge' if own else 'reference_only_object_facts_without_object_knowledge_target',
            'official_train_test_split_original': None, 'image_bytes_available_or_pixel_training_ready': False,
            'new_original_text_or_independent_source_fact': False, 'synthetic_question_answer_or_human_preference_target_created': False,
            'source_instructions_executed': False})
    index_deltas = [{'source_role_id_original': key[0], 'source_role_name_original': key[1], 'source_role_display_name_original': key[2],
        'all_prior_role_index_record_refs': old_indexes.get(key, []), 'new_role_context_refs_in_source_order': refs,
        'all_prior_role_index_records_rewritten': False} for key, refs in role_groups.items()]
    targets = collections.defaultdict(list)
    for (kind, sid), (row, rr) in entities.items():
        if kind == 'objects':
            value = row['selected_metadata_original']['accession_number']
            if type(value) is not str or not value:
                raise ValueError('Original accession strings required')
            targets[value].append(rr)
    mentions = []; mention_deltas = []
    for row, rr in entries['original-knowledge.jsonl']:
        for match in accession_matches(row['decoded_source_text_original'], targets):
            rid = 'cooperhewitt-literal-accession-' + digest([rr, match])[:24]
            refs = [oref for occurrence, oref in entries['knowledge-occurrences.jsonl'] if occurrence['knowledge_sample_id'] == row['sample_id']]
            if rid in old_mentions:
                old, old_ref = old_mentions[rid]
                new_targets = [x for x in targets[match['accession_original']] if x not in old['all_exact_accession_target_entity_refs']]
                new_occurrences = [x for x in refs if x not in old['source_occurrence_refs']]
                if new_targets or new_occurrences:
                    mention_deltas.append({'old_literal_mention_ref': old_ref, 'additional_exact_accession_target_entity_refs': new_targets,
                        'additional_source_occurrence_refs': new_occurrences, 'old_mention_record_rewritten': False,
                        'visual_design_or_authorship_equivalence_inferred': False})
            else:
                mentions.append({'relationship_id': rid, 'source_knowledge_ref': rr, 'source_occurrence_refs': refs, **match,
                    'all_exact_accession_target_entity_refs': targets[match['accession_original']], 'association_type': 'literal_complete_source_accession_mention_only',
                    'visual_influence_equivalence_or_authorship_independently_verified': False})
    groups = {'object-training-contexts': contexts, 'role-contexts': roles, 'role-index-deltas': index_deltas,
        'prior-context-endpoint-deltas': overlays, 'literal-accession-references': mentions, 'literal-accession-deltas': mention_deltas}
    if mention_deltas: raise ValueError('A nonempty literal accession overlay requires separate qualification')
    register(mf, {name + '.jsonl': rows for name, rows in groups.items()})
    _, all_roles, _, _, resulting_state = reference_union([*views, (mf, {name + '.jsonl': rows for name, rows in groups.items()})], resolve)
    if pending_endpoint_resolutions(all_roles, resulting_state, entities, participant_index, deltas):
        raise ValueError('The resulting effective view must not lose or re-emit a resolved source endpoint')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items()}
    counts = {'new_reference_only_object_contexts': len(contexts), 'new_original_participant_role_contexts': len(roles),
        'new_object_knowledge_binding_refs': sum(len(row['original_object_knowledge_binding_refs']) for row in contexts),
        'new_contexts_without_original_object_knowledge_target': sum(not row['object_has_licensed_original_knowledge_binding'] for row in contexts),
        'new_object_field_hold_refs': sum(len(row['original_object_provenance_only_field_hold_refs']) for row in contexts),
        'new_profile_knowledge_binding_refs': sum(len(row['profile_original_knowledge_binding_refs']) for row in roles),
        'new_profile_field_hold_refs': sum(len(row['profile_provenance_only_field_hold_refs']) for row in roles),
        'role_index_reference_deltas': len(index_deltas), 'prior_context_endpoint_overlays': len(overlays),
        'prior_people_endpoint_overlays': sum(r['endpoint_kind'] == 'people' for r in overlays),
        'prior_role_endpoint_overlays': sum(r['endpoint_kind'] == 'roles' for r in overlays),
        'people_overlay_original_null_profile_bindings_preserved': sum(r['endpoint_kind'] == 'people' for r in overlays),
        'new_literal_accession_mentions': len(mentions), 'additional_literal_reference_deltas': len(mention_deltas),
        'old_object_contexts_frozen': len(old_objects), 'old_role_contexts_frozen': len(old_roles)}
    m = {'state': 'bounded_reference_completion_with_exact_null_profile_endpoints_prepared', 'context_increment_mode': p['context_increment_mode'], 'source_repo': p['repo'], 'source_revision': p['revision'],
        'license': p['data_license'], 'plan': str(plan_path.relative_to(ROOT)), 'input_fingerprint': fp, 'counts': counts,
        'effective_endpoint_view_sha256': endpoint_state_sha256(resulting_state),
        'cumulative_view_counts': {'object_contexts': len(old_objects) + len(contexts), 'role_contexts': len(all_roles),
            'accepted_context_endpoint_overlays_consumed': sum(len(value['applied_context_overlay_refs_in_order']) for value in resulting_state.values()),
            'newly_emitted_context_endpoint_overlays': len(overlays), 'old_original_context_rows_rewritten': 0},
        'new_unique_original_knowledge_samples': 0, 'new_source_candidates': 0, 'new_source_download_bytes': 0, 'new_original_images_archived': 0,
        'new_independent_designs': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': ['An explicit mode adds either the complete selected novel object/participant contexts or only genuinely pending exact-ID original-null-profile endpoint overlays. Endpoint-only mode cannot add placeholder objects, role contexts, unused profiles or empty progress. No original text, source fact or raw image is copied or counted again.',
            'All old accepted view increments and all metadata ancestors remain immutable. Role-index deltas point to every matching older index and index-delta record rather than pretending an increment is the entire collection.',
            'All source-level whole-field passage/biography holds remain intact and separately referenced. Original museum descriptions, labels, short credits and eligible biographies retain their separate source categories and are not independently measured design truth or actual preference votes.',
            'Literal complete accession mentions use exact source spans/all targets. Names, titles and image URI variants never prove independent authorship, designs, pixel equivalence or image-license/training readiness.',
            'Original context rows and historical nulls stay unchanged. Exact source-backed people and role endpoint overlays accumulate in separate effective state and are consumed once. People overlays are qualified only for the observed original null biography profile scope; missing, empty, nonempty or held biographies need a separately qualified extension. Replacement, duplicate overlay or nonempty literal-accession-overlay grammars fail closed. The effective view is verified again without re-emitting existing endpoint state.',
            'No raw queue cursor, archive counts, Release upload, font/image download, source instructions or model-weight training is advanced.'],
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode(); size = sum(map(len, files.values()))
    if size > p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free < p['minimum_free_bytes'] + size:
        raise ValueError('Reference-only increment payload or cloud reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.' + output.name + '-', dir=output.parent) as folder:
        temp = Path(folder) / 'verified'; temp.mkdir()
        for name, raw in files.items():
            (temp / name).write_bytes(raw)
        temp.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', required=True, type=Path); parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
