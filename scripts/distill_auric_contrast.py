#!/usr/bin/env python3
"""Verify source WCAG facts and preserve a small traceable method-comparison slice."""
import argparse
import collections
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path
from collect_auric_contrast_metadata import BASE, SPECS, checked

sha = lambda data: hashlib.sha256(data).hexdigest()
def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def digest(value):
    return sha(canonical(value))


def rgb(value):
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', value):
        raise ValueError('Expected an opaque six-digit sRGB literal')
    return list(bytes.fromhex(value[1:]))


def luminance(channels):
    normalized = [n / 255 for n in channels]
    linear = [n / 12.92 if n <= .04045 else ((n + .055) / 1.055)**2.4 for n in normalized]
    return sum(n * weight for n, weight in zip(linear, [.2126, .7152, .0722]))


def contrast(foreground, background):
    a, b = luminance(foreground), luminance(background)
    return (max(a, b) + .05) / (min(a, b) + .05)


def verdicts(value):
    return {'wcag_aa': value >= 4.5, 'wcag_aa_large': value >= 3, 'wcag_aaa': value >= 7}


def csv_rows(data, fields):
    reader = csv.DictReader(io.StringIO(data.decode(), newline=''))
    if reader.fieldnames != fields:
        raise ValueError('Published fixed CSV schema differs')
    rows = list(reader)
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError('Source CSV cell alignment differs')
    return rows


def prior_colors(folders):
    refs, parents = collections.defaultdict(list), {}
    for folder in folders:
        manifest = json.loads((folder / 'manifest.json').read_text())
        parents[str(folder / 'manifest.json')] = sha((folder / 'manifest.json').read_bytes())
        for entry in manifest['outputs']:
            data = (folder / entry['path']).read_bytes()
            if len(data) != entry['bytes'] or sha(data) != entry['sha256']:
                raise ValueError('Prior color artifact differs')
            if entry['path'] not in ('colors.jsonl', 'color-scales.jsonl'):
                continue
            for row in map(json.loads, data.splitlines()):
                if entry['path'] == 'color-scales.jsonl':
                    if row['color_space'] != 'srgb':
                        continue
                    for step in row['steps']:
                        if step['alpha'] == 1 and re.fullmatch(r'#[0-9a-fA-F]{6}', step['original_value']):
                            refs[tuple(rgb(step['original_value']))].append({'manifest': str(folder / 'manifest.json'),
                                'source_scale_id': row['scale_id'], 'source_token': step['source_token']})
                elif 'rgb8_from_source_hex' in row:
                    refs[tuple(row['rgb8_from_source_hex'])].append({'manifest': str(folder / 'manifest.json'), 'sample_id': row['sample_id']})
                else:
                    refs[tuple(row['source_color_original']['rgb'])].append({'manifest': str(folder / 'manifest.json'), 'sample_id': row['sample_id']})
    return refs, parents


