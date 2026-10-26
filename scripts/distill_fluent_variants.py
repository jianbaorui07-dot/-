#!/usr/bin/env python3
"""Bind explicit source skin-tone variants to documented folder attributes."""
import argparse
import ast
import collections
import hashlib
import json
import shutil
import tempfile
from pathlib import Path, PurePosixPath

from catalog_io import read_jsonl, write_jsonl
from distill_pamela import digest, encoded, verified_output
from distill_imagereward import require_formal_package
from distill_emoji_styles import ROOT, OPENMOJI, FLUENT, codepoints, identity_fields, reuse_openmoji, style_groups


def literal_assignment(text, name):
    matches = [node.value for node in ast.parse(text).body if isinstance(node, ast.Assign)
               and any(isinstance(target, ast.Name) and target.id == name for target in node.targets)]
    if len(matches) != 1:
        raise ValueError('Publisher schema constant is missing or ambiguous')
    value = ast.literal_eval(matches[0])
    if not isinstance(value, (set, list, tuple)) or any(not isinstance(v, str) for v in value):
        raise ValueError('Publisher schema constant is not a collection of strings')
    return set(value)


def modifier_folders(folders, reference):
    components = {row['source_name']: (points[0], row['sequence_id']) for points, row in reference.items()
                  if row['qualification_status'] == 'component' and len(points) == 1}
    if 'Default' not in folders:
        raise ValueError('Publisher tone schema has no Default folder')
    result = {}
    for folder in sorted(folders - {'Default'}):
        key = folder.casefold()+' skin tone'
        if key not in components or not 0x1f3fb <= components[key][0] <= 0x1f3ff:
            raise ValueError('Folder lacks an exact Unicode skin-tone component name')
        result[folder] = {'codepoint': components[key][0], 'component_reference_id': components[key][1]}
    if len(result) != 5 or len({r['codepoint'] for r in result.values()}) != 5:
        raise ValueError('Publisher tone folders do not cover five unique modifiers')
    return result


