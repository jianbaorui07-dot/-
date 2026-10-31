#!/usr/bin/env python3
"""Backfill new exact-ID task references to frozen annotation records, without copying sources."""
import argparse
import collections
import contextlib
import fcntl
import io
import json
import re
import shutil
from pathlib import Path

from materialize_uicrit_reviewed_headers import build as verify_task_hashes
from audit_uicrit_attribution import review
from distill_rico_annotation_metadata import digest, encode, sha
from uicrit_context_refs import check_candidate, exact_pairs, exact_rico_id

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-uicrit-additional-existing-context-plan.json'
SCRIPTS = ['link_uicrit_existing_contexts.py', 'uicrit_context_refs.py', 'materialize_uicrit_reviewed_headers.py',
           'materialize_uicrit_marker_variants.py', 'materialize_uicrit_source_tasks.py',
           'audit_uicrit_attribution.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']
BUILDERS = {'catalog/distilled/uicrit/annotations-001/manifest.json': 'distill_uicrit.py',
            'catalog/distilled/uicrit/attribution-review-001/manifest.json': 'audit_uicrit_attribution.py'}
for source, script in [('validation-002', 'distill_rico_annotation_metadata.py'), ('test-001', 'distill_rico_test_annotations.py')]:
    for name in (('screen-annotation-valid', 'rico-semantics-val') if source == 'validation-002' else ('screen-annotation-test', 'rico-semantics-test')):
        BUILDERS[f'catalog/distilled/rico-annotation-context/{source}/{name}/manifest.json'] = script


def frozen(path, prefixes=None):
    path = path.resolve()
    m = json.loads(path.read_text()); records = collections.defaultdict(list)
    for entry in m['outputs']:
        name = entry['path']
        if Path(name).name != name:
            raise ValueError('Frozen output leaves its source artifact')
        raw = (path.parent / name).read_bytes()
        if len(raw) != entry['bytes'] or sha(raw) != entry['sha256']:
            raise ValueError('Frozen source output differs')
        prefix = re.sub(r'-[0-9]+\.jsonl$', '', name).removesuffix('.jsonl')
        if name.endswith('.jsonl') and (prefixes is None or prefix in prefixes):
            records[prefix].extend((str((path.parent / name).relative_to(ROOT)), json.loads(line)) for line in raw.splitlines())
    maps = [m.get('script_sha256', {}), m.get('input_fingerprint', {}).get('scripts', {})]
    for scripts in maps:
        for name, expected in scripts.items():
            if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != expected:
                raise ValueError('Frozen source script fingerprint differs')
    relative = str(path.relative_to(ROOT))
    if relative in BUILDERS and sha((ROOT / 'scripts' / BUILDERS[relative]).read_bytes()) != m['builder_sha256']:
        raise ValueError('Original builder fingerprint differs')
    for relative, expected in m.get('prior_manifest_sha256', {}).items():
        if sha((ROOT / relative).read_bytes()) != expected:
            raise ValueError('Frozen source parent manifest differs')
    return m, records


def record_ref(path, row):
    return {'path': path, 'sample_id': row['sample_id'], 'record_sha256': digest(row)}


