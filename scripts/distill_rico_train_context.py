#!/usr/bin/env python3
"""Link licensed official train annotations to existing critique candidates and splits.

The full raw CSV/JSON stays in the ignored cloud cache. Only source contexts for
existing exact-ID critique candidates and source-locator relationships are emitted.
"""
import argparse
import collections
import csv
import io
import json
import math
import shutil
from pathlib import Path

from collect_rico_train_metadata import PLAN, ROOT, checked, plans
from distill_rico_annotation_metadata import digest, encode, rico_key, sha
from distill_rico_test_annotations import read_batch

PRIOR_FOLDERS = {
    'screen_annotation_valid': 'catalog/distilled/rico-annotation-context/validation-002/screen-annotation-valid',
    'rico_semantics_val': 'catalog/distilled/rico-annotation-context/validation-002/rico-semantics-val',
    'screen_annotation_test': 'catalog/distilled/rico-annotation-context/test-001/screen-annotation-test',
    'rico_semantics_test': 'catalog/distilled/rico-annotation-context/test-001/rico-semantics-test',
    'validation_links': 'catalog/distilled/rico-annotation-context/validation-002/shared-id-index',
    'test_links': 'catalog/distilled/rico-annotation-context/test-001/shared-id-delta',
    'uicrit_ratings': 'catalog/distilled/uicrit/annotations-001',
    'attribution_overlay': 'catalog/distilled/uicrit/attribution-review-001',
    'source_tasks': 'catalog/distilled/uicrit/source-training-candidates-001',
}
SPLITS = {'screen_annotation_valid': 'valid', 'rico_semantics_val': 'val',
          'screen_annotation_test': 'test', 'rico_semantics_test': 'test',
          'screen_annotation_train': 'train', 'rico_semantics_train': 'train', 'uicrit_ratings': None}
SCRIPTS = ['distill_rico_train_context.py', 'collect_rico_train_metadata.py',
           'distill_rico_annotation_metadata.py', 'distill_rico_test_annotations.py']


def source_rows(key):
    plan = plans()[key]
    cache = ROOT / plan['cache']
    receipts = json.loads((cache / 'sources.json').read_text())
    if len(receipts) != len(plan['files']) or {r['path'] for r in receipts} != set(plan['files']):
        raise ValueError('Train text receipt file set differs')
    contents = {}
    for r in receipts:
        blob, size = plan['files'][r['path']]
        raw = (cache / blob).read_bytes()
        checked(raw, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (plan['repo'], plan['revision'], blob, size, sha(raw)):
            raise ValueError('Train text receipt identity differs')
        contents[r['path']] = raw
    notice = ' '.join(contents['README.md'].decode().split())
    if key == 'screen-annotation-train':
        if 'The dataset is licensed under' not in notice or 'CC BY 4.0' not in notice:
            raise ValueError('Dataset-specific annotation license differs')
        reader = csv.DictReader(io.StringIO(contents[plan['annotation_path']].decode(), newline=''))
        if reader.fieldnames != ['screen_id', 'screen_annotation']:
            raise ValueError('Fixed train CSV schema differs')
        rows = list(reader)
    else:
        if ('RICO Semantics dataset is released under' not in notice or 'CC BY-SA 4.0' not in notice or
                b'Attribution-ShareAlike 4.0' not in contents['LICENSE']):
            raise ValueError('Dataset-specific share-alike notice differs')
        rows = json.loads(contents[plan['annotation_path']])
        if not isinstance(rows, list):
            raise ValueError('Expected train semantic screen list')
    return rows, receipts


def geometry_flags(element):
    if set(element) != {'xmin', 'ymin', 'xmax', 'ymax', 'label'} or not isinstance(element['label'], str):
        raise ValueError('Semantic source element schema differs')
    box = [element[k] for k in ['xmin', 'ymin', 'xmax', 'ymax']]
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in box):
        return ['bbox_not_finite_numeric']
    flags = []
    if any(v < 0 or v > 1 for v in box):
        flags.append('bbox_outside_normalized_canvas')
    if box[0] > box[2] or box[1] > box[3]:
        flags.append('bbox_inverted')
    if box[0] == box[2] or box[1] == box[3]:
        flags.append('bbox_zero_area')
    return flags


