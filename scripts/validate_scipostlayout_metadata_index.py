#!/usr/bin/env python3
"""Compare all metadata cells, exact-title memberships and prior eval references to source."""
import argparse
import binascii
import collections
import hashlib
import json
from pathlib import Path
sha = lambda data: hashlib.sha256(data).hexdigest()
def digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def validate(cache, output):
    m = json.loads((output / 'manifest.json').read_text())
    source = m['source_member']
    data = (cache / source['local_path']).read_bytes()
    assert len(data) == source['uncompressed_bytes'] and sha(data) == source['sha256']
    assert f'{binascii.crc32(data) & 0xffffffff:08x}' == source['crc32']
    original = [json.loads(line) for line in data.splitlines() if line.strip()]
    parent_path = Path(m['prior_provenance_manifest'])
    assert sha(parent_path.read_bytes()) == m['prior_provenance_manifest_sha256']
    parent = json.loads(parent_path.read_text())
    prior = collections.defaultdict(list)
    for entry in parent['outputs']:
        data = (parent_path.parent / entry['path']).read_bytes()
        assert len(data) == entry['bytes'] and sha(data) == entry['sha256']
        if entry['path'] in ('dev.jsonl', 'test.jsonl'):
            for i, row in enumerate(map(json.loads, data.splitlines())):
                prior[row['source_poster_idx']].append({'poster_idx': row['source_poster_idx'], 'provenance_file': entry['path'],
                    'source_row': i, 'provenance_row_sha256': digest(row), 'layout_record_id': row['layout_record_id'], 'official_source_split': row['source_split']})
    rows, groups = [], []
    for e in m['outputs']:
        data = (output / e['path']).read_bytes()
        assert len(data) == e['bytes'] and sha(data) == e['sha256'] and len(data) <= 2 * 1024**2
        target = rows if e['path'].startswith('posters-') else groups
        target.extend(json.loads(line) for line in data.splitlines())
    assert len(rows) == len(original) == m['existing_metadata_rows_indexed']
    assert len({r['record_id'] for r in rows}) == len(rows)
    assert len({r['publisher_metadata_original']['idx'] for r in rows}) == len(rows)
    titles = collections.defaultdict(list)
    for i, (raw, row) in enumerate(zip(original, rows)):
        assert row['source_row'] == i and row['publisher_metadata_original'] == raw and row['source_row_sha256'] == digest(raw)
        assert row['exact_publisher_url_sha256'] == sha(raw['url'].encode())
        assert row['exact_source_title_sha256'] == sha(raw['title'].encode())
        assert row['existing_official_eval_layout_refs'] == prior.get(raw['idx'], [])
        assert not row['origin_license_independently_verified'] and not row['media_available']
        titles[raw['title']].append({'metadata_record_id': row['record_id'], 'source_poster_idx': raw['idx'], 'source_row': i})
    duplicates = {title: refs for title, refs in titles.items() if len(refs) > 1}
    assert len(groups) == len(duplicates) == m['exact_title_duplicate_groups']
    assert {r['literal_source_title_original'] for r in groups} == set(duplicates)
    for group in groups:
        title = group['literal_source_title_original']
        assert group['metadata_refs'] == duplicates[title] and group['exact_source_title_sha256'] == sha(title.encode())
        splits = sorted({ref['official_source_split'] for item in duplicates[title] for ref in prior.get(item['source_poster_idx'], [])})
        assert group['existing_official_eval_splits_observed'] == splits
        assert group['relationship'] == 'exact_source_title_string_only'
        assert not group['same_title_is_verified_same_design_or_pixels']
    assert sum(len(r['existing_official_eval_layout_refs']) for r in rows) == m['existing_eval_layout_refs_preserved']
    return {'existing_metadata_rows_checked': len(rows), 'all_source_cells_ids_and_exact_title_hashes_verified': True,
            'exact_title_groups_checked': len(groups), 'existing_eval_layout_refs_preserved': m['existing_eval_layout_refs_preserved'],
            'prior_provenance_and_source_member_crc_sha_verified': True,
            'new_source_candidates_or_designs': 0, 'source_origin_rights_independently_verified': False,
            'new_metadata_download_bytes': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['cache', 'output', 'report']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    result = validate(a.cache, a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
