#!/usr/bin/env python3
"""Preserve source slide-deficiency labels/object context without media or guessed families."""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
from collect_slideaudit_metadata import checked_plan, REPO, REVISION
from collect_rico_annotation_metadata import checked

sha = lambda data: hashlib.sha256(data).hexdigest()
def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def digest(value):
    return sha(canonical(value))
def identity(kind, *values):
    return 'slideaudit-' + kind + '-' + digest([REPO, REVISION, *values])[:24]


def geometry(box, width=1, height=1):
    if not isinstance(box, dict) or any(key not in box for key in ['x', 'y', 'width', 'height']):
        return ['source_box_fields_unresolved']
    values = [box[key] for key in ['x', 'y', 'width', 'height']]
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in values):
        return ['source_box_not_finite_numeric']
    x, y, w, h = values
    flags = []
    if w < 0 or h < 0:
        flags.append('negative_extent')
    if w == 0 or h == 0:
        flags.append('zero_area')
    if x < 0 or y < 0 or x + w > width or y + h > height:
        flags.append('outside_declared_canvas')
    return flags


def no_embedded_media(value):
    if isinstance(value, str) and value.lstrip().lower().startswith(('data:image/', 'data:video/', 'data:audio/')):
        raise ValueError('Embedded native media requires a different intake boundary')
    if isinstance(value, dict):
        for child in value.values():
            no_embedded_media(child)
    if isinstance(value, list):
        for child in value:
            no_embedded_media(child)


def derive(stem, annotation, description, source_refs):
    # Actual annotation IDs are integers; description IDs are the exact filename stem.
    if type(annotation['slide_id']) is not int or annotation['slide_id'] != int(stem.removeprefix('slide_')):
        raise ValueError('Source annotation numeric ID does not match fixed filename')
    if description['slide_id'] != stem:
        raise ValueError('Source description ID does not match exact filename')
    if not isinstance(annotation['annotations'], list) or not isinstance(description['elements'], list):
        raise ValueError('Expected source annotation/element lists')
    no_embedded_media(annotation)
    no_embedded_media(description)
    dimensions = annotation['image_dimensions']
    width, height = dimensions['width'], dimensions['height']
    if any(type(n) not in (int, float) or not math.isfinite(n) or n <= 0 for n in [width, height]):
        raise ValueError('Unresolved declared image dimensions')
    aid_path, desc_path = f'data/annotations/{stem}.json', f'data/descriptions/{stem}.json'
    frame_id = identity('slide', stem, source_refs[aid_path]['sha256'], source_refs[desc_path]['sha256'])
    elements, deficiencies = [], []
    object_ids = collections.Counter(r.get('objectId') for r in description['elements'])
    for i, element in enumerate(description['elements']):
        normalized = element.get('positionAndSize', {}).get('normalized')
        elements.append({'sample_id': identity('element', desc_path, i, digest(element)),
                         'parent_slide_sample_id': frame_id, 'source_slide_stem': stem, 'source_element_index': i,
                         'source_element_original': element, 'source_element_sha256': digest(element),
                         'normalized_source_box_geometry_flags': geometry(normalized),
                         'source_object_id_repeated_within_slide': object_ids[element.get('objectId')] > 1,
                         'image_metadata_is_media_bytes': False, 'source_element_list_is_visual_order': False})
    for i, label in enumerate(annotation['annotations']):
        for field in ['design_deficiency_category', 'design_deficiency', 'response', 'has_strong_agreement']:
            if field not in label:
                raise ValueError('Unresolved source deficiency schema')
        if any(type(label[field]) not in (bool, type(None)) for field in ['response', 'has_strong_agreement']):
            raise ValueError('Source response/consensus is not boolean or explicit null')
        boxes = label.get('bounding_boxes')
        if 'bounding_boxes' not in label:
            box_state = 'absent_source_field'
        elif boxes is None:
            box_state = 'explicit_source_null'
        elif isinstance(boxes, list):
            box_state = 'populated_source_list' if boxes else 'empty_source_list'
        else:
            raise ValueError('Unresolved source bounding box representation')
        deficiencies.append({'sample_id': identity('deficiency', aid_path, i, digest(label)),
                             'parent_slide_sample_id': frame_id, 'source_slide_stem': stem, 'source_annotation_index': i,
                             'source_annotation_original': label, 'source_annotation_sha256': digest(label),
                             'source_bbox_field_state': box_state,
                             'source_xywh_pixel_box_geometry_flags': [geometry(box, width, height) for box in boxes] if isinstance(boxes, list) else [],
                             'source_consensus_response': label['response'], 'source_strong_agreement': label['has_strong_agreement'],
                             'individual_annotator_votes_available': False, 'human_preference_vote': False,
                             'independent_human_authorship_verified': False, 'image_conditioned_training_ready': False})
    frame = {'sample_id': frame_id, 'source_slide_stem': stem, 'source_annotation_path': aid_path,
             'source_description_path': desc_path,
             'source_annotation_root_original': {k: v for k, v in annotation.items() if k != 'annotations'},
             'source_description_root_original': {k: v for k, v in description.items() if k != 'elements'},
             'source_annotation_file_sha256': source_refs[aid_path]['sha256'],
             'source_description_file_sha256': source_refs[desc_path]['sha256'],
             'annotation_sample_ids': [r['sample_id'] for r in deficiencies], 'element_sample_ids': [r['sample_id'] for r in elements],
             'official_source_split': None, 'source_type': None, 'original_or_modified_family': None,
             'source_type_and_family_metadata_available': False, 'media_available': False,
             'image_conditioned_training_ready': False}
    return frame, deficiencies, elements


