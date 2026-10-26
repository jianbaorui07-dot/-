#!/usr/bin/env python3
"""Index original Radix color scales and compute opaque-sRGB contrast facts."""
import argparse
import collections
import hashlib
import itertools
import json
import math
import re
import shutil
import tempfile
from pathlib import Path

from catalog_io import read_jsonl
from distill_pamela import digest, encoded, verified_output
from distill_imagereward import require_formal_package

ROOT = Path(__file__).resolve().parents[1]
BLOCK = re.compile(r'export const (\w+) = \{\n(.*?)\n\};', re.S)
ENTRY = re.compile(r'  (\w+): "([^"\n]+)",\n?')


def parse_color(value):
    if re.fullmatch(r'#[0-9a-f]{6}([0-9a-f]{2})?', value):
        channels = [int(value[i:i+2], 16)/255 for i in (1, 3, 5)]
        alpha = int(value[7:9], 16)/255 if len(value) == 9 else 1.0
        return {'color_space': 'srgb', 'encoding': 'hex_rgba' if len(value) == 9 else 'hex_rgb', 'channels': channels, 'alpha': alpha}
    rgba = re.fullmatch(r'rgba\((\d+), (\d+), (\d+), (0(?:\.\d+)?|1(?:\.0+)?)\)', value)
    if rgba and all(int(rgba[i]) <= 255 for i in (1, 2, 3)):
        return {'color_space': 'srgb', 'encoding': 'css_rgba', 'channels': [int(rgba[i])/255 for i in (1, 2, 3)], 'alpha': float(rgba[4])}
    p3 = re.fullmatch(r'color\(display-p3 ([0-9.]+) ([0-9.]+) ([0-9.]+)(?: / ([0-9.]+))?\)', value)
    if p3:
        components = [float(p3[i]) for i in (1, 2, 3)]
        alpha = float(p3[4]) if p3[4] is not None else 1.0
        if all(math.isfinite(x) and 0 <= x <= 1 for x in components+[alpha]):
            return {'color_space': 'display-p3', 'encoding': 'css_color_display_p3', 'channels': components, 'alpha': alpha}
    raise ValueError('Unsupported or invalid original color literal')


def parse_scales(text, material):
    path = material['source_path']
    if path not in ('src/light.ts', 'src/dark.ts', 'src/blackA.ts', 'src/whiteA.ts'):
        raise ValueError('Unexpected source scale file')
    if BLOCK.sub('', text).strip():
        raise ValueError('Source contains unparsed TypeScript outside literal scales')
    output, names = [], set()
    for block in BLOCK.finditer(text):
        name, body = block[1], block[2]
        if name in names:
            raise ValueError('Duplicate source export')
        names.add(name)
        match = re.fullmatch(r'([a-z]+)(Dark)?(P3)?(A)?', name)
        if not match or (bool(match[2]) != (path == 'src/dark.ts')):
            raise ValueError('Export namespace differs from source theme')
        family, _, gamut, alpha = match.groups()
        theme = 'light' if path == 'src/light.ts' else 'dark' if path == 'src/dark.ts' else 'universal_transparency'
        if ENTRY.sub('', body).strip():
            raise ValueError('Source contains unparsed scale entries')
        entries = list(ENTRY.finditer(body)); steps = []
        if len(entries) != 12:
            raise ValueError('Source scale does not contain exactly twelve steps')
        for step, entry in enumerate(entries, 1):
            token, literal = entry[1], entry[2]
            if token != family+('A' if alpha else '')+str(step):
                raise ValueError('Source scale token differs from original step order')
            color = parse_color(literal)
            if (color['color_space'] == 'display-p3') != bool(gamut):
                raise ValueError('Source color gamut differs from scale variant')
            has_alpha = ' / ' in literal if gamut else color['encoding'] != 'hex_rgb'
            # The publisher's A variants may contain implicit alpha=1 literals.
            if not alpha and has_alpha:
                raise ValueError('Source alpha syntax differs from scale variant')
            start = block.start(2)+entry.start(2); end = block.start(2)+entry.end(2)
            steps.append({'step': step, 'source_token': token, 'original_value': literal, **color,
                          'source_character_range': [start, end], 'source_line': text.count('\n', 0, start)+1})
        output.append({'scale_id': 'radix-scale-'+hashlib.sha256(encoded([material['sha256'], name]).encode()).hexdigest()[:24],
                       'source_export': name, 'family': family, 'theme': theme, 'alpha_variant': bool(alpha),
                       'color_space': 'display-p3' if gamut else 'srgb', 'steps': steps, 'material': material,
                       'publisher_step_roles': None, 'role_evidence': 'not_declared_in_archived_files',
                       'evidence_type': 'publisher_source_color_literals'})
    if not output:
        raise ValueError('No literal source scales found')
    return output


