#!/usr/bin/env python3
"""Independently compare selected contexts and every train/split locator to sources."""
import argparse
import collections
import csv
import io
import json
import math
from pathlib import Path

from validate_rico_test_annotations import canonical, records, sha, sources

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-rico-train-metadata-plan.json'


def validate(output):
    manifest, out = records(output, True)
    assert sha(PLAN.read_bytes()) == manifest['reviewed_plan_sha256']
    plan = json.loads(PLAN.read_text())
    original, locator, receipt_map = {}, {}, {}
    for spec in plan['sources']:
        key = spec['key']
        receipts, raw_files = sources(ROOT / spec['cache'])
        assert set(raw_files) == set(spec['files']) and receipts == manifest['source_files'][key]
        for receipt in receipts:
            assert (receipt['repo'], receipt['revision']) == (spec['repo'], spec['revision'])
            assert [receipt['git_blob_sha'], receipt['bytes']] == spec['files'][receipt['path']]
        receipt_map[key] = receipts
        if key == 'screen-annotation-train':
            reader = csv.DictReader(io.StringIO(raw_files['train.csv'].decode(), newline=''))
            assert reader.fieldnames == ['screen_id', 'screen_annotation']
            raw_rows = list(reader)
        else:
            raw_rows = json.loads(raw_files['data/semantics/train.json'])
        assert len({str(r['screen_id']) for r in raw_rows}) == len(raw_rows)
        original[key] = raw_rows
        locator[key] = {str(r['screen_id']): (i, r) for i, r in enumerate(raw_rows)}
        coverage = manifest['source_coverage'][key]
        assert coverage['source_screen_rows'] == coverage['unique_exact_rico_ids'] == len(raw_rows)
        for raw in raw_rows:
            assert type(raw['screen_id']) in (int, str) and str(raw['screen_id']).isascii() and str(raw['screen_id']).isdigit()
            if key == 'screen-annotation-train':
                assert set(raw) == {'screen_id', 'screen_annotation'} and isinstance(raw['screen_annotation'], str)
            else:
                assert set(raw) == {'screen_id', 'screen_elements'} and isinstance(raw['screen_elements'], list)
                for e in raw['screen_elements']:
                    assert set(e) == {'xmin', 'ymin', 'xmax', 'ymax', 'label'} and isinstance(e['label'], str)
        if key == 'rico-semantics-train':
            assert coverage['source_element_occurrences'] == sum(len(r['screen_elements']) for r in raw_rows)
            assert coverage['empty_semantic_screens'] == sum(not r['screen_elements'] for r in raw_rows)
            assert coverage['source_label_counts'] == dict(collections.Counter(e['label'] for r in raw_rows for e in r['screen_elements']))
    prior = {}
    for path, expected in manifest['prior_manifest_sha256'].items():
        assert sha((ROOT / path).read_bytes()) == expected
        _, prior[path.removesuffix('/manifest.json')] = records(ROOT / path.removesuffix('/manifest.json'))
    def old(relative):
        return prior[relative]
    task_records = old('catalog/distilled/uicrit/source-training-candidates-001')['tasks']
    task_ids = collections.defaultdict(list)
    for task in task_records:
        assert task['official_split'] is None and not task['authorship_independently_verified']
        assert not task['image_conditioned_training_ready']
        task_ids[task['rico_id']].append(task['sample_id'])
    assert len({r['sample_id'] for r in task_records}) == len(task_records)
    context_by_key, all_context_ids, linked_tasks = {}, set(), set()
    geometry_totals = collections.Counter()
    for key, group in [('screen-annotation-train', 'screen-contexts'), ('rico-semantics-train', 'semantic-contexts')]:
        expected_ids = set(task_ids) & set(locator[key])
        actual = out[group]
        assert len(actual) == len(expected_ids) == manifest['source_coverage'][key]['materialized_uicrit_related_contexts']
        assert {r['rico_id'] for r in actual} == expected_ids
        context_by_key[key] = {}
        spec = next(s for s in plan['sources'] if s['key'] == key)
        for row in actual:
            i, raw = locator[key][row['rico_id']]
            assert row['source_row'] == i and row['source_original'] == raw
            content = sha(canonical(raw))
            assert row['source_row_sha256'] == content
            sid = 'rico-train-context-' + sha(canonical([spec['repo'], spec['revision'], spec['annotation_path'], i, row['rico_id'], content]))[:24]
            assert row['sample_id'] == sid and sid not in all_context_ids
            all_context_ids.add(sid)
            context_by_key[key][row['rico_id']] = sid
            assert row['official_source_split'] == 'train' and row['annotation_data_license'] == spec['data_license']
            assert row['existing_uicrit_source_task_ids'] == task_ids[row['rico_id']]
            linked_tasks.update(row['existing_uicrit_source_task_ids'])
            assert not any(row[name] for name in ['serialized_screen_annotation_grammar_or_units_inferred', 'source_list_position_is_visual_order', 'uicrit_split_reassigned_from_context', 'visual_context_available', 'image_conditioned_training_ready', 'independent_authorship_verification', 'new_human_preference_vote'])
            if key == 'screen-annotation-train':
                assert row['semantic_element_index'] is None and row['empty_semantic_screen_retained'] is None
            else:
                first = {}
                assert len(row['semantic_element_index']) == len(raw['screen_elements'])
                assert row['empty_semantic_screen_retained'] == (not raw['screen_elements'])
                for j, (e, index) in enumerate(zip(raw['screen_elements'], row['semantic_element_index'])):
                    h = sha(canonical(e))
                    assert index['source_list_index'] == j and index['source_element_sha256'] == h
                    assert index['duplicate_of_first_source_index'] == first.get(h)
                    first.setdefault(h, j)
                    box = [e[k] for k in ['xmin', 'ymin', 'xmax', 'ymax']]
                    if any(type(v) not in (int, float) or not math.isfinite(v) for v in box):
                        flags = ['bbox_not_finite_numeric']
                    else:
                        flags = []
                        if min(box) < 0 or max(box) > 1: flags.append('bbox_outside_normalized_canvas')
                        if box[2] < box[0] or box[3] < box[1]: flags.append('bbox_inverted')
                        if box[2] == box[0] or box[3] == box[1]: flags.append('bbox_zero_area')
                    assert index['geometry_flags'] == flags
    # Check full-source geometry coverage independently, including unselected rows.
    for raw in original['rico-semantics-train']:
        for e in raw['screen_elements']:
            box = [e[k] for k in ['xmin', 'ymin', 'xmax', 'ymax']]
            if any(type(v) not in (int, float) or not math.isfinite(v) for v in box): geometry_totals['bbox_not_finite_numeric'] += 1
            else:
                if min(box) < 0 or max(box) > 1: geometry_totals['bbox_outside_normalized_canvas'] += 1
                if box[2] < box[0] or box[3] < box[1]: geometry_totals['bbox_inverted'] += 1
                if box[2] == box[0] or box[3] == box[1]: geometry_totals['bbox_zero_area'] += 1
    assert manifest['source_coverage']['rico-semantics-train']['geometry_flag_counts'] == dict(geometry_totals)
    source_rows = {
        'screen_annotation_valid': old('catalog/distilled/rico-annotation-context/validation-002/screen-annotation-valid')['annotations'],
        'rico_semantics_val': old('catalog/distilled/rico-annotation-context/validation-002/rico-semantics-val')['screens'],
        'screen_annotation_test': old('catalog/distilled/rico-annotation-context/test-001/screen-annotation-test')['annotations'],
        'rico_semantics_test': old('catalog/distilled/rico-annotation-context/test-001/rico-semantics-test')['screens'],
        'uicrit_ratings': old('catalog/distilled/uicrit/annotations-001')['ratings']}
    splits = {'screen_annotation_valid': 'valid', 'rico_semantics_val': 'val', 'screen_annotation_test': 'test', 'rico_semantics_test': 'test', 'uicrit_ratings': None}
    previous = collections.defaultdict(lambda: collections.defaultdict(list))
    prior_sample_ids = set()
    for name, rows in source_rows.items():
        for r in rows:
            previous[r['rico_id']][name].append(r['sample_id'])
            prior_sample_ids.add(r['sample_id'])
    assert not prior_sample_ids & all_context_ids
    old_ids = {r['rico_id'] for path in ['catalog/distilled/rico-annotation-context/validation-002/shared-id-index', 'catalog/distilled/rico-annotation-context/test-001/shared-id-delta'] for r in old(path)['links']}
    train_names = {'screen_annotation_train': 'screen-annotation-train', 'rico_semantics_train': 'rico-semantics-train'}
    train_ids = set(locator['screen-annotation-train']) | set(locator['rico-semantics-train'])
    expected = {rid for rid in train_ids if len(previous.get(rid, {})) + sum(rid in locator[key] for key in train_names.values()) > 1}
    links = out['shared-id-delta']
    assert len(links) == len(expected) and {r['rico_id'] for r in links} == expected
    for row in links:
        rid = row['rico_id']
        current = {}
        for name, key in train_names.items():
            if rid in locator[key]:
                i, raw = locator[key][rid]
                current[name] = {'source_row': i, 'source_screen_id_original': raw['screen_id'], 'source_row_sha256': sha(canonical(raw)), 'materialized_context_sample_id': context_by_key[key].get(rid)}
        assert row['source_train_annotation_refs'] == current
        assert row['prior_annotation_sample_ids'] == dict(previous.get(rid, {}))
        roles = {name: splits[name] for name in previous.get(rid, {})} | {name: 'train' for name in current}
        assert row['official_split_by_source'] == roles and row['uicrit_source_task_sample_ids'] == task_ids.get(rid, [])
        assert row['cross_source_train_evaluation_overlap'] == any(v in ('valid', 'val', 'test') for v in roles.values())
        conflict = ('screen_annotation_train' in current and bool({'screen_annotation_valid', 'screen_annotation_test'} & roles.keys())) or ('rico_semantics_train' in current and bool({'rico_semantics_val', 'rico_semantics_test'} & roles.keys()))
        assert row['same_source_train_evaluation_conflict'] == conflict
        assert row['prior_shared_id_record_updated'] == (rid in old_ids)
        assert row['association_type'] == 'exact_external_rico_screen_id'
        assert not any(row[k] for k in ['source_split_reassigned', 'screenshot_bytes_or_pixels_matched', 'new_independent_design', 'new_human_preference_vote'])
    counts = manifest['relationship_counts']
    assert counts == {'train_touched_shared_id_records': len(links), 'new_shared_ids': len(expected - old_ids), 'prior_shared_ids_updated': len(expected & old_ids),
                      'train_evaluation_overlap_ids': sum(r['cross_source_train_evaluation_overlap'] for r in links), 'same_source_train_evaluation_conflict_ids': sum(r['same_source_train_evaluation_conflict'] for r in links),
                      'existing_uicrit_tasks_with_any_selected_train_context': len(linked_tasks)}
    assert manifest['source_annotation_licenses'] == {'screen-annotation-train': 'CC-BY-4.0', 'rico-semantics-train': 'CC-BY-SA-4.0', 'shared-id-delta': 'CC-BY-SA-4.0'}
    return {'all_source_text_files_and_fixed_git_blobs_sha256_verified': True,
            'full_source_screen_annotation_rows_checked': len(original['screen-annotation-train']),
            'full_source_semantic_screens_checked': len(original['rico-semantics-train']),
            'selected_original_contexts_fully_reconstructed': len(all_context_ids),
            'selected_semantic_elements_checked': sum(len(r['source_original']['screen_elements']) for r in out['semantic-contexts']),
            'selected_empty_semantic_screens_retained': sum(r['empty_semantic_screen_retained'] for r in out['semantic-contexts']),
            'relationship_counts_checked': counts, 'all_source_locators_prior_refs_and_per_source_splits_verified': True,
            'all_output_prior_and_script_fingerprints_verified': True, 'new_critique_tasks_or_votes': 0,
            'visual_training_readiness_promoted': False, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    a = p.parse_args()
    result = validate(a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
