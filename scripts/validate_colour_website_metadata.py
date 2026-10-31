#!/usr/bin/env python3
"""Independently reconstruct all three source CSV tables and exact upstream reuse links."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
sha = lambda data: hashlib.sha256(data).hexdigest()
def digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def validate(cache, upstream, output):
    m = json.loads((output / 'manifest.json').read_text())
    raw_tables, url_versions = {}, []
    for r in m['sources']:
        data = (cache / r['sha256']).read_bytes()
        assert len(data) == r['bytes'] and sha(data) == r['sha256']
        url_versions.append((r['url'], r['sha256']))
        if r['url'].endswith('.csv'):
            reader = csv.DictReader(io.StringIO(data.decode(), newline=''))
            name = r['url'].rsplit('/', 1)[-1]
            assert reader.fieldnames == m['source_csv_columns'][name]
            raw_tables[name] = list(reader)
    assert m['source_snapshot_sha256'] == digest(sorted(url_versions))
    assert m['upstream_git_revision'] is None
    for script, expected in m['script_sha256'].items():
        assert sha((Path(__file__).parent / script).read_bytes()) == expected
    groups = {}
    for e in m['outputs']:
        data = (output / e['path']).read_bytes()
        assert len(data) == e['bytes'] and sha(data) == e['sha256'] and len(data) <= 2 * 1024**2
        groups[e['path']] = [json.loads(line) for line in data.splitlines()]
    assert sha((upstream / 'manifest.json').read_bytes()) == m['prior_upstream_manifest_sha256']
    um = json.loads((upstream / 'manifest.json').read_text())
    prior = collections.defaultdict(list)
    for e in um['outputs']:
        data = (upstream / e['path']).read_bytes()
        assert sha(data) == e['sha256'] and len(data) == e['bytes']
        if e['path'] == 'combinations.jsonl':
            for row in map(json.loads, data.splitlines()):
                prior[row['unordered_srgb8_multiset_sha256']].append({'sample_id': row['sample_id'], 'source_combination_id': row['source_combination_id']})
    palettes = groups['palettes.jsonl']
    assert len(palettes) == len(raw_tables['palettes.csv']) == m['observed_palette_records']
    literal_name_palettes = collections.defaultdict(set)
    exact_name_hex_palettes = collections.defaultdict(set)
    all_palette_hex = set()
    for i, (source, record) in enumerate(zip(raw_tables['palettes.csv'], palettes)):
        assert record['source_row'] == i and record['source_slug'] == source['slug']
        reconstructed = dict(record['source_palette_metadata_original'])
        for member in record['members_in_source_slot_order']:
            j = member['source_slot']
            reconstructed.update({f'hex_{j}': member['hex_original'], f'color_{j}': member['name_original'], f'color_{j}_ja': member['name_ja_original']})
            assert member['rgb8_from_literal'] == list(bytes.fromhex(source[f'hex_{j}'][1:]))
            literal_name_palettes[member['name_original']].add(source['slug'])
            exact_name_hex_palettes[(member['name_original'], member['hex_original'].lower())].add(source['slug'])
            all_palette_hex.add(member['hex_original'].lower())
            expected_names = [index for index, c in enumerate(raw_tables['colors.csv']) if c['name'] == member['name_original']]
            expected_exact = [index for index in expected_names if raw_tables['colors.csv'][index]['hex'].lower() == member['hex_original'].lower()]
            assert member['named_color_source_rows_with_exact_name'] == expected_names
            assert member['named_color_source_rows_with_exact_name_and_hex'] == expected_exact
        for values in record['unused_source_slots_original']:
            assert all(value == '' for value in values.values())
            reconstructed.update(values)
        assert reconstructed == source and record['source_row_sha256'] == digest(source)
        rgb_values = [list(bytes.fromhex(source[f'hex_{j}'][1:])) for j in range(1, int(source['color_count']) + 1)]
        key = digest(['sRGB8-multiset', sorted(rgb_values)])
        assert key == record['unordered_srgb8_multiset_sha256']
        assert record['exact_upstream_combination_matches'] == prior.get(key, [])
        assert record['new_numeric_combination_relative_to_checked_upstream'] == (key not in prior)
        assert not record['publisher_moods_era_or_history_independently_verified'] and not record['human_preference_vote']
    colors = groups['colors.jsonl']
    assert len(colors) == len(raw_tables['colors.csv']) == m['observed_named_color_records']
    for i, (source, record) in enumerate(zip(raw_tables['colors.csv'], colors)):
        assert record['source_row'] == i and record['source_color_original'] == source and record['source_row_sha256'] == digest(source)
        expected_rgb = list(bytes.fromhex(source['hex'][1:]))
        assert record['rgb8_from_source_hex'] == expected_rgb == [int(source[k]) for k in ['rgb_r', 'rgb_g', 'rgb_b']]
        assert record['exact_srgb8_sha256'] == digest(['sRGB8', expected_rgb])
        observed = len(literal_name_palettes[source['name']])
        exact = len(exact_name_hex_palettes[(source['name'], source['hex'].lower())])
        assert record['observed_distinct_palettes_with_exact_name'] == observed == int(source['palette_count'])
        assert record['observed_distinct_palettes_with_exact_name_and_hex'] == exact
        assert record['same_name_different_source_hex_occurrences_present'] == (observed != exact)
        assert not record['numeric_or_count_flags'] and not record['human_preference_vote']
    collections_rows = groups['collections.jsonl']
    assert len(collections_rows) == len(raw_tables['collections.csv']) == m['observed_collection_metadata_records']
    for i, (source, record) in enumerate(zip(raw_tables['collections.csv'], collections_rows)):
        assert record['source_row'] == i and record['source_collection_original'] == source and record['source_row_sha256'] == digest(source)
        assert record['source_palette_count_claim'] == int(source['palette_count'])
        assert not any(record[key] for key in ['collection_membership_available_in_this_csv', 'collection_membership_independently_verified', 'human_preference_vote'])
    assert m['exact_upstream_palette_match_records'] == sum(bool(r['exact_upstream_combination_matches']) for r in palettes)
    assert m['additional_numeric_palette_records_relative_to_upstream'] == sum(not r['exact_upstream_combination_matches'] for r in palettes)
    assert m['palette_hex_values_absent_from_named_color_table'] == sorted(all_palette_hex - {c['hex'].lower() for c in raw_tables['colors.csv']})
    assert len({row['sample_id'] for rows in groups.values() for row in rows}) == sum(map(len, groups.values()))
    return {'source_palette_rows_reconstructed': len(palettes), 'source_named_color_rows_checked': len(colors),
            'source_collection_metadata_rows_checked': len(collections_rows), 'exact_upstream_numeric_palette_matches': m['exact_upstream_palette_match_records'],
            'additional_numeric_palette_records_relative_to_upstream': m['additional_numeric_palette_records_relative_to_upstream'],
            'all_original_csv_cells_empty_slots_and_source_relations_verified': True, 'all_snapshot_prior_output_and_script_hashes_verified': True,
            'upstream_immutable_git_revision_verified': False, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['cache', 'upstream', 'output', 'report']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    result = validate(a.cache, a.upstream, a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
