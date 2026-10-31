#!/usr/bin/env python3
"""Read only the two reviewed, fixed RICO train text files and verified notices."""
import argparse
import fcntl
import hashlib
import json
import shutil
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-rico-train-metadata-plan.json'
IDENTITIES = {
    'screen-annotation-train': ('google-research-datasets/screen_annotation', '053a4a1c4737969def99fd36084d7adf3715798f', 'train.csv', 'CC-BY-4.0'),
    'rico-semantics-train': ('google-research-datasets/rico_semantics', '6e1a71f1490a68cc1f4f3109397adeca7c6b58df', 'data/semantics/train.json', 'CC-BY-SA-4.0'),
}
FILE_LIMIT = 18 * 1024**2
RUN_LIMIT = 32 * 1024**2
sha = lambda data: hashlib.sha256(data).hexdigest()


def checked(data, blob, size):
    if len(data) != size or hashlib.sha1(b'blob ' + str(size).encode() + b'\0' + data).hexdigest() != blob:
        raise ValueError('Fixed text size or Git blob differs')


def plans():
    p = json.loads(PLAN.read_text())
    if p['maximum_source_file_bytes'] != FILE_LIMIT or p['maximum_new_source_bytes_per_run'] != RUN_LIMIT:
        raise ValueError('Reviewed text bounds differ')
    result = {}
    for source in p['sources']:
        key = source['key']
        if key in result or (source['repo'], source['revision'], source['annotation_path'], source['data_license']) != IDENTITIES.get(key):
            raise ValueError('Reviewed source identity or data license differs')
        expected = {source['annotation_path'], 'README.md'} | ({'LICENSE'} if key == 'rico-semantics-train' else set())
        if set(source['files']) != expected or any(type(size) is not int or not 0 < size <= FILE_LIMIT for blob, size in source['files'].values()):
            raise ValueError('Reviewed source text file list differs')
        result[key] = source
    if set(result) != set(IDENTITIES):
        raise ValueError('Reviewed source list differs')
    return result


def bounded_response(response, size):
    if response.status_code != 200:
        raise RuntimeError('Fixed text source HTTP status ' + str(response.status_code))
    if response.headers.get('Content-Encoding', 'identity').lower() not in ('', 'identity'):
        raise ValueError('Encoded source response is outside the text byte plan')
    declared = response.headers.get('Content-Length')
    if declared is not None and declared != str(size):
        raise ValueError('Declared source text length differs')
    data = bytearray()
    for block in response.iter_content(65536):
        data.extend(block)
        if len(data) > size or len(data) > FILE_LIMIT:
            raise ValueError('Source text response exceeds its fixed bound')
    if len(data) != size:
        raise ValueError('Source text response is truncated')
    return bytes(data)


def atomic_json(path, value):
    temporary = path.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(value, indent=2) + '\n')
    temporary.replace(path)


def collect(key, remaining):
    plan = plans()[key]
    cache = ROOT / plan['cache']
    reuse = ROOT / plan['reuse_notice_cache']
    cache.mkdir(parents=True, exist_ok=True)
    receipt_path = cache / 'sources.json'
    receipts = json.loads(receipt_path.read_text()) if receipt_path.exists() else []
    seen = set()
    for r in receipts:
        if r['path'] in seen or r['path'] not in plan['files']:
            raise ValueError('Cached source text paths differ')
        blob, size = plan['files'][r['path']]
        data = (cache / blob).read_bytes()
        checked(data, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (plan['repo'], plan['revision'], blob, size, sha(data)):
            raise ValueError('Cached source identity or checksum differs')
        seen.add(r['path'])
    downloaded, reused = 0, 0
    for path, (blob, size) in plan['files'].items():
        if path in seen:
            continue
        target = cache / blob
        if target.exists():
            data = target.read_bytes()
        elif path != plan['annotation_path'] and (reuse / blob).exists():
            data = (reuse / blob).read_bytes()
            reused += len(data)
        else:
            if size > remaining[0] or shutil.disk_usage(ROOT).free < 6 * 1024**3 + size:
                raise RuntimeError('Reviewed metadata allowance or disk reserve reached')
            url = f"https://raw.githubusercontent.com/{plan['repo']}/{plan['revision']}/{path}"
            with requests.get(url, stream=True, timeout=(20, 60), headers={'Accept-Encoding': 'identity'}) as response:
                data = bounded_response(response, size)
            downloaded += len(data)
            remaining[0] -= len(data)
        checked(data, blob, size)
        if not target.exists():
            temporary = target.with_suffix('.verified.tmp')
            temporary.write_bytes(data)
            temporary.replace(target)
        receipts.append({'repo': plan['repo'], 'revision': plan['revision'], 'path': path,
                         'git_blob_sha': blob, 'bytes': size, 'sha256': sha(data)})
        atomic_json(receipt_path, receipts)
    return {'source': key, 'verified_source_text_files': len(receipts), 'new_text_bytes': downloaded,
            'verified_notice_bytes_reused': reused, 'native_media_downloaded': 0, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--source', choices=[*IDENTITIES, 'both'], default='both')
    a = p.parse_args()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + RUN_LIMIT:
        raise RuntimeError('Cloud disk reserve reached')
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        remaining = [RUN_LIMIT]
        for key in IDENTITIES if a.source == 'both' else [a.source]:
            print(json.dumps(collect(key, remaining)), flush=True)
