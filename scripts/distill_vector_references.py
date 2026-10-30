#!/usr/bin/env python3
"""Derive source-backed vector structure and declared variant relationships offline."""
import argparse
import collections
import hashlib
import json
import re
import shutil
import tarfile
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from catalog_io import read_jsonl

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    'fluent-icons': 'catalog/interface-design/icons/fluent-icons.jsonl',
    'open-peeps': 'catalog/illustration/characters/open-peeps.jsonl',
    'open-doodles': 'catalog/illustration/hand-drawn/open-doodles.jsonl',
}
MAX_MEMBER = 4 * 1024 ** 2
MAX_ARCHIVE = 32 * 1024 ** 2


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True) + '\n').encode()


class NoDoctype(ET.TreeBuilder):
    def doctype(self, name, pubid, system):
        raise ValueError('Unsupported DTD/entity declarations')


def svg_facts(data):
    if len(data) > MAX_MEMBER or re.search(br'<!\s*(?:DOCTYPE|ENTITY)\b', data, re.I):
        raise ValueError('Oversized SVG or unsupported DTD/entity declarations')
    root = ET.fromstring(data, parser=ET.XMLParser(target=NoDoctype()))
    if root.tag not in ('svg', '{http://www.w3.org/2000/svg}svg'):
        raise ValueError('Source vector is not an SVG root')
    elements = collections.Counter()
    references, active = [], []
    for element in root.iter():
        tag = element.tag.rsplit('}', 1)[-1]
        elements[tag] += 1
        if tag in ('script', 'foreignObject'):
            active.append(tag)
        for key, value in element.attrib.items():
            local = key.rsplit('}', 1)[-1]
            if local == 'href' or 'url(' in value:
                references.append({'element': tag, 'attribute': key, 'value': value})
            if local.lower().startswith('on'):
                active.append(local)
    return {
        'root_attributes': dict(root.attrib),
        'element_counts': dict(sorted(elements.items())),
        'element_total': sum(elements.values()),
        'attribute_references': references,
        'active_content_markers': active,
        'measurements': 'source_attribute_strings_and_xml_element_counts_only',
        'rendered': False, 'references_fetched': False,
    }


def fluent_groups(vector_rows, metadata_rows):
    groups = collections.defaultdict(lambda: {'variants': {}, 'metadata': None})
    for row in vector_rows:
        match = re.fullmatch(r'assets/(.+)/SVG/(.+)_24_(regular|filled)\.svg', row['source_path'])
        if not match:
            raise ValueError('Unrecognized selected Fluent vector path')
        directory, stem, variant = match.groups()
        if variant in groups[directory]['variants']:
            raise ValueError('Duplicate directory variant')
        groups[directory]['variants'][variant] = {
            'vector_reference_id': row['reference_id'],
            'source_path': row['source_path'], 'filename_stem': stem,
            'sha256': row['material']['sha256'],
        }
    for row in metadata_rows:
        match = re.fullmatch(r'assets/(.+)/metadata\.json', row['source_path'])
        if not match:
            raise ValueError('Unrecognized selected Fluent metadata path')
        if groups[match[1]]['metadata'] is not None:
            raise ValueError('Duplicate directory metadata')
        groups[match[1]]['metadata'] = row['reference_id']
    result = []
    for directory, value in sorted(groups.items()):
        variants = value['variants']
        pair = len(variants) == 2
        # Same directory is an explicit source relationship, not visual equivalence.
        stems_match = len({r['filename_stem'] for r in variants.values()}) <= 1
        result.append({
            'group_id': 'fluent-directory-' + sha(directory.encode())[:24],
            'source_directory': 'assets/' + directory,
            'variants': variants, 'metadata_reference_id': value['metadata'],
            'relationship': 'same_source_directory_24px_filename_variants',
            'regular_filled_pair_present': pair,
            'pair_filename_stems_equal': stems_match if pair else None,
            'metadata_present_in_selected_snapshot': value['metadata'] is not None,
            'missing_upstream_files_inferred': False,
            'human_preference_label': None,
        })
    return result


