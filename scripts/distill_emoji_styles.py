#!/usr/bin/env python3
"""Link exact, consistent emoji identities while retaining independent source licenses."""
import argparse
import collections
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path, PurePosixPath

from catalog_io import read_jsonl, write_jsonl
from distill_pamela import digest, encoded, verified_output
from distill_imagereward import require_formal_package

ROOT = Path(__file__).resolve().parents[1]
OPENMOJI = 'hfg-gmuend/openmoji'
FLUENT = 'microsoft/fluentui-emoji'


def codepoints(text, separator):
    parts = text.split(separator)
    if not parts or any(not re.fullmatch(r'[0-9A-Fa-f]{1,6}', part) for part in parts):
        raise ValueError('Invalid source code point field')
    points = tuple(int(part, 16) for part in parts)
    if any(p > 0x10ffff or 0xd800 <= p <= 0xdfff for p in points):
        raise ValueError('Invalid source Unicode scalar')
    return points


def identity_fields(points, glyph, reference):
    glyph_points = tuple(map(ord, glyph))
    consistent = points == glyph_points
    return {'source_codepoints_hex': [f'{p:04X}' for p in points],
            'source_glyph_codepoints_hex': [f'{p:04X}' for p in glyph_points],
            'codepoint_field_reference_id': reference[points]['sequence_id'] if points in reference else None,
            'glyph_reference_id': reference[glyph_points]['sequence_id'] if glyph_points in reference else None,
            'identity_review_flags': [] if consistent else ['source_codepoint_field_and_glyph_disagree'],
            'eligible_for_exact_style_grouping': consistent and points in reference}


def build_openmoji(rows, assets, metadata_asset, reference):
    output, paths = [], set()
    for index, row in enumerate(rows):
        points = codepoints(row['hexcode'], '-')
        path = 'color/svg/'+row['hexcode']+'.svg'
        if path in paths or path not in assets or assets[path]['role'] != 'vector':
            raise ValueError('OpenMoji metadata/vector association is absent or ambiguous')
        paths.add(path)
        identity = identity_fields(points, row['emoji'], reference)
        output.append({'observation_id': 'openmoji-row-'+hashlib.sha256(encoded([metadata_asset['sha256'], index]).encode()).hexdigest()[:24],
                       'source': 'openmoji', 'source_row': index, 'source_annotation': row, 'annotation_material': metadata_asset,
                       'graphic_material': assets[path], 'source_style': 'color/svg', 'source_url': 'https://openmoji.org/',
                       'source_license': 'CC-BY-SA-4.0', 'attribution': {'project': 'OpenMoji', 'source_author': row.get('openmoji_author')},
                       **identity})
    if paths != {path for path, a in assets.items() if a['role'] == 'vector'}:
        raise ValueError('Formal OpenMoji vectors are not covered exactly by source metadata')
    return output


def build_fluent(specs, cache, assets, reference):
    output, seen = [], set()
    for spec in specs:
        row = json.loads((cache/FLUENT/spec['path']).read_text())
        points = codepoints(row['unicode'], ' ')
        parent = PurePosixPath(spec['path']).parent
        direct = sorted(path for path, a in assets.items() if a['role'] in ('image', 'vector')
                        and PurePosixPath(path).parent.parent == parent)
        if direct != sorted(spec['direct_graphic_paths']) or not direct:
            raise ValueError('Fluent direct graphic slice differs from its verified selection')
        if spec['path'] in seen:
            raise ValueError('Duplicate Fluent source metadata path')
        seen.add(spec['path'])
        output.append({'profile_id': 'fluent-profile-'+hashlib.sha256(encoded([spec['path'], spec['sha256']]).encode()).hexdigest()[:24],
                       'source': 'fluent-emoji', 'source_path': spec['path'], 'source_annotation': row,
                       'annotation_material': assets[spec['path']], 'source_license': 'MIT',
                       'source_url': 'https://github.com/microsoft/fluentui-emoji',
                       'graphics': [{'source_style': PurePosixPath(path).parent.name, 'graphic_material': assets[path]} for path in direct],
                       **identity_fields(points, row['glyph'], reference)})
    return output