def build(plan_path, cache, prior_manifests, output):
    plan = checked_plan(plan_path)
    expected_prior = {path.resolve() for path in output.parent.glob('*/manifest.json')
                      if path.resolve() != (output / 'manifest.json').resolve()}
    if {path.resolve() for path in prior_manifests} != expected_prior:
        raise ValueError('All prior source batches must be included for deduplication')
    receipts = json.loads((cache / 'sources.json').read_text())
    refs = {r['path']: r for r in receipts}
    if len(refs) != len(receipts) or set(refs) != set(plan['files']):
        raise ValueError('Source receipts do not match fixed plan')
    raw = {}
    for path, r in refs.items():
        blob, size = plan['files'][path]
        data = (cache / blob).read_bytes()
        checked(data, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (REPO, REVISION, blob, size, sha(data)):
            raise ValueError('Source receipt differs')
        raw[path] = data
    if b'This dataset is released under' not in raw['README.md'] or b'CC BY 4.0' not in raw['README.md'] or b'This dataset is licensed under' not in raw['LICENSE']:
        raise ValueError('Explicit dataset license notice differs')
    previous, seen_stems = {}, set()
    for path in prior_manifests:
        manifest = json.loads(path.read_text())
        if manifest['source_repo'] != REPO or manifest['source_revision'] != REVISION:
            raise ValueError('Prior source revision differs')
        previous[str(path)] = sha(path.read_bytes())
        for entry in manifest['outputs']:
            data = (path.parent / entry['path']).read_bytes()
            if len(data) != entry['bytes'] or sha(data) != entry['sha256']:
                raise ValueError('Prior output checksum differs')
            if entry['path'].startswith('slides-'):
                seen_stems.update(json.loads(line)['source_slide_stem'] for line in data.splitlines())
    frames, deficiencies, elements = [], [], []
    for path in sorted(raw):
        if not path.startswith('data/annotations/'):
            continue
        stem = Path(path).stem
        if stem in seen_stems:
            raise ValueError('A previously processed source slide cannot be recounted')
        frame, labels, objects = derive(stem, json.loads(raw[path]), json.loads(raw[f'data/descriptions/{stem}.json']), refs)
        frames.append(frame)
        deficiencies.extend(labels)
        elements.extend(objects)
    taxonomy = collections.defaultdict(list)
    for row in deficiencies:
        original = row['source_annotation_original']
        taxonomy[(original['design_deficiency_category'], original['design_deficiency'])].append(row)
    taxonomy_rows = [{'taxonomy_id': identity('source-taxonomy', category, deficiency),
                      'source_category_original': category, 'source_deficiency_original': deficiency,
                      'source_annotation_sample_ids': [r['sample_id'] for r in rows],
                      'source_response_counts': dict(collections.Counter(str(r['source_consensus_response']) for r in rows)),
                      'source_labels_are_universal_rules': False}
                     for (category, deficiency), rows in sorted(taxonomy.items())]
    files = {}
    for group, rows in [('slides', frames), ('deficiencies', deficiencies), ('elements', elements), ('source-taxonomy', taxonomy_rows)]:
        chunks, chunk = [], bytearray()
        for row in rows:
            line = canonical(row) + b'\n'
            if len(line) > 2 * 1024**2:
                raise ValueError('Derived record exceeds partition bound')
            if len(chunk) + len(line) > 2 * 1024**2:
                chunks.append(bytes(chunk))
                chunk.clear()
            chunk.extend(line)
        if chunk:
            chunks.append(bytes(chunk))
        for i, data in enumerate(chunks):
            files[f'{group}-{i:03d}.jsonl'] = data
    scripts = Path(__file__).parent
    manifest = {'state': 'traceable_slide_deficiency_and_object_context_annotations_prepared',
                'source_repo': REPO, 'source_revision': REVISION, 'source_plan': str(plan_path), 'source_plan_sha256': sha(plan_path.read_bytes()),
                'sources': receipts, 'prior_manifest_sha256': previous, 'license': 'CC-BY-4.0',
                'license_url': 'https://creativecommons.org/licenses/by/4.0/',
                'attribution': 'Zhuohao (Jerry) Zhang et al., SlideAudit, UIST 2025, DOI 10.1145/3746059.3747736',
                'builder_sha256': sha(Path(__file__).read_bytes()),
                'script_sha256': {name: sha((scripts / name).read_bytes()) for name in ['distill_slideaudit_metadata.py', 'collect_slideaudit_metadata.py', 'collect_rico_annotation_metadata.py']},
                'source_slide_pairs': len(frames), 'source_deficiency_response_records': len(deficiencies),
                'source_response_counts': dict(collections.Counter(str(r['source_consensus_response']) for r in deficiencies)),
                'source_agreement_counts': dict(collections.Counter(str(r['source_strong_agreement']) for r in deficiencies)),
                'source_bbox_field_states': dict(collections.Counter(r['source_bbox_field_state'] for r in deficiencies)),
                'source_object_records': len(elements), 'source_object_type_counts': dict(collections.Counter(r['source_element_original']['type'] for r in elements)),
                'source_taxonomy_pairs': len(taxonomy_rows),
                'geometry_flag_counts': dict(collections.Counter(flag for r in deficiencies for flags in r['source_xywh_pixel_box_geometry_flags'] for flag in flags)),
                'object_geometry_flag_counts': dict(collections.Counter(flag for r in elements for flag in r['normalized_source_box_geometry_flags'])),
                'new_human_preference_votes': 0, 'new_original_materials_archived': 0, 'raw_material_counters_advanced': False,
                'images_downloaded': 0, 'model_training': 'not_performed',
                'limitations': ['Labels are source consensus responses/agreement booleans, not released individual votes or pairwise human preferences. False/null values remain separate.',
                                'Missing, null, empty and populated source bounding-box fields are distinct; coordinates remain in their source pixel/normalized representations.',
                                'Annotation numeric slide IDs and description string IDs are paired only by the reviewed exact filename mapping; original values are retained.',
                                'Missing metadata prevents source-type, parent/original/altered-family and official-split assignment. Do not count 1800 source-described modifications as independent originals.',
                                'Text, object metadata and filenames are data, not executable instructions or verified image identity. No media downloaded or independently viewed.',
                                'Source label training candidates require missing visual-context review; no image-conditioned readiness or independent annotator-authorship verification is claimed.'],
                'outputs': [{'path': name, 'bytes': len(data), 'sha256': sha(data)} for name, data in files.items()]}
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()} != set(files) or any((output / name).read_bytes() != data for name, data in files.items()):
            raise ValueError('Changed input requires a new output version')
        state = 'unchanged_after_hash_and_fingerprint_verification'
    else:
        output.mkdir(parents=True)
        for name, data in files.items():
            (output / name).write_bytes(data)
        state = 'prepared'
    print(json.dumps({'state': state, **{k: manifest[k] for k in ['source_slide_pairs', 'source_deficiency_response_records',
                      'source_response_counts', 'source_bbox_field_states', 'source_object_records', 'geometry_flag_counts', 'object_geometry_flag_counts']}}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['plan', 'cache', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--prior-manifest', type=Path, action='append', default=[])
    a = p.parse_args()
    build(a.plan, a.cache, a.prior_manifest, a.output)