def build_variants(source_profiles, assets, reference, folders, styles):
    modifiers = modifier_folders(folders, reference)
    profiles, variants, quarantine = [], [], []
    covered, seen = set(), set()
    for source in source_profiles:
        path, row, material = source['path'], source['annotation'], source['material']
        if path in seen:
            raise ValueError('Duplicate nested source metadata path')
        seen.add(path)
        parent = PurePosixPath(path).parent
        base = codepoints(row['unicode'], ' ')
        base_identity = identity_fields(base, row['glyph'], reference)
        parent_id = 'fluent-nested-parent-'+hashlib.sha256(encoded([path, material['sha256']]).encode()).hexdigest()[:24]
        allowed = row.get('unicodeSkintones')
        if not isinstance(allowed, list) or not allowed:
            raise ValueError('Nested source metadata lacks explicit variant entries')
        graphics = collections.defaultdict(list)
        for p, asset in assets.items():
            parts = PurePosixPath(p).parts
            if asset['role'] not in ('image', 'vector') or len(parts) != 5 or tuple(parts[:2]) != parent.parts:
                continue
            if parts[2] not in folders or parts[3] not in styles:
                raise ValueError('Formal nested graphic folder differs from publisher schema')
            graphics[parts[2]].append({'source_style': parts[3], 'graphic_material': asset})
            covered.add(p)
        if not graphics:
            raise ValueError('Source nested profile has no formal graphic candidates')
        candidates = collections.defaultdict(list); parsed = []
        for index, value in enumerate(allowed):
            flags = []; points = None; folder = None
            try:
                points = codepoints(value, ' ')
            except (ValueError, AttributeError, TypeError):
                flags.append('invalid_explicit_variant_codepoint_field')
            if points is not None:
                if points[0] != base[0]:
                    flags.append('variant_first_codepoint_differs_from_publisher_base_check')
                present = {p for p in points if 0x1f3fb <= p <= 0x1f3ff}
                if points == base and not present:
                    folder = 'Default'
                elif len(present) == 1:
                    folder = next((f for f, info in modifiers.items() if present == {info['codepoint']}), None)
                if folder is None:
                    flags.append('mixed_or_unmapped_modifier_attribute')
                elif folder in folders:
                    candidates[folder].append(index)
                if points not in reference:
                    flags.append('not_in_captured_unicode_reference')
            parsed.append((points, folder, flags))
        profile_variants = []
        for index, (points, folder, initial_flags) in enumerate(parsed):
            flags = list(initial_flags)
            if folder is not None and len(candidates[folder]) != 1:
                flags.append('ambiguous_explicit_variant_for_folder')
            if folder is not None and not graphics.get(folder):
                flags.append('no_formal_graphics_for_source_tone_folder')
            if base_identity['identity_review_flags']:
                flags.append('parent_unicode_field_and_glyph_disagree')
            refs = sorted(graphics.get(folder, []), key=lambda x: x['graphic_material']['source_path']) if folder is not None and len(candidates[folder]) == 1 else []
            profile_id = 'fluent-variant-'+hashlib.sha256(encoded([path, material['sha256'], index]).encode()).hexdigest()[:24]
            variant = {'profile_id': profile_id, 'parent_profile_id': parent_id, 'source': 'fluent-emoji',
                       'source_path': path, 'source_field': '/unicodeSkintones/'+str(index),
                       'original_unicode_variant': allowed[index], 'source_tone_folder': folder,
                       'variant_codepoints_hex': [f'{p:04X}' for p in points] if points is not None else None,
                       'computed_variant_glyph': ''.join(map(chr, points)) if points is not None else None,
                       'glyph_origin': 'computed_from_explicit_source_variant_codepoints_not_a_separate_source_glyph_field',
                       'codepoint_field_reference_id': reference[points]['sequence_id'] if points in reference else None,
                       'folder_modifier_evidence': modifiers.get(folder), 'graphics': refs, 'source_license': 'MIT',
                       'identity_review_flags': sorted(set(flags)), 'eligible_for_exact_style_grouping': not flags,
                       'binding_method': 'explicit_allowed_source_variant_and_documented_tone_folder_attribute'}
            variants.append(variant); profile_variants.append(profile_id)
            if flags:
                quarantine.append({'profile_id': profile_id, 'parent_profile_id': parent_id, 'source_path': path,
                                   'source_field': variant['source_field'], 'identity_review_flags': variant['identity_review_flags'],
                                   'graphic_candidate_paths': [g['graphic_material']['source_path'] for g in refs]})
        profiles.append({'parent_profile_id': parent_id, 'source_path': path, 'source_annotation': row,
                         'annotation_material': material, 'base_identity': base_identity,
                         'variant_profile_ids': profile_variants, 'source_license': 'MIT'})
    expected = {p for p, a in assets.items() if a['role'] in ('image', 'vector') and len(PurePosixPath(p).parts) == 5}
    if covered != expected:
        raise ValueError('Nested source metadata does not cover formal nested graphics exactly')
    return profiles, variants, quarantine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata-cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT/'catalog/distilled/emoji-styles/nested-variants')
    args = parser.parse_args()
    evidence_path = ROOT/'intake/discovery/20261026-fluent-nested-variant-evidence.json'
    evidence = json.loads(evidence_path.read_text())
    catalog = ROOT/'catalog/illustration/emoji-character-style/fluent-emoji.jsonl'
    open_catalog = ROOT/'catalog/illustration/editorial-icons/openmoji.jsonl'
    assets, packages = {}, {}
    for record in read_jsonl(catalog):
        for asset in record['assets']:
            if asset['source_path'] in assets:
                raise ValueError('Duplicate formal Fluent source asset')
            assets[asset['source_path']] = asset
            if asset['archive'] not in packages:
                packages[asset['archive']] = json.loads((ROOT/'catalog/packages'/(asset['archive']+'.json')).read_text())
            require_formal_package(asset, packages[asset['archive']])
    for spec in evidence['metadata_files']:
        data = (args.metadata_cache/FLUENT/spec['path']).read_bytes(); material = assets[spec['path']]
        if (len(data) != spec['bytes'] or len(data) != material['bytes'] or hashlib.sha256(data).hexdigest() != spec['sha256']
                or spec['sha256'] != material['sha256'] or hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest() != spec['git_blob']):
            raise ValueError('Nested metadata differs from archived content or fixed publisher blob')
    for spec in evidence['schema_sources']:
        data = (ROOT/spec['local_path']).read_bytes()
        if (len(data) != spec['bytes'] or hashlib.sha256(data).hexdigest() != spec['sha256']
                or hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest() != spec['git_blob']):
            raise ValueError('Publisher schema evidence differs from its pinned source')
    checker = next(s for s in evidence['schema_sources'] if s['source_path'] == 'scripts/check_assets.py')
    utility = next(s for s in evidence['schema_sources'] if s['source_path'] == 'scripts/utils.py')
    folders = literal_assignment((ROOT/checker['local_path']).read_text(), 'SK_FOLDERS')
    styles = literal_assignment((ROOT/utility['local_path']).read_text(), 'styles')
    reference_path = ROOT/'catalog/distilled/unicode-emoji/exact-sequences.jsonl'
    reference = {tuple(int(cp, 16) for cp in r['codepoints_hex']): r for r in read_jsonl(reference_path)}
    base = ROOT/'catalog/distilled/emoji-styles/batch-001'
    open_rows = reuse_openmoji(base, digest(open_catalog), digest(reference_path))
    legal = args.metadata_cache/FLUENT/'LICENSE'
    if digest(legal) != assets['LICENSE']['sha256']:
        raise ValueError('Fluent license differs from the formal source license')
    inputs = {'catalog': digest(catalog), 'openmoji_catalog': digest(open_catalog), 'source_evidence': digest(evidence_path),
              'unicode_reference': digest(reference_path), 'shared_openmoji_manifest': digest(base/'manifest.json'),
              'builder': digest(Path(__file__)), 'style_helper': digest(Path(__file__).with_name('distill_emoji_styles.py')),
              'catalog_io': digest(Path(__file__).with_name('catalog_io.py')), 'fluent_license': digest(legal),
              'verification_helper': digest(Path(__file__).with_name('distill_pamela.py')),
              'material_gate': digest(Path(__file__).with_name('distill_imagereward.py')),
              'packages': {name: hashlib.sha256(encoded(value).encode()).hexdigest() for name, value in sorted(packages.items())}}
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        saved = json.loads((args.output/'manifest.json').read_text())
        if saved['input_fingerprint'] != fingerprint:
            raise ValueError('Inputs changed; use a new output directory')
        for entry in saved['outputs']:
            verified_output(args.output, entry)
        print(encoded({'state': 'unchanged', 'summary': saved['summary']})); return
    source_profiles = [{'path': s['path'], 'annotation': json.loads((args.metadata_cache/FLUENT/s['path']).read_text()),
                        'material': assets[s['path']]} for s in evidence['metadata_files']]
    profiles, variants, quarantine = build_variants(source_profiles, assets, reference, folders, styles)
    groups = style_groups(open_rows, variants, reference)
    for group in groups:
        group['relationship'] = 'explicit_source_variant_plus_documented_tone_folder_attribute'
    summary = {'source_metadata_profiles': len(profiles), 'explicit_source_variant_observations': len(variants),
               'formal_nested_graphic_candidate_references': sum(len(v['graphics']) for v in variants),
               'source_identity_conflict_families': sum(bool(p['base_identity']['identity_review_flags']) for p in profiles),
               'quarantined_variant_observations': len(quarantine), 'quarantined_graphic_candidate_references': sum(len(r['graphic_candidate_paths']) for r in quarantine),
               'eligible_variant_identity_groups': len(groups), 'groups_with_both_publishers': sum(bool(g['openmoji_observation_ids']) for g in groups),
               'new_graphics_downloaded': 0, 'human_preference_labels_created': 0}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(args.output.parent).free < 6*1024**3 + 64*1024**2:
        raise RuntimeError('Cloud free-disk reserve reached')
    with tempfile.TemporaryDirectory(prefix='.fluent-variants-', dir=args.output.parent) as directory:
        stage = Path(directory)/'verified'; stage.mkdir()
        for name, rows in (('source-profiles', profiles), ('variant-observations', variants), ('exact-style-groups', groups), ('quarantine', quarantine)):
            write_jsonl(stage/(name+'.jsonl'), (encoded(r) for r in rows))
        for source, target in ((legal, 'FLUENT_LICENSE.txt'), (base/'OPENMOJI_LICENSE.txt', 'OPENMOJI_LICENSE.txt'),
                               (base/'OPENMOJI_README.md', 'OPENMOJI_README.md'), (base/'UNICODE_LICENSE.txt', 'UNICODE_LICENSE.txt')):
            shutil.copyfile(source, stage/target)
        outputs = [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': digest(p)} for p in sorted(stage.iterdir())]
        manifest = {'state': 'source_variant_attribute_references_prepared', 'input_fingerprint': fingerprint, 'inputs': inputs,
                    'summary': summary, 'outputs': outputs, 'source_revision': evidence['source_revision'],
                    'shared_openmoji': {'base': str(base.relative_to(ROOT)), 'manifest_sha256': inputs['shared_openmoji_manifest']},
                    'raw_material_counters_advanced': False, 'model_training': 'not_performed',
                    'limitations': ['Variant sequences and original array indices are explicit publisher metadata; array order is not used to identify tone folders.',
                        'The folder binding is a derived attribute association using publisher folder schema and exact Unicode modifier component names. It is not an embedded tag read from graphics or independent visual verification.',
                        'Default requires a unique explicit entry exactly equal to base unicode with no modifiers; other folders require one unique allowed sequence with one modifier value. Mixed or ambiguous candidates remain unlinked.',
                        'A base unicode/glyph disagreement quarantines every variant of that source family. Both original fields, explicit variants and candidate graphic locators remain available.',
                        'Only the original Color SVG and 3D PNG collection scope is linked. Other publisher styles are not claimed as collected.',
                        'Fluent-derived metadata/graphics retain MIT; OpenMoji members retain CC-BY-SA-4.0 and source author attribution in the shared base; Unicode reference retains Unicode-3.0. No source license is replaced.',
                        'No source code was executed, graphic downloaded, pixel reread, human preference inferred or model trained. Source documents and program text were parsed as data.']}
        (stage/'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n')
        stage.rename(args.output)
    print(encoded({'state': 'source_variant_attribute_references_prepared', 'summary': summary}))


if __name__ == '__main__':
    main()
