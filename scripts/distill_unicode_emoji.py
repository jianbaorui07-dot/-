#!/usr/bin/env python3
"""Prepare exact symbol identity references from a pinned Unicode test-data snapshot."""
import argparse
import collections
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path

from distill_pamela import digest, encoded, verified_output

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {'fully-qualified', 'minimally-qualified', 'unqualified', 'component'}
ENTRY = re.compile(r'([0-9A-F ]+);\s*([a-z-]+)\s*#\s*(\S+) E([0-9.]+) (.+)')


def parse_test_data(text, source_sha, expected_version):
    rows, group, subgroup, seen, counts = [], None, None, set(), {}
    version = None; eof = False
    for line_number, line in enumerate(text.splitlines(), 1):
        if line.startswith('# Version: '):
            if version is not None:
                raise ValueError('Duplicate Unicode source version header')
            version = line.removeprefix('# Version: ')
        elif line.startswith('# group: '):
            group = line.removeprefix('# group: '); subgroup = None
        elif line.startswith('# subgroup: '):
            subgroup = line.removeprefix('# subgroup: ')
        elif line == '#EOF':
            eof = True
        elif re.fullmatch(r'# ([a-z-]+) : ([0-9]+)', line):
            status, count = line[2:].split(' : ')
            if status in counts:
                raise ValueError('Duplicate Unicode footer count')
            counts[status] = int(count)
        elif not line or line.startswith('#'):
            continue
        else:
            match = ENTRY.fullmatch(line)
            if not match or not group or not subgroup or eof:
                raise ValueError('Unparsed Unicode row or missing source group')
            codepoints, status, glyph, introduced, name = match.groups()
            if status not in STATUSES:
                raise ValueError('Unknown source qualification status')
            tokens = codepoints.split(); sequence = tuple(int(token, 16) for token in tokens)
            if any(cp > 0x10ffff or 0xd800 <= cp <= 0xdfff for cp in sequence):
                raise ValueError('Invalid Unicode scalar value')
            if glyph != ''.join(chr(cp) for cp in sequence):
                raise ValueError('Source glyph differs from its exact code point sequence')
            if sequence in seen:
                raise ValueError('Duplicate exact code point sequence')
            seen.add(sequence)
            rows.append({'sequence_id': 'unicode-emoji-'+'-'.join(tokens),
                         'snapshot_row_id': 'unicode-row-'+hashlib.sha256(encoded([source_sha, line_number]).encode()).hexdigest()[:24],
                         'source_line': line_number, 'original_line': line, 'codepoints_hex': tokens,
                         'source_glyph': glyph, 'qualification_status': status,
                         'source_introduced_emoji_version': introduced, 'source_name': name,
                         'source_group': group, 'source_subgroup': subgroup,
                         'contains_zwj': 0x200d in sequence, 'contains_vs15': 0xfe0e in sequence,
                         'contains_vs16': 0xfe0f in sequence, 'contains_skin_tone_modifier': any(0x1f3fb <= cp <= 0x1f3ff for cp in sequence),
                         'usage': 'exact_symbol_identity_reference', 'aesthetic_preference_label': None})
    observed = dict(collections.Counter(r['qualification_status'] for r in rows))
    if version != expected_version or not eof or set(counts) != STATUSES or {s: observed.get(s, 0) for s in STATUSES} != counts:
        raise ValueError('Unicode version, EOF or complete footer counts differ from the source rows')
    summary = {'exact_sequences': len(rows), 'source_status_counts': observed,
               'source_groups': len({r['source_group'] for r in rows}), 'source_subgroups': len({(r['source_group'], r['source_subgroup']) for r in rows}),
               'rows_containing_zwj': sum(r['contains_zwj'] for r in rows), 'rows_containing_vs16': sum(r['contains_vs16'] for r in rows),
               'rows_containing_skin_tone_modifier': sum(r['contains_skin_tone_modifier'] for r in rows),
               'codepoint_sequences_normalized_or_collapsed': 0, 'human_preference_labels_created': 0, 'image_files_downloaded': 0}
    return rows, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'catalog/distilled/unicode-emoji')
    args = parser.parse_args()
    evidence_path = ROOT/'intake/discovery/20261026-unicode-emoji-snapshot.json'
    evidence = json.loads(evidence_path.read_text())
    source, legal = (ROOT/evidence[key]['path'] for key in ('annotation', 'license'))
    for key, path in (('annotation', source), ('license', legal)):
        if digest(path) != evidence[key]['sha256'] or path.stat().st_size != evidence[key]['bytes']:
            raise ValueError('Unicode source snapshot or data license differs from its receipt')
    if evidence['license']['spdx_id'] != 'Unicode-3.0':
        raise ValueError('Unicode data license requires review')
    inputs = {'annotation': digest(source), 'data_license': digest(legal), 'source_evidence': digest(evidence_path),
              'builder': digest(Path(__file__)), 'verification_helper': digest(Path(__file__).with_name('distill_pamela.py'))}
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        saved = json.loads((args.output/'manifest.json').read_text())
        if saved['input_fingerprint'] != fingerprint:
            raise ValueError('Inputs changed; use a new output directory')
        for entry in saved['outputs']:
            verified_output(args.output, entry)
        print(encoded({'state': 'unchanged', 'summary': saved['summary']})); return
    rows, summary = parse_test_data(source.read_text(), evidence['annotation']['sha256'], evidence['declared_version'])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(args.output.parent).free < 6*1024**3 + 8*1024**2:
        raise RuntimeError('Cloud free-disk reserve reached')
    with tempfile.TemporaryDirectory(prefix='.unicode-symbols-', dir=args.output.parent) as directory:
        stage = Path(directory)/'verified'; stage.mkdir()
        (stage/'exact-sequences.jsonl').write_text(''.join(encoded(r)+'\n' for r in rows), encoding='utf-8')
        shutil.copyfile(legal, stage/'SOURCE_LICENSE.txt')
        outputs = [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': digest(p)} for p in sorted(stage.iterdir())]
        manifest = {'state': 'symbol_identity_reference_prepared', 'input_fingerprint': fingerprint, 'inputs': inputs,
                    'summary': summary, 'source_url': evidence['source_url'], 'source_version': evidence['declared_version'],
                    'source_channel': evidence['source_channel'], 'release_status': evidence['release_status'],
                    'source_annotation': str(source.relative_to(ROOT)), 'source_license': 'Unicode-3.0',
                    'outputs': outputs, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
                    'limitations': ['The captured latest URL is mutable; this artifact pins exact source bytes and declared version, not an independently verified release designation.',
                        'Every code point and source qualification status is preserved. Variation selectors, ZWJ, modifiers and components are not removed or equated by name.',
                        'Names, introduced-version strings and illustrative source groups are Unicode reference data, not human aesthetic judgments or image content verification.',
                        'No image, vector artwork, style correspondence or preference pair was collected or inferred in this increment. Later style links must verify exact source identities and retain each artwork license.']}
        (stage/'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n')
        stage.rename(args.output)
    print(encoded({'state': 'symbol_identity_reference_prepared', 'summary': summary}))


if __name__ == '__main__':
    main()
