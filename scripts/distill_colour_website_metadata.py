#!/usr/bin/env python3
"""Derive metadata from an exact URL/content-hash snapshot, separating upstream reuse."""
import argparse
import collections
import csv
import hashlib
from html.parser import HTMLParser
import io
import json
import re
from pathlib import Path
from collect_colour_website_metadata import URLS, PER_FILE, TOTAL

sha = lambda data: hashlib.sha256(data).hexdigest()
def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def digest(value):
    return sha(canonical(value))


class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'noscript'):
            self.skip += 1
    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript'):
            self.skip = max(0, self.skip - 1)
    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def visible(data):
    parser = TextOnly()
    parser.feed(data.decode())
    return ' '.join(' '.join(parser.parts).split())


def rgb(value):
    if not isinstance(value, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', value):
        raise ValueError('Unresolved source hex value')
    return list(bytes.fromhex(value[1:]))


def parse_csv(data):
    reader = csv.DictReader(io.StringIO(data.decode(), newline=''))
    rows = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError('CSV column alignment differs')
    if len({row['slug'] for row in rows}) != len(rows):
        raise ValueError('Duplicate source slug')
    return rows, reader.fieldnames


def derive(palettes, colors, collections_rows, prior_palettes, snapshot):
    prior = collections.defaultdict(list)
    for row in prior_palettes:
        prior[row['unordered_srgb8_multiset_sha256']].append({'sample_id': row['sample_id'],
                                                            'source_combination_id': row['source_combination_id']})
    names = collections.defaultdict(list)
    for i, row in enumerate(colors):
        names[row['name']].append((i, row))
    source_name_palettes = collections.defaultdict(set)
    source_name_hex_palettes = collections.defaultdict(set)
    out_palettes, out_colors, out_collections = [], [], []
    all_values = set()
    for i, row in enumerate(palettes):
        n = int(row['color_count'])
        if not 2 <= n <= 4:
            raise ValueError('Unexpected source palette size')
        members = []
        for j in range(1, n + 1):
            value, name = row[f'hex_{j}'], row[f'color_{j}']
            channels = rgb(value)
            source_name_palettes[name].add(row['slug'])
            source_name_hex_palettes[(name, value.lower())].add(row['slug'])
            all_values.add(value.lower())
            candidates = names.get(name, [])
            members.append({'source_slot': j, 'hex_original': value, 'name_original': name,
                            'name_ja_original': row[f'color_{j}_ja'], 'rgb8_from_literal': channels,
                            'named_color_source_rows_with_exact_name': [index for index, _ in candidates],
                            'named_color_source_rows_with_exact_name_and_hex': [index for index, c in candidates if c['hex'].lower() == value.lower()]})
        unused = []
        for j in range(n + 1, 5):
            values = {key: row[key] for key in [f'hex_{j}', f'color_{j}', f'color_{j}_ja']}
            if any(values.values()):
                raise ValueError('Nonempty source palette slot outside declared size')
            unused.append(values)
        rgb_rows = [member['rgb8_from_literal'] for member in members]
        numeric_key = digest(['sRGB8-multiset', sorted(rgb_rows)])
        matches = prior.get(numeric_key, [])
        claimed_id = re.match(r'^wada-(\d+)-', row['slug'])
        claimed_id = int(claimed_id.group(1)) if claimed_id else None
        out_palettes.append({'sample_id': 'colour-website-palette-' + digest([URLS[2], snapshot['palettes.csv'], i, row['slug'], digest(row)])[:24],
                             'source_row': i, 'source_slug': row['slug'], 'source_row_sha256': digest(row),
                             'content_identity_sha256': digest([URLS[2], row['slug'], row]),
                             'source_palette_metadata_original': {k: v for k, v in row.items() if not re.match(r'^(?:hex|color)_\d', k)},
                             'members_in_source_slot_order': members, 'unused_source_slots_original': unused,
                             'unordered_srgb8_multiset_sha256': numeric_key,
                             'exact_upstream_combination_matches': matches,
                             'source_slug_claimed_wada_combination_id': claimed_id,
                             'claimed_id_is_exact_numeric_match': None if claimed_id is None else claimed_id in {r['source_combination_id'] for r in matches},
                             'new_numeric_combination_relative_to_checked_upstream': not matches,
                             'publisher_moods_era_or_history_independently_verified': False,
                             'human_preference_vote': False})
    for i, row in enumerate(colors):
        channels = rgb(row['hex'])
        flags = []
        if channels != [int(row[k]) for k in ['rgb_r', 'rgb_g', 'rgb_b']]:
            flags.append('source_hex_rgb_disagreement')
        count = len(source_name_palettes[row['name']])
        exact_count = len(source_name_hex_palettes[(row['name'], row['hex'].lower())])
        if count != int(row['palette_count']):
            flags.append('source_name_palette_count_differs_from_csv')
        out_colors.append({'sample_id': 'colour-website-color-' + digest([URLS[3], snapshot['colors.csv'], i, row['slug'], digest(row)])[:24],
                           'source_row': i, 'source_color_original': row, 'source_row_sha256': digest(row),
                           'content_identity_sha256': digest([URLS[3], row['slug'], row]),
                           'rgb8_from_source_hex': channels, 'exact_srgb8_sha256': digest(['sRGB8', channels]),
                           'observed_distinct_palettes_with_exact_name': count,
                           'observed_distinct_palettes_with_exact_name_and_hex': exact_count,
                           'same_name_different_source_hex_occurrences_present': count != exact_count,
                           'numeric_or_count_flags': flags, 'human_preference_vote': False})
    for i, row in enumerate(collections_rows):
        out_collections.append({'sample_id': 'colour-website-collection-' + digest([URLS[4], snapshot['collections.csv'], i, row['slug'], digest(row)])[:24],
                                'source_row': i, 'source_collection_original': row, 'source_row_sha256': digest(row),
                                'content_identity_sha256': digest([URLS[4], row['slug'], row]),
                                'source_palette_count_claim': int(row['palette_count']),
                                'collection_membership_available_in_this_csv': False,
                                'collection_membership_independently_verified': False, 'human_preference_vote': False})
    return out_palettes, out_colors, out_collections, sorted(all_values - {row['hex'].lower() for row in colors})


def build(cache, upstream, output):
    receipts = json.loads((cache / 'sources.json').read_text())
    if len(receipts) != len(URLS) or {r['url'] for r in receipts} != set(URLS):
        raise ValueError('Fixed snapshot URL plan differs')
    data = {}
    for r in receipts:
        raw = (cache / r['sha256']).read_bytes()
        if len(raw) != r['bytes'] or sha(raw) != r['sha256'] or len(raw) > PER_FILE:
            raise ValueError('Snapshot checksum differs')
        data[r['url']] = raw
    if sum(len(raw) for raw in data.values()) > TOTAL:
        raise ValueError('Snapshot allowance exceeded')
    data_notice = visible(data[URLS[0]])
    method_notice = visible(data[URLS[1]])
    if 'Released under CC-BY-4.0' not in data_notice or 'All site content (palette compositions, editorial descriptions, curation, layout) is released under CC-BY-4.0' not in method_notice:
        raise ValueError('Explicit dataset/content license notice differs')
    snapshot = digest(sorted((r['url'], r['sha256']) for r in receipts))
    tables, schemas = {}, {}
    for url in URLS[2:]:
        name = url.rsplit('/', 1)[-1]
        tables[name], schemas[name] = parse_csv(data[url])
    um = json.loads((upstream / 'manifest.json').read_text())
    prior_palettes = []
    for e in um['outputs']:
        raw = (upstream / e['path']).read_bytes()
        if len(raw) != e['bytes'] or sha(raw) != e['sha256']:
            raise ValueError('Prior fixed upstream output differs')
        if e['path'] == 'combinations.jsonl':
            prior_palettes = [json.loads(line) for line in raw.splitlines()]
    versions = {url.rsplit('/', 1)[-1]: sha(data[url]) for url in URLS[2:]}
    palettes, colors, collections_rows, extra_hex = derive(tables['palettes.csv'], tables['colors.csv'], tables['collections.csv'], prior_palettes, versions)
    files = {name + '.jsonl': b''.join(canonical(row) + b'\n' for row in rows)
             for name, rows in [('palettes', palettes), ('colors', colors), ('collections', collections_rows)]}
    if any(len(raw) > 2 * 1024**2 for raw in files.values()):
        raise ValueError('Small metadata output exceeds bound')
    scripts = Path(__file__).parent
    manifest = {'state': 'exact_snapshot_metadata_and_upstream_palette_reuse_verified', 'source_url': 'https://colorcombinations.org/data/',
                'source_snapshot_sha256': snapshot, 'upstream_git_revision': None,
                'version_limitation': 'The referenced public origin repository was 404; URL/content SHA snapshot identity is verified, immutable upstream Git revision is unavailable.',
                'sources': receipts, 'source_csv_columns': schemas, 'license': 'CC-BY-4.0',
                'license_url': 'https://creativecommons.org/licenses/by/4.0/', 'attribution': 'colorcombinations.org / Caslon Media, data and editorial curation; upstream digitization Matt DesLauriers, Dain M. Blodorn Kim; original colour source Sanzo Wada.',
                'prior_upstream_manifest': str(upstream / 'manifest.json'), 'prior_upstream_manifest_sha256': sha((upstream / 'manifest.json').read_bytes()),
                'upstream_source_license': 'MIT; preserved in referenced upstream derivative',
                'builder_sha256': sha(Path(__file__).read_bytes()),
                'script_sha256': {name: sha((scripts / name).read_bytes()) for name in ['distill_colour_website_metadata.py', 'collect_colour_website_metadata.py']},
                'observed_palette_records': len(palettes), 'observed_named_color_records': len(colors), 'observed_collection_metadata_records': len(collections_rows),
                'exact_upstream_palette_match_records': sum(bool(r['exact_upstream_combination_matches']) for r in palettes),
                'additional_numeric_palette_records_relative_to_upstream': sum(not r['exact_upstream_combination_matches'] for r in palettes),
                'unique_unordered_numeric_palettes': len({r['unordered_srgb8_multiset_sha256'] for r in palettes}),
                'unique_named_color_rgb8_values': len({r['exact_srgb8_sha256'] for r in colors}),
                'named_colors_with_palette_specific_hex_variation': sum(r['same_name_different_source_hex_occurrences_present'] for r in colors),
                'palette_hex_values_absent_from_named_color_table': extra_hex,
                'source_count_or_numeric_flags': dict(collections.Counter(flag for r in colors for flag in r['numeric_or_count_flags'])),
                'publisher_claims': {'palettes': 378, 'named_colors': 210, 'collections': 71, 'upstream_derived_palettes': 348, 'editorial_palettes': 30},
                'new_human_preference_votes': 0, 'new_original_materials_archived': 0, 'raw_material_counters_advanced': False,
                'images_downloaded': 0, 'model_training': 'not_performed',
                'limitations': ['Only exact numeric multiset equality is used for upstream reuse; 378 and 348 are not summed as independent palettes.',
                                'The 30 unmatched numeric combinations are additional relative to this checked upstream only; editorial origin/history/moods remain publisher claims.',
                                'Names can refer to different hex values in individual palettes. Keep each original source-slot hex and name; do not replace with a central named-color hex.',
                                'Two named records may share one exact RGB value; each name/source relationship remains separate.',
                                'Collection CSV exposes counts/keywords, not member IDs. No collection-to-palette links are invented.',
                                'No native media, archived originals, independent human preference, universal aesthetic rule, or screenshot identity is claimed.'],
                'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()} != set(files) or any((output / name).read_bytes() != raw for name, raw in files.items()):
            raise ValueError('Changed snapshot requires a new output version')
        state = 'unchanged_after_hash_and_fingerprint_verification'
    else:
        output.mkdir(parents=True)
        for name, raw in files.items():
            (output / name).write_bytes(raw)
        state = 'prepared'
    print(json.dumps({'state': state, **{key: manifest[key] for key in ['observed_palette_records', 'observed_named_color_records',
                      'observed_collection_metadata_records', 'exact_upstream_palette_match_records', 'additional_numeric_palette_records_relative_to_upstream',
                      'named_colors_with_palette_specific_hex_variation', 'source_count_or_numeric_flags']}}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['cache', 'upstream', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    build(a.cache, a.upstream, a.output)
