#!/usr/bin/env python3
"""Build reference facts from checksum-verified existing Poly Haven metadata."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

from catalog_io import read_jsonl, write_jsonl

ROOT = Path(__file__).resolve().parents[1]
CATALOG = 'catalog/production-assets/models-materials-hdri/polyhaven.jsonl'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def build_records(records, packages):
    seen = set()
    result = []
    for record in records:
        rid = record['source_record_id']
        if record['source'] != 'polyhaven' or rid in seen:
            raise ValueError('Wrong source or duplicate source identity')
        seen.add(rid)
        assets = record['assets']
        paths = [a['source_path'] for a in assets]
        if len(paths) != len(set(paths)):
            raise ValueError('Duplicate material source paths')
        metadata_assets = [a for a in assets if a['source_path'] == rid + '/metadata.json']
        if len(metadata_assets) != 1:
            raise ValueError('Missing original metadata material')
        metadata = record['metadata']
        # Exact original collector encoding, including insertion order and spacing.
        original = json.dumps(metadata, ensure_ascii=False).encode()
        material = metadata_assets[0]
        if (sha(original) != material['sha256'] or len(original) != material['bytes']
                or sha(original) != material['source_sha256']
                or len(original) != material['source_bytes']):
            raise ValueError('Original metadata checksum or byte length mismatch')
        for asset in assets:
            package = packages.get(asset['archive'], {})
            if (package.get('archive') != asset['archive']
                    or package.get('storage') not in ('git_chunks', 'github_release')
                    or package.get('uploaded') is False):
                raise ValueError('Material pointer lacks a formal package manifest')
        result.append({
            'reference_id': 'polyhaven:' + rid,
            'source': 'polyhaven', 'source_record_id': rid,
            'usage': 'publisher_asset_reference_facts',
            'source_url': record['source_url'],
            'source_catalog': CATALOG,
            'source_metadata': metadata,
            'metadata_serialization_sha256': sha(original),
            'materials': assets,
            'material_scope': 'catalog_pointers_to_metadata_preview_and_file_list',
            'native_asset_acquisition_verified': False,
            'package_bytes_reverified_this_build': False,
            'numeric_units': 'unchanged_publisher_values_no_unit_inference',
            'source_license_declaration': record['license'],
            'asset_license': 'CC0-1.0',
            'api_data_terms': 'https://github.com/Poly-Haven/Public-API/blob/master/ToS.md',
            'credit': 'Powered by Poly Haven',
            'human_preference_label': None,
            'eligible_for_training': False,
            'human_visual_review': 'not_performed',
        })
    return result


def run(root, output):
    source = root / CATALOG
    packages = {p['archive']: p for path in (root / 'catalog/packages').glob('*.json')
                for p in [json.loads(path.read_text())]}
    rows = build_records(read_jsonl(source), packages)
    output.mkdir(parents=True, exist_ok=True)
    target = output / 'asset-references.jsonl'
    # Do not overwrite any earlier output with different content.
    lines = [json.dumps(r, ensure_ascii=False, sort_keys=True) for r in rows]
    expected = ('\n'.join(lines) + '\n').encode()
    if target.exists() and target.read_bytes() != expected:
        raise ValueError('Changed output requires a new build directory')
    if not target.exists():
        write_jsonl(target, lines)
    output_data = target.read_bytes()
    manifest = {
        'state': 'publisher_asset_references_prepared',
        'source_catalog': CATALOG, 'source_catalog_sha256': sha(source.read_bytes()),
        'builder_sha256': sha(Path(__file__).read_bytes()),
        'records': len(rows), 'metadata_hashes_verified': len(rows),
        'publisher_type_counts': dict(collections.Counter(str(r['source_metadata'].get('type')) for r in rows)),
        'output': {'path': target.name, 'bytes': len(output_data), 'sha256': sha(output_data)},
        'new_raw_files': 0, 'raw_material_counters_advanced': False,
        'model_training': 'not_performed', 'human_visual_review': 'not_performed',
        'credit': 'Powered by Poly Haven',
        'limitations': [
            'API data terms and CC0 asset licensing are distinct; records are reference facts, not unrestricted training text.',
            'Preview and files.json pointers do not establish acquisition of native binaries or dependencies.',
            'Metadata bytes are reconstructed and matched to historical hashes; archive payloads were not downloaded again.',
            'No inferred numeric units, quality judgments, preference labels or train/evaluation splits.',
        ],
    }
    manifest_path = output / 'manifest.json'
    text = json.dumps(manifest, ensure_ascii=False, indent=2) + '\n'
    if manifest_path.exists() and manifest_path.read_text() != text:
        raise ValueError('Changed manifest requires a new build directory')
    manifest_path.write_text(text)
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'catalog/distilled/polyhaven')
    args = parser.parse_args()
    print(json.dumps(run(ROOT, args.output), ensure_ascii=False, indent=2))
