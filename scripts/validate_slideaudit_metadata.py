#!/usr/bin/env python3
"""Independently reconstruct pinned annotation/description JSON, including false/empty values."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
sha = lambda data: hashlib.sha256(data).hexdigest()
def digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def validate(cache, output):
    m = json.loads((output / 'manifest.json').read_text())
    assert sha(Path(m['source_plan']).read_bytes()) == m['source_plan_sha256']
    raw_sources, refs = {}, {}
    for r in m['sources']:
        data = (cache / r['git_blob_sha']).read_bytes()
        assert len(data) == r['bytes'] and sha(data) == r['sha256']
        assert hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest() == r['git_blob_sha']
        refs[r['path']] = r
        if r['path'].endswith('.json'):
            raw_sources[r['path']] = json.loads(data)
    for name, expected in m['script_sha256'].items():
        assert sha((Path(__file__).parent / name).read_bytes()) == expected
    prior_stems = set()
    for path, expected in m['prior_manifest_sha256'].items():
        path = Path(path)
        assert sha(path.read_bytes()) == expected
        prior = json.loads(path.read_text())
        for r in prior['outputs']:
            data = (path.parent / r['path']).read_bytes()
            assert len(data) == r['bytes'] and sha(data) == r['sha256']
            if r['path'].startswith('slides-'):
                prior_stems.update(json.loads(line)['source_slide_stem'] for line in data.splitlines())
    groups = collections.defaultdict(list)
    for r in m['outputs']:
        data = (output / r['path']).read_bytes()
        assert len(data) == r['bytes'] and sha(data) == r['sha256'] and len(data) <= 2 * 1024**2
        groups[re.sub(r'-\d+\.jsonl$', '', r['path'])].extend(json.loads(line) for line in data.splitlines())
    labels = {r['sample_id']: r for r in groups['deficiencies']}
    elements = {r['sample_id']: r for r in groups['elements']}
    assert len(labels) == len(groups['deficiencies']) and len(elements) == len(groups['elements'])
    checked_labels, checked_elements, stems = set(), set(), set()
    for frame in groups['slides']:
        stem = frame['source_slide_stem']
        assert stem not in stems and stem not in prior_stems
        stems.add(stem)
        annotation = raw_sources[frame['source_annotation_path']]
        description = raw_sources[frame['source_description_path']]
        assert type(annotation['slide_id']) is int and annotation['slide_id'] == int(stem[6:])
        assert description['slide_id'] == stem
        assert frame['source_annotation_file_sha256'] == refs[frame['source_annotation_path']]['sha256']
        assert frame['source_description_file_sha256'] == refs[frame['source_description_path']]['sha256']
        rebuilt_annotation = dict(frame['source_annotation_root_original'])
        rebuilt_description = dict(frame['source_description_root_original'])
        actual_labels, actual_elements = [], []
        for i, sid in enumerate(frame['annotation_sample_ids']):
            assert sid not in checked_labels
            checked_labels.add(sid)
            row = labels[sid]
            original = row['source_annotation_original']
            assert row['parent_slide_sample_id'] == frame['sample_id'] and row['source_slide_stem'] == stem
            assert row['source_annotation_index'] == i and original == annotation['annotations'][i]
            assert row['source_annotation_sha256'] == digest(original)
            assert row['source_consensus_response'] is original['response'] and row['source_strong_agreement'] is original['has_strong_agreement']
            expected_state = ('absent_source_field' if 'bounding_boxes' not in original else 'explicit_source_null' if original['bounding_boxes'] is None
                              else 'populated_source_list' if original['bounding_boxes'] else 'empty_source_list')
            assert row['source_bbox_field_state'] == expected_state
            assert not any(row[k] for k in ['individual_annotator_votes_available', 'human_preference_vote', 'independent_human_authorship_verified', 'image_conditioned_training_ready'])
            actual_labels.append(original)
        for i, sid in enumerate(frame['element_sample_ids']):
            assert sid not in checked_elements
            checked_elements.add(sid)
            row = elements[sid]
            original = row['source_element_original']
            assert row['parent_slide_sample_id'] == frame['sample_id'] and row['source_slide_stem'] == stem
            assert row['source_element_index'] == i and original == description['elements'][i]
            assert row['source_element_sha256'] == digest(original)
            repeated = sum(e.get('objectId') == original.get('objectId') for e in description['elements']) > 1
            assert row['source_object_id_repeated_within_slide'] == repeated
            assert not row['image_metadata_is_media_bytes'] and not row['source_element_list_is_visual_order']
            actual_elements.append(original)
        rebuilt_annotation['annotations'] = actual_labels
        rebuilt_description['elements'] = actual_elements
        assert rebuilt_annotation == annotation and rebuilt_description == description
        assert frame['source_type'] is None and frame['original_or_modified_family'] is None and frame['official_source_split'] is None
        assert not any(frame[k] for k in ['source_type_and_family_metadata_available', 'media_available', 'image_conditioned_training_ready'])
    assert checked_labels == set(labels) and checked_elements == set(elements)
    taxonomy_members = set()
    for record in groups['source-taxonomy']:
        expected_labels = [row for row in groups['deficiencies'] if (row['source_annotation_original']['design_deficiency_category'],
                           row['source_annotation_original']['design_deficiency']) == (record['source_category_original'], record['source_deficiency_original'])]
        assert record['source_annotation_sample_ids'] == [row['sample_id'] for row in expected_labels]
        assert record['source_response_counts'] == dict(collections.Counter(str(row['source_consensus_response']) for row in expected_labels))
        assert not record['source_labels_are_universal_rules']
        taxonomy_members.update(record['source_annotation_sample_ids'])
    assert taxonomy_members == set(labels)
    return {'source_slide_pairs_checked': len(stems), 'source_deficiency_labels_checked': len(labels),
            'source_object_context_records_checked': len(elements), 'source_response_counts': dict(collections.Counter(str(row['source_consensus_response']) for row in labels.values())),
            'source_bbox_field_states': dict(collections.Counter(row['source_bbox_field_state'] for row in labels.values())),
            'complete_original_json_reconstructed_without_field_loss': True, 'all_source_plan_output_prior_and_script_hashes_verified': True,
            'prior_slide_ids_recounted': len(stems & prior_stems), 'new_human_preference_votes': 0,
            'image_pixel_identity_verified': False, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['cache', 'output', 'report']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    result = validate(a.cache, a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
