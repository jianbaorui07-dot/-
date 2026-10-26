#!/usr/bin/env python3
"""Verify the complete archived annotation stream, retaining only formal-image rows."""
import argparse
import collections
import fcntl
import hashlib
import importlib.metadata
import json
import shutil
import tempfile
from pathlib import Path, PurePosixPath
from urllib.parse import quote

import ijson
import requests
from catalog_io import read_jsonl
from distill_pamela import digest, encoded
from distill_imagereward import require_formal_package

ROOT = Path(__file__).resolve().parents[1]
REVISION = '0851a2959be65870257d9ddb1a653e0d1ab621dc'
ANNOTATION_SHA = '2965923bd1b0f80f72626c8e57910a11f8a4cc95ba2a8e8ab8c7b31d4af7a7d0'
ANNOTATION_BYTES = 197957966
SUBSET_LIMIT = 64 * 1024**2


class HashReader:
    def __init__(self, source, maximum):
        self.source, self.maximum = source, maximum
        self.sha = hashlib.sha256()
        self.bytes = 0

    def read(self, size=-1):
        # ijson probes read(0); reject unbounded reads instead of buffering the table.
        if size < 0:
            size = 65536
        data = self.source.read(min(size, 65536))
        self.sha.update(data)
        self.bytes += len(data)
        if self.bytes > self.maximum:
            raise ValueError('Annotation stream exceeds its pinned byte count')
        return data


def formal_selection(root):
    catalog = root / 'catalog/aesthetics/human-critique/aesmmit.jsonl'
    index = root / 'catalog/pending/derived/aesmmit-instructions.jsonl'
    images, annotation, readme, packages = {}, None, None, {}
    for record in read_jsonl(catalog):
        for asset in record['assets']:
            if asset['archive'] not in packages:
                packages[asset['archive']] = json.loads((root / 'catalog/packages' / (asset['archive']+'.json')).read_text())
            require_formal_package(asset, packages[asset['archive']])
            if asset['role'] == 'image':
                if asset['source_path'] in images:
                    raise ValueError('Duplicate formal image source path')
                images[asset['source_path']] = asset
            elif asset['source_path'] == 'README.md':
                readme = asset
            elif asset['role'] == 'annotation':
                if annotation is not None:
                    raise ValueError('Multiple annotation tables require review')
                annotation = asset
    if not annotation or annotation['sha256'] != ANNOTATION_SHA or annotation['bytes'] != ANNOTATION_BYTES or not readme:
        raise ValueError('Unexpected formal source metadata')
    basenames = {}
    for path in images:
        key = PurePosixPath(path).name
        if key in basenames:
            raise ValueError('Ambiguous formal image basename')
        basenames[key] = path
    expected, links = {}, {}
    for record in read_jsonl(index):
        path = record['image_id']
        if path not in images:
            continue
        if (path in links or record['image'] != images[path] or record['annotation_table'] != annotation
                or record['annotation_source_revision'] != REVISION):
            raise ValueError('Existing association differs from formal material or source version')
        links[path] = record
        for row in record['annotation_row_indices']:
            if isinstance(row, bool) or not isinstance(row, int) or row < 0 or row in expected:
                raise ValueError('Invalid or ambiguous source row index')
            expected[row] = path
    if set(links) != set(images):
        raise ValueError('A formal image lacks a source instruction association')
    inputs = {'catalog': digest(catalog), 'association_index': digest(index),
              'packages': {name: hashlib.sha256(encoded(value).encode()).hexdigest() for name, value in sorted(packages.items())}}
    return images, annotation, readme, basenames, expected, links, inputs


