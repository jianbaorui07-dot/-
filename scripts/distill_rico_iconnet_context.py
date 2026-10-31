#!/usr/bin/env python3
"""Preserve literal icon labels, exact-coordinate semantic references and source splits."""
import argparse
import collections
import json
import shutil
from pathlib import Path

from collect_rico_iconnet_metadata import FILES, PLAN, ROOT, reviewed_plan
from collect_rico_train_metadata import checked
from distill_rico_annotation_metadata import digest, encode, rico_key, sha
from distill_rico_test_annotations import read_batch
from distill_rico_train_context import PRIOR_FOLDERS, SPLITS, geometry_flags, project as train_project, source_rows as train_source_rows
from distill_rico_grouping_context import sources as grouping_sources

SCRIPTS = ['distill_rico_iconnet_context.py', 'collect_rico_iconnet_metadata.py',
           'collect_rico_train_metadata.py', 'distill_rico_train_context.py',
           'distill_rico_test_annotations.py', 'distill_rico_annotation_metadata.py',
           'distill_rico_grouping_context.py', 'collect_rico_grouping_metadata.py']


def sources():
    plan = reviewed_plan()
    cache = ROOT / plan['cache']
    receipts = json.loads((cache / 'sources.json').read_text())
    if len(receipts) != len(FILES) or {r['path'] for r in receipts} != set(FILES):
        raise ValueError('Iconnet cache file set differs')
    contents = {}
    for r in receipts:
        blob, size = FILES[r['path']]
        raw = (cache / blob).read_bytes()
        checked(raw, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (plan['repo'], plan['revision'], blob, size, sha(raw)):
            raise ValueError('Iconnet source identity or checksum differs')
        contents[r['path']] = raw
    notice = ' '.join(contents['README.md'].decode().split())
    if 'RICO Semantics dataset is released under' not in notice or 'CC BY-SA 4.0' not in notice or b'Attribution-ShareAlike 4.0' not in contents['LICENSE']:
        raise ValueError('Dataset-specific iconnet annotation license differs')
    return {split: json.loads(contents[f'data/iconnet/{split}.json']) for split in ['val', 'test']}, receipts


def project(split, rows, tasks):
    if split not in ('val', 'test') or not isinstance(rows, list):
        raise ValueError('Unexpected iconnet split or source structure')
    p = reviewed_plan()
    contexts, refs = [], {}
    labels, flags = collections.Counter(), collections.Counter()
    empty, count = 0, 0
    for i, raw in enumerate(rows):
        if set(raw) != {'screen_id', 'screen_elements'} or not isinstance(raw['screen_elements'], list):
            raise ValueError('Actual iconnet source schema differs')
        rid = rico_key(raw['screen_id'])
        if rid in refs:
            raise ValueError('Repeated exact iconnet source ID')
        element_index, first = [], {}
        for j, element in enumerate(raw['screen_elements']):
            ef = geometry_flags(element)
            content = digest(element)
            element_index.append({'source_list_index': j, 'source_element_sha256': content,
                                  'geometry_flags': ef, 'duplicate_of_first_source_index': first.get(content)})
            first.setdefault(content, j)
            labels[element['label']] += 1; flags.update(ef)
        count += len(element_index); empty += not element_index
        content = digest(raw)
        sid = 'rico-iconnet-context-' + digest([p['repo'], p['revision'], f'data/iconnet/{split}.json', i, rid, content])[:24]
        refs[rid] = {'source_row': i, 'source_screen_id_original': raw['screen_id'], 'source_row_sha256': content,
                     'materialized_context_sample_id': sid if rid in tasks else None}
        if rid in tasks:
            contexts.append({'sample_id': sid, 'rico_id': rid, 'source_row': i,
                'source_row_sha256': content, 'source_original': raw, 'official_source_split': split,
                'annotation_data_license': 'CC-BY-SA-4.0', 'source_element_index': element_index,
                'empty_screen_retained': not element_index, 'existing_uicrit_source_task_ids': tasks[rid],
                'explicit_source_element_pairing_fields_available': False,
                'semantic_function_inferred_from_icon_label_name': False,
                'source_list_position_is_visual_order': False,
                'uicrit_split_reassigned_from_context': False, 'visual_context_available': False,
                'image_conditioned_training_ready': False, 'independent_authorship_verification': False,
                'new_human_preference_vote': False})
    return contexts, refs, {'source_screen_rows': len(rows), 'unique_exact_rico_ids': len(refs),
        'source_element_occurrences': count, 'empty_source_screens': empty, 'source_label_counts': dict(labels),
        'geometry_flag_counts': dict(flags), 'materialized_uicrit_related_contexts': len(contexts)}


def link_delta(iconnet, previous, splits, prior_link_ids, tasks):
    links = []
    for rid in sorted(set(iconnet['val']) | set(iconnet['test'])):
        current = {'rico_iconnet_' + split: refs[rid] for split, refs in iconnet.items() if rid in refs}
        old = {source: refs[rid] for source, refs in previous.items() if rid in refs}
        if len(current) + len(old) < 2:
            continue
        roles = {name: splits[name] for name in old} | {name: name.removeprefix('rico_iconnet_') for name in current}
        links.append({'rico_id': rid, 'source_iconnet_annotation_refs': current,
            'prior_source_annotation_refs': old, 'official_split_by_source': roles,
            'uicrit_source_task_sample_ids': tasks.get(rid, []),
            'association_type': 'exact_external_rico_screen_id',
            'cross_source_train_evaluation_overlap': 'train' in roles.values(),
            'cross_source_validation_test_overlap': 'test' in roles.values() and any(v in ('valid', 'val') for v in roles.values()),
            'same_iconnet_val_test_conflict': len(current) == 2,
            'prior_shared_id_record_updated': rid in prior_link_ids,
            'source_split_reassigned': False, 'screenshot_bytes_or_pixels_matched': False,
            'new_independent_design': False, 'new_human_preference_vote': False})
    return links


def coordinate_associations(raw, semantic_elements, contexts):
    """Keep every exact canonical-bbox candidate; never pick the closest box."""
    semantic = collections.defaultdict(list)
    for row in semantic_elements:
        semantic[(row['rico_id'], digest(row['bbox_original_normalized_xyxy']))].append(row)
    context_map = {(split, r['source_row']): r for split, rows in contexts.items() for r in rows}
    label_counts = collections.defaultdict(collections.Counter)
    label_semantics = collections.defaultdict(collections.Counter)
    label_matched, first_ref = collections.Counter(), {}
    associations, matched_elements, multiple = [], 0, 0
    p = reviewed_plan()
    for split in ['val', 'test']:
        for i, screen in enumerate(raw[split]):
            rid = rico_key(screen['screen_id'])
            for j, element in enumerate(screen['screen_elements']):
                label = element['label']
                box = [element[k] for k in ['xmin', 'ymin', 'xmax', 'ymax']]
                ref = {'path': f'data/iconnet/{split}.json', 'source_row': i, 'source_element_index': j,
                       'rico_id': rid, 'source_element_sha256': digest(element)}
                first_ref.setdefault(label, ref)
                label_counts[label][split] += 1
                candidates = semantic.get((rid, digest(box)), [])
                matched_elements += bool(candidates); multiple += len(candidates) > 1
                label_matched[label] += bool(candidates)
                ids = []
                for candidate in candidates:
                    sid = 'rico-iconnet-bbox-association-' + digest([p['repo'], p['revision'], ref, candidate['sample_id']])[:24]
                    ids.append(sid)
                    semantic_label = candidate['source_element_original']['label']
                    label_semantics[label][semantic_label] += 1
                    associations.append({'association_id': sid, 'source_iconnet_annotation_ref': ref,
                        'iconnet_source_label_original': label, 'exact_original_bbox_values': box,
                        'exact_canonical_bbox_sha256': digest(box),
                        'prior_semantic_annotation_sample_id': candidate['sample_id'],
                        'prior_semantic_element_sha256': candidate['source_element_sha256'],
                        'semantic_source_label_original': semantic_label,
                        'official_split_by_source': {'iconnet': split, 'semantics': candidate['official_source_split']},
                        'basis': 'same_exact_external_rico_id_and_canonical_original_bbox_values',
                        'multiple_semantic_candidates_for_source_element': len(candidates) > 1,
                        'source_explicit_cross_file_pair_id': None,
                        'source_annotation_identity_or_pixels_verified': False,
                        'semantic_function_inferred_from_icon_name': False,
                        'image_conditioned_training_ready': False, 'new_human_preference_vote': False})
                if (split, i) in context_map:
                    context_map[(split, i)]['source_element_index'][j]['exact_bbox_semantic_association_ids'] = ids
    labels = [{'source_label_original': label, 'source_occurrence_counts_by_split': dict(label_counts[label]),
               'first_source_annotation_ref': first_ref[label],
               'source_elements_with_exact_bbox_semantic_candidates': label_matched[label],
               'context_specific_semantic_label_candidate_occurrences': dict(label_semantics[label]),
               'label_name_is_universal_function_mapping': False, 'counts_are_preference_votes': False}
              for label in sorted(label_counts)]
    return associations, labels, {'exact_bbox_matched_source_elements': matched_elements,
        'semantic_candidate_association_records': len(associations), 'multiple_semantic_candidate_source_elements': multiple,
        'unique_literal_iconnet_labels': len(labels)}


def write(output, groups, manifest):
    files = {}
    for group, rows in groups.items():
        parts, current = [], bytearray()
        for row in rows:
            line = (encode(row) + '\n').encode()
            if len(line) > 2 * 1024**2:
                raise ValueError('Iconnet derived record exceeds partition bound')
            if len(current) + len(line) > 2 * 1024**2:
                parts.append(bytes(current)); current.clear()
            current.extend(line)
        if current:
            parts.append(bytes(current))
        for i, raw in enumerate(parts):
            files[f'{group}-{i:03d}.jsonl'] = raw
    manifest.update({'builder_sha256': sha(Path(__file__).read_bytes()),
        'script_sha256': {name: sha((Path(__file__).parent / name).read_bytes()) for name in SCRIPTS},
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]})
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()} != set(files) or any((output / name).read_bytes() != raw for name, raw in files.items()):
            raise ValueError('Changed iconnet inputs require a new output version')
        state = 'unchanged_after_source_prior_hash_and_fingerprint_verification'
    else:
        if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
            raise RuntimeError('Cloud disk reserve reached')
        output.mkdir(parents=True)
        for name, raw in files.items(): (output / name).write_bytes(raw)
        state = 'prepared'
    print(json.dumps({'state': state, 'source_coverage': manifest['source_coverage'], 'relationships': manifest['relationship_counts']}))