def luminance(color):
    if color['color_space'] != 'srgb' or color['alpha'] != 1:
        raise ValueError('Contrast requires opaque sRGB values without compositing')
    channels = color['channels']
    if len(channels) != 3 or any(not math.isfinite(c) or not 0 <= c <= 1 for c in channels):
        raise ValueError('Invalid sRGB channels')
    linear = [c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4 for c in channels]
    return sum(c*w for c, w in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(a, b):
    first, second = sorted((luminance(a), luminance(b)))
    return (second+0.05)/(first+0.05)


def contrast_facts(scales):
    output = []
    for scale in scales:
        if scale['alpha_variant'] or scale['color_space'] != 'srgb':
            continue
        for a, b in itertools.combinations(scale['steps'], 2):
            ratio = contrast(a, b)
            output.append({'scale_id': scale['scale_id'], 'source_export': scale['source_export'], 'theme': scale['theme'],
                           'steps': [a['step'], b['step']], 'source_tokens': [a['source_token'], b['source_token']],
                           'original_values': [a['original_value'], b['original_value']], 'contrast_ratio': ratio,
                           'ratio_at_least_3': ratio >= 3, 'ratio_at_least_4_5': ratio >= 4.5, 'ratio_at_least_7': ratio >= 7,
                           'evidence_type': 'computed_from_opaque_source_srgb', 'human_preference_vote': False})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata-cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT/'catalog/distilled/radix-colors')
    args = parser.parse_args()
    catalog = ROOT/'catalog/color-design/interface-palettes/radix-colors.jsonl'
    version_path = ROOT/'intake/discovery/20261026-radix-archived-version.json'
    version = json.loads(version_path.read_text())
    assets, packages = {}, {}
    for record in read_jsonl(catalog):
        for asset in record['assets']:
            if asset['source_path'] in assets:
                raise ValueError('Duplicate source asset')
            assets[asset['source_path']] = asset
            if asset['archive'] not in packages:
                packages[asset['archive']] = json.loads((ROOT/'catalog/packages'/(asset['archive']+'.json')).read_text())
            require_formal_package(asset, packages[asset['archive']])
    if {f['path'] for f in version['files']} != set(assets):
        raise ValueError('Source revision does not cover formal palette files')
    for spec in version['files']:
        data = (args.metadata_cache/spec['path']).read_bytes(); asset = assets[spec['path']]
        if (len(data) != spec['bytes'] or len(data) != asset['bytes'] or hashlib.sha256(data).hexdigest() != spec['sha256']
                or spec['sha256'] != asset['sha256'] or hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest() != spec['git_blob']):
            raise ValueError('Source color file differs from fixed source revision or archived content')
    inputs = {'catalog': digest(catalog), 'source_version': digest(version_path), 'builder': digest(Path(__file__)),
              'material_gate': digest(Path(__file__).with_name('distill_imagereward.py')),
              'verification_helper': digest(Path(__file__).with_name('distill_pamela.py')),
              'packages': {name: hashlib.sha256(encoded(p).encode()).hexdigest() for name, p in sorted(packages.items())}}
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        saved = json.loads((args.output/'manifest.json').read_text())
        if saved['input_fingerprint'] != fingerprint:
            raise ValueError('Inputs changed; use a new output directory')
        for entry in saved['outputs']:
            verified_output(args.output, entry)
        print(encoded({'state': 'unchanged', 'summary': saved['summary']})); return
    scales = []
    for path in ('src/light.ts', 'src/dark.ts', 'src/blackA.ts', 'src/whiteA.ts'):
        scales.extend(parse_scales((args.metadata_cache/path).read_text(), assets[path]))
    facts = contrast_facts(scales)
    summary = {'source_files_verified': len(assets), 'named_color_scales': len(scales), 'original_color_steps': sum(len(s['steps']) for s in scales),
               'scales_by_theme': dict(collections.Counter(s['theme'] for s in scales)),
               'scales_by_color_space': dict(collections.Counter(s['color_space'] for s in scales)),
               'alpha_scales_preserved': sum(s['alpha_variant'] for s in scales),
               'alpha_variant_steps_with_implicit_opaque_alpha': sum(s['alpha_variant'] and step['alpha'] == 1 and (step['encoding'] == 'hex_rgb' or (step['color_space'] == 'display-p3' and ' / ' not in step['original_value'])) for s in scales for step in s['steps']),
               'opaque_srgb_pair_contrast_facts': len(facts), 'human_preference_labels_created': 0,
               'new_raw_material_files': 0, 'publisher_step_roles_inferred': 0}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(args.output.parent).free < 6*1024**3 + 8*1024**2:
        raise RuntimeError('Cloud free-disk reserve reached')
    with tempfile.TemporaryDirectory(prefix='.radix-knowledge-', dir=args.output.parent) as directory:
        stage = Path(directory)/'verified'; stage.mkdir()
        for name, rows in (('color-scales', scales), ('opaque-srgb-contrast', facts)):
            (stage/(name+'.jsonl')).write_text(''.join(encoded(r)+'\n' for r in rows), encoding='utf-8')
        for source, target in (('LICENSE', 'SOURCE_LICENSE.txt'), ('README.md', 'SOURCE_README.md')):
            shutil.copyfile(args.metadata_cache/source, stage/target)
        outputs = [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': digest(p)} for p in sorted(stage.iterdir())]
        manifest = {'state': 'source_color_knowledge_prepared', 'input_fingerprint': fingerprint, 'inputs': inputs,
                    'source_repo': version['source_repo'], 'source_revision': version['revision'], 'summary': summary,
                    'outputs': outputs, 'license': 'MIT', 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
                    'contrast_formula': {'reference': 'https://www.w3.org/TR/WCAG22/#dfn-relative-luminance', 'srgb_linear_breakpoint': 0.04045,
                                         'linear_weights': [0.2126, 0.7152, 0.0722], 'ratio': '(max(L1,L2)+0.05)/(min(L1,L2)+0.05)',
                                         'rounding_before_threshold_comparison': False},
                    'limitations': ['Original values, source export namespace and token names are kept separately; identical tokens in dark/light exports are not collapsed.',
                        'Display-P3 and alpha scales are preserved without gamut conversion or an assumed compositing background; no sRGB contrast is assigned to them.',
                        'Computed ratios describe opaque color pairs only. They do not establish general accessibility, readable font sizes, semantic UI roles, aesthetic quality or human preference.',
                        'The archived source README does not document per-step usage roles; none are invented or derived from scale order.',
                        'Source files were rehydrated and match formal archive hashes. Original material archive bytes were not re-downloaded.']}
        (stage/'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n')
        stage.rename(args.output)
    print(encoded({'state': 'source_color_knowledge_prepared', 'summary': summary}))


if __name__ == '__main__':
    main()