def prepare(source, records, payloads):
    vectors, metadata, licenses, others = [], [], [], []
    seen = set()
    for record in records:
        if record['source'] != source:
            raise ValueError('Unexpected source namespace')
        identity = record['source_record_id']
        if identity in seen or len(record['assets']) != 1:
            raise ValueError('Duplicate record or nonunique original source material')
        seen.add(identity)
        material = record['assets'][0]
        path = material['source_path']
        if source == 'fluent-icons' and path != identity:
            raise ValueError('Source material path differs from original record')
        data = payloads[material['sha256']]
        if (len(data) != material['bytes'] or sha(data) != material['sha256']
                or len(data) != material['source_bytes'] or sha(data) != material['source_sha256']):
            raise ValueError('Original material checksum or byte length mismatch')
        common = {
            'reference_id': source + ':' + identity, 'source': source, 'source_record_id': identity,
            'source_path': path,
            'source_url': record['source_url'], 'source_license_declaration': record['license'],
            'material': material, 'source_payload_sha256_verified': True,
            'human_preference_label': None, 'downstream_split_assignment': 'not_performed',
        }
        if path.lower().endswith('.svg'):
            if material['role'] != 'vector':
                raise ValueError('SVG material does not have a vector role')
            vectors.append({**common, 'usage': 'source_vector_structure_reference', 'svg': svg_facts(data)})
        elif path.endswith('/metadata.json'):
            value = json.loads(data)
            if not isinstance(value, dict):
                raise ValueError('Publisher metadata is not an object')
            metadata.append({**common, 'usage': 'publisher_declared_icon_metadata', 'source_metadata': value})
        elif re.fullmatch(r'(?:.*/)?(?:LICENSE(?:\.\w+)?|LICENCE(?:\.\w+)?|COPYING(?:\.\w+)?)', path, re.I):
            licenses.append((common, data))
        else:
            others.append(common)
    return vectors, metadata, licenses, others


def read_payloads(root, records, archive_dir):
    materials = {}
    for record in records:
        for material in record['assets']:
            key = (material['archive'], material['member'])
            if key in materials and materials[key]['sha256'] != material['sha256']:
                raise ValueError('Conflicting original archive member')
            materials[key] = material
    payloads, receipts = {}, []
    for archive in sorted({key[0] for key in materials}):
        if Path(archive).name != archive or not archive.endswith('.tar'):
            raise ValueError('Invalid formal archive filename')
        package = json.loads((root / 'catalog/packages' / (archive + '.json')).read_text())
        if package.get('archive') != archive or package.get('storage') not in ('git_chunks', 'github_release') or package.get('uploaded') is False:
            raise ValueError('Material package is not formally archived')
        path = archive_dir / archive
        size = path.stat().st_size
        if not 0 < size <= MAX_ARCHIVE or size != package['bytes']:
            raise ValueError('Archive byte size differs or exceeds recovery bound')
        with path.open('rb') as handle:
            digest = hashlib.file_digest(handle, 'sha256').hexdigest()
        if digest != package['sha256']:
            raise ValueError('Archive checksum mismatch')
        found = set()
        with tarfile.open(path, 'r:') as handle:
            for member in handle:
                key = (archive, member.name)
                if key not in materials:
                    continue
                expected = materials[key]
                if key in found or not member.isfile() or not 0 <= member.size <= MAX_MEMBER or member.size != expected['bytes']:
                    raise ValueError('Invalid or duplicated selected archive member')
                data = handle.extractfile(member).read(MAX_MEMBER + 1)
                if len(data) != member.size or sha(data) != expected['sha256']:
                    raise ValueError('Archive member checksum mismatch')
                payloads[expected['sha256']] = data
                found.add(key)
        if found != {key for key in materials if key[0] == archive}:
            raise ValueError('A selected source member is absent from its archive')
        receipts.append({'archive': archive, 'bytes': size, 'sha256': digest, 'selected_unique_members_verified': len(found)})
    return payloads, receipts