def build(output):
    loaded, prior = {}, {}
    folders = {**PRIOR_FOLDERS, 'train_delta': 'catalog/distilled/rico-annotation-context/train-001',
               'grouping_delta': 'catalog/distilled/rico-grouping/context-001'}
    for name, relative in folders.items():
        _, loaded[name] = read_batch(ROOT / relative)
        prior[relative + '/manifest.json'] = sha((ROOT / relative / 'manifest.json').read_bytes())
    tasks = collections.defaultdict(list)
    for row in loaded['source_tasks']['tasks']:
        if row['official_split'] is not None or row['authorship_independently_verified'] or row['image_conditioned_training_ready']:
            raise ValueError('Critique task boundaries differ')
        tasks[row['rico_id']].append(row['sample_id'])
    previous = {}
    for name in SPLITS:
        if name.endswith('_train'):
            source_key = name.replace('_', '-')
            rows, receipts = train_source_rows(source_key)
            _, refs, _ = train_project(source_key, rows, tasks)
            previous[name] = {rid: {'source_locator': ref} for rid, ref in refs.items()}
        else:
            rows = loaded[name]['ratings' if name == 'uicrit_ratings' else 'annotations' if name.startswith('screen_annotation') else 'screens']
            refs = collections.defaultdict(list)
            for row in rows:
                if name != 'uicrit_ratings' and row['official_source_split'] != SPLITS[name]:
                    raise ValueError('Prior official source split differs')
                refs[row['rico_id']].append(row['sample_id'])
            previous[name] = {rid: {'sample_ids': ids} for rid, ids in refs.items()}
    splits = dict(SPLITS)
    old_grouping, _ = grouping_sources()
    for split in ['val', 'test']:
        materialized = {r['rico_id']: r['sample_id'] for r in loaded['grouping_delta'][split + '-contexts']}
        previous['rico_grouping_' + split] = {rico_key(r['screen_id']): {'source_locator': {
            'source_row': i, 'source_screen_id_original': r['screen_id'], 'source_row_sha256': digest(r),
            'materialized_context_sample_id': materialized.get(rico_key(r['screen_id']))}} for i, r in enumerate(old_grouping[split])}
        splits['rico_grouping_' + split] = split
    raw, receipts = sources()
    contexts, iconnet, coverage = {}, {}, {}
    for split in ['val', 'test']:
        contexts[split], iconnet[split], coverage[split] = project(split, raw[split], tasks)
    old_ids = {r['rico_id'] for name, group in [('validation_links', 'links'), ('test_links', 'links'), ('train_delta', 'shared-id-delta'), ('grouping_delta', 'shared-id-delta')] for r in loaded[name][group]}
    links = link_delta(iconnet, previous, splits, old_ids, tasks)
    associations, label_index, coordinate_counts = coordinate_associations(raw,
        loaded['rico_semantics_val']['elements'] + loaded['rico_semantics_test']['elements'], contexts)
    counts = {'iconnet_touched_shared_id_records': len(links), 'new_shared_ids': sum(not r['prior_shared_id_record_updated'] for r in links),
        'prior_shared_ids_updated': sum(r['prior_shared_id_record_updated'] for r in links),
        'train_evaluation_overlap_ids': sum(r['cross_source_train_evaluation_overlap'] for r in links),
        'validation_test_overlap_ids': sum(r['cross_source_validation_test_overlap'] for r in links),
        'same_iconnet_val_test_conflicts': sum(r['same_iconnet_val_test_conflict'] for r in links),
        'existing_uicrit_tasks_with_selected_iconnet_context': len({sid for records in contexts.values() for r in records for sid in r['existing_uicrit_source_task_ids']})}
    manifest = {'state': 'iconnet_region_source_context_and_exact_split_relationship_delta_prepared',
        'sources': receipts, 'source_coverage': coverage, 'relationship_counts': counts,
        'coordinate_association_counts': coordinate_counts,
        'reviewed_plan': str(PLAN.relative_to(ROOT)), 'reviewed_plan_sha256': sha(PLAN.read_bytes()),
        'license': 'CC-BY-SA-4.0', 'license_url': 'https://creativecommons.org/licenses/by-sa/4.0/',
        'attribution': 'Sunkara et al., Towards Better Semantic Understanding of Mobile Interfaces, 2022, arXiv:2210.02663',
        'prior_manifest_sha256': prior, 'mandatory_uicrit_attribution_overlay': PRIOR_FOLDERS['attribution_overlay'] + '/manifest.json',
        'source_fields': ['screen_id', 'screen_elements'], 'element_fields': ['xmin', 'ymin', 'xmax', 'ymax', 'label'],
        'paper_task_name_mapping': 'Released iconnet filenames have not been independently mapped to paper task names; literal source labels are retained.',
        'explicit_source_pairing_ids_available': False, 'semantic_function_inferred_from_icon_name': False,
        'coordinate_association_policy': 'Exact external screen ID and canonical original bbox values, with every candidate retained; no nearest-box/rounding/prefix match, original cross-file pair-ID or pixel identity claimed.',
        'selection': 'Original region context only for exact screen IDs of existing critique source-task candidates. All source rows support a compact source-locator association index.',
        'new_critique_tasks': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0,
        'raw_material_counters_advanced': False, 'native_media_downloaded': 0, 'model_training': 'not_performed',
        'limitations': ['Raw JSON is only in ignored cloud cache; this is selected source context and source-locator relationships, not bulk raw JSON in Git.',
            'Literal icon labels are not universal function labels. Multiple semantic candidates, if present, remain separate coordinate-based source associations.',
            'The publisher exporter was read only as documentation; its code license does not determine data licensing and it was not executed.',
            'Exact RICO IDs establish source references, not screenshot/pixel equality. No visual readiness, authorship, official split or preference promotion.',
            'Prior critique tasks keep null split and mandatory attribution review. Each annotation source/task split remains separate.',
            'Cross-source derivative retains CC BY-SA 4.0. Other prior source artifacts keep their own licenses.',
            'The 54.7 MB iconnet train file is not part of this fixed evaluation slice and has not been downloaded.']}
    write(output, {'val-contexts': contexts['val'], 'test-contexts': contexts['test'],
                   'shared-id-delta': links, 'coordinate-associations': associations, 'source-labels': label_index}, manifest)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True)
    build(p.parse_args().output)