def extract_subset(source, target, basenames, expected, expected_sha, expected_bytes, subset_limit=SUBSET_LIMIT):
    reader = HashReader(source, expected_bytes)
    found, raw_paths = {}, collections.defaultdict(set)
    selected_bytes = total_rows = 0
    try:
        with target.open('wb') as out:
            for index, row in enumerate(ijson.items(reader, 'item', use_float=True)):
                total_rows = index + 1
                if not isinstance(row, dict):
                    raise ValueError('Source annotation row is not an object')
                raw_path = row.get('image')
                key = PurePosixPath(raw_path).name if isinstance(raw_path, str) and raw_path else None
                path = basenames.get(key)
                if index in expected and path != expected[index]:
                    raise ValueError('Source row differs from the existing image association')
                if path is None:
                    continue
                if expected.get(index) != path:
                    raise ValueError('Formal-image instruction is missing from the existing association index')
                raw_paths[key].add(raw_path)
                if len(raw_paths[key]) > 1:
                    raise ValueError('Ambiguous raw annotation image basename')
                found[index] = path
                data = (encoded({'source_row': index, 'image_id': path, 'source_annotation': row})+'\n').encode()
                selected_bytes += len(data)
                if selected_bytes > subset_limit:
                    raise ValueError('Selected annotation cache exceeds its bound')
                out.write(data)
            # Exhaust the source: a parser must not hide trailing bytes from the hash.
            while reader.read(65536):
                pass
        if reader.bytes != expected_bytes or reader.sha.hexdigest() != expected_sha:
            raise ValueError('Complete annotation checksum or byte count differs from the archived source')
        if found != expected:
            raise ValueError('Selected source rows differ from the complete formal-image index')
        return {'annotation_sha256': reader.sha.hexdigest(), 'annotation_bytes': reader.bytes,
                'annotation_rows': total_rows, 'selected_rows': len(found), 'subset_sha256': digest(target),
                'subset_bytes': selected_bytes}
    except BaseException:
        target.unlink(missing_ok=True)
        raise


def verify_cache(cache, selection_fingerprint):
    receipt = json.loads((cache / 'receipt.json').read_text())
    path = cache / 'selected.jsonl'
    if (receipt['selection_fingerprint'] != selection_fingerprint or receipt['annotation_sha256'] != ANNOTATION_SHA
            or receipt['annotation_bytes'] != ANNOTATION_BYTES or receipt['source_revision'] != REVISION
            or path.stat().st_size != receipt['subset_bytes'] or digest(path) != receipt['subset_sha256']):
        raise ValueError('Verified annotation subset cache differs from its receipt or formal selection')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, required=True)
    args = parser.parse_args()
    _, annotation, _, basenames, expected, _, inputs = formal_selection(ROOT)
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    args.cache.parent.mkdir(parents=True, exist_ok=True)
    lock_path = ROOT / '.collection-work/staging/collector.lock'
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.cache.exists():
            print(encoded({'state': 'verified_cache_reused', **verify_cache(args.cache, fingerprint)}))
            return
        if shutil.disk_usage(args.cache.parent).free < 6*1024**3 + SUBSET_LIMIT:
            raise RuntimeError('Cloud free-disk reserve reached')
        with tempfile.TemporaryDirectory(prefix='.aesmmit-stream-', dir=args.cache.parent) as directory:
            stage = Path(directory) / 'verified'; stage.mkdir()
            url = 'https://huggingface.co/datasets/YiPo/AesMMIT/resolve/' + REVISION + '/' + quote(annotation['source_path'])
            # Cache-Control avoids reusing an earlier ranged response as a full source.
            with requests.get(url, stream=True, headers={'Cache-Control': 'no-cache'}, timeout=(20, 60)) as response:
                if response.status_code != 200:
                    raise RuntimeError('Annotation source HTTP status ' + str(response.status_code))
                response.raw.decode_content = True
                receipt = extract_subset(response.raw, stage/'selected.jsonl', basenames, expected, ANNOTATION_SHA, ANNOTATION_BYTES)
            receipt.update({'source_repo': 'YiPo/AesMMIT', 'source_revision': REVISION,
                            'selection_fingerprint': fingerprint, 'selection_inputs': inputs,
                            'ijson_version': importlib.metadata.version('ijson'),
                            'collector_sha256': digest(Path(__file__)), 'full_annotation_persisted': False})
            (stage/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
            stage.rename(args.cache)
    print(encoded({'state': 'verified_subset_recovered', **receipt}))


if __name__ == '__main__':
    main()