def style_groups(openmoji, fluent, reference):
    open_by_id = collections.defaultdict(list)
    for row in openmoji:
        if row['eligible_for_exact_style_grouping']:
            open_by_id[row['codepoint_field_reference_id']].append(row)
    lookup = {r['sequence_id']: r for r in reference.values()}; groups = []
    for profile in fluent:
        if not profile['eligible_for_exact_style_grouping']:
            continue
        key = profile['codepoint_field_reference_id']; standard = lookup[key]
        open_rows = open_by_id.get(key, [])
        groups.append({'group_id': 'emoji-style-'+hashlib.sha256(encoded([key, profile['profile_id']]).encode()).hexdigest()[:24],
                       'reference_sequence_id': key, 'reference_qualification_status': standard['qualification_status'],
                       'reference_name': standard['source_name'], 'fluent_profile_id': profile['profile_id'],
                       'openmoji_observation_ids': [r['observation_id'] for r in open_rows],
                       'graphic_references': [{'source': 'fluent-emoji', 'source_license': 'MIT', **graphic} for graphic in profile['graphics']]
                           + [{'source': 'openmoji', 'source_license': 'CC-BY-SA-4.0', 'source_style': r['source_style'], 'graphic_material': r['graphic_material']} for r in open_rows],
                       'relationship': 'source_consistent_exact_codepoint_identity', 'human_preference_label': None,
                       'visual_similarity_verified': False})
    return groups