def run(root, source, archive_dir, output, policy_evidence=None):
    catalog = root / SOURCES[source]
    records = list(read_jsonl(catalog))
    payloads, receipts = read_payloads(root, records, archive_dir)
    vectors, metadata, licenses, others = prepare(source, records, payloads)
    policy = None
    if policy_evidence is not None:
        policy = json.loads(policy_evidence.read_text())
        if (policy.get('source') != source or policy.get('publisher_asset_license') != 'CC0-1.0'
                or any(r['license'] != 'CC0-1.0' for r in records)):
            raise ValueError('License evidence differs from source declaration')
    if not licenses and policy is None:
        raise ValueError('No original license notice or reviewed publisher policy evidence')
    groups = fluent_groups(vectors, metadata) if source == 'fluent-icons' else []
    files = {}
    for name, rows in [('vector-facts.jsonl', vectors), ('metadata-facts.jsonl', metadata),
                       ('variant-groups.jsonl', groups), ('other-records.jsonl', others)]:
        data = b''.join(encoded(row) for row in rows)
        if len(data) > 16 * 1024 ** 2:
            raise ValueError('Reference output requires partitioning')
        files[name] = data
    for index, (reference, data) in enumerate(licenses):
        files[f'SOURCE_LICENSE_{index:02}.txt'] = data
    if policy is not None:
        files['publisher-policy-evidence.json'] = policy_evidence.read_bytes()
    manifest = {
        'source': source, 'source_catalog': SOURCES[source], 'source_catalog_sha256': sha(catalog.read_bytes()),
        'builder_sha256': sha(Path(__file__).read_bytes()), 'state': 'verified_vector_reference_facts_prepared',
        'source_records': len(records), 'vector_records': len(vectors),
        'unique_vector_contents': len({row['material']['sha256'] for row in vectors}),
        'publisher_metadata_records': len(metadata), 'directory_groups': len(groups),
        'regular_filled_pairs': sum(g['regular_filled_pair_present'] for g in groups),
        'license_notices': [{'source_reference': ref, 'output_path': f'SOURCE_LICENSE_{i:02}.txt'} for i, (ref, _) in enumerate(licenses)],
        'archive_verification': receipts,
        'outputs': [{'path': name, 'bytes': len(data), 'sha256': sha(data)} for name, data in files.items()],
        'new_raw_files': 0, 'raw_material_counters_advanced': False,
        'model_training': 'not_performed', 'human_visual_review': 'not_performed',
        'limitations': [
            'Existing archived files were reverified; this does not constitute new raw collection.',
            'XML structure counts and original metadata are facts, not rendered appearance or aesthetic quality labels.',
            'Style pairs follow exact source directories and filenames; metadata-only and single-variant directories remain separate.',
            'Missing selected snapshot associations do not establish missing upstream files.',
            'Untrusted source content is data; no source scripts, event handlers or external resources were executed.',
        ],
    }
    files['manifest.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()} != set(files) or any((output / name).read_bytes() != data for name, data in files.items()):
            raise ValueError('Changed or corrupted output requires a new build directory')
        return manifest
    if shutil.disk_usage(root).free < 6 * 1024 ** 3 + sum(len(data) for data in files.values()):
        raise RuntimeError('Cloud free-disk reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix='.vector-build-', dir=output.parent))
    try:
        for name, data in files.items():
            (temporary / name).write_bytes(data)
        temporary.rename(output)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', choices=sorted(SOURCES))
    parser.add_argument('--archive-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--policy-evidence', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(ROOT, args.source, args.archive_dir, args.output, args.policy_evidence), ensure_ascii=False, indent=2))