def inputs():
    p = json.loads(PLAN.read_text())
    if p['maximum_new_download_bytes'] != 0 or p['task_manifests'] != [
            'catalog/distilled/uicrit/marker-variants-001/manifest.json',
            'catalog/distilled/uicrit/marker-variants-002/manifest.json']:
        raise ValueError('Unreviewed offline source-task scope')
    if p['mandatory_attribution_overlay'] != 'catalog/distilled/uicrit/attribution-review-001/manifest.json':
        raise ValueError('Mandatory source-attribution overlay differs')
    with contextlib.redirect_stdout(io.StringIO()):
        verify_task_hashes((ROOT / p['task_manifests'][-1]).parent)
    manifests = {}; data = {}; hashes = {}
    for path, expected in p['checked_input_manifest_sha256'].items():
        source = ROOT / path
        if sha(source.read_bytes()) != expected:
            raise ValueError('Qualified source or task manifest changed')
        prefixes = {'tasks'} if path in p['task_manifests'] or path == p['frozen_original_task_manifest'] else None
        manifests[path], data[path] = frozen(source, prefixes)
        hashes[path] = expected
    annotations_path = 'catalog/distilled/uicrit/annotations-001/manifest.json'
    for path, prefixes in [(annotations_path, {'critiques'}), (p['mandatory_attribution_overlay'], {'attribution-review'})]:
        source = ROOT / path; manifests[path], data[path] = frozen(source, prefixes); hashes[path] = sha(source.read_bytes())
    overlay = manifests[p['mandatory_attribution_overlay']]
    if overlay['source_annotation_manifest_sha256'] != hashes[annotations_path]:
        raise ValueError('Attribution overlay belongs to another original annotation set')
    return p, manifests, data, hashes


