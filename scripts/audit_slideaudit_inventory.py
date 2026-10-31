#!/usr/bin/env python3
"""Verify complete source-path coverage, cached bytes, cross-batch IDs and taxonomy references."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

sha = lambda data: hashlib.sha256(data).hexdigest()
def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def build(tree_path, cache_map_path, output):
    tree = json.loads(tree_path.read_text())
    assert not tree.get('truncated')
    expected = {r['path']: r for r in tree['tree'] if r['type'] == 'blob' and (
        re.fullmatch(r'data/(annotations|descriptions)/slide_[0-9]{4}\.json', r['path']) or r['path'] in ['README.md', 'LICENSE'])}
    mapping = json.loads(cache_map_path.read_text())
    source_files, parents, sample_ids, slide_ids = {}, {}, set(), set()
    taxonomy = collections.defaultdict(list)
    counts = collections.Counter()
    response, agreement, bbox_states, annotation_geometry, object_geometry, types = [collections.Counter() for _ in range(6)]
    for path_string, cache_string in sorted(mapping.items()):
        path, cache = Path(path_string), Path(cache_string)
        manifest = json.loads(path.read_text())
        assert manifest['source_repo'] == 'zhuohaouw/SlideAudit' and manifest['source_revision'] == '642d490b7c1d2e78a50a631bfd359433397f3ecf'
        parents[path_string] = sha(path.read_bytes())
        counts['batches'] += 1
        response.update(manifest['source_response_counts'])
        agreement.update(manifest['source_agreement_counts'])
        bbox_states.update(manifest['source_bbox_field_states'])
        annotation_geometry.update(manifest['geometry_flag_counts'])
        object_geometry.update(manifest['object_geometry_flag_counts'])
        for r in manifest['sources']:
            source = expected[r['path']]
            data = (cache / r['git_blob_sha']).read_bytes()
            assert len(data) == source['size'] == r['bytes'] and source['sha'] == r['git_blob_sha']
            assert sha(data) == r['sha256'] and hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest() == r['git_blob_sha']
            if r['path'] in source_files:
                assert source_files[r['path']] == r
            else:
                source_files[r['path']] = r
        for entry in manifest['outputs']:
            data = (path.parent / entry['path']).read_bytes()
            assert len(data) == entry['bytes'] and sha(data) == entry['sha256'] and len(data) <= 2 * 1024**2
            rows = [json.loads(line) for line in data.splitlines()]
            group = re.sub(r'-\d+\.jsonl$', '', entry['path'])
            if group == 'source-taxonomy':
                for i, r in enumerate(rows):
                    taxonomy[(r['source_category_original'], r['source_deficiency_original'])].append({
                        'manifest': path_string, 'file': entry['path'], 'row': i, 'row_sha256': sha(canonical(r)),
                        'source_response_counts': r['source_response_counts']})
                continue
            counts[group] += len(rows)
            for r in rows:
                assert r['sample_id'] not in sample_ids
                sample_ids.add(r['sample_id'])
                if group == 'slides':
                    assert r['source_slide_stem'] not in slide_ids
                    slide_ids.add(r['source_slide_stem'])
                if group == 'elements':
                    types[r['source_element_original']['type']] += 1
    assert set(source_files) == set(expected)
    expected_stems = {Path(path).stem for path in expected if path.startswith('data/annotations/')}
    assert slide_ids == expected_stems and len(slide_ids) == 2400
    file_rows = [source_files[path] for path in sorted(source_files)]
    taxonomy_rows = []
    for (category, deficiency), refs in sorted(taxonomy.items()):
        total = collections.Counter()
        for ref in refs:
            total.update(ref['source_response_counts'])
        taxonomy_rows.append({'source_category_original': category, 'source_deficiency_original': deficiency,
                              'source_batch_taxonomy_refs': refs, 'source_response_counts': dict(total),
                              'universal_aesthetic_rule_claimed': False})
    summary = {'state': 'all_published_annotation_description_paths_and_cross_batch_ids_verified',
               'source_repo': 'zhuohaouw/SlideAudit', 'source_revision': '642d490b7c1d2e78a50a631bfd359433397f3ecf',
               'license': 'CC-BY-4.0', 'attribution': 'Zhuohao (Jerry) Zhang et al., SlideAudit, UIST 2025, DOI 10.1145/3746059.3747736',
               'builder_sha256': sha(Path(__file__).read_bytes()), 'source_tree_sha256': sha(tree_path.read_bytes()),
               'source_manifest_sha256': parents, 'counts': dict(counts), 'unique_source_slide_ids': len(slide_ids),
               'unique_source_json_paths': sum(path.endswith('.json') for path in source_files),
               'unique_source_files_including_dataset_notices': len(source_files),
               'unique_verified_metadata_bytes': sum(r['bytes'] for r in source_files.values()),
               'source_response_counts': dict(response), 'source_agreement_counts': dict(agreement),
               'source_bbox_field_states': dict(bbox_states), 'annotation_geometry_flag_counts': dict(annotation_geometry),
               'object_geometry_flag_counts': dict(object_geometry), 'source_object_type_counts': dict(types),
               'unique_source_taxonomy_pairs': len(taxonomy_rows), 'cross_batch_duplicate_sample_or_slide_ids': 0,
               'complete_fixed_source_annotation_description_path_coverage': True,
               'new_human_preference_votes': 0, 'new_original_materials_archived': 0, 'raw_material_counters_advanced': False,
               'image_files_downloaded': 0, 'model_training': 'not_performed',
               'limitations': ['Complete coverage here concerns the published annotation/description JSON and dataset notices; original images/archives were not collected.',
                               '2400 is the number of source slide IDs, not verified independent original designs. Missing family/source metadata remains unresolved.',
                               'Individual annotator votes and independently verified human authorship are unavailable. All original response/agreement values and geometry are retained.',
                               'The source file hash index supports metadata recovery; it is not evidence of same-repository Release archival of original files.']}
    files = {}
    for name, rows in [('source-files', file_rows), ('source-taxonomy', taxonomy_rows)]:
        chunks, chunk = [], bytearray()
        for r in rows:
            line = canonical(r) + b'\n'
            if len(chunk) + len(line) > 2 * 1024**2:
                chunks.append(bytes(chunk))
                chunk.clear()
            chunk.extend(line)
        if chunk:
            chunks.append(bytes(chunk))
        for i, data in enumerate(chunks):
            files[f'{name}-{i:03d}.jsonl'] = data
    summary['outputs'] = [{'path': name, 'bytes': len(data), 'sha256': sha(data)} for name, data in files.items()]
    files['manifest.json'] = (json.dumps(summary, indent=2) + '\n').encode()
    if output.exists():
        assert {p.name for p in output.iterdir()} == set(files) and all((output / name).read_bytes() == data for name, data in files.items())
    else:
        output.mkdir(parents=True)
        for name, data in files.items():
            (output / name).write_bytes(data)
    print(json.dumps({k: summary[k] for k in ['counts', 'unique_source_slide_ids', 'unique_verified_metadata_bytes', 'source_response_counts',
                      'source_object_type_counts', 'source_bbox_field_states', 'unique_source_taxonomy_pairs']}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['source-tree', 'cache-map', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    build(a.source_tree, a.cache_map, a.output)
