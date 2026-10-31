#!/usr/bin/env python3
"""Independent source-field, absence, old-association-reference and graph-delta verification."""
import argparse
import collections
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path

from validate_uicrit_existing_contexts import artifact, canonical, digest, ref, sha

ROOT = Path(__file__).resolve().parents[1]


def geometry(element):
    assert set(element) == {'xmin', 'ymin', 'xmax', 'ymax', 'label'} and type(element['label']) is str
    box = [element[k] for k in ('xmin', 'ymin', 'xmax', 'ymax')]
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in box):
        return ['bbox_not_finite_numeric']
    flags = []
    if min(box) < 0 or max(box) > 1:
        flags.append('bbox_outside_normalized_canvas')
    if box[2] < box[0] or box[3] < box[1]:
        flags.append('bbox_inverted')
    if box[2] == box[0] or box[3] == box[1]:
        flags.append('bbox_zero_area')
    return flags


def validate(output):
    output = output.resolve(); m, out = artifact(output / 'manifest.json'); fp = m['input_fingerprint']; pp = ROOT / m['plan']
    assert sha(pp.read_bytes()) == fp['plan_sha256']; p = json.loads(pp.read_text()); parents = {}; data = {}
    for path, h in fp['source_and_task_manifest_sha256'].items():
        source = ROOT / path; assert sha(source.read_bytes()) == h; parents[path], data[path] = artifact(source)
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    bp = ROOT / m['backfill_manifest']; assert sha(bp.read_bytes()) == p['backfill_manifest_sha256'] == fp['backfill_manifest_sha256']
    bm, bg = artifact(bp)
    assert bm['input_fingerprint']['source_and_task_manifest_sha256'] == fp['source_and_task_manifest_sha256']
    assert p['maximum_new_download_bytes'] == 0 and m['sources'] == p['sources']
    tasks = {}; task_refs = {}; task_parents = {}; by_rico = collections.defaultdict(list)
    for path in p['task_manifests']:
        for file, t in data[path]['tasks']:
            assert t['sample_id'] not in tasks and t['official_split'] is None and t['suggested_split'] is None
            assert t['original_source_label'] == 'human'
            assert not any(t[k] for k in ('authorship_independently_verified', 'visual_context_available', 'image_conditioned_training_ready', 'new_human_preference_vote'))
            tasks[t['sample_id']] = t; task_refs[t['sample_id']] = ref(file, t); task_parents[t['sample_id']] = path
            by_rico[t['rico_id']].append(t['sample_id'])
    assert len(tasks) == 2937
    old_index = {r['source_task_ref']['sample_id']: (file, r) for file, r in bg['task-context-index']}
    assert set(old_index) == set(tasks)
    all_old_context_ids = {r['sample_id'] for path in p['parent_manifest_sha256'] for group, rows in data[path].items()
                           if group.endswith('contexts') for _, r in rows}
    coordinate_rows = data['catalog/distilled/rico-iconnet/context-001/manifest.json']['coordinate-associations']
    semantic_rows = {r['sample_id']: r for folder in ('rico-annotation-context/validation-002/rico-semantics-val',
                    'rico-annotation-context/test-001/rico-semantics-test')
                    for _, r in data['catalog/distilled/' + folder + '/manifest.json']['elements']}
    caches = {}; cache_hashes = {}; new_contexts = {}; context_refs = {}; coverage = {}; coordinate_references = 0
    for spec in p['sources']:
        key = spec['key']; cache = ROOT / spec['cache']; source_m = parents[spec['parent_manifest']]
        assert sha((ROOT / spec['parent_manifest']).read_bytes()) == p['parent_manifest_sha256'][spec['parent_manifest']]
        expected_receipts = source_m['source_files'][key] if key.endswith('-train') else source_m['sources']
        receipts = json.loads((cache / 'sources.json').read_text()); assert receipts == expected_receipts == spec['source_file_receipts']
        if spec['cache'] not in caches:
            files = {}
            for r in receipts:
                b = (cache / r['git_blob_sha']).read_bytes()
                assert len(b) == r['bytes'] and sha(b) == r['sha256']
                assert hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest() == r['git_blob_sha']
                assert (r['repo'], r['revision']) == (spec['repo'], spec['revision'])
                files[r['path']] = b; cache_hashes[str((cache / r['git_blob_sha']).relative_to(ROOT))] = sha(b)
            caches[spec['cache']] = files
        source_files = caches[spec['cache']]; notice = ' '.join(source_files['README.md'].decode().split())
        if spec['data_license'] == 'CC-BY-4.0':
            assert 'The dataset is licensed under' in notice and 'CC BY 4.0' in notice
        else:
            assert spec['data_license'] == 'CC-BY-SA-4.0' and 'RICO Semantics dataset is released under' in notice
            assert 'CC BY-SA 4.0' in notice and b'Attribution-ShareAlike 4.0' in source_files['LICENSE']
        source_bytes = source_files[spec['annotation_path']]
        if key == 'screen-annotation-train':
            reader = csv.DictReader(io.StringIO(source_bytes.decode(), newline=''))
            assert reader.fieldnames == ['screen_id', 'screen_annotation']; originals = list(reader)
        else:
            originals = json.loads(source_bytes); assert type(originals) is list
        source_ids = [str(r['screen_id']) for r in originals]
        assert all(type(r['screen_id']) in (int, str) and re.fullmatch(r'[0-9]+', str(r['screen_id'])) for r in originals)
        assert len(set(source_ids)) == len(source_ids)
        prefix = 'screen-contexts' if key == 'screen-annotation-train' else 'semantic-contexts' if key == 'rico-semantics-train' else key.rsplit('-', 1)[1] + '-contexts'
        old_rows = data[spec['parent_manifest']][prefix]; old_ids = {r['rico_id'] for _, r in old_rows}
        expected_rows = [(i, r) for i, r in enumerate(originals) if str(r['screen_id']) in by_rico and str(r['screen_id']) not in old_ids]
        actual_rows = out[key + '-contexts']; assert len(actual_rows) == len(expected_rows)
        split = 'train' if key.endswith('-train') else key.rsplit('-', 1)[1]
        namespace = 'rico-train-context-' if key.endswith('-train') else 'rico-grouping-context-' if key.startswith('rico-grouping-') else 'rico-iconnet-context-'
        for (file, r), (i, original) in zip(actual_rows, expected_rows):
            rid = str(original['screen_id']); h = digest(original); sid = namespace + digest([spec['repo'], spec['revision'], spec['annotation_path'], i, rid, h])[:24]
            assert sid not in all_old_context_ids and sid not in new_contexts
            assert canonical(r['source_original']) == canonical(original) and r['source_row'] == i and r['source_row_sha256'] == h
            assert r['sample_id'] == sid and r['rico_id'] == rid and r['official_source_split'] == split
            assert r['annotation_data_license'] == spec['data_license'] and r['existing_uicrit_source_task_ids'] == by_rico[rid]
            expected = {'sample_id': sid, 'rico_id': rid, 'source_row': i, 'source_row_sha256': h, 'source_original': original,
                'official_source_split': split, 'annotation_data_license': spec['data_license'], 'existing_uicrit_source_task_ids': by_rico[rid],
                'source_list_position_is_visual_order': False, 'uicrit_split_reassigned_from_context': False, 'visual_context_available': False,
                'image_conditioned_training_ready': False, 'independent_authorship_verification': False, 'new_human_preference_vote': False}
            if key == 'screen-annotation-train':
                assert set(original) == {'screen_id', 'screen_annotation'} and type(original['screen_annotation']) is str
                expected.update({'semantic_element_index': None, 'empty_semantic_screen_retained': None,
                                 'serialized_screen_annotation_grammar_or_units_inferred': False})
            else:
                assert set(original) == {'screen_id', 'screen_elements'} and type(original['screen_elements']) is list
                indexes = []; first = {}
                for j, e in enumerate(original['screen_elements']):
                    eh = digest(e); entry = {'source_list_index': j, 'source_element_sha256': eh,
                        'geometry_flags': geometry(e), 'duplicate_of_first_source_index': first.get(eh)}; first.setdefault(eh, j)
                    if key.startswith('rico-iconnet-'):
                        associations = [(af, a) for af, a in coordinate_rows if a['source_iconnet_annotation_ref']['path'] == spec['annotation_path']
                            and a['source_iconnet_annotation_ref']['source_row'] == i and a['source_iconnet_annotation_ref']['source_element_index'] == j]
                        references = []
                        for af, a in associations:
                            ar = a['source_iconnet_annotation_ref']; sem = semantic_rows[a['prior_semantic_annotation_sample_id']]
                            assert ar['rico_id'] == rid and ar['source_element_sha256'] == eh
                            bbox = [e[k] for k in ('xmin', 'ymin', 'xmax', 'ymax')]
                            assert canonical(a['exact_original_bbox_values']) == canonical(bbox) and a['exact_canonical_bbox_sha256'] == digest(bbox)
                            assert a['prior_semantic_element_sha256'] == sem['source_element_sha256']
                            assert a['iconnet_source_label_original'] == e['label'] and a['semantic_source_label_original'] == sem['source_element_original']['label']
                            assert a['official_split_by_source'] == {'iconnet': split, 'semantics': sem['official_source_split']}
                            assert not a['source_annotation_identity_or_pixels_verified'] and a['source_explicit_cross_file_pair_id'] is None
                            references.append({'path': af, 'association_id': a['association_id'], 'record_sha256': digest(a)})
                        entry['existing_exact_bbox_association_refs'] = references; coordinate_references += len(references)
                    indexes.append(entry)
                if key == 'rico-semantics-train':
                    expected.update({'semantic_element_index': indexes, 'empty_semantic_screen_retained': not indexes,
                                     'serialized_screen_annotation_grammar_or_units_inferred': False})
                else:
                    expected.update({'source_element_index': indexes, 'empty_screen_retained': not indexes,
                                     'explicit_source_element_pairing_fields_available': False})
                    expected['group_membership_or_control_label_pairings_inferred' if key.startswith('rico-grouping-') else 'semantic_function_inferred_from_icon_label_name'] = False
            expected.update({'source_key': key, 'source_annotation_path': spec['annotation_path'],
                             'selected_for_later_disjoint_uicrit_task_sets': True, 'old_context_record_replaced': False})
            assert canonical(r) == canonical(expected)
            new_contexts[sid] = r; context_refs[sid] = ref(file, r)
        coverage[key] = {'cached_source_rows_verified': len(originals), 'old_context_rows_frozen': len(old_ids),
            'new_selected_context_rows': len(expected_rows), 'new_task_context_relationships': sum(len(by_rico[str(r['screen_id'])]) for _, r in expected_rows)}
    assert cache_hashes == fp['cached_source_file_sha256'] and coverage == m['source_coverage'] and len(new_contexts) == 127
    links = []; additions = collections.defaultdict(list)
    for cid, context in new_contexts.items():
        for sid in context['existing_uicrit_source_task_ids']:
            lid = 'uicrit-cached-context-link-' + digest([sid, context_refs[cid]])[:24]
            links.append({'relationship_id': lid, 'source_task_ref': task_refs[sid], 'source_task_manifest': task_parents[sid],
                'new_context_record_ref': context_refs[cid], 'source_key': context['source_key'], 'rico_id': context['rico_id'],
                'association_type': 'exact_external_rico_screen_id_only', 'official_context_source_split': context['official_source_split'],
                'source_data_licenses': {'task': 'CC-BY-4.0', 'annotation_context': context['annotation_data_license']},
                'uicrit_official_split': None, 'uicrit_suggested_split': None, 'source_split_reassigned': False,
                'screenshot_bytes_or_pixels_matched': False, 'bbox_or_element_pairing_inferred': False,
                'image_conditioned_training_ready': False, 'authorship_independently_verified': False, 'new_human_preference_vote': False})
            additions[sid].append((cid, lid))
    actual_links = [r for _, r in out['task-context-links']]
    assert actual_links == links and len(links) == len({r['relationship_id'] for r in links}) == 581
    delta = []; newly_covered = 0; train_eval_delta = 0; val_test_delta = 0
    for sid, added in additions.items():
        file, old = old_index[sid]; combined = dict(old['official_context_split_by_reference'])
        for cid, _ in added:
            combined[cid] = new_contexts[cid]['official_source_split']
        splits = set(combined.values()); te = 'train' in splits and bool(splits & {'valid', 'val', 'test'})
        vt = 'test' in splits and bool(splits & {'valid', 'val'}); unlinked = not old['context_reference_ids']
        newly_covered += unlinked; train_eval_delta += int(te) - int(old['cross_source_train_evaluation_contexts'])
        val_test_delta += int(vt) - int(old['cross_source_validation_test_contexts'])
        delta.append({'source_task_ref': task_refs[sid], 'rico_id': old['rico_id'],
            'prior_task_context_index_ref': {'path': file, 'source_task_sample_id': sid, 'record_sha256': digest(old)},
            'added_context_record_refs': [context_refs[cid] for cid, _ in added], 'added_relationship_ids': [lid for _, lid in added],
            'was_previously_without_materialized_context': unlinked, 'combined_official_context_split_by_reference': combined,
            'cross_source_train_evaluation_contexts': te, 'cross_source_validation_test_contexts': vt,
            'uicrit_split_reassigned': False, 'visual_context_available': False, 'image_conditioned_training_ready': False})
    assert delta == [r for _, r in out['task-context-index-delta']] and len(delta) == 397 and newly_covered == 297
    assert {lid for r in delta for lid in r['added_relationship_ids']} == {r['relationship_id'] for r in links}
    assert {r['sample_id'] for d in delta for r in d['added_context_record_refs']} == set(new_contexts)
    counts = {'new_selected_original_context_rows': len(new_contexts), 'new_exact_id_task_context_relationships': len(links),
        'additional_task_index_delta_rows': len(delta), 'previously_unlinked_tasks_newly_contextualized': newly_covered,
        'cumulative_later_tasks_with_materialized_context': bm['counts']['additional_tasks_with_any_existing_context'] + newly_covered,
        'remaining_later_tasks_without_materialized_context': len(old_index) - bm['counts']['additional_tasks_with_any_existing_context'] - newly_covered,
        'cumulative_later_task_context_relationships': bm['counts']['new_exact_id_task_context_relationships'] + len(links),
        'existing_coordinate_association_reference_occurrences': coordinate_references, 'new_coordinate_associations': 0,
        'cumulative_tasks_with_cross_source_train_evaluation_contexts': bm['counts']['tasks_with_cross_source_train_evaluation_contexts'] + train_eval_delta,
        'cumulative_tasks_with_cross_source_validation_test_contexts': bm['counts']['tasks_with_cross_source_validation_test_contexts'] + val_test_delta}
    assert m['counts'] == counts and counts['remaining_later_tasks_without_materialized_context'] == 499
    assert m['license'] == 'CC-BY-SA-4.0' and m['attribution'] == bm['attribution']
    assert m['mandatory_uicrit_attribution_overlay'] == p['mandatory_attribution_overlay']
    assert all(m[k] == 0 for k in ('new_source_download_bytes', 'new_source_candidates', 'new_source_comments', 'new_training_candidates',
        'old_context_rows_regenerated', 'new_independent_designs', 'new_human_preference_votes'))
    assert not m['raw_material_counters_advanced'] and m['model_training'] == 'not_performed'
    assert all(e['bytes'] <= 2 * 1024**2 for e in m['outputs'])
    return {'counts_checked': counts, 'source_coverage_checked': coverage,
        'all_selected_original_fields_types_order_empty_strings_lists_and_geometry_independently_verified': True,
        'complete_cached_source_id_selection_and_absence_from_each_old_context_set_verified': True,
        'all_existing_coordinate_association_and_semantic_source_references_resolved_without_regeneration': True,
        'all_forward_reverse_and_parent_index_delta_references_and_source_splits_licenses_verified': True,
        'all_cached_git_blobs_source_task_backfill_script_and_output_sha_verified': True,
        'new_source_download_bytes': 0, 'new_comments_or_preference_votes': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); result = validate(args.output)
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