def project(key, rows, tasks_by_id):
    plan = plans()[key]
    contexts, locators, ids = [], {}, set()
    elements, empty = 0, 0
    labels, flags = collections.Counter(), collections.Counter()
    for i, raw in enumerate(rows):
        rid = rico_key(raw['screen_id'])
        if rid in ids:
            raise ValueError('Duplicate exact source screen ID')
        ids.add(rid)
        if key == 'screen-annotation-train':
            if set(raw) != {'screen_id', 'screen_annotation'} or not isinstance(raw['screen_annotation'], str):
                raise ValueError('Train CSV source schema differs')
            element_index = None
        else:
            if set(raw) != {'screen_id', 'screen_elements'} or not isinstance(raw['screen_elements'], list):
                raise ValueError('Train JSON source screen schema differs')
            element_index, first = [], {}
            for j, element in enumerate(raw['screen_elements']):
                ef = geometry_flags(element)
                content = digest(element)
                element_index.append({'source_list_index': j, 'source_element_sha256': content,
                                      'geometry_flags': ef, 'duplicate_of_first_source_index': first.get(content)})
                first.setdefault(content, j)
                flags.update(ef)
                labels[element['label']] += 1
            elements += len(element_index)
            empty += not element_index
        content = digest(raw)
        sid = 'rico-train-context-' + digest([plan['repo'], plan['revision'], plan['annotation_path'], i, rid, content])[:24]
        selected = rid in tasks_by_id
        locators[rid] = {'source_row': i, 'source_screen_id_original': raw['screen_id'],
                         'source_row_sha256': content, 'materialized_context_sample_id': sid if selected else None}
        if selected:
            contexts.append({'sample_id': sid, 'source_row': i, 'rico_id': rid,
                'source_row_sha256': content, 'source_original': raw, 'official_source_split': 'train',
                'annotation_data_license': plan['data_license'],
                'existing_uicrit_source_task_ids': tasks_by_id[rid],
                'semantic_element_index': element_index,
                'empty_semantic_screen_retained': (not element_index) if element_index is not None else None,
                'serialized_screen_annotation_grammar_or_units_inferred': False,
                'source_list_position_is_visual_order': False,
                'uicrit_split_reassigned_from_context': False, 'visual_context_available': False,
                'image_conditioned_training_ready': False, 'independent_authorship_verification': False,
                'new_human_preference_vote': False})
    return contexts, locators, {'source_screen_rows': len(rows), 'unique_exact_rico_ids': len(ids),
        'source_element_occurrences': elements if key == 'rico-semantics-train' else None,
        'empty_semantic_screens': empty if key == 'rico-semantics-train' else None,
        'source_label_counts': dict(labels), 'geometry_flag_counts': dict(flags),
        'materialized_uicrit_related_contexts': len(contexts)}


def relationships(train, prior_groups, prior_link_ids, tasks_by_id):
    known = collections.defaultdict(lambda: collections.defaultdict(list))
    for source, rows in prior_groups.items():
        for row in rows:
            if source != 'uicrit_ratings' and row['official_source_split'] != SPLITS[source]:
                raise ValueError('Prior official split differs')
            known[row['rico_id']][source].append(row['sample_id'])
    links = []
    for rid in sorted(set().union(*(set(rows) for rows in train.values()))):
        current = {name: rows[rid] for name, rows in train.items() if rid in rows}
        previous = dict(known.get(rid, {}))
        sources = list(previous) + list(current)
        if len(sources) < 2:
            continue
        splits = {name: SPLITS[name] for name in sources}
        links.append({'rico_id': rid, 'source_train_annotation_refs': current,
                      'prior_annotation_sample_ids': previous, 'official_split_by_source': splits,
                      'uicrit_source_task_sample_ids': tasks_by_id.get(rid, []),
                      'association_type': 'exact_external_rico_screen_id',
                      'cross_source_train_evaluation_overlap': any(v in ('valid', 'val', 'test') for v in splits.values()),
                      'same_source_train_evaluation_conflict': any(name + '_train' in sources and any(name + suffix in sources for suffix in ['_valid', '_val', '_test']) for name in ['screen_annotation', 'rico_semantics']),
                      'prior_shared_id_record_updated': rid in prior_link_ids,
                      'source_split_reassigned': False, 'screenshot_bytes_or_pixels_matched': False,
                      'new_independent_design': False, 'new_human_preference_vote': False})
    return links


def write(output, groups, manifest):
    files = {}
    for group, rows in groups.items():
        chunks, chunk = [], bytearray()
        for row in rows:
            line = (encode(row) + '\n').encode()
            if len(line) > 2 * 1024**2:
                raise ValueError('Derived context record exceeds partition bound')
            if len(chunk) + len(line) > 2 * 1024**2:
                chunks.append(bytes(chunk)); chunk.clear()
            chunk.extend(line)
        if chunk:
            chunks.append(bytes(chunk))
        for i, raw in enumerate(chunks):
            files[f'{group}-{i:03d}.jsonl'] = raw
    manifest.update({'builder_sha256': sha(Path(__file__).read_bytes()),
        'script_sha256': {name: sha((Path(__file__).parent / name).read_bytes()) for name in SCRIPTS},
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]})
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()} != set(files) or any((output / name).read_bytes() != raw for name, raw in files.items()):
            raise ValueError('Changed source/context requires a new output version')
        state = 'unchanged_after_source_prior_hash_and_fingerprint_verification'
    else:
        if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
            raise RuntimeError('Cloud disk reserve reached')
        output.mkdir(parents=True)
        for name, raw in files.items():
            (output / name).write_bytes(raw)
        state = 'prepared'
    print(json.dumps({'state': state, 'source_coverage': manifest['source_coverage'], 'relationships': manifest['relationship_counts']}))


