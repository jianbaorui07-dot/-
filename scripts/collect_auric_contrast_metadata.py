#!/usr/bin/env python3
"""Collect only fixed published-hash color CSV/package metadata under the shared lock."""
import argparse
import fcntl
import hashlib
import json
import shutil
from pathlib import Path
import requests
from read_rapidata_parquet_metadata import ROOT, atomic_json

BASE = 'https://auricartisan.com/datasets/contrast-pairs/1.0.0/'
SPECS = {
    'datapackage.json': ('d99c14207ebca0550d614cfc78e1986d5744db00e6de234dafb860a6fd1beacd', None, 16384),
    'colors.csv': ('103f337060a04008472ff90a1c0b771bcba6fca031cd3e5dc381bc81756a7e7e', 8785, 8785),
    'contrast-pairs.csv': ('b62bd82983c3730bfa82764cc7150f6009f50fbbc2dd19eb0c9cf9d32fe3181c', 1569239, 1569239),
}
LIMIT = 2 * 1024**2
sha = lambda data: hashlib.sha256(data).hexdigest()


def checked(name, data):
    expected, exact_size, maximum = SPECS[name]
    if sha(data) != expected or len(data) > maximum or (exact_size is not None and len(data) != exact_size):
        raise ValueError('Published versioned metadata SHA/size differs')
    if name == 'datapackage.json':
        package = json.loads(data)
        if package['version'] != '1.0.0' or package['id'] != BASE or {r['name'] for r in package['licenses']} != {'CC-BY-4.0'}:
            raise ValueError('Explicit dataset version/license differs')


def collect(cache):
    cache.mkdir(parents=True, exist_ok=True)
    manifest = cache / 'sources.json'
    receipts = json.loads(manifest.read_text()) if manifest.exists() else []
    seen = set()
    for r in receipts:
        if r['path'] not in SPECS or r['path'] in seen:
            raise ValueError('Unexpected/repeated metadata path')
        data = (cache / SPECS[r['path']][0]).read_bytes()
        checked(r['path'], data)
        if r['url'] != BASE + r['path'] or r['version'] != '1.0.0' or r['bytes'] != len(data) or r['sha256'] != sha(data):
            raise ValueError('Source receipt differs')
        seen.add(r['path'])
    downloaded = 0
    session = requests.Session()
    session.auth = lambda request: request  # Public source only; no netrc credentials.
    for name, (expected, _, maximum) in SPECS.items():
        if name in seen:
            continue
        with session.get(BASE + name, stream=True, allow_redirects=False, timeout=(15, 30),
                         headers={'User-Agent': 'Design-Metadata-Source-Review/1.0'}) as response:
            if response.status_code != 200:
                raise RuntimeError(f'Public versioned source HTTP {response.status_code}: {name}')
            expected_mime = 'application/json' if name.endswith('.json') else 'text/csv'
            if expected_mime not in response.headers.get('Content-Type', '').lower():
                raise ValueError('Unexpected versioned metadata content type')
            payload = bytearray()
            for chunk in response.iter_content(16384):
                payload.extend(chunk)
                downloaded += len(chunk)
                if len(payload) > maximum or downloaded + sum(r['bytes'] for r in receipts if r['path'] in seen) > LIMIT:
                    raise ValueError('Source metadata allowance exceeded')
        data = bytes(payload)
        checked(name, data)  # Package/license checked before subsequent source CSVs.
        (cache / expected).write_bytes(data)
        receipts.append({'path': name, 'url': BASE + name, 'version': '1.0.0', 'bytes': len(data), 'sha256': sha(data)})
        atomic_json(manifest, receipts)
    print(json.dumps({'source_metadata_files': len(receipts), 'new_source_metadata_bytes': downloaded,
                      'all_match_published_version_sha256': True, 'source_scripts_or_images_downloaded': 0}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--cache', type=Path, required=True)
    a = p.parse_args()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + LIMIT:
        raise RuntimeError('Disk reserve reached')
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect(a.cache)
