#!/usr/bin/env python3
"""Materialize only absent licensed cached contexts and append task-reference deltas."""
import argparse
import collections
import csv
import fcntl
import io
import json
import shutil
from pathlib import Path

import link_uicrit_existing_contexts as prior
from collect_rico_train_metadata import checked
from distill_rico_annotation_metadata import digest, encode, rico_key, sha
from uicrit_cached_context_rows import project_row

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-uicrit-cached-context-gap-plan.json'
SCRIPTS = ['materialize_uicrit_cached_contexts.py', 'uicrit_cached_context_rows.py',
           'link_uicrit_existing_contexts.py', 'uicrit_context_refs.py', 'collect_rico_train_metadata.py',
           'distill_rico_train_context.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']
KEYS = ['screen-annotation-train', 'rico-semantics-train', 'rico-grouping-val', 'rico-grouping-test', 'rico-iconnet-val', 'rico-iconnet-test']


def inputs():
    p = json.loads(PLAN.read_text())
    if p['maximum_new_download_bytes'] != 0 or [s['key'] for s in p['sources']] != KEYS:
        raise ValueError('Unreviewed offline source slice')
    old_plan, manifests, data, hashes = prior.inputs()
    backfill = ROOT / p['backfill_manifest']
    if sha(backfill.read_bytes()) != p['backfill_manifest_sha256']:
        raise ValueError('Frozen backfill differs')
    bm, bg = prior.frozen(backfill)
    expected = {'plan_sha256': sha(prior.PLAN.read_bytes()), 'source_and_task_manifest_sha256': hashes,
                'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in prior.SCRIPTS}}
    if bm['input_fingerprint'] != expected:
        raise ValueError('Backfill source/task/script fingerprint changed')
    for path, h in p['parent_manifest_sha256'].items():
        if hashes[path] != h:
            raise ValueError('Frozen original context parent differs')
    caches = {}; cache_hashes = {}
    for s in p['sources']:
        key = s['key']; cache = ROOT / s['cache']; pm = manifests[s['parent_manifest']]
        if s['repo'] not in ('google-research-datasets/screen_annotation', 'google-research-datasets/rico_semantics'):
            raise ValueError('Unreviewed original source identity')
        expected_receipts = pm['source_files'][key] if key.endswith('-train') else pm['sources']
        receipts = json.loads((cache / 'sources.json').read_text())
        if receipts != s['source_file_receipts'] or receipts != expected_receipts:
            raise ValueError('Original cached-source receipts differ')
        if s['cache'] not in caches:
            files = {}
            for e in receipts:
                raw = (cache / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
                if sha(raw) != e['sha256'] or (e['repo'], e['revision']) != (s['repo'], s['revision']):
                    raise ValueError('Cached original source identity/SHA differs')
                files[e['path']] = raw
                cache_hashes[str((cache / e['git_blob_sha']).relative_to(ROOT))] = sha(raw)
            caches[s['cache']] = files
        files = caches[s['cache']]; notice = ' '.join(files['README.md'].decode().split())
        if s['data_license'] == 'CC-BY-4.0':
            if 'The dataset is licensed under' not in notice or 'CC BY 4.0' not in notice:
                raise ValueError('Original annotation data grant differs')
        elif s['data_license'] == 'CC-BY-SA-4.0':
            if 'RICO Semantics dataset is released under' not in notice or 'CC BY-SA 4.0' not in notice or b'Attribution-ShareAlike 4.0' not in files['LICENSE']:
                raise ValueError('Original share-alike annotation data grant differs')
        else:
            raise ValueError('Unreviewed annotation data licence')
    return p, old_plan, manifests, data, hashes, bm, bg, caches, cache_hashes


def build(output):
    output = output.resolve()
    p, old_plan, manifests, data, hashes, bm, bg, caches, cache_hashes = inputs()
    fp = {'plan_sha256': sha(PLAN.read_bytes()), 'backfill_manifest_sha256': p['backfill_manifest_sha256'],
          'source_and_task_manifest_sha256': hashes, 'cached_source_file_sha256': cache_hashes,
          'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old, _ = prior.frozen(output / 'manifest.json', set())
        if old['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Changed cached context inputs need a new output version')
        print(json.dumps({'state': 'unchanged_after_cached_source_parent_script_and_output_sha_verification', 'counts': old['counts']}))
        return
    tasks_by_rico = collections.defaultdict(list); task_refs = {}; task_manifests = {}
    for path in old_plan['task_manifests']:
        for file, t in data[path]['tasks']:
            tasks_by_rico[t['rico_id']].append(t['sample_id']); task_refs[t['sample_id']] = prior.record_ref(file, t); task_manifests[t['sample_id']] = path
    old_index = {r['source_task_ref']['sample_id']: (file, r) for file, r in bg['task-context-index']}
    old_context_ids = {r['sample_id'] for path in p['parent_manifest_sha256'] for name, rows in data[path].items()
                       if name.endswith('contexts') for _, r in rows}
    association_map = collections.defaultdict(list)
    for file, r in data['catalog/distilled/rico-iconnet/context-001/manifest.json']['coordinate-associations']:
        a = r['source_iconnet_annotation_ref']; association_map[(a['path'], a['source_row'], a['source_element_index'])].append((file, r))
    semantic_elements = {r['sample_id']: r for name in ('rico-semantics-val', 'rico-semantics-test')
        for _, r in data['catalog/distilled/rico-annotation-context/' + ('validation-002/' if name.endswith('-val') else 'test-001/') + name + '/manifest.json']['elements']}
    source_contexts = {}; source_coverage = {}; existing_association_refs = 0
    for spec in p['sources']:
        key = spec['key']; parent_groups = data[spec['parent_manifest']]
        prefix = 'screen-contexts' if key == 'screen-annotation-train' else 'semantic-contexts' if key == 'rico-semantics-train' else key.rsplit('-', 1)[1] + '-contexts'
        old_rows = parent_groups[prefix]; old_rico_ids = {r['rico_id'] for _, r in old_rows}
        raw = caches[spec['cache']][spec['annotation_path']]
        if key == 'screen-annotation-train':
            reader = csv.DictReader(io.StringIO(raw.decode(), newline=''))
            if reader.fieldnames != ['screen_id', 'screen_annotation']:
                raise ValueError('Original cached CSV fields differ')
            rows = list(reader)
        else:
            rows = json.loads(raw)
            if type(rows) is not list:
                raise ValueError('Original cached JSON screen-list schema differs')
        seen = set(); selected = []
        for i, original in enumerate(rows):
            rid = rico_key(original['screen_id'])
            if rid in seen:
                raise ValueError('Duplicate exact source row ID')
            seen.add(rid)
            if rid not in tasks_by_rico or rid in old_rico_ids:
                continue
            context = project_row(spec, i, original, tasks_by_rico[rid])
            if context['sample_id'] in old_context_ids:
                raise ValueError('An old context would be regenerated')
            if key.startswith('rico-iconnet-'):
                for j, e in enumerate(context['source_element_index']):
                    refs = []
                    for file, a in association_map.get((spec['annotation_path'], i, j), []):
                        original_element = original['screen_elements'][j]; ar = a['source_iconnet_annotation_ref']
                        se = semantic_elements[a['prior_semantic_annotation_sample_id']]
                        if ar['rico_id'] != rid or ar['source_element_sha256'] != digest(original_element) or a['prior_semantic_element_sha256'] != se['source_element_sha256']:
                            raise ValueError('Existing exact-coordinate source reference differs')
                        if a['exact_canonical_bbox_sha256'] != digest([original_element[k] for k in ('xmin', 'ymin', 'xmax', 'ymax')]) or a['source_annotation_identity_or_pixels_verified']:
                            raise ValueError('Existing coordinate scope differs')
                        refs.append({'path': file, 'association_id': a['association_id'], 'record_sha256': digest(a)})
                    e['existing_exact_bbox_association_refs'] = refs; existing_association_refs += len(refs)
            context.update({'source_key': key, 'source_annotation_path': spec['annotation_path'],
                            'selected_for_later_disjoint_uicrit_task_sets': True, 'old_context_record_replaced': False})
            selected.append(context)
        expected_scope = p['source_coverage'][key]
        if (len(rows), len(old_rico_ids), len(selected)) != (expected_scope['cached_source_rows_checked'],
                expected_scope['existing_context_rows_frozen'], expected_scope['genuinely_missing_selected_context_rows']):
            raise ValueError('Qualified cached context selection coverage differs')
        source_contexts[key] = selected
        source_coverage[key] = {'cached_source_rows_verified': len(rows), 'old_context_rows_frozen': len(old_rico_ids),
            'new_selected_context_rows': len(selected), 'new_task_context_relationships': sum(len(r['existing_uicrit_source_task_ids']) for r in selected)}
    files = {}; context_refs = {}; context_by_id = {}
    for key, rows in source_contexts.items():
        name = key + '-contexts-000.jsonl'; files[name] = ''.join(encode(r) + '\n' for r in rows).encode()
        for r in rows:
            if r['sample_id'] in context_by_id:
                raise ValueError('Duplicate new context identity')
            context_by_id[r['sample_id']] = r; context_refs[r['sample_id']] = prior.record_ref(str((output / name).relative_to(ROOT)), r)
    links = []; additions = collections.defaultdict(list)
    for key, rows in source_contexts.items():
        for context in rows:
            cid = context['sample_id']
            for sid in context['existing_uicrit_source_task_ids']:
                lid = 'uicrit-cached-context-link-' + digest([sid, context_refs[cid]])[:24]
                links.append({'relationship_id': lid, 'source_task_ref': task_refs[sid], 'source_task_manifest': task_manifests[sid],
                    'new_context_record_ref': context_refs[cid], 'source_key': key, 'rico_id': context['rico_id'],
                    'association_type': 'exact_external_rico_screen_id_only', 'official_context_source_split': context['official_source_split'],
                    'source_data_licenses': {'task': 'CC-BY-4.0', 'annotation_context': context['annotation_data_license']},
                    'uicrit_official_split': None, 'uicrit_suggested_split': None, 'source_split_reassigned': False,
                    'screenshot_bytes_or_pixels_matched': False, 'bbox_or_element_pairing_inferred': False,
                    'image_conditioned_training_ready': False, 'authorship_independently_verified': False, 'new_human_preference_vote': False})
                additions[sid].append((cid, lid))
    delta = []; newly_covered = 0; train_eval_delta = 0; val_test_delta = 0
    for sid, additions_for_task in additions.items():
        file, old = old_index[sid]; combined = dict(old['official_context_split_by_reference'])
        for cid, _ in additions_for_task:
            combined[cid] = context_by_id[cid]['official_source_split']
        splits = set(combined.values()); train_eval = 'train' in splits and bool(splits & {'valid', 'val', 'test'})
        val_test = 'test' in splits and bool(splits & {'valid', 'val'}); was_unlinked = not old['context_reference_ids']
        newly_covered += was_unlinked; train_eval_delta += train_eval - old['cross_source_train_evaluation_contexts']
        val_test_delta += val_test - old['cross_source_validation_test_contexts']
        delta.append({'source_task_ref': task_refs[sid], 'rico_id': old['rico_id'],
            'prior_task_context_index_ref': {'path': file, 'source_task_sample_id': sid, 'record_sha256': digest(old)},
            'added_context_record_refs': [context_refs[cid] for cid, _ in additions_for_task],
            'added_relationship_ids': [lid for _, lid in additions_for_task], 'was_previously_without_materialized_context': was_unlinked,
            'combined_official_context_split_by_reference': combined, 'cross_source_train_evaluation_contexts': train_eval,
            'cross_source_validation_test_contexts': val_test, 'uicrit_split_reassigned': False,
            'visual_context_available': False, 'image_conditioned_training_ready': False})
    counts = {'new_selected_original_context_rows': len(context_refs), 'new_exact_id_task_context_relationships': len(links),
        'additional_task_index_delta_rows': len(delta), 'previously_unlinked_tasks_newly_contextualized': newly_covered,
        'cumulative_later_tasks_with_materialized_context': bm['counts']['additional_tasks_with_any_existing_context'] + newly_covered,
        'remaining_later_tasks_without_materialized_context': len(old_index) - bm['counts']['additional_tasks_with_any_existing_context'] - newly_covered,
        'cumulative_later_task_context_relationships': bm['counts']['new_exact_id_task_context_relationships'] + len(links),
        'existing_coordinate_association_reference_occurrences': existing_association_refs, 'new_coordinate_associations': 0,
        'cumulative_tasks_with_cross_source_train_evaluation_contexts': bm['counts']['tasks_with_cross_source_train_evaluation_contexts'] + train_eval_delta,
        'cumulative_tasks_with_cross_source_validation_test_contexts': bm['counts']['tasks_with_cross_source_validation_test_contexts'] + val_test_delta}
    if (len(context_refs), len(links), newly_covered, counts['remaining_later_tasks_without_materialized_context']) != (127, 581, 297, 499):
        raise ValueError('Qualified cached context increment differs')
    for name, rows in [('task-context-links', links), ('task-context-index-delta', delta)]:
        files[name + '-000.jsonl'] = ''.join(encode(r) + '\n' for r in rows).encode()
    if any(len(b) > 2 * 1024**2 for b in files.values()):
        raise ValueError('Selected cached context metadata needs bounded partitions')
    m = {'state': 'genuinely_missing_cached_original_contexts_and_reference_delta_prepared_offline',
        'plan': str(PLAN.relative_to(ROOT)), 'input_fingerprint': fp, 'sources': p['sources'], 'source_coverage': source_coverage,
        'backfill_manifest': p['backfill_manifest'], 'counts': counts, 'license': 'CC-BY-SA-4.0',
        'license_url': 'https://creativecommons.org/licenses/by-sa/4.0/', 'attribution': bm['attribution'],
        'license_scope': 'Cross-source context/reference derivative; selected source rows retain explicit CC BY or CC BY-SA annotation licences, with UICrit task/source attribution kept separate.',
        'mandatory_uicrit_attribution_overlay': p['mandatory_attribution_overlay'], 'new_source_download_bytes': 0,
        'new_source_candidates': 0, 'new_source_comments': 0, 'new_training_candidates': 0,
        'old_context_rows_regenerated': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': ['Only 127 exact-ID rows absent from each frozen source/task/split context set are materialized from already hash-verified caches. Complete raw CSV/JSON files stay ignored and are not downloaded again.',
            'Original serialized strings, empty/list values, row/element order, duplicate elements, unusual geometry and separate source splits/licences are retained. No group membership or semantic function is inferred from labels.',
            'Existing global coordinate associations are referenced by record SHA; none are regenerated. Their exact-coordinate documentary scope does not prove cross-file pair IDs or pixels.',
            'The 581 new relationships and 397 task-index deltas preserve earlier graph records, null UICrit splits, uncertain authorship and unavailable visual training context. Remaining unmatched tasks do not establish source absence.',
            'No images, deferred grouping/iconnet train files, raw archive queue promotion, preference votes or model weights.']}
    m['outputs'] = [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
        raise RuntimeError('Cloud disk reserve reached')
    output.mkdir(parents=True)
    for name, raw in files.items():
        (output / name).write_bytes(raw)
    print(json.dumps({'state': m['state'], 'counts': counts, 'source_coverage': source_coverage}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.output)