def build(output):
    prior, loaded = {}, {}
    for name, relative in PRIOR_FOLDERS.items():
        folder = ROOT / relative
        _, loaded[name] = read_batch(folder)
        prior[relative + '/manifest.json'] = sha((folder / 'manifest.json').read_bytes())
    tasks_by_id = collections.defaultdict(list)
    for row in loaded['source_tasks']['tasks']:
        if row['official_split'] is not None or row['authorship_independently_verified'] or row['image_conditioned_training_ready']:
            raise ValueError('Prior critique candidate boundaries differ')
        tasks_by_id[row['rico_id']].append(row['sample_id'])
    coverage, sources, train, contexts = {}, {}, {}, {}
    for key, name in [('screen-annotation-train', 'screen_annotation_train'), ('rico-semantics-train', 'rico_semantics_train')]:
        rows, receipts = source_rows(key)
        contexts[key], train[name], coverage[key] = project(key, rows, tasks_by_id)
        sources[key] = receipts
    groups = {name: loaded[name]['ratings' if name == 'uicrit_ratings' else 'annotations' if name.startswith('screen_annotation') else 'screens'] for name in SPLITS if not name.endswith('_train')}
    prior_ids = {r['rico_id'] for name in ['validation_links', 'test_links'] for r in loaded[name]['links']}
    links = relationships(train, groups, prior_ids, tasks_by_id)
    counts = {'train_touched_shared_id_records': len(links),
              'new_shared_ids': sum(not r['prior_shared_id_record_updated'] for r in links),
              'prior_shared_ids_updated': sum(r['prior_shared_id_record_updated'] for r in links),
              'train_evaluation_overlap_ids': sum(r['cross_source_train_evaluation_overlap'] for r in links),
              'same_source_train_evaluation_conflict_ids': sum(r['same_source_train_evaluation_conflict'] for r in links),
              'existing_uicrit_tasks_with_any_selected_train_context': len({sid for records in contexts.values() for r in records for sid in r['existing_uicrit_source_task_ids']})}
    manifest = {'state': 'selected_original_train_contexts_for_existing_critiques_and_exact_split_association_delta_prepared',
        'source_files': sources, 'source_coverage': coverage, 'relationship_counts': counts,
        'reviewed_plan': str(PLAN.relative_to(ROOT)), 'reviewed_plan_sha256': sha(PLAN.read_bytes()),
        'source_annotation_licenses': {'screen-annotation-train': 'CC-BY-4.0', 'rico-semantics-train': 'CC-BY-SA-4.0', 'shared-id-delta': 'CC-BY-SA-4.0'},
        'attribution': {'screen-annotation-train': 'Baechler et al., ScreenAI, 2024, arXiv:2402.04615',
                        'rico-semantics-train': 'Sunkara et al., Towards Better Semantic Understanding of Mobile Interfaces, 2022, arXiv:2210.02663'},
        'prior_manifest_sha256': prior, 'mandatory_uicrit_attribution_overlay': PRIOR_FOLDERS['attribution_overlay'] + '/manifest.json',
        'selection': 'Only exact RICO IDs referenced by existing source-training-candidates-001 tasks materialize original train annotation context. All source rows are schema/ID/field-hash checked and considered for train-touched cross-source split relationships.',
        'publisher_screen_annotation_train_rows_claim': 15743,
        'new_source_candidates': 0, 'new_critique_tasks': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0,
        'raw_material_counters_advanced': False, 'native_media_downloaded': 0, 'model_training': 'not_performed',
        'limitations': ['Full raw train CSV/JSON files stay only in ignored cloud cache; source row counts do not mean all annotations were materialized into Git.',
            'Exact external IDs establish source-reference associations, not screenshot/pixel equality or new independent designs.',
            'UICrit tasks keep their own null split, source-authorship uncertainty and missing visual context. Train annotation context does not reassign or promote them.',
            'Keep each source split independently; train/evaluation overlap requires grouping before downstream evaluation.',
            'Serialized Screen Annotation labels stay unparsed; semantic list positions are not visual order and unusual geometry is retained.',
            'CC BY-SA applies to the semantic context and cross-source relationship derivative. Other source annotations retain their separate licenses.',
            'Publisher human-verification descriptions remain claims. Raw Release archival and the historical queue are not advanced.']}
    write(output, {'screen-contexts': contexts['screen-annotation-train'], 'semantic-contexts': contexts['rico-semantics-train'], 'shared-id-delta': links}, manifest)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    build(p.parse_args().output)
