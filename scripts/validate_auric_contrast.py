#!/usr/bin/env python3
"""Audit full source pair grid and every materialized color/alias/method-context field."""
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


def y_from_hex(value):
    srgb = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return sum(weight * (channel / 12.92 if channel <= .04045 else pow((channel + .055) / 1.055, 2.4))
               for channel, weight in zip(srgb, [.2126, .7152, .0722]))


def validate(cache, output):
    m = json.loads((output / 'manifest.json').read_text())
    raw = {}
    for r in m['sources']:
        data = (cache / r['sha256']).read_bytes()
        assert sha(data) == r['sha256'] and len(data) == r['bytes']
        raw[r['path']] = data
    package = json.loads(raw['datapackage.json'])
    assert package['version'] == '1.0.0' and package['licenses'][0]['name'] == m['license'] == 'CC-BY-4.0'
    for resource in package['resources']:
        assert resource['hash'] == 'sha256:' + sha(raw[resource['path']])
        assert resource['bytes'] == len(raw[resource['path']])
    tables = {name: list(csv.DictReader(io.StringIO(raw[name].decode(), newline=''))) for name in ['colors.csv', 'contrast-pairs.csv']}
    groups = {}
    for e in m['outputs']:
        data = (output / e['path']).read_bytes()
        assert len(data) == e['bytes'] and sha(data) == e['sha256'] and len(data) <= 2 * 1024**2
        groups[e['path']] = [json.loads(line) for line in data.splitlines()]
    for name, expected in m['script_sha256'].items():
        assert sha((Path(__file__).parent / name).read_bytes()) == expected
    prior_rows, prior_scales = {}, {}
    for path, expected in m['prior_color_manifest_sha256'].items():
        path = Path(path)
        assert sha(path.read_bytes()) == expected
        parent = json.loads(path.read_text())
        for e in parent['outputs']:
            data = (path.parent / e['path']).read_bytes()
            assert len(data) == e['bytes'] and sha(data) == e['sha256']
            if e['path'] == 'colors.jsonl':
                prior_rows[path.as_posix()] = {row['sample_id']: row for row in map(json.loads, data.splitlines())}
            if e['path'] == 'color-scales.jsonl':
                prior_scales[path.as_posix()] = {row['scale_id']: row for row in map(json.loads, data.splitlines())}
    colors = groups['source-colors.jsonl']
    assert len(colors) == len(tables['colors.csv']) == m['source_color_rows_observed']
    color_ids, aliases = {}, collections.defaultdict(list)
    for i, (original, record) in enumerate(zip(tables['colors.csv'], colors)):
        assert record['source_row'] == i and record['source_cells_original'] == original and record['source_cells_sha256'] == digest(original)
        channels = list(bytes.fromhex(original['hex'][1:]))
        assert record['rgb8_from_source_literal'] == channels
        assert record['exact_srgb8_sha256'] == digest(['sRGB8', channels])
        assert record['source_oklch_hue_number_or_null'] == (None if original['oklch_h'] == '' else float(original['oklch_h']))
        assert abs(record['independently_recomputed_wcag_luminance'] - y_from_hex(original['hex'])) < 1e-14
        color_ids[original['name']] = record['sample_id']
        aliases[tuple(channels)].append(original['name'])
        for ref in record['exact_prior_color_value_refs']:
            if 'sample_id' in ref:
                prior = prior_rows[ref['manifest']][ref['sample_id']]
                prior_rgb = prior['rgb8_from_source_hex'] if 'rgb8_from_source_hex' in prior else prior['source_color_original']['rgb']
            else:
                scale = prior_scales[ref['manifest']][ref['source_scale_id']]
                step = next(step for step in scale['steps'] if step['source_token'] == ref['source_token'])
                assert scale['color_space'] == 'srgb' and step['alpha'] == 1
                prior_rgb = list(bytes.fromhex(step['original_value'][1:]))
            assert prior_rgb == channels
        assert not record['human_preference_vote']
    alias_records = groups['rgb-aliases.jsonl']
    assert len(alias_records) == len(aliases) == m['unique_source_rgb8_values']
    for record in alias_records:
        assert record['exact_srgb8_sha256'] == digest(['sRGB8', record['rgb8']])
        assert record['source_color_names'] == aliases[tuple(record['rgb8'])]
        assert record['source_color_sample_ids'] == [color_ids[name] for name in record['source_color_names']]
    source_pairs = tables['contrast-pairs.csv']
    assert len(source_pairs) == m['source_ordered_name_pairs_checked']
    seen = set()
    expected_case_rows = set()
    for i, row in enumerate(source_pairs):
        key = row['text_name'], row['background_name']
        assert key not in seen
        seen.add(key)
        y1, y2 = y_from_hex(row['text_hex']), y_from_hex(row['background_hex'])
        ratio = (max(y1, y2) + .05) / (min(y1, y2) + .05)
        assert abs(ratio - float(row['wcag_ratio'])) <= .0000500001
        for field, threshold in [('wcag_aa', 4.5), ('wcag_aa_large', 3), ('wcag_aaa', 7)]:
            assert row[field] == str(ratio >= threshold).lower()
        if row['wcag_aa'] == 'true' and abs(float(row['apca_lc'])) < 60:
            expected_case_rows.add(i)
    assert seen == {(a, b) for a in color_ids for b in color_ids}
    cases = groups['method-comparison-cases.jsonl']
    assert {row['source_row'] for row in cases} == expected_case_rows and len(cases) == len(expected_case_rows) == m['materialized_method_context_cases']
    for case in cases:
        original = source_pairs[case['source_row']]
        assert case['source_cells_original'] == original and case['source_cells_sha256'] == digest(original)
        assert case['foreground_color_sample_id'] == color_ids[original['text_name']]
        assert case['background_color_sample_id'] == color_ids[original['background_name']]
        a, b = list(bytes.fromhex(original['text_hex'][1:])), list(bytes.fromhex(original['background_hex'][1:]))
        assert case['ordered_rgb_value_sha256'] == digest(['sRGB8-foreground-background', a, b])
        assert case['source_signed_apca_lc'] == float(original['apca_lc'])
        assert case['source_delta_e_2000_d65'] == float(original['delta_e_2000'])
        y1, y2 = y_from_hex(original['text_hex']), y_from_hex(original['background_hex'])
        ratio = (max(y1, y2) + .05) / (min(y1, y2) + .05)
        assert abs(case['independently_recomputed_wcag_ratio'] - ratio) < 1e-12
        assert case['wcag_verdicts_from_unrounded_ratio'] == {field: ratio >= threshold for field, threshold in [('wcag_aa', 4.5), ('wcag_aa_large', 3), ('wcag_aaa', 7)]}
        assert not any(case[key] for key in ['method_predicates_are_equivalent_accessibility_verdicts', 'apca_or_delta_e_formula_independently_recomputed', 'human_preference_vote'])
    assert len({row['sample_id'] for row in colors + cases}) == len(colors) + len(cases)
    return {'source_color_rows_checked': len(colors), 'source_ordered_name_pairs_checked': len(source_pairs),
            'materialized_method_context_cases_checked': len(cases), 'all_original_selected_cells_aliases_roles_and_hashes_verified': True,
            'all_wcag_ratios_and_unrounded_thresholds_independently_checked': True,
            'source_apca_and_delta_e_formulas_independently_recomputed': False,
            'new_human_preference_votes': 0, 'new_original_materials_archived': 0, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['cache', 'output', 'report']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    result = validate(a.cache, a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
