#!/usr/bin/env python3
"""Compare every derived numeric color, combination occurrence, and prior match to source."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path
sha = lambda data: hashlib.sha256(data).hexdigest()
def digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def validate(cache, radix, output):
    m = json.loads((output / 'manifest.json').read_text())
    content = {}
    for r in m['sources']:
        data = (cache / r['git_blob_sha']).read_bytes()
        assert len(data) == r['bytes'] and sha(data) == r['sha256']
        assert hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest() == r['git_blob_sha']
        content[r['path']] = data
    groups = {}
    for e in m['outputs']:
        data = (output / e['path']).read_bytes()
        assert len(data) == e['bytes'] and sha(data) == e['sha256'] and len(data) <= 2 * 1024**2
        if e['path'].endswith('.jsonl'):
            groups[e['path']] = [json.loads(line) for line in data.splitlines()]
        else:
            assert data == content['LICENSE.md']
    for name, expected in m['script_sha256'].items():
        assert sha((Path(__file__).parent / name).read_bytes()) == expected
    assert sha((radix / 'manifest.json').read_bytes()) == m['prior_radix_manifest_sha256']
    rm = json.loads((radix / 'manifest.json').read_text())
    prior = collections.defaultdict(list)
    for e in rm['outputs']:
        data = (radix / e['path']).read_bytes()
        assert len(data) == e['bytes'] and sha(data) == e['sha256']
        if e['path'] == 'color-scales.jsonl':
            for scale in map(json.loads, data.splitlines()):
                if scale['color_space'] == 'srgb':
                    for step in scale['steps']:
                        if step['alpha'] == 1 and re.fullmatch(r'#[0-9a-fA-F]{6}', step['original_value']):
                            prior[step['original_value'].lower()].append({'scale_id': scale['scale_id'],
                                'source_token': step['source_token'], 'source_export': scale['source_export']})
    raw = json.loads(content['colors.json'])
    colors = groups['colors.jsonl']
    assert len(raw) == len(colors) == m['source_color_records']
    expected_members = collections.defaultdict(list)
    for i, (source, record) in enumerate(zip(raw, colors)):
        assert record['source_color_original'] == source and record['source_color_sha256'] == digest(source)
        assert record['source_row'] == i and record['exact_opaque_srgb8_sha256'] == digest(['sRGB8', source['rgb']])
        assert record['source_cmyk_percent_sha256'] == digest(['source_cmyk_percent', source['cmyk']])
        numeric_hex = '#' + ''.join(f'{n:02x}' for n in source['rgb'])
        assert record['exact_prior_radix_hex_matches'] == prior.get(numeric_hex, [])
        flags = []
        if source['hex'].lower() != numeric_hex:
            flags.append('source_hex_rgb_disagreement')
        if any(n < 0 or n > 100 for n in source['cmyk']):
            flags.append('source_cmyk_outside_percent_range')
        assert record['numeric_consistency_flags'] == flags
        assert not record['human_preference_vote'] and not record['independent_print_color_verification']
        for j, combination in enumerate(source['combinations']):
            expected_members[combination].append({'source_row': i, 'source_membership_index': j,
                                                  'color_sample_id': record['sample_id'], 'rgb': source['rgb']})
    palettes = groups['combinations.jsonl']
    assert len(palettes) == len(expected_members) == m['source_combination_records']
    assert {r['source_combination_id'] for r in palettes} == set(expected_members)
    first_set = {}
    for palette in palettes:
        members = expected_members[palette['source_combination_id']]
        assert palette['source_color_memberships_in_source_row_order'] == members
        assert palette['member_occurrences'] == len(members)
        rgb = [member['rgb'] for member in members]
        unordered = digest(['sRGB8-multiset', sorted(rgb)])
        assert palette['unordered_srgb8_multiset_sha256'] == unordered
        assert palette['source_row_ordered_srgb8_sha256'] == digest(['sRGB8-source-row-order', rgb])
        assert palette['duplicate_of_first_exact_rgb_multiset'] == first_set.get(unordered)
        first_set.setdefault(unordered, palette['sample_id'])
        assert palette['source_palette_area_ratios'] is None
        assert not palette['human_preference_vote'] and not palette['source_row_order_is_original_palette_visual_order']
    assert sum(r['member_occurrences'] for r in palettes) == m['source_color_membership_occurrences']
    return {'source_color_records_checked': len(colors), 'source_combination_records_checked': len(palettes),
            'source_membership_occurrences_checked': sum(len(r) for r in expected_members.values()),
            'all_original_numeric_fields_and_membership_occurrences_verified': True,
            'all_source_output_and_prior_hashes_verified': True,
            'source_numeric_flag_counts': dict(collections.Counter(flag for r in colors for flag in r['numeric_consistency_flags'])),
            'independent_printed_color_agreement_verified': False, 'new_human_preference_votes': 0,
            'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['cache', 'radix', 'output', 'report']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    result = validate(a.cache, a.radix, a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
