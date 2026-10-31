#!/usr/bin/env python3
"""Index verified publisher metadata and exact-title references, without rights promotion."""
import argparse
import binascii
import collections
import hashlib
import json
from pathlib import Path

sha = lambda data: hashlib.sha256(data).hexdigest()
def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def digest(value):
    return sha(canonical(value))


def make_index(rows, relations, source, member):
    ids = {row['idx'] for row in rows}
    if len(ids) != len(rows) or any(type(idx) is not int for idx in ids):
        raise ValueError('Publisher metadata ID is repeated or unresolved')
    linked = collections.defaultdict(list)
    for relation in relations:
        if relation['poster_idx'] not in ids:
            raise ValueError('Prior layout relation has no source metadata ID')
        linked[relation['poster_idx']].append(relation)
    records, titles = [], collections.defaultdict(list)
    for i, row in enumerate(rows):
        if set(row) != {'idx', 'url', 'title', 'license'} or any(not isinstance(row[key], str) for key in ['url', 'title', 'license']):
            raise ValueError('Fixed publisher metadata schema differs')
        sid = 'scipostlayout-publisher-meta-' + digest([source['repo'], source['revision'], member['path'], i, row['idx'], digest(row)])[:24]
        record = {'record_id': sid, 'source_row': i, 'publisher_metadata_original': row,
                  'source_row_sha256': digest(row), 'exact_publisher_url_sha256': sha(row['url'].encode()),
                  'exact_source_title_sha256': sha(row['title'].encode()),
                  'existing_official_eval_layout_refs': linked.get(row['idx'], []),
                  'origin_license_independently_verified': False, 'media_available': False}
        records.append(record)
        titles[row['title']].append({'metadata_record_id': sid, 'source_poster_idx': row['idx'], 'source_row': i})
    groups = [{'literal_source_title_original': title, 'exact_source_title_sha256': sha(title.encode()),
               'metadata_refs': refs, 'relationship': 'exact_source_title_string_only',
               'existing_official_eval_splits_observed': sorted({link['official_source_split'] for ref in refs for link in linked[ref['source_poster_idx']]}),
               'same_title_is_verified_same_design_or_pixels': False}
              for title, refs in sorted(titles.items()) if len(refs) > 1]
    return records, groups


def build(cache, provenance, output):
    manifest_path = provenance / 'manifest.json'
    parent = json.loads(manifest_path.read_text())
    member = next(r for r in parent['source_members'] if r['path'] == 'scipostlayout/poster/pdf/meta.json')
    data = (cache / member['local_path']).read_bytes()
    if len(data) != member['uncompressed_bytes'] or sha(data) != member['sha256'] or f'{binascii.crc32(data) & 0xffffffff:08x}' != member['crc32']:
        raise ValueError('Previously verified metadata member bytes differ')
    if parent['metadata_license'] != 'CC-BY-4.0':
        raise ValueError('Dataset metadata license differs')
    rows = [json.loads(line) for line in data.splitlines() if line.strip()]
    relations = []
    for e in parent['outputs']:
        raw = (provenance / e['path']).read_bytes()
        if len(raw) != e['bytes'] or sha(raw) != e['sha256']:
            raise ValueError('Prior provenance output differs')
        if e['path'] not in ('dev.jsonl', 'test.jsonl'):
            continue
        for i, original in enumerate(map(json.loads, raw.splitlines())):
            position = original['poster_metadata_reference']['source_row']
            row = rows[position]
            if (row['idx'] != original['source_poster_idx'] or row['url'] != original['publisher_poster_url'] or
                    row['title'] != original['publisher_poster_title'] or row['license'] != original['publisher_poster_license_declaration'] or
                    digest(row) != original['poster_metadata_reference']['source_row_sha256']):
                raise ValueError('Prior eval relation contradicts source metadata')
            relations.append({'poster_idx': row['idx'], 'provenance_file': e['path'], 'source_row': i,
                              'provenance_row_sha256': digest(original), 'layout_record_id': original['layout_record_id'],
                              'official_source_split': original['source_split']})
    records, title_groups = make_index(rows, relations, parent['source'], member)
    files = {}
    for name, source_rows in [('posters', records), ('exact-title-groups', title_groups)]:
        chunks, chunk = [], bytearray()
        for row in source_rows:
            line = canonical(row) + b'\n'
            if len(line) > 2 * 1024**2:
                raise ValueError('Metadata index record exceeds bound')
            if len(chunk) + len(line) > 2 * 1024**2:
                chunks.append(bytes(chunk))
                chunk.clear()
            chunk.extend(line)
        if chunk:
            chunks.append(bytes(chunk))
        for i, raw in enumerate(chunks):
            files[f'{name}-{i:03d}.jsonl'] = raw
    manifest = {'state': 'existing_publisher_metadata_exact_id_and_literal_title_index_prepared',
                'builder_sha256': sha(Path(__file__).read_bytes()), 'source': parent['source'], 'source_member': member,
                'prior_provenance_manifest': str(manifest_path), 'prior_provenance_manifest_sha256': sha(manifest_path.read_bytes()),
                'metadata_license': 'CC-BY-4.0', 'attribution': parent['attribution'],
                'existing_metadata_rows_indexed': len(records), 'unique_source_poster_ids': len({row['idx'] for row in rows}),
                'unique_exact_source_urls': len({row['url'] for row in rows}), 'exact_title_duplicate_groups': len(title_groups),
                'metadata_rows_in_exact_title_groups': sum(len(r['metadata_refs']) for r in title_groups),
                'exact_title_groups_with_both_existing_dev_and_test_refs': sum(set(r['existing_official_eval_splits_observed']) == {'dev', 'test'} for r in title_groups),
                'existing_eval_layout_refs_preserved': len(relations),
                'metadata_ids_without_existing_eval_layout_ref': sum(not r['existing_official_eval_layout_refs'] for r in records),
                'publisher_poster_license_declarations': dict(collections.Counter(row['license'] for row in rows)),
                'new_source_candidates_discovered': 0, 'new_independent_designs_acquired': 0,
                'new_source_metadata_bytes_downloaded': 0, 'new_human_preference_votes': 0,
                'raw_material_counters_advanced': False, 'whole_source_archive_sha256_verified': False,
                'model_training': 'not_performed',
                'limitations': ['The 7855 metadata IDs were already verified in the source-coverage summary. This index is a new lookup/relationship artifact, not new source discovery or acquired designs.',
                                'Exact title strings support duplicate-candidate review only. Equal titles do not establish equal poster content, pixels, authorship or parent designs.',
                                'Only existing official dev/test relations are referenced. Metadata IDs without such links remain unassigned; none are inferred to be train.',
                                'Dataset metadata license is separate from publisher poster license declarations. Origin checks, paper rights and COCO numeric license 0 mapping remain unresolved.',
                                'The small source member is CRC/SHA verified. Full 32GB archive/media bytes, original raw queue and Release archival are not re-established.'],
                'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()} != set(files) or any((output / name).read_bytes() != raw for name, raw in files.items()):
            raise ValueError('Changed input requires a new output version')
        state = 'unchanged_after_hash_and_fingerprint_verification'
    else:
        output.mkdir(parents=True)
        for name, raw in files.items():
            (output / name).write_bytes(raw)
        state = 'prepared'
    print(json.dumps({'state': state, **{k: manifest[k] for k in ['existing_metadata_rows_indexed', 'exact_title_duplicate_groups',
                      'metadata_rows_in_exact_title_groups', 'existing_eval_layout_refs_preserved', 'metadata_ids_without_existing_eval_layout_ref']}}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['cache', 'provenance', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    build(a.cache, a.provenance, a.output)