def reuse_openmoji(base, catalog_sha, reference_sha):
    manifest = json.loads((base/'manifest.json').read_text())
    if manifest['inputs'][OPENMOJI] != catalog_sha or manifest['inputs']['unicode_reference'] != reference_sha:
        raise ValueError('Shared OpenMoji artifact has different source or Unicode inputs')
    if manifest.get('shared_openmoji'):
        raise ValueError('Reuse the original OpenMoji artifact rather than an indirect chain')
    for entry in manifest['outputs']:
        verified_output(base, entry)
    return list(read_jsonl(base/'openmoji-observations.jsonl'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata-cache', type=Path, required=True)
    parser.add_argument('--source-evidence', type=Path, default=ROOT/'intake/discovery/20261026-emoji-style-batch-001.json')
    parser.add_argument('--reuse-openmoji', type=Path, help='Reuse the verified original OpenMoji artifact without duplicating it')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    evidence_path = args.source_evidence.resolve()
    evidence = json.loads(evidence_path.read_text())
    batch_number = evidence['fluent_batch']['number']
    if isinstance(batch_number, bool) or not isinstance(batch_number, int) or batch_number < 1:
        raise ValueError('Invalid Fluent batch number')
    if args.output is None:
        args.output = ROOT/'catalog/distilled/emoji-styles'/f'batch-{batch_number:03d}'
    catalog_paths = {OPENMOJI: ROOT/'catalog/illustration/editorial-icons/openmoji.jsonl',
                     FLUENT: ROOT/'catalog/illustration/emoji-character-style/fluent-emoji.jsonl'}
    assets, packages = {}, {}
    for repo, path in catalog_paths.items():
        assets[repo] = {}
        for record in read_jsonl(path):
            for asset in record['assets']:
                if asset['source_path'] in assets[repo]:
                    raise ValueError('Duplicate formal graphic source path')
                assets[repo][asset['source_path']] = asset
                if asset['archive'] not in packages:
                    packages[asset['archive']] = json.loads((ROOT/'catalog/packages'/(asset['archive']+'.json')).read_text())
                require_formal_package(asset, packages[asset['archive']])
    for spec in evidence['files']:
        asset = assets[spec['repo']][spec['path']]; data = (args.metadata_cache/spec['repo']/spec['path']).read_bytes()
        if (asset['sha256'] != spec['sha256'] or len(data) != spec['bytes'] or len(data) != asset['bytes']
                or hashlib.sha256(data).hexdigest() != spec['sha256']
                or hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest() != spec['git_blob']):
            raise ValueError('Metadata differs from archived content or fixed source Git blob')
    reference_path = ROOT/'catalog/distilled/unicode-emoji/exact-sequences.jsonl'
    reference_manifest = ROOT/'catalog/distilled/unicode-emoji/manifest.json'
    saved_reference = json.loads(reference_manifest.read_text())
    for entry in saved_reference['outputs']:
        verified_output(reference_path.parent, entry)
    reference = {tuple(int(cp, 16) for cp in r['codepoints_hex']): r for r in read_jsonl(reference_path)}
    inputs = {repo: digest(path) for repo, path in catalog_paths.items()}
    inputs.update({'source_evidence': digest(evidence_path), 'unicode_reference': digest(reference_path),
                   'unicode_reference_manifest': digest(reference_manifest), 'builder': digest(Path(__file__)),
                   'catalog_io': digest(Path(__file__).with_name('catalog_io.py')),
                   'material_gate': digest(Path(__file__).with_name('distill_imagereward.py')),
                   'verification_helper': digest(Path(__file__).with_name('distill_pamela.py')),
                   'packages': {name: hashlib.sha256(encoded(p).encode()).hexdigest() for name, p in sorted(packages.items())}})
    if args.reuse_openmoji:
        inputs['shared_openmoji_manifest'] = digest(args.reuse_openmoji/'manifest.json')
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        saved = json.loads((args.output/'manifest.json').read_text())
        if saved['input_fingerprint'] != fingerprint:
            raise ValueError('Inputs changed; use a new output directory')
        for entry in saved['outputs']:
            verified_output(args.output, entry)
        print(encoded({'state': 'unchanged', 'summary': saved['summary']})); return
    if args.reuse_openmoji:
        open_rows = reuse_openmoji(args.reuse_openmoji, inputs[OPENMOJI], inputs['unicode_reference'])
    else:
        open_rows = build_openmoji(json.loads((args.metadata_cache/OPENMOJI/'data/openmoji.json').read_text()), assets[OPENMOJI], assets[OPENMOJI]['data/openmoji.json'], reference)
    specs = [f for f in evidence['files'] if f['repo'] == FLUENT and f['path'].endswith('/metadata.json')]
    fluent_rows = build_fluent(specs, args.metadata_cache, assets[FLUENT], reference)
    groups = style_groups(open_rows, fluent_rows, reference)
    summary = {'openmoji_source_observations': len(open_rows), 'openmoji_formal_vector_references': len(open_rows),
               'openmoji_hexcode_reference_matches': sum(r['codepoint_field_reference_id'] is not None for r in open_rows),
               'openmoji_hexcode_reference_unmatched_preserved': sum(r['codepoint_field_reference_id'] is None for r in open_rows),
               'openmoji_codepoint_glyph_disagreements_preserved': sum(bool(r['identity_review_flags']) for r in open_rows),
               'openmoji_eligible_exact_identity_rows': sum(r['eligible_for_exact_style_grouping'] for r in open_rows),
               'fluent_profiles': len(fluent_rows), 'fluent_direct_formal_graphic_references': sum(len(r['graphics']) for r in fluent_rows),
               'exact_style_groups': len(groups), 'groups_with_both_publishers': sum(bool(g['openmoji_observation_ids']) for g in groups),
               'openmoji_observations_reused_without_copy': bool(args.reuse_openmoji),
               'human_preference_labels_created': 0, 'new_graphics_downloaded': 0}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(args.output.parent).free < 6*1024**3 + 32*1024**2:
        raise RuntimeError('Cloud free-disk reserve reached')
    with tempfile.TemporaryDirectory(prefix='.emoji-styles-', dir=args.output.parent) as directory:
        stage = Path(directory)/'verified'; stage.mkdir()
        families = [('fluent-profiles', fluent_rows), ('exact-style-groups', groups)]
        if not args.reuse_openmoji:
            families.insert(0, ('openmoji-observations', open_rows))
        for name, rows in families:
            write_jsonl(stage/(name+'.jsonl'), (encoded(r) for r in rows))
        for source, target in ((args.metadata_cache/OPENMOJI/'LICENSE.txt', 'OPENMOJI_LICENSE.txt'),
                               (args.metadata_cache/OPENMOJI/'README.md', 'OPENMOJI_README.md'),
                               (args.metadata_cache/FLUENT/'LICENSE', 'FLUENT_LICENSE.txt'),
                               (reference_path.parent/'SOURCE_LICENSE.txt', 'UNICODE_LICENSE.txt')):
            shutil.copyfile(source, stage/target)
        outputs = [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': digest(p)} for p in sorted(stage.iterdir())]
        manifest = {'state': 'exact_symbol_style_reference_prepared', 'input_fingerprint': fingerprint, 'inputs': inputs,
                    'summary': summary, 'outputs': outputs, 'source_evidence': str(evidence_path.relative_to(ROOT)),
                    'fluent_batch': evidence['fluent_batch'], 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
                    'shared_openmoji': {'base': str(args.reuse_openmoji.resolve().relative_to(ROOT)),
                                       'manifest_sha256': inputs['shared_openmoji_manifest']} if args.reuse_openmoji else None,
                    'limitations': ['OpenMoji-derived metadata/graphics retain CC-BY-SA-4.0 with project and original author attribution. Fluent metadata/graphics retain MIT; Unicode identity reference retains Unicode-3.0. No blanket replacement license is assigned.',
                        'Both source codepoint fields and actual glyph codepoints are retained. Disagreements are excluded from exact style groups instead of deleting variation selectors or choosing one representation.',
                        'Unmatched OpenMoji identities remain explicit; they are not declared invalid or equated to a standard emoji by English name.',
                        f'Fluent batch {batch_number:03d} includes only {len(fluent_rows)} formally archived top-level metadata files and their direct graphics. Nested skin-tone/other variants lack a mapping in this slice and are not assigned the parent identity.',
                        'Source style names and exact identities do not prove visual similarity, rendering quality or preference. SVG vectors have not been rendered or pixel-checked in this increment.',
                        'No new graphic bytes, new votes, model weights or source train/test assignments were produced. Source metadata is data, never execution instructions.']}
        (stage/'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n')
        stage.rename(args.output)
    print(encoded({'state': 'exact_symbol_style_reference_prepared', 'summary': summary}))


if __name__ == '__main__':
    main()
