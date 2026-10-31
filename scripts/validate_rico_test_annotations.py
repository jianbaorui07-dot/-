#!/usr/bin/env python3
"""Audit every official-test source field and all test-touched shared ID links."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def sources(cache):
    receipts = json.loads((cache / 'sources.json').read_text())
    data = {}
    for r in receipts:
        raw = (cache / r['git_blob_sha']).read_bytes()
        assert len(raw) == r['bytes'] and sha(raw) == r['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == r['git_blob_sha']
        assert r['path'] not in data
        data[r['path']] = raw
    return receipts, data


def records(folder, bounded_parts=False):
    m = json.loads((folder / 'manifest.json').read_text())
    groups = collections.defaultdict(list)
    for r in m['outputs']:
        assert Path(r['path']).name == r['path']
        data = (folder / r['path']).read_bytes()
        assert len(data) == r['bytes'] and sha(data) == r['sha256']
        if bounded_parts:
            assert len(data) <= 2 * 1024**2
        groups[r['path'].rsplit('-', 1)[0]].extend(json.loads(line) for line in data.splitlines())
    if 'script_sha256' in m:
        for name, expected in m['script_sha256'].items():
            assert sha((Path(__file__).parent / name).read_bytes()) == expected
    return m, groups


def validate(screen_cache, semantic_cache, validation, uicrit, overlay, output):
    screen_receipts, sc = sources(screen_cache)
    semantic_receipts, sem = sources(semantic_cache)
    reader = csv.DictReader(io.StringIO(sc['test.csv'].decode(), newline=''))
    assert reader.fieldnames == ['screen_id', 'screen_annotation']
    raw_screens = list(reader)
    raw_semantic = json.loads(sem['data/semantics/test.json'])
    sm, sg = records(output / 'screen-annotation-test', True)
    rm, rg = records(output / 'rico-semantics-test', True)
    im, ig = records(output / 'shared-id-delta', True)
    assert sm['sources'] == screen_receipts and rm['sources'] == semantic_receipts
    assert sm['license'] == 'CC-BY-4.0' and rm['license'] == im['license'] == 'CC-BY-SA-4.0'
    assert len(raw_screens) == len(sg['annotations']) == sm['observed_rows']
    for i, (raw, row) in enumerate(zip(raw_screens, sg['annotations'])):
        assert row['source_row'] == i and row['source_screen_id_original'] == raw['screen_id']
        assert row['rico_id'] == str(raw['screen_id']) and row['official_source_split'] == 'test'
        assert row['screen_annotation_original'] == raw['screen_annotation']
        assert row['annotation_sha256'] == sha(raw['screen_annotation'].encode())
        assert row['source_cells_sha256'] == sha(canonical(raw))
        assert not any(row[k] for k in ['media_available', 'image_text_training_ready', 'human_preference_vote', 'independent_authorship_verification'])
    assert len(raw_semantic) == len(rg['screens']) == rm['source_screen_rows']
    element_map = {(r['source_screen_row'], r['source_element_index']): r for r in rg['elements']}
    assert len(element_map) == len(rg['elements'])
    positions, first_content, duplicate_count = set(), {}, 0
    for i, (raw, row) in enumerate(zip(raw_semantic, rg['screens'])):
        assert row['source_screen_row'] == i and row['source_screen_id_original'] == raw['screen_id']
        assert row['rico_id'] == str(raw['screen_id']) and row['official_source_split'] == 'test'
        assert row['source_screen_sha256'] == sha(canonical(raw))
        assert row['source_element_count'] == len(raw['screen_elements'])
        assert row['empty_source_annotation_retained'] == (not raw['screen_elements'])
        ids = []
        for j, element in enumerate(raw['screen_elements']):
            positions.add((i, j))
            r = element_map[(i, j)]
            ids.append(r['sample_id'])
            assert r['rico_id'] == str(raw['screen_id']) and r['official_source_split'] == 'test'
            assert r['source_element_original'] == element and r['source_element_sha256'] == sha(canonical(element))
            assert r['bbox_original_normalized_xyxy'] == [element[k] for k in ['xmin', 'ymin', 'xmax', 'ymax']]
            key = (r['rico_id'], sha(canonical(element)))
            assert r['duplicate_of_first_same_screen_content'] == first_content.get(key)
            duplicate_count += key in first_content
            first_content.setdefault(key, r['sample_id'])
            assert not any(r[k] for k in ['media_available', 'image_text_training_ready', 'human_preference_vote', 'independent_authorship_verification', 'source_list_position_is_visual_order'])
        assert row['source_element_sample_ids'] == ids
    assert positions == set(element_map) and len(positions) == rm['source_element_occurrences']
    all_test_samples = sg['annotations'] + rg['screens'] + rg['elements']
    assert len({r['sample_id'] for r in all_test_samples}) == len(all_test_samples)
    prior = {}
    for path, expected in im['prior_manifest_sha256'].items():
        assert sha(Path(path).read_bytes()) == expected
    for relative, expected in im['derived_source_manifest_sha256'].items():
        assert sha((output / relative).read_bytes()) == expected
    _, sv = records(validation / 'screen-annotation-valid')
    _, rv = records(validation / 'rico-semantics-val')
    _, pv = records(validation / 'shared-id-index')
    _, uv = records(uicrit)
    records(overlay)
    groups = {'screen_annotation_valid': sv['annotations'], 'rico_semantics_val': rv['screens'],
              'uicrit_ratings': uv['ratings'], 'screen_annotation_test': sg['annotations'],
              'rico_semantics_test': rg['screens']}
    source_splits = {'screen_annotation_valid': 'valid', 'rico_semantics_val': 'val',
                     'uicrit_ratings': None, 'screen_annotation_test': 'test', 'rico_semantics_test': 'test'}
    member = collections.defaultdict(lambda: collections.defaultdict(list))
    touched = set()
    for source, rows in groups.items():
        for row in rows:
            member[row['rico_id']][source].append(row['sample_id'])
            if source.endswith('_test'):
                touched.add(row['rico_id'])
    previous_ids = {r['rico_id'] for r in pv['links']}
    expected_ids = {key for key in touched if len(member[key]) > 1}
    links = ig['links']
    assert len(links) == len(expected_ids) == im['delta_link_records']
    assert {r['rico_id'] for r in links} == expected_ids
    for row in links:
        assert row['source_sample_ids'] == dict(member[row['rico_id']])
        splits = {name: source_splits[name] for name in member[row['rico_id']]}
        assert row['official_split_by_source'] == splits
        assert row['cross_source_validation_test_overlap'] == (any(v in ('val', 'valid') for v in splits.values()) and 'test' in splits.values())
        assert row['prior_validation_link_record_updated'] == (row['rico_id'] in previous_ids)
        assert not any(row[k] for k in ['source_ratings_split_changed', 'screenshot_bytes_or_pixels_matched', 'human_preference_vote'])
    assert im['new_shared_rico_id_records'] == len(expected_ids - previous_ids)
    assert im['prior_shared_rico_id_records_updated'] == len(expected_ids & previous_ids)
    assert im['cross_source_validation_test_overlap_ids'] == sum(r['cross_source_validation_test_overlap'] for r in links)
    assert not ({r['sample_id'] for r in all_test_samples} & {r['sample_id'] for source, rows in groups.items() if not source.endswith('_test') for r in rows})
    return {'screen_annotation_test_rows_checked': len(raw_screens), 'semantic_test_screens_checked': len(raw_semantic),
            'semantic_test_elements_checked': len(positions), 'empty_semantic_screens_retained': sum(not r['screen_elements'] for r in raw_semantic),
            'exact_element_duplicate_occurrences_retained': duplicate_count, 'shared_id_delta_records_checked': len(links),
            'new_shared_rico_ids': len(expected_ids - previous_ids), 'prior_shared_rico_ids_updated': len(expected_ids & previous_ids),
            'cross_source_validation_test_overlap_ids': im['cross_source_validation_test_overlap_ids'],
            'all_source_fields_source_positions_and_hashes_verified': True, 'per_source_official_splits_retained': True,
            'image_pixel_equality_verified': False, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['screen-cache', 'semantic-cache', 'validation', 'uicrit', 'overlay', 'output', 'report']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    result = validate(a.screen_cache, a.semantic_cache, a.validation, a.uicrit, a.overlay, a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