def build(cache, prior_folders, output):
    receipts = json.loads((cache / 'sources.json').read_text())
    if len(receipts) != len(SPECS) or {r['path'] for r in receipts} != set(SPECS):
        raise ValueError('Fixed metadata file plan differs')
    source = {}
    for r in receipts:
        data = (cache / SPECS[r['path']][0]).read_bytes()
        checked(r['path'], data)
        if r['sha256'] != sha(data) or r['bytes'] != len(data) or r['url'] != BASE + r['path'] or r['version'] != '1.0.0':
            raise ValueError('Versioned source receipt differs')
        source[r['path']] = data
    package = json.loads(source['datapackage.json'])
    resources = {r['path']: r for r in package['resources']}
    for name in ['colors.csv', 'contrast-pairs.csv']:
        if resources[name]['hash'] != 'sha256:' + sha(source[name]) or resources[name]['bytes'] != len(source[name]):
            raise ValueError('Dataset package file identity differs')
    color_rows = csv_rows(source['colors.csv'], [r['name'] for r in resources['colors.csv']['schema']['fields']])
    pair_rows = csv_rows(source['contrast-pairs.csv'], [r['name'] for r in resources['contrast-pairs.csv']['schema']['fields']])
    by_name = {r['name']: r for r in color_rows}
    if len(by_name) != len(color_rows):
        raise ValueError('Duplicate source color name')
    prior, parent_hashes = prior_colors(prior_folders)
    profiles, aliases = [], collections.defaultdict(list)
    maximum_luminance_error = 0
    for i, row in enumerate(color_rows):
        channels = rgb(row['hex'])
        if channels != [int(row[k]) for k in ['r', 'g', 'b']]:
            raise ValueError('Source RGB/hex differs')
        error = abs(luminance(channels) - float(row['relative_luminance']))
        maximum_luminance_error = max(maximum_luminance_error, error)
        if error > .000000500001:
            raise ValueError('Source luminance exceeds stated rounding')
        sid = 'auric-color-' + digest([BASE, 'colors.csv', sha(source['colors.csv']), i, row])[:24]
        profiles.append({'sample_id': sid, 'source_row': i, 'source_cells_original': row,
                         'source_cells_sha256': digest(row), 'rgb8_from_source_literal': channels,
                         'exact_srgb8_sha256': digest(['sRGB8', channels]),
                         'source_oklch_hue_number_or_null': float(row['oklch_h']) if row['oklch_h'] != '' else None,
                         'independently_recomputed_wcag_luminance': luminance(channels),
                         'exact_prior_color_value_refs': prior.get(tuple(channels), []), 'human_preference_vote': False})
        aliases[tuple(channels)].append(row['name'])
    for row in color_rows:
        if set(row['same_as'].split()) != set(aliases[tuple(rgb(row['hex']))]) - {row['name']}:
            raise ValueError('Source alias relationship differs from exact values')
    profile_ids = {row['source_cells_original']['name']: row['sample_id'] for row in profiles}
    observed_pairs, ordered_rgb_pairs, max_ratio_error = {}, set(), 0
    cases = []
    category_counts = collections.Counter()
    for i, row in enumerate(pair_rows):
        key = (row['text_name'], row['background_name'])
        if key in observed_pairs or any(name not in by_name for name in key):
            raise ValueError('Duplicate pair or unresolved color name')
        observed_pairs[key] = row
        a, b = rgb(row['text_hex']), rgb(row['background_hex'])
        if row['text_hex'] != by_name[key[0]]['hex'] or row['background_hex'] != by_name[key[1]]['hex']:
            raise ValueError('Pair value differs from source color context')
        ratio = contrast(a, b)
        error = abs(ratio - float(row['wcag_ratio']))
        max_ratio_error = max(max_ratio_error, error)
        if error > .0000500001:
            raise ValueError('Source ratio exceeds stated rounding')
        decisions = verdicts(ratio)
        if any(row[name] != str(value).lower() for name, value in decisions.items()):
            raise ValueError('Source WCAG threshold differs before rounding')
        lc, delta_e = float(row['apca_lc']), float(row['delta_e_2000'])
        if not math.isfinite(lc) or not math.isfinite(delta_e) or delta_e < 0:
            raise ValueError('Unresolved source measurement')
        if (lc > 0 and not luminance(a) < luminance(b)) or (lc < 0 and not luminance(a) > luminance(b)):
            raise ValueError('Source APCA polarity contradicts luminance order')
        ordered_rgb_pairs.add((tuple(a), tuple(b)))  # APCA is directed: never sort the two roles.
        category_counts['aaa' if ratio >= 7 else 'aa_below_aaa' if ratio >= 4.5 else 'large_only' if ratio >= 3 else 'below_3'] += 1
        if decisions['wcag_aa'] and abs(lc) < 60:
            cases.append({'sample_id': 'auric-method-case-' + digest([BASE, 'contrast-pairs.csv', sha(source['contrast-pairs.csv']), i, row])[:24],
                          'source_row': i, 'source_cells_original': row, 'source_cells_sha256': digest(row),
                          'foreground_color_sample_id': profile_ids[key[0]], 'background_color_sample_id': profile_ids[key[1]],
                          'ordered_rgb_value_sha256': digest(['sRGB8-foreground-background', a, b]),
                          'independently_recomputed_wcag_ratio': ratio, 'wcag_verdicts_from_unrounded_ratio': decisions,
                          'source_signed_apca_lc': lc, 'source_delta_e_2000_d65': delta_e,
                          'selection_rule': 'source_WCAG2_AA_true_and_absolute_source_APCA_Lc_below_60',
                          'method_predicates_are_equivalent_accessibility_verdicts': False,
                          'apca_or_delta_e_formula_independently_recomputed': False, 'human_preference_vote': False})
    if set(observed_pairs) != {(a, b) for a in by_name for b in by_name}:
        raise ValueError('Source ordered color pair grid incomplete')
    for (a, b), row in observed_pairs.items():
        reverse = observed_pairs[(b, a)]
        if row['wcag_ratio'] != reverse['wcag_ratio'] or row['delta_e_2000'] != reverse['delta_e_2000']:
            raise ValueError('Source symmetric measurements differ across roles')
    alias_rows = [{'exact_srgb8_sha256': digest(['sRGB8', list(channels)]), 'rgb8': list(channels),
                   'source_color_names': names, 'source_color_sample_ids': [profile_ids[name] for name in names],
                   'aliases_are_distinct_source_name_relations': True} for channels, names in sorted(aliases.items())]
    files = {name + '.jsonl': b''.join(canonical(r) + b'\n' for r in rows) for name, rows in
             [('source-colors', profiles), ('rgb-aliases', alias_rows), ('method-comparison-cases', cases)]}
    if any(len(data) > 2 * 1024**2 for data in files.values()):
        raise ValueError('Small derived knowledge output exceeds bound')
    scripts = Path(__file__).parent
    manifest = {'state': 'versioned_colour_measurement_knowledge_and_method_context_prepared', 'source_homepage': package['homepage'],
                'source_version': '1.0.0', 'sources': receipts, 'license': 'CC-BY-4.0',
                'attribution': 'Auric Artisan (2026), CSS named color contrast pairs, Version 1.0.0; names/values originate in CSS Color Module Level 4.',
                'builder_sha256': sha(Path(__file__).read_bytes()),
                'script_sha256': {name: sha((scripts / name).read_bytes()) for name in ['distill_auric_contrast.py', 'collect_auric_contrast_metadata.py']},
                'prior_color_manifest_sha256': parent_hashes, 'source_color_rows_observed': len(color_rows),
                'unique_source_rgb8_values': len(aliases), 'source_ordered_name_pairs_checked': len(pair_rows),
                'unique_ordered_rgb8_pairs_checked': len(ordered_rgb_pairs), 'materialized_method_context_cases': len(cases),
                'color_profiles_with_exact_prior_value_refs': sum(bool(r['exact_prior_color_value_refs']) for r in profiles),
                'source_blank_hue_cells_retained': sum(r['oklch_h'] == '' for r in color_rows),
                'independent_wcag_verification': {'source_ratios_checked': len(pair_rows), 'source_verdicts_checked': len(pair_rows) * 3,
                    'maximum_luminance_error': maximum_luminance_error, 'maximum_ratio_rounding_error': max_ratio_error,
                    'comparisons_use_unrounded_ratio': True, 'computed_category_counts': dict(category_counts)},
                'source_method_context': {'APCA': 'APCA-W3 0.0.98G-4g, directed signed Lc; formula not independently recomputed.',
                                         'CIEDE2000': 'CIELAB D65 without chromatic adaptation, source values; formula not independently recomputed.',
                                         'existing_colour_dictionary_Lab': 'D50 source context; never merged with D65 Lab measurements.'},
                'new_human_preference_votes': 0, 'new_original_materials_archived': 0, 'raw_material_counters_advanced': False,
                'model_training': 'not_performed',
                'limitations': ['All 21904 input rows are examined, but only the explicitly selected method-context cases and source color/alias indexes are materialized here; full source CSV remains in ignored metadata cache.',
                                'Exact RGB aliases retain distinct names and directed foreground/background roles. No preference rankings are inferred.',
                                'Source APCA/CIEDE2000 fields are hash-backed and structurally checked, not independently formula-verified; their thresholds are not interchangeable with WCAG.',
                                'Color ratios alone do not establish general accessibility, font suitability, aesthetic quality or human preference. No source scripts or media were fetched/executed.'],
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
    print(json.dumps({'state': state, **{key: manifest[key] for key in ['source_color_rows_observed', 'unique_source_rgb8_values',
                      'source_ordered_name_pairs_checked', 'unique_ordered_rgb8_pairs_checked', 'materialized_method_context_cases',
                      'source_blank_hue_cells_retained', 'independent_wcag_verification']}}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--prior-color-folder', type=Path, action='append', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    build(a.cache, a.prior_color_folder, a.output)
