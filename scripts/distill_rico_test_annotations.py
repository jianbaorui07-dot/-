#!/usr/bin/env python3
"""Preserve fixed official test annotations and a delta of exact RICO ID links.

Source text is data. This adapter does not fetch/execute media or source prompts.
The frozen validation adapter and its output fingerprints remain unchanged.
"""
import argparse
import collections
import csv
import io
import json
import math
from pathlib import Path

from collect_rico_annotation_metadata import PLANS, checked
from distill_rico_annotation_metadata import digest, encode, rico_key, sha

SPECS = {
    'screen-annotation-test': ('test.csv', 'CC-BY-4.0'),
    'rico-semantics-test': ('data/semantics/test.json', 'CC-BY-SA-4.0'),
}
SPLITS = {'screen_annotation_valid': 'valid', 'rico_semantics_val': 'val',
          'screen_annotation_test': 'test', 'rico_semantics_test': 'test',
          'uicrit_ratings': None}
SCRIPT_NAMES = ['distill_rico_test_annotations.py', 'distill_rico_annotation_metadata.py',
                'collect_rico_annotation_metadata.py']


def source_rows(source, cache):
    path, _ = SPECS[source]
    plan = PLANS[source]
    receipts = json.loads((cache / 'sources.json').read_text())
    if (len(receipts) != len(plan['files']) or
            {r['path'] for r in receipts} != set(plan['files'])):
        raise ValueError('Source file plan differs')
    contents = {}
    for r in receipts:
        blob, size = plan['files'][r['path']]
        data = (cache / blob).read_bytes()
        checked(data, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (
                plan['repo'], plan['revision'], blob, size, sha(data)):
            raise ValueError('Source identity or receipt differs')
        contents[r['path']] = data
    notice = ' '.join(contents['README.md'].decode().split())
    if source == 'screen-annotation-test':
        if 'The dataset is licensed under' not in notice or 'CC BY 4.0' not in notice:
            raise ValueError('Dataset-specific license notice differs')
        reader = csv.DictReader(io.StringIO(contents[path].decode(), newline=''))
        if reader.fieldnames != ['screen_id', 'screen_annotation']:
            raise ValueError('Fixed source CSV schema differs')
        rows = list(reader)
    else:
        if ('RICO Semantics dataset is released under' not in notice or
                'CC BY-SA 4.0' not in notice or
                b'Attribution-ShareAlike 4.0' not in contents['LICENSE']):
            raise ValueError('Dataset-specific share-alike notice differs')
        rows = json.loads(contents[path])
        if not isinstance(rows, list):
            raise ValueError('Expected a source screen list')
    return rows, receipts


def sample_id(source, kind, *locator):
    plan = PLANS[source]
    return source + '-' + kind + '-' + digest([
        plan['repo'], plan['revision'], SPECS[source][0], *locator])[:24]


def screen_records(rows):
    records, seen = [], set()
    for i, row in enumerate(rows):
        if set(row) != {'screen_id', 'screen_annotation'} or not isinstance(row['screen_annotation'], str):
            raise ValueError('Source CSV row differs')
        key = rico_key(row['screen_id'])
        if key in seen:
            raise ValueError('Duplicate source screen ID')
        seen.add(key)
        records.append({
            'sample_id': sample_id('screen-annotation-test', 'annotation', i, key, digest(row)),
            'source_row': i, 'source_screen_id_original': row['screen_id'], 'rico_id': key,
            'external_screen_reference': 'rico:' + key, 'official_source_split': 'test',
            'screen_annotation_original': row['screen_annotation'],
            'annotation_sha256': sha(row['screen_annotation'].encode()),
            'source_cells_sha256': digest(row),
            'geometry_representation': 'Unparsed original serialized source text; no inferred grammar/coordinate units.',
            'publisher_origin_claim': 'Automatically produced labels verified/corrected by human raters.',
            'independent_authorship_verification': False, 'media_available': False,
            'image_text_training_ready': False, 'human_preference_vote': False,
        })
    return records


def semantic_records(rows):
    frames, elements, seen, first_content = [], [], set(), {}
    for i, row in enumerate(rows):
        if set(row) != {'screen_id', 'screen_elements'} or not isinstance(row['screen_elements'], list):
            raise ValueError('Source JSON screen schema differs')
        key = rico_key(row['screen_id'])
        if key in seen:
            raise ValueError('Duplicate source screen ID')
        seen.add(key)
        ids = []
        for j, element in enumerate(row['screen_elements']):
            if set(element) != {'xmin', 'ymin', 'xmax', 'ymax', 'label'}:
                raise ValueError('Source element schema differs')
            bbox = [element[k] for k in ['xmin', 'ymin', 'xmax', 'ymax']]
            flags = []
            if any(type(v) not in (int, float) or not math.isfinite(v) for v in bbox):
                flags.append('bbox_not_finite_numeric')
            else:
                if any(v < 0 or v > 1 for v in bbox):
                    flags.append('bbox_outside_normalized_canvas')
                if bbox[0] > bbox[2] or bbox[1] > bbox[3]:
                    flags.append('bbox_inverted')
                if bbox[0] == bbox[2] or bbox[1] == bbox[3]:
                    flags.append('bbox_zero_area')
            content = digest(element)
            sid = sample_id('rico-semantics-test', 'element', i, j, key, content)
            duplicate = first_content.get((key, content))
            first_content.setdefault((key, content), sid)
            ids.append(sid)
            elements.append({
                'sample_id': sid, 'source_screen_row': i, 'source_element_index': j,
                'rico_id': key, 'external_screen_reference': 'rico:' + key,
                'official_source_split': 'test', 'source_element_original': element,
                'source_element_sha256': content, 'bbox_original_normalized_xyxy': bbox,
                'geometry_flags': flags, 'duplicate_of_first_same_screen_content': duplicate,
                'source_list_position_is_visual_order': False,
                'publisher_origin_claim': 'Publisher describes human-rater labels and bounding boxes.',
                'independent_authorship_verification': False, 'media_available': False,
                'image_text_training_ready': False, 'human_preference_vote': False,
            })
        frames.append({
            'sample_id': sample_id('rico-semantics-test', 'screen', i, key, digest(row)),
            'source_screen_row': i, 'source_screen_id_original': row['screen_id'],
            'rico_id': key, 'external_screen_reference': 'rico:' + key,
            'official_source_split': 'test', 'source_screen_sha256': digest(row),
            'source_element_sample_ids': ids, 'source_element_count': len(ids),
            'empty_source_annotation_retained': not ids, 'media_available': False,
        })
    return frames, elements


def read_batch(folder):
    manifest = json.loads((folder / 'manifest.json').read_text())
    groups = collections.defaultdict(list)
    for entry in manifest['outputs']:
        if Path(entry['path']).name != entry['path']:
            raise ValueError('Unsafe prior output path')
        data = (folder / entry['path']).read_bytes()
        if len(data) != entry['bytes'] or sha(data) != entry['sha256']:
            raise ValueError('Prior output checksum differs')
        groups[entry['path'].rsplit('-', 1)[0]].extend(json.loads(line) for line in data.splitlines())
    return manifest, groups


def write_batch(folder, groups, metadata):
    files = {}
    for group, rows in groups.items():
        chunks, chunk = [], bytearray()
        for row in rows:
            line = (encode(row) + '\n').encode()
            if len(line) > 2 * 1024**2:
                raise ValueError('Metadata record exceeds partition bound')
            if len(chunk) + len(line) > 2 * 1024**2:
                chunks.append(bytes(chunk))
                chunk.clear()
            chunk.extend(line)
        if chunk:
            chunks.append(bytes(chunk))
        for i, data in enumerate(chunks):
            files[f'{group}-{i:03d}.jsonl'] = data
    scripts = Path(__file__).parent
    manifest = {**metadata, 'builder_sha256': sha(Path(__file__).read_bytes()),
                'script_sha256': {name: sha((scripts / name).read_bytes()) for name in SCRIPT_NAMES},
                'outputs': [{'path': name, 'bytes': len(data), 'sha256': sha(data)} for name, data in files.items()]}
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if folder.exists():
        if ({p.name for p in folder.iterdir()} != set(files) or
                any((folder / name).read_bytes() != data for name, data in files.items())):
            raise ValueError('Changed input requires a new output version')
    else:
        folder.mkdir(parents=True)
        for name, data in files.items():
            (folder / name).write_bytes(data)
    return sha((folder / 'manifest.json').read_bytes())


def shared_links(groups, previous_link_ids):
    membership = collections.defaultdict(lambda: collections.defaultdict(list))
    touched = set()
    for source, rows in groups.items():
        for row in rows:
            if source != 'uicrit_ratings' and row['official_source_split'] != SPLITS[source]:
                raise ValueError('Official source split differs')
            membership[row['rico_id']][source].append(row['sample_id'])
            if source.endswith('_test'):
                touched.add(row['rico_id'])
    links = []
    for key in sorted(touched):
        sources = membership[key]
        if len(sources) < 2:
            continue
        splits = {source: SPLITS[source] for source in sources}
        roles = {'validation' if value in ('valid', 'val') else value for value in splits.values()}
        links.append({
            'rico_id': key, 'external_screen_reference': 'rico:' + key,
            'source_sample_ids': dict(sources), 'official_split_by_source': splits,
            'association_type': 'exact_external_rico_screen_id',
            'cross_source_validation_test_overlap': {'validation', 'test'} <= roles,
            'prior_validation_link_record_updated': key in previous_link_ids,
            'source_ratings_split_changed': False, 'screenshot_bytes_or_pixels_matched': False,
            'human_preference_vote': False,
        })
    return links


def build(screen_cache, semantic_cache, validation, uicrit, overlay, output):
    sr, ss = source_rows('screen-annotation-test', screen_cache)
    sem_rows, sem_sources = source_rows('rico-semantics-test', semantic_cache)
    annotations = screen_records(sr)
    frames, elements = semantic_records(sem_rows)
    prior, prior_groups = {}, {}
    folders = {'screen_annotation_valid': validation / 'screen-annotation-valid',
               'rico_semantics_val': validation / 'rico-semantics-val',
               'prior_links': validation / 'shared-id-index', 'uicrit_ratings': uicrit,
               'attribution_overlay': overlay}
    for source, folder in folders.items():
        _, prior_groups[source] = read_batch(folder)
        prior[str(folder / 'manifest.json')] = sha((folder / 'manifest.json').read_bytes())
    groups = {'screen_annotation_valid': prior_groups['screen_annotation_valid']['annotations'],
              'rico_semantics_val': prior_groups['rico_semantics_val']['screens'],
              'uicrit_ratings': prior_groups['uicrit_ratings']['ratings'],
              'screen_annotation_test': annotations, 'rico_semantics_test': frames}
    overlaps = {}
    for name, validation_name in [('screen_annotation', 'screen_annotation_valid'),
                                  ('rico_semantics', 'rico_semantics_val')]:
        overlaps[name] = len({r['rico_id'] for r in groups[name + '_test']} &
                             {r['rico_id'] for r in groups[validation_name]})
    # Preserve any discovered same-source split conflict; do not silently discard/reassign it.
    previous_ids = {r['rico_id'] for r in prior_groups['prior_links']['links']}
    links = shared_links(groups, previous_ids)
    prior_sample_ids = {r['sample_id'] for name, rows in groups.items() if not name.endswith('_test') for r in rows}
    if prior_sample_ids & {r['sample_id'] for r in annotations + frames + elements}:
        raise ValueError('New source identity collides with a prior sample')
    common = {'official_source_split': 'test', 'raw_material_counters_advanced': False,
              'screenshots_downloaded': 0, 'model_training': 'not_performed',
              'independent_visual_review': 'not_performed',
              'limitations': ['Source annotation records are not new independent designs, screenshots or human preference votes.',
                              'Publisher authorship/verification descriptions remain source claims.',
                              'Screenshot bytes/rights are not recovered; image-text training readiness is false.']}
    sm = {'source_repo': ss[0]['repo'], 'source_revision': ss[0]['revision'], 'sources': ss,
          'license': 'CC-BY-4.0', 'license_url': 'https://creativecommons.org/licenses/by/4.0/',
          'attribution': 'Baechler et al., ScreenAI, 2024, arXiv:2402.04615',
          'observed_rows': len(annotations), 'unique_rico_ids': len({r['rico_id'] for r in annotations}),
          'unique_serialized_label_contents': len({r['annotation_sha256'] for r in annotations}),
          'publisher_readme_claim': {'test_screens': 4310, 'columns': ['image_id', 'label']},
          'actual_source_columns': ['screen_id', 'screen_annotation'], **common}
    rm = {'source_repo': sem_sources[0]['repo'], 'source_revision': sem_sources[0]['revision'],
          'sources': sem_sources, 'license': 'CC-BY-SA-4.0',
          'license_url': 'https://creativecommons.org/licenses/by-sa/4.0/',
          'license_scope': 'This derived annotation slice retains share-alike; screenshots are not relicensed.',
          'attribution': 'Sunkara et al., Towards Better Semantic Understanding of Mobile Interfaces, 2022, arXiv:2210.02663',
          'source_screen_rows': len(frames), 'source_element_occurrences': len(elements),
          'empty_source_screens': sum(not r['source_element_count'] for r in frames),
          'unique_screen_element_contents': len({(r['rico_id'], r['source_element_sha256']) for r in elements}),
          'source_label_counts': dict(collections.Counter(r['source_element_original']['label'] for r in elements)),
          'geometry_flag_counts': dict(collections.Counter(f for r in elements for f in r['geometry_flags'])), **common}
    manifests = {
        'screen-annotation-test/manifest.json': write_batch(output / 'screen-annotation-test', {'annotations': annotations}, sm),
        'rico-semantics-test/manifest.json': write_batch(output / 'rico-semantics-test', {'screens': frames, 'elements': elements}, rm),
    }
    pairs = {}
    for i, a in enumerate(groups):
        for b in list(groups)[i + 1:]:
            if not (a.endswith('_test') or b.endswith('_test')):
                continue
            pairs[a + '__' + b] = len({r['rico_id'] for r in groups[a]} & {r['rico_id'] for r in groups[b]})
    index = {'state': 'test_touched_exact_rico_id_relationship_delta', 'license': 'CC-BY-SA-4.0',
             'license_url': 'https://creativecommons.org/licenses/by-sa/4.0/',
             'source_annotation_licenses': {'Screen Annotation': 'CC-BY-4.0', 'RICO Semantics': 'CC-BY-SA-4.0', 'UICrit': 'CC-BY-4.0'},
             'derived_source_manifest_sha256': manifests, 'prior_manifest_sha256': prior,
             'related_uicrit_attribution_overlay': str(overlay / 'manifest.json'),
             'delta_link_records': len(links),
             'new_shared_rico_id_records': sum(not r['prior_validation_link_record_updated'] for r in links),
             'prior_shared_rico_id_records_updated': sum(r['prior_validation_link_record_updated'] for r in links),
             'cross_source_validation_test_overlap_ids': sum(r['cross_source_validation_test_overlap'] for r in links),
             'same_source_validation_test_overlap_counts': overlaps, 'source_pair_overlap_counts': pairs,
             'raw_material_counters_advanced': False, 'new_screenshots_archived': 0,
             'limitations': ['Only test-touched shared IDs are emitted; this is a delta, not a full replacement of the validation index.',
                            'Preserve source split per occurrence; cross-source validation/test shared IDs need grouping before downstream evaluation.',
                            'No screenshot byte/pixel equality, global split reassignment or independent-design increase is claimed.',
                            'Apply the UICrit attribution overlay before any comment-sensitive use; rating IDs are references only.',
                            'Share-alike applies to this cross-source derivative index; sources retain their respective licenses.']}
    write_batch(output / 'shared-id-delta', {'links': links}, index)
    stats = {key: index[key] for key in ['delta_link_records', 'new_shared_rico_id_records',
             'prior_shared_rico_id_records_updated', 'cross_source_validation_test_overlap_ids',
             'same_source_validation_test_overlap_counts', 'source_pair_overlap_counts']}
    stats.update({'screen_annotation_test_rows': len(annotations), 'semantic_test_screens': len(frames),
                  'semantic_test_elements': len(elements), 'empty_semantic_test_screens': rm['empty_source_screens']})
    print(json.dumps(stats))
    return stats


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['screen-cache', 'semantic-cache', 'validation', 'uicrit', 'overlay', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    build(a.screen_cache, a.semantic_cache, a.validation, a.uicrit, a.overlay, a.output)