def build(output):
    p, manifests, data, hashes = inputs()
    fp = {'plan_sha256': sha(PLAN.read_bytes()), 'source_and_task_manifest_sha256': hashes,
          'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json', set())
        if old['input_fingerprint'] != fp:
            raise ValueError('Changed source references require a new output version')
        if {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Frozen reference output file set differs')
        print(json.dumps({'state': 'unchanged_after_source_parent_script_and_output_sha_verification', 'counts': old['counts']}))
        return
    old_tasks = {r['sample_id'] for _, r in data[p['frozen_original_task_manifest']]['tasks']}
    comments = {r['sample_id']: r for _, r in data['catalog/distilled/uicrit/annotations-001/manifest.json']['critiques']}
    audits = {r['comment_sample_id']: r for _, r in data[p['mandatory_attribution_overlay']]['attribution-review']}
    tasks = []; task_refs = {}; task_manifests = {}; tasks_by_rico = collections.defaultdict(list)
    for path in p['task_manifests']:
        m = manifests[path]
        if (m['source_repo'], m['source_revision'], m['license']) != (
                'google-research-datasets/uicrit', 'adc92136cdaecf6a5c8bb85af08594dd9271eb00', 'CC-BY-4.0'):
            raise ValueError('Source task data identity or grant differs')
        for file, task in data[path]['tasks']:
            check_candidate(task); sid = task['sample_id']; comment = comments[task['parent_comment_sample_id']]; audit = audits[comment['sample_id']]
            if sid in old_tasks or sid in task_refs or review(comment) != audit or not audit['human_only_candidate_after_conflict_filter']:
                raise ValueError('Prior/duplicate/excluded source task cannot enter the backfill')
            if task['parent_comment_sha256'] != comment['comment_sha256'] or task['rico_id'] != comment['rico_id'] or task['attribution_overlay_state'] != audit['attribution_review_state']:
                raise ValueError('Original task attribution or identity differs')
            tasks.append(task); task_refs[sid] = record_ref(file, task); task_manifests[sid] = path; tasks_by_rico[task['rico_id']].append(sid)
    registry = []; source_counts = {}; element_resolved = 0
    for spec in p['sources']:
        path = spec['manifest']; m = manifests[path]; groups = data[path]; records_seen = set(); selected_count = 0
        elements = {r['sample_id']: (file, r) for file, r in groups.get('elements', [])}
        if len(elements) != len(groups.get('elements', [])):
            raise ValueError('Duplicate existing semantic-element identity')
        for prefix in spec['record_file_prefixes']:
            expected_license = spec['source_annotation_license_by_prefix'][prefix]
            for file, row in groups[prefix]:
                rid = exact_rico_id(row['rico_id']); key = (file, row['sample_id'])
                if key in records_seen:
                    raise ValueError('Duplicate existing context record')
                records_seen.add(key)
                if rid not in tasks_by_rico:
                    continue
                if row.get('annotation_data_license', m.get('license')) != expected_license:
                    raise ValueError('Original annotation data licence differs')
                if any(row.get(k, False) for k in ('media_available', 'visual_context_available', 'image_conditioned_training_ready',
                        'image_text_training_ready', 'human_preference_vote', 'new_human_preference_vote', 'independent_authorship_verification')):
                    raise ValueError('Old context boundaries changed')
                resolved = []
                for eid in row.get('source_element_sample_ids', []):
                    ef, element = elements[eid]
                    if element['rico_id'] != rid or element['official_source_split'] != row['official_source_split']:
                        raise ValueError('Broken existing semantic element reference')
                    resolved.append(record_ref(ef, element))
                if 'source_element_count' in row and len(resolved) != row['source_element_count']:
                    raise ValueError('Existing element-reference count differs')
                element_resolved += len(resolved)
                ref = record_ref(file, row); refid = 'uicrit-existing-context-ref-' + digest([path, hashes[path], ref])[:24]
                embedded = row.get('source_original', {}).get('screen_elements')
                registry.append({'context_reference_id': refid, 'source_key': spec['source_key'],
                    'source_annotation_family': spec['source_key'] + '/' + prefix, 'source_manifest': path,
                    'context_record_ref': ref, 'rico_id': rid, 'official_source_split': row['official_source_split'],
                    'annotation_data_license': expected_license, 'source_attribution_manifest': path,
                    'referenced_existing_semantic_element_records': len(resolved),
                    'existing_element_reference_list_sha256': digest(resolved),
                    'embedded_original_element_count': len(embedded) if embedded is not None else None,
                    'source_record_copied_or_regenerated': False, 'screenshot_bytes_or_pixels_matched': False,
                    'visual_context_available': False, 'new_independent_design': False, 'new_human_preference_vote': False})
                selected_count += 1
        source_counts[spec['source_key']] = {'existing_context_records_checked': len(records_seen), 'existing_context_records_referenced': selected_count}
    pairs = exact_pairs(tasks, registry); links = []; reverse = collections.defaultdict(list)
    for task, context in pairs:
        sid = task['sample_id']; cid = context['context_reference_id']
        link = {'relationship_id': 'uicrit-existing-context-link-' + digest([sid, cid])[:24],
            'source_task_ref': task_refs[sid], 'source_task_manifest': task_manifests[sid],
            'context_reference_id': cid, 'rico_id': task['rico_id'], 'association_type': 'exact_external_rico_screen_id_only',
            'official_context_source_split': context['official_source_split'], 'uicrit_official_split': None, 'uicrit_suggested_split': None,
            'source_data_licenses': {'task': 'CC-BY-4.0', 'annotation_context': context['annotation_data_license']},
            'source_split_reassigned': False, 'screenshot_bytes_or_pixels_matched': False, 'bbox_or_element_pairing_inferred': False,
            'authorship_independently_verified': False, 'visual_context_available': False,
            'image_conditioned_training_ready': False, 'new_human_preference_vote': False}
        links.append(link); reverse[sid].append((context, link['relationship_id']))
        source_counts[context['source_key']].setdefault('new_task_context_reference_pairs', 0)
        source_counts[context['source_key']]['new_task_context_reference_pairs'] += 1
    index = []
    for task in tasks:
        sid = task['sample_id']; rr = reverse[sid]; splits = [c['official_source_split'] for c, _ in rr]
        index.append({'source_task_ref': task_refs[sid], 'rico_id': task['rico_id'],
            'context_reference_ids': [c['context_reference_id'] for c, _ in rr], 'relationship_ids': [lid for _, lid in rr],
            'official_context_split_by_reference': {c['context_reference_id']: c['official_source_split'] for c, _ in rr},
            'state': 'existing_materialized_context_references_available' if rr else 'no_existing_materialized_context_reference',
            'cross_source_train_evaluation_contexts': 'train' in splits and any(s in ('valid', 'val', 'test') for s in splits),
            'cross_source_validation_test_contexts': 'test' in splits and any(s in ('valid', 'val') for s in splits),
            'uicrit_split_reassigned': False, 'visual_context_available': False, 'image_conditioned_training_ready': False})
    covered = sum(bool(r['context_reference_ids']) for r in index)
    counts = {'additional_source_tasks_checked': len(tasks), 'frozen_original_tasks_unchanged': len(old_tasks),
        'additional_exact_rico_ids': len(tasks_by_rico), 'new_exact_id_task_context_relationships': len(links),
        'existing_context_records_referenced': len(registry), 'existing_semantic_element_references_resolved': element_resolved,
        'additional_tasks_with_any_existing_context': covered, 'additional_tasks_without_existing_materialized_context': len(tasks) - covered,
        'tasks_with_cross_source_train_evaluation_contexts': sum(r['cross_source_train_evaluation_contexts'] for r in index),
        'tasks_with_cross_source_validation_test_contexts': sum(r['cross_source_validation_test_contexts'] for r in index)}
    if (len(tasks), len(old_tasks), len(links), len(registry), covered) != (2937, 3054, 3504, 1085, 2141):
        raise ValueError('Qualified additional-task/context coverage differs')
    m = {'state': 'additional_uicrit_exact_id_references_to_frozen_existing_contexts_prepared',
        'plan': str(PLAN.relative_to(ROOT)), 'input_fingerprint': fp, 'counts': counts, 'source_context_coverage': source_counts,
        'license': 'CC-BY-SA-4.0', 'license_url': 'https://creativecommons.org/licenses/by-sa/4.0/',
        'license_scope': 'Cross-source reference derivative including CC BY-SA annotation references; each unchanged task/context record keeps its explicitly recorded original data licence.',
        'attribution': {'uicrit': manifests[p['task_manifests'][0]]['attribution'],
            'screen_annotation': 'Baechler et al., ScreenAI, 2024, arXiv:2402.04615',
            'rico_semantics': 'Sunkara et al., Towards Better Semantic Understanding of Mobile Interfaces, 2022, arXiv:2210.02663'},
        'mandatory_uicrit_attribution_overlay': p['mandatory_attribution_overlay'], 'new_source_download_bytes': 0,
        'new_source_candidates': 0, 'new_source_comments': 0, 'new_training_candidates': 0,
        'new_independent_designs': 0, 'new_human_preference_votes': 0, 'old_source_rows_copied_or_regenerated': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': ['Only the two later disjoint task sets receive new references. All earlier tasks, annotation/context records, source labels and source geometry remain frozen.',
            'Exact external RICO IDs are documentary source associations; screenshot bytes/pixels, visual readiness, authorship, bbox or element pairings are not established.',
            'Every original source split/licence is retained separately; cross-source train/evaluation contexts do not assign any split to UICrit.',
            'Unmatched tasks mean no already materialized context was referenced, not absence of original annotations. Inspect existing verified raw metadata caches next without redownloading old files.']}
    groups = {'context-reference-registry': registry, 'task-context-links': links, 'task-context-index': index}
    files = {}
    for name, rows in groups.items():
        buffer = bytearray(); part = 0
        for row in rows:
            line = (encode(row) + '\n').encode()
            if len(line) > 2 * 1024**2:
                raise ValueError('Reference record exceeds the metadata bound')
            if len(buffer) + len(line) > 2 * 1024**2:
                files[f'{name}-{part:03d}.jsonl'] = bytes(buffer); buffer.clear(); part += 1
            buffer.extend(line)
        if buffer:
            files[f'{name}-{part:03d}.jsonl'] = bytes(buffer)
    m['outputs'] = [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
        raise RuntimeError('Cloud disk reserve reached')
    output.mkdir(parents=True)
    for name, raw in files.items():
        (output / name).write_bytes(raw)
    print(json.dumps({'state': m['state'], 'counts': counts, 'source_context_coverage': source_counts}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.output)
