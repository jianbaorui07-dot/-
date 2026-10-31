#!/usr/bin/env python3
"""Audit literal icon labels, exact-coordinate semantic references and source splits."""
import argparse
import collections
import csv
import io
import json
import math
from pathlib import Path

from validate_rico_test_annotations import canonical, records, sha, sources
from audit_iconnet_coordinate_refs import audit_coordinates

ROOT = Path(__file__).resolve().parents[1]


def flags(e):
    b = [e[k] for k in ['xmin', 'ymin', 'xmax', 'ymax']]
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in b):
        return ['bbox_not_finite_numeric']
    result = []
    if min(b) < 0 or max(b) > 1: result.append('bbox_outside_normalized_canvas')
    if b[2] < b[0] or b[3] < b[1]: result.append('bbox_inverted')
    if b[2] == b[0] or b[3] == b[1]: result.append('bbox_zero_area')
    return result


def validate(output):
    m, out = records(output, True)
    plan_path = ROOT / m['reviewed_plan']
    assert sha(plan_path.read_bytes()) == m['reviewed_plan_sha256']
    plan = json.loads(plan_path.read_text())
    receipt, data = sources(ROOT / plan['cache'])
    assert receipt == m['sources'] and set(data) == set(plan['files'])
    for r in receipt:
        assert (r['repo'], r['revision']) == (plan['repo'], plan['revision'])
        assert [r['git_blob_sha'], r['bytes']] == plan['files'][r['path']]
    assert m['license'] == plan['data_license'] == 'CC-BY-SA-4.0'
    loaded = {}
    for path, expected in m['prior_manifest_sha256'].items():
        assert sha((ROOT / path).read_bytes()) == expected
        _, loaded[path.removesuffix('/manifest.json')] = records(ROOT / path.removesuffix('/manifest.json'))
    def old(path): return loaded[path]
    tasks = collections.defaultdict(list)
    for r in old('catalog/distilled/uicrit/source-training-candidates-001')['tasks']:
        assert r['official_split'] is None and not r['authorship_independently_verified'] and not r['image_conditioned_training_ready']
        tasks[r['rico_id']].append(r['sample_id'])
    current, selected_ids, linked_tasks, all_raw = {}, set(), set(), {}
    for split in ['val', 'test']:
        rows = json.loads(data[f'data/iconnet/{split}.json'])
        all_raw[split] = rows
        assert len({str(r['screen_id']) for r in rows}) == len(rows)
        labels, geometry = collections.Counter(), collections.Counter()
        selected = {r['rico_id']: r for r in out[split + '-contexts']}
        expected = {str(r['screen_id']) for r in rows} & tasks.keys()
        assert set(selected) == expected and len(selected) == len(out[split + '-contexts'])
        current['rico_iconnet_' + split] = {}
        for i, raw in enumerate(rows):
            assert set(raw) == {'screen_id', 'screen_elements'} and isinstance(raw['screen_elements'], list)
            assert type(raw['screen_id']) in (int, str) and str(raw['screen_id']).isascii() and str(raw['screen_id']).isdigit()
            rid, h = str(raw['screen_id']), sha(canonical(raw))
            sid = 'rico-iconnet-context-' + sha(canonical([plan['repo'], plan['revision'], f'data/iconnet/{split}.json', i, rid, h]))[:24]
            current['rico_iconnet_' + split][rid] = {'source_row': i, 'source_screen_id_original': raw['screen_id'], 'source_row_sha256': h, 'materialized_context_sample_id': sid if rid in selected else None}
            indexes, first = [], {}
            for j, e in enumerate(raw['screen_elements']):
                assert set(e) == {'xmin', 'ymin', 'xmax', 'ymax', 'label'} and isinstance(e['label'], str)
                eh, ef = sha(canonical(e)), flags(e)
                indexes.append({'source_list_index': j, 'source_element_sha256': eh, 'geometry_flags': ef, 'duplicate_of_first_source_index': first.get(eh)})
                first.setdefault(eh, j); labels[e['label']] += 1; geometry.update(ef)
            if rid in selected:
                r = selected[rid]
                assert r['sample_id'] == sid and sid not in selected_ids
                selected_ids.add(sid)
                assert r['source_row'] == i and r['source_original'] == raw and r['source_row_sha256'] == h
                assert r['official_source_split'] == split and r['annotation_data_license'] == 'CC-BY-SA-4.0'
                base_indexes = [{k: v for k, v in index.items() if k != 'exact_bbox_semantic_association_ids'} for index in r['source_element_index']]
                assert base_indexes == indexes and r['empty_screen_retained'] == (not raw['screen_elements'])
                assert r['existing_uicrit_source_task_ids'] == tasks[rid]
                linked_tasks.update(tasks[rid])
                assert not any(r[k] for k in ['explicit_source_element_pairing_fields_available', 'semantic_function_inferred_from_icon_label_name', 'source_list_position_is_visual_order', 'uicrit_split_reassigned_from_context', 'visual_context_available', 'image_conditioned_training_ready', 'independent_authorship_verification', 'new_human_preference_vote'])
        assert m['source_coverage'][split] == {'source_screen_rows': len(rows), 'unique_exact_rico_ids': len(rows), 'source_element_occurrences': sum(len(r['screen_elements']) for r in rows), 'empty_source_screens': sum(not r['screen_elements'] for r in rows), 'source_label_counts': dict(labels), 'geometry_flag_counts': dict(geometry), 'materialized_uicrit_related_contexts': len(selected)}
    previous, splits = {}, {}
    for name, path, group, split in [
        ('screen_annotation_valid', 'catalog/distilled/rico-annotation-context/validation-002/screen-annotation-valid', 'annotations', 'valid'),
        ('rico_semantics_val', 'catalog/distilled/rico-annotation-context/validation-002/rico-semantics-val', 'screens', 'val'),
        ('screen_annotation_test', 'catalog/distilled/rico-annotation-context/test-001/screen-annotation-test', 'annotations', 'test'),
        ('rico_semantics_test', 'catalog/distilled/rico-annotation-context/test-001/rico-semantics-test', 'screens', 'test'),
        ('uicrit_ratings', 'catalog/distilled/uicrit/annotations-001', 'ratings', None)]:
        refs = collections.defaultdict(list)
        for r in old(path)[group]: refs[r['rico_id']].append(r['sample_id'])
        previous[name] = {rid: {'sample_ids': ids} for rid, ids in refs.items()}; splits[name] = split
    train_path = 'catalog/distilled/rico-annotation-context/train-001'
    train_manifest = json.loads((ROOT / train_path / 'manifest.json').read_text())
    for name, key, group in [('screen_annotation_train', 'screen-annotation-train', 'screen-contexts'), ('rico_semantics_train', 'rico-semantics-train', 'semantic-contexts')]:
        train_plan = json.loads((ROOT / train_manifest['reviewed_plan']).read_text())
        spec = next(r for r in train_plan['sources'] if r['key'] == key)
        train_receipts, train_data = sources(ROOT / spec['cache'])
        assert train_receipts == train_manifest['source_files'][key]
        raw = train_data[spec['annotation_path']]
        rows = list(csv.DictReader(io.StringIO(raw.decode(), newline=''))) if key == 'screen-annotation-train' else json.loads(raw)
        contexts = {r['rico_id']: r['sample_id'] for r in old(train_path)[group]}
        previous[name] = {str(r['screen_id']): {'source_locator': {'source_row': i, 'source_screen_id_original': r['screen_id'], 'source_row_sha256': sha(canonical(r)), 'materialized_context_sample_id': contexts.get(str(r['screen_id']))}} for i, r in enumerate(rows)}
        splits[name] = 'train'
    grouping_path = 'catalog/distilled/rico-grouping/context-001'
    grouping_m = json.loads((ROOT / grouping_path / 'manifest.json').read_text())
    grouping_plan = json.loads((ROOT / grouping_m['reviewed_plan']).read_text())
    grouping_receipts, grouping_data = sources(ROOT / grouping_plan['cache'])
    assert grouping_receipts == grouping_m['sources']
    for split in ['val', 'test']:
        raw_rows = json.loads(grouping_data[f'data/grouping/{split}.json'])
        contexts = {r['rico_id']: r['sample_id'] for r in old(grouping_path)[split + '-contexts']}
        name = 'rico_grouping_' + split
        previous[name] = {str(r['screen_id']): {'source_locator': {'source_row': i,
            'source_screen_id_original': r['screen_id'], 'source_row_sha256': sha(canonical(r)),
            'materialized_context_sample_id': contexts.get(str(r['screen_id']))}} for i, r in enumerate(raw_rows)}
        splits[name] = split
    old_ids = {r['rico_id'] for path, group in [('catalog/distilled/rico-annotation-context/validation-002/shared-id-index', 'links'), ('catalog/distilled/rico-annotation-context/test-001/shared-id-delta', 'links'), (train_path, 'shared-id-delta'), (grouping_path, 'shared-id-delta')] for r in old(path)[group]}
    touched = set().union(*(set(r) for r in current.values()))
    expected = {rid for rid in touched if sum(rid in r for r in current.values()) + sum(rid in r for r in previous.values()) > 1}
    links = out['shared-id-delta']
    assert len(links) == len(expected) and {r['rico_id'] for r in links} == expected
    for r in links:
        rid = r['rico_id']; a = {name: refs[rid] for name, refs in current.items() if rid in refs}; b = {name: refs[rid] for name, refs in previous.items() if rid in refs}
        roles = {name: name.removeprefix('rico_iconnet_') for name in a} | {name: splits[name] for name in b}
        assert r['source_iconnet_annotation_refs'] == a and r['prior_source_annotation_refs'] == b
        assert r['official_split_by_source'] == roles and r['uicrit_source_task_sample_ids'] == tasks.get(rid, [])
        assert r['cross_source_train_evaluation_overlap'] == ('train' in roles.values())
        assert r['cross_source_validation_test_overlap'] == ('test' in roles.values() and any(v in ('valid', 'val') for v in roles.values()))
        assert r['same_iconnet_val_test_conflict'] == (len(a) == 2) and r['prior_shared_id_record_updated'] == (rid in old_ids)
        assert r['association_type'] == 'exact_external_rico_screen_id'
        assert not any(r[k] for k in ['source_split_reassigned', 'screenshot_bytes_or_pixels_matched', 'new_independent_design', 'new_human_preference_vote'])
    counts = {'iconnet_touched_shared_id_records': len(links), 'new_shared_ids': len(expected - old_ids), 'prior_shared_ids_updated': len(expected & old_ids),
              'train_evaluation_overlap_ids': sum(r['cross_source_train_evaluation_overlap'] for r in links), 'validation_test_overlap_ids': sum(r['cross_source_validation_test_overlap'] for r in links),
              'same_iconnet_val_test_conflicts': sum(r['same_iconnet_val_test_conflict'] for r in links), 'existing_uicrit_tasks_with_selected_iconnet_context': len(linked_tasks)}
    assert counts == m['relationship_counts']
    assert not m['explicit_source_pairing_ids_available'] and not m['semantic_function_inferred_from_icon_name']
    coordinate_audit = audit_coordinates(m, out, all_raw,
        old('catalog/distilled/rico-annotation-context/validation-002/rico-semantics-val')['elements'] +
        old('catalog/distilled/rico-annotation-context/test-001/rico-semantics-test')['elements'])
    return {'all_fixed_source_blobs_sha256_and_schema_verified': True, 'source_screen_rows_checked': sum(r['source_screen_rows'] for r in m['source_coverage'].values()),
            'source_element_occurrences_checked': sum(r['source_element_occurrences'] for r in m['source_coverage'].values()), 'selected_original_contexts_fully_reconstructed': len(selected_ids),
            'selected_original_element_occurrences': sum(len(r['source_original']['screen_elements']) for group in ['val-contexts', 'test-contexts'] for r in out[group]),
            'relationship_counts_checked': counts, 'all_source_locators_previous_materialized_context_refs_and_splits_verified': True,
            'all_output_prior_and_script_fingerprints_verified': True, 'coordinate_association_audit': coordinate_audit,
            'semantic_function_inferred_from_icon_name': False, 'new_critique_tasks_or_votes': 0, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True); p.add_argument('--report', type=Path, required=True)
    a = p.parse_args(); result = validate(a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True); a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
