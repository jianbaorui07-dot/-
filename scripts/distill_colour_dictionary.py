#!/usr/bin/env python3
"""Derive traceable numeric color knowledge and source combination relations, without media."""
import argparse
import collections
import hashlib
import json
import math
import re
from pathlib import Path
from collect_colour_dictionary import PLAN
from collect_rico_annotation_metadata import checked

sha = lambda data: hashlib.sha256(data).hexdigest()
def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def digest(value):
    return sha(canonical(value))


def derive(rows, radix_matches):
    colors, combinations = [], collections.defaultdict(list)
    for i, row in enumerate(rows):
        if set(row) != {'name', 'combinations', 'swatch', 'cmyk', 'lab', 'rgb', 'hex'}:
            raise ValueError('Fixed source color schema differs')
        if (not isinstance(row['name'], str) or type(row['swatch']) is not int or
                len(row['cmyk']) != 4 or len(row['lab']) != 3 or len(row['rgb']) != 3):
            raise ValueError('Source color field shape differs')
        for values in [row['cmyk'], row['lab'], row['rgb']]:
            if any(type(v) not in (int, float) or not math.isfinite(v) for v in values):
                raise ValueError('Non-finite source color channel')
        if any(type(v) is not int or not 0 <= v <= 255 for v in row['rgb']):
            raise ValueError('Source RGB must remain exact 8-bit integers')
        hex_rgb = '#' + ''.join(f'{v:02x}' for v in row['rgb'])
        flags = []
        if not isinstance(row['hex'], str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', row['hex']):
            raise ValueError('Unresolved source hex encoding')
        if hex_rgb != row['hex'].lower():
            flags.append('source_hex_rgb_disagreement')
        if any(not 0 <= v <= 100 for v in row['cmyk']):
            flags.append('source_cmyk_outside_percent_range')
        sid = 'colour-dictionary-color-' + digest([PLAN['repo'], PLAN['revision'], 'colors.json', i, digest(row)])[:24]
        color = {'sample_id': sid, 'source_row': i, 'source_color_original': row,
                 'source_color_sha256': digest(row), 'exact_opaque_srgb8_sha256': digest(['sRGB8', row['rgb']]),
                 'source_cmyk_percent_sha256': digest(['source_cmyk_percent', row['cmyk']]),
                 'numeric_consistency_flags': flags,
                 'exact_prior_radix_hex_matches': radix_matches.get(hex_rgb, []),
                 'independent_print_color_verification': False, 'human_preference_vote': False}
        colors.append(color)
        if not isinstance(row['combinations'], list) or any(type(n) is not int or n < 1 for n in row['combinations']):
            raise ValueError('Unresolved source combination identity')
        for occurrence, combination in enumerate(row['combinations']):
            combinations[combination].append({'source_row': i, 'source_membership_index': occurrence,
                                               'color_sample_id': sid, 'rgb': row['rgb']})
    palettes = []
    first_set = {}
    for key, members in sorted(combinations.items()):
        rgb = [r['rgb'] for r in members]
        unordered = digest(['sRGB8-multiset', sorted(rgb)])
        duplicate = first_set.get(unordered)
        sid = 'colour-dictionary-combination-' + digest([PLAN['repo'], PLAN['revision'], 'colors.json', key, members])[:24]
        first_set.setdefault(unordered, sid)
        palettes.append({'sample_id': sid, 'source_combination_id': key,
                         'source_color_memberships_in_source_row_order': members,
                         'member_occurrences': len(members),
                         'source_row_ordered_srgb8_sha256': digest(['sRGB8-source-row-order', rgb]),
                         'unordered_srgb8_multiset_sha256': unordered,
                         'duplicate_of_first_exact_rgb_multiset': duplicate,
                         'source_row_order_is_original_palette_visual_order': False,
                         'source_palette_area_ratios': None, 'human_preference_vote': False})
    return colors, palettes


def build(cache, radix, output):
    receipts = json.loads((cache / 'sources.json').read_text())
    if len(receipts) != len(PLAN['files']) or {r['path'] for r in receipts} != set(PLAN['files']):
        raise ValueError('Fixed source file plan differs')
    source = {}
    for r in receipts:
        blob, size = PLAN['files'][r['path']]
        data = (cache / blob).read_bytes()
        checked(data, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (PLAN['repo'], PLAN['revision'], blob, size, sha(data)):
            raise ValueError('Fixed source receipt differs')
        source[r['path']] = data
    if b'A JSON dataset of 348 colour combinations' not in source['README.md'] or b'## License\n\nMIT' not in source['README.md']:
        raise ValueError('Dataset-specific MIT notice differs')
    if b'Copyright (c) 2020 Matt DesLauriers' not in source['LICENSE.md']:
        raise ValueError('Source copyright notice differs')
    rm = json.loads((radix / 'manifest.json').read_text())
    matches = collections.defaultdict(list)
    for e in rm['outputs']:
        data = (radix / e['path']).read_bytes()
        if len(data) != e['bytes'] or sha(data) != e['sha256']:
            raise ValueError('Prior Radix source artifact differs')
        if e['path'] != 'color-scales.jsonl':
            continue
        for scale in map(json.loads, data.splitlines()):
            if scale['color_space'] != 'srgb':
                continue
            for step in scale['steps']:
                value = step['original_value']
                if step['alpha'] == 1 and re.fullmatch(r'#[0-9a-fA-F]{6}', value):
                    matches[value.lower()].append({'scale_id': scale['scale_id'], 'source_token': step['source_token'],
                                                    'source_export': scale['source_export']})
    rows = json.loads(source['colors.json'])
    colors, palettes = derive(rows, matches)
    scripts = Path(__file__).parent
    files = {'colors.jsonl': b''.join(canonical(r) + b'\n' for r in colors),
             'combinations.jsonl': b''.join(canonical(r) + b'\n' for r in palettes),
             'SOURCE_LICENSE.txt': source['LICENSE.md']}
    if any(len(data) > 2 * 1024**2 for data in files.values()):
        raise ValueError('Small knowledge artifact exceeds bound')
    manifest = {'state': 'source_numeric_colour_knowledge_and_combination_relations_prepared',
                'source_repo': PLAN['repo'], 'source_revision': PLAN['revision'], 'sources': receipts,
                'license': 'MIT', 'attribution': ['Matt DesLauriers, 2020', 'Dain M. Blodorn Kim, original digital compilation', 'Sanzo Wada, original colour-combination source'],
                'builder_sha256': sha(Path(__file__).read_bytes()),
                'script_sha256': {name: sha((scripts / name).read_bytes()) for name in [
                    'distill_colour_dictionary.py', 'collect_colour_dictionary.py', 'collect_rico_annotation_metadata.py']},
                'prior_radix_manifest': str(radix / 'manifest.json'), 'prior_radix_manifest_sha256': sha((radix / 'manifest.json').read_bytes()),
                'publisher_claim': {'color_combinations': 348, 'unique_colors': 159},
                'source_color_records': len(colors), 'source_combination_records': len(palettes),
                'source_color_membership_occurrences': sum(r['member_occurrences'] for r in palettes),
                'combination_member_count_distribution': dict(collections.Counter(r['member_occurrences'] for r in palettes)),
                'unique_source_srgb8_colors': len({r['exact_opaque_srgb8_sha256'] for r in colors}),
                'exact_prior_radix_srgb8_color_matches': sum(bool(r['exact_prior_radix_hex_matches']) for r in colors),
                'unique_unordered_rgb_combinations': len({r['unordered_srgb8_multiset_sha256'] for r in palettes}),
                'numeric_flag_counts': dict(collections.Counter(flag for r in colors for flag in r['numeric_consistency_flags'])),
                'conversion_context': {'source_cmyk_profile': 'U.S. Web Coated (SWOP) v2.icc', 'source_rgb_profile': 'sRGB IEC61966-2.1.icc',
                                       'source_lab_illuminant': 'D50', 'method_claim': 'Relative Colorimetric with Black Point Compensation',
                                       'conversion_recomputed': False, 'printed_swatch_accuracy_independently_verified': False},
                'raw_material_counters_advanced': False, 'new_original_materials_archived': 0, 'new_human_preference_votes': 0,
                'book_images_downloaded': 0, 'model_training': 'not_performed',
                'limitations': ['Original numeric values and source membership occurrences are retained. No CMYK/RGB/Lab conversion is executed or silently corrected.',
                                'Combination order is derived from color source-row order; original palette layout/area ratios and aesthetic rankings are not inferred.',
                                'Exact RGB duplicate keys support reuse checks; same color values across distinct palettes/sources do not erase relationships.',
                                'Prior Radix matching covers opaque six-digit sRGB hex literals only, excluding P3/alpha conversion or approximate color similarity.',
                                'Publisher palette/color counts are separate from observed records; these are not independent designs or human preference votes.',
                                'The website derivative candidate is not merged/count-added here; its claimed reuse needs a separate byte-backed comparison.'],
                'outputs': [{'path': name, 'bytes': len(data), 'sha256': sha(data)} for name, data in files.items()]}
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()} != set(files) or any((output / name).read_bytes() != data for name, data in files.items()):
            raise ValueError('Changed inputs require a new output version')
        state = 'unchanged_after_hash_and_fingerprint_verification'
    else:
        output.mkdir(parents=True)
        for name, data in files.items():
            (output / name).write_bytes(data)
        state = 'prepared'
    print(json.dumps({'state': state, **{k: manifest[k] for k in ['source_color_records', 'source_combination_records',
                      'source_color_membership_occurrences', 'exact_prior_radix_srgb8_color_matches', 'numeric_flag_counts']}}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['cache', 'radix', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    build(a.cache, a.radix, a.output)
