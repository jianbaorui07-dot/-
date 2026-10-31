#!/usr/bin/env python3
"""Independent full cross-product and forward/reverse reference audit for the context backfill."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return sha(canonical(value).encode())


def artifact(path):
    path = path.resolve()
    m = json.loads(path.read_text()); groups = collections.defaultdict(list)
    for e in m['outputs']:
        assert Path(e['path']).name == e['path']; raw = (path.parent / e['path']).read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256']
        if e['path'].endswith('.jsonl'):
            group = re.sub(r'-[0-9]+\.jsonl$', '', e['path']).removesuffix('.jsonl')
            groups[group].extend((str((path.parent / e['path']).relative_to(ROOT)), json.loads(line)) for line in raw.splitlines())
    for scripts in (m.get('script_sha256', {}), m.get('input_fingerprint', {}).get('scripts', {})):
        for name, h in scripts.items():
            assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    for name, h in m.get('prior_manifest_sha256', {}).items():
        assert sha((ROOT / name).read_bytes()) == h
    return m, groups


def ref(file, row):
    return {'path': file, 'sample_id': row['sample_id'], 'record_sha256': digest(row)}


def validate(output):
    m, groups = artifact(output / 'manifest.json'); fp = m['input_fingerprint']; pp = ROOT / m['plan']
    assert sha(pp.read_bytes()) == fp['plan_sha256']; p = json.loads(pp.read_text()); parents = {}; data = {}
    assert set(p['checked_input_manifest_sha256']) <= set(fp['source_and_task_manifest_sha256'])
    for path, h in fp['source_and_task_manifest_sha256'].items():
        source = ROOT / path; assert sha(source.read_bytes()) == h
        if path in p['checked_input_manifest_sha256']:
            assert p['checked_input_manifest_sha256'][path] == h
        parents[path], data[path] = artifact(source)
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    annotations_path = 'catalog/distilled/uicrit/annotations-001/manifest.json'
    overlay_path = p['mandatory_attribution_overlay']; annotations = parents[annotations_path]; overlay = parents[overlay_path]
    assert annotations['license'] == 'CC-BY-4.0'
    assert annotations['builder_sha256'] == sha((ROOT / 'scripts/distill_uicrit.py').read_bytes())
    assert overlay['builder_sha256'] == sha((ROOT / 'scripts/audit_uicrit_attribution.py').read_bytes())
    assert overlay['source_annotation_manifest_sha256'] == fp['source_and_task_manifest_sha256'][annotations_path]
    comments = {r['sample_id']: r for _, r in data[annotations_path]['critiques']}
    audits = {r['comment_sample_id']: r for _, r in data[overlay_path]['attribution-review']}
    old_tasks = {r['sample_id'] for _, r in data[p['frozen_original_task_manifest']]['tasks']}
    tasks = []; task_refs = {}; task_parents = {}; by_id = collections.defaultdict(list)
    for path in p['task_manifests']:
        tm = parents[path]
        assert (tm['source_repo'], tm['source_revision'], tm['license']) == (
            'google-research-datasets/uicrit', 'adc92136cdaecf6a5c8bb85af08594dd9271eb00', 'CC-BY-4.0')
        for file, task in data[path]['tasks']:
            sid = task['sample_id']; comment = comments[task['parent_comment_sample_id']]; audit = audits[comment['sample_id']]
            assert sid not in task_refs and sid not in old_tasks
            assert type(task['rico_id']) is str and re.fullmatch(r'[0-9]+', task['rico_id'])
            assert task['official_split'] is None and task['suggested_split'] is None
            assert task['original_source_label'] == comment['source_label'] == audit['original_source_label'] == 'human'
            assert not re.match(r'^\s*LLM\s+Comment\b', comment['comment_original'], re.I)
            assert audit['human_only_candidate_after_conflict_filter'] and not audit['resolved_authorship_established']
            assert task['attribution_overlay_state'] == audit['attribution_review_state']
            assert task['parent_comment_sha256'] == comment['comment_sha256'] == audit['comment_sha256'] == sha(comment['comment_original'].encode())
            assert task['rico_id'] == comment['rico_id']
            assert not any(task[k] for k in ('authorship_independently_verified', 'visual_context_available',
                'image_conditioned_training_ready', 'new_human_preference_vote', 'new_comment_created'))
            tasks.append(task); task_refs[sid] = ref(file, task); task_parents[sid] = path; by_id[task['rico_id']].append(task)
    assert len(tasks) == len(task_refs) == 2937 and len(old_tasks) == 3054
    expected_registry = []; resolved_count = 0; coverage = {}
    for spec in p['sources']:
        path = spec['manifest']; source_m = parents[path]; source = data[path]; seen = set(); selected_count = 0
        element_map = {r['sample_id']: (file, r) for file, r in source.get('elements', [])}
        assert len(element_map) == len(source.get('elements', []))
        if '/validation-002/' in path:
            assert source_m['builder_sha256'] == sha((ROOT / 'scripts/distill_rico_annotation_metadata.py').read_bytes())
        elif '/test-001/' in path:
            assert source_m['builder_sha256'] == sha((ROOT / 'scripts/distill_rico_test_annotations.py').read_bytes())
        for prefix in spec['record_file_prefixes']:
            for file, row in source[prefix]:
                key = (file, row['sample_id']); assert key not in seen; seen.add(key)
                rid = row['rico_id']; assert type(rid) is str and re.fullmatch(r'[0-9]+', rid)
                if rid not in by_id:
                    continue
                licence = spec['source_annotation_license_by_prefix'][prefix]
                assert row.get('annotation_data_license', source_m.get('license')) == licence
                expected_split = ('train' if spec['source_key'] == 'train_contexts' else
                    'valid' if spec['source_key'] == 'screen_annotation_valid' else
                    'val' if spec['source_key'] == 'rico_semantics_val' or prefix == 'val-contexts' else 'test')
                assert row['official_source_split'] == expected_split
                for field in ('media_available', 'visual_context_available', 'image_conditioned_training_ready',
                              'image_text_training_ready', 'human_preference_vote', 'new_human_preference_vote', 'independent_authorship_verification'):
                    assert not row.get(field, False)
                elements = []
                for eid in row.get('source_element_sample_ids', []):
                    ef, e = element_map[eid]
                    assert e['rico_id'] == rid and e['official_source_split'] == row['official_source_split']
                    elements.append(ref(ef, e))
                if 'source_element_count' in row:
                    assert row['source_element_count'] == len(elements)
                resolved_count += len(elements); target_ref = ref(file, row)
                embedded = row.get('source_original', {}).get('screen_elements')
                expected_registry.append({'context_reference_id': 'uicrit-existing-context-ref-' + digest([
                    path, fp['source_and_task_manifest_sha256'][path], target_ref])[:24],
                    'source_key': spec['source_key'], 'source_annotation_family': spec['source_key'] + '/' + prefix,
                    'source_manifest': path, 'context_record_ref': target_ref, 'rico_id': rid,
                    'official_source_split': row['official_source_split'], 'annotation_data_license': licence,
                    'source_attribution_manifest': path, 'referenced_existing_semantic_element_records': len(elements),
                    'existing_element_reference_list_sha256': digest(elements),
                    'embedded_original_element_count': len(embedded) if embedded is not None else None,
                    'source_record_copied_or_regenerated': False, 'screenshot_bytes_or_pixels_matched': False,
                    'visual_context_available': False, 'new_independent_design': False, 'new_human_preference_vote': False})
                selected_count += 1
        coverage[spec['source_key']] = {'existing_context_records_checked': len(seen), 'existing_context_records_referenced': selected_count}
    actual_registry = [r for _, r in groups['context-reference-registry']]
    assert actual_registry == expected_registry and len({r['context_reference_id'] for r in actual_registry}) == 1085
    expected_links = []; expected_index = []
    # Reconstruct each task's entire eligible context list independently, including zero-context rows.
    for task in tasks:
        sid = task['sample_id']; contexts = [c for c in expected_registry if c['rico_id'] == task['rico_id']]
        ids = []; split_map = {}; context_ids = []
        for c in contexts:
            cid = c['context_reference_id']; lid = 'uicrit-existing-context-link-' + digest([sid, cid])[:24]
            ids.append(lid); context_ids.append(cid); split_map[cid] = c['official_source_split']
            expected_links.append({'relationship_id': lid, 'source_task_ref': task_refs[sid], 'source_task_manifest': task_parents[sid],
                'context_reference_id': cid, 'rico_id': task['rico_id'], 'association_type': 'exact_external_rico_screen_id_only',
                'official_context_source_split': c['official_source_split'], 'uicrit_official_split': None, 'uicrit_suggested_split': None,
                'source_data_licenses': {'task': 'CC-BY-4.0', 'annotation_context': c['annotation_data_license']},
                'source_split_reassigned': False, 'screenshot_bytes_or_pixels_matched': False, 'bbox_or_element_pairing_inferred': False,
                'authorship_independently_verified': False, 'visual_context_available': False, 'image_conditioned_training_ready': False,
                'new_human_preference_vote': False})
            coverage[c['source_key']].setdefault('new_task_context_reference_pairs', 0)
            coverage[c['source_key']]['new_task_context_reference_pairs'] += 1
        splits = list(split_map.values())
        expected_index.append({'source_task_ref': task_refs[sid], 'rico_id': task['rico_id'], 'context_reference_ids': context_ids,
            'relationship_ids': ids, 'official_context_split_by_reference': split_map,
            'state': 'existing_materialized_context_references_available' if contexts else 'no_existing_materialized_context_reference',
            'cross_source_train_evaluation_contexts': 'train' in splits and bool(set(splits) & {'val', 'valid', 'test'}),
            'cross_source_validation_test_contexts': 'test' in splits and bool(set(splits) & {'val', 'valid'}),
            'uicrit_split_reassigned': False, 'visual_context_available': False, 'image_conditioned_training_ready': False})
    actual_links = [r for _, r in groups['task-context-links']]; actual_index = [r for _, r in groups['task-context-index']]
    assert len(actual_links) == len({r['relationship_id'] for r in actual_links}) == 3504
    assert collections.Counter(map(canonical, actual_links)) == collections.Counter(map(canonical, expected_links))
    assert actual_index == expected_index and len({r['source_task_ref']['sample_id'] for r in actual_index}) == 2937
    assert {lid for r in actual_index for lid in r['relationship_ids']} == {r['relationship_id'] for r in actual_links}
    assert {cid for r in actual_index for cid in r['context_reference_ids']} == {r['context_reference_id'] for r in actual_registry}
    covered = sum(bool(r['context_reference_ids']) for r in actual_index)
    counts = {'additional_source_tasks_checked': len(tasks), 'frozen_original_tasks_unchanged': len(old_tasks),
        'additional_exact_rico_ids': len(by_id), 'new_exact_id_task_context_relationships': len(actual_links),
        'existing_context_records_referenced': len(actual_registry), 'existing_semantic_element_references_resolved': resolved_count,
        'additional_tasks_with_any_existing_context': covered, 'additional_tasks_without_existing_materialized_context': len(tasks) - covered,
        'tasks_with_cross_source_train_evaluation_contexts': sum(r['cross_source_train_evaluation_contexts'] for r in actual_index),
        'tasks_with_cross_source_validation_test_contexts': sum(r['cross_source_validation_test_contexts'] for r in actual_index)}
    assert counts == m['counts'] and m['source_context_coverage'] == coverage
    assert m['license'] == 'CC-BY-SA-4.0' and m['mandatory_uicrit_attribution_overlay'] == overlay_path
    assert all(m[k] == 0 for k in ('new_source_download_bytes', 'new_source_candidates', 'new_source_comments',
        'new_training_candidates', 'new_independent_designs', 'new_human_preference_votes', 'old_source_rows_copied_or_regenerated'))
    assert not m['raw_material_counters_advanced'] and m['model_training'] == 'not_performed'
    assert all(e['bytes'] <= 2 * 1024**2 for e in m['outputs'])
    return {'counts_checked': counts, 'source_context_coverage_checked': coverage,
        'all_forward_and_reverse_references_and_exact_id_cross_product_independently_reconstructed': True,
        'all_existing_semantic_element_reference_hashes_resolved_without_copying': True,
        'source_labels_attribution_filter_official_splits_and_separate_data_licenses_retained': True,
        'no_visual_authorship_split_or_training_readiness_promotion': True,
        'all_source_task_overlay_script_parent_and_output_sha_verified': True,
        'new_source_download_bytes': 0, 'new_comments_or_preference_votes': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); result = validate(args.output)
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
