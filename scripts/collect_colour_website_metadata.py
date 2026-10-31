#!/usr/bin/env python3
"""Capture a bounded public metadata snapshot; never download linked media or execute HTML."""
import argparse
import datetime
import fcntl
import hashlib
import json
import shutil
from pathlib import Path
import requests
from read_rapidata_parquet_metadata import ROOT, atomic_json

URLS = ['https://colorcombinations.org/data/', 'https://colorcombinations.org/methodology/',
        'https://colorcombinations.org/data/palettes.csv', 'https://colorcombinations.org/data/colors.csv',
        'https://colorcombinations.org/data/collections.csv']
PER_FILE = 1024**2
TOTAL = 3 * 1024**2
sha = lambda data: hashlib.sha256(data).hexdigest()


def collect(cache):
    cache.mkdir(parents=True, exist_ok=True)
    receipt = cache / 'sources.json'
    entries = json.loads(receipt.read_text()) if receipt.exists() else []
    seen = set()
    for entry in entries:
        if entry['url'] not in URLS or entry['url'] in seen:
            raise ValueError('Unexpected or repeated source URL')
        data = (cache / entry['sha256']).read_bytes()
        if len(data) != entry['bytes'] or sha(data) != entry['sha256'] or len(data) > PER_FILE:
            raise ValueError('Previously captured source bytes differ')
        seen.add(entry['url'])
    if sum(entry['bytes'] for entry in entries) > TOTAL:
        raise ValueError('Prior snapshot exceeds allowance')
    cached_bytes = sum(entry['bytes'] for entry in entries)
    downloaded = 0
    session = requests.Session()
    session.auth = lambda request: request  # Anonymous public request, with no netrc lookup.
    for url in URLS:
        if url in seen:
            continue
        data = bytearray()
        with session.get(url, stream=True, allow_redirects=False,
                         headers={'Accept': 'text/csv,text/html;q=0.9', 'User-Agent': 'Design-Metadata-Source-Review/1.0'},
                         timeout=(15, 30)) as response:
            if response.status_code != 200:
                raise RuntimeError(f'Public source HTTP {response.status_code}: {url}')
            mime = response.headers.get('Content-Type', '').lower()
            expected_mime = 'text/csv' if url.endswith('.csv') else 'text/html'
            if expected_mime not in mime:
                raise ValueError('Unexpected public metadata content type')
            for chunk in response.iter_content(16384):
                downloaded += len(chunk)
                data.extend(chunk)
                if len(data) > PER_FILE or downloaded + cached_bytes > TOTAL:
                    raise ValueError('Public metadata snapshot exceeds allowance')
            contents = bytes(data)
            digest = sha(contents)
            (cache / digest).write_bytes(contents)
            entries.append({'url': url, 'bytes': len(contents), 'sha256': digest, 'content_type': mime,
                            'etag': response.headers.get('ETag'), 'last_modified': response.headers.get('Last-Modified'),
                            'captured_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                            'upstream_git_revision': None,
                            'version_identity': 'URL plus exact content SHA-256 snapshot; immutable upstream revision unavailable'})
        atomic_json(receipt, entries)
    print(json.dumps({'captured_metadata_files': len(entries), 'new_snapshot_bytes': downloaded,
                      'book_or_design_images_downloaded': 0, 'upstream_git_revision_verified': False}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--cache', type=Path, required=True)
    a = p.parse_args()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + TOTAL:
        raise RuntimeError('Disk reserve reached')
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect(a.cache)
