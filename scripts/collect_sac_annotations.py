#!/usr/bin/env python3
"""Fetch one fixed CC0 annotation index to the managed cloud; no images, bot or models."""
import argparse
import fcntl
import hashlib
import json
import shutil
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-sac-annotations-source-plan.json'
REPO = 'JD-P/simulacra-aesthetic-captions'
REVISION = '5b78f9eee45698ba8629fbaa461952952433553d'
BLOB = '8bc7c03cb88b28601d2f4f256ef4babed1c0b3a8'
SIZE = 44748800
SOURCE = 'sac_public_2022_06_29.sqlite'


def checksum(path, size, blob, expected_sha256=None):
    if path.stat().st_size != size:
        raise ValueError('Original annotation-index byte count differs')
    git = hashlib.sha1(b'blob ' + str(size).encode() + b'\0'); strong = hashlib.sha256()
    with path.open('rb') as f:
        while block := f.read(1024 * 1024):
            git.update(block); strong.update(block)
    if git.hexdigest() != blob or expected_sha256 is not None and strong.hexdigest() != expected_sha256:
        raise ValueError('Fixed upstream annotation-index Git blob/SHA differs')
    return strong.hexdigest()


def checked_plan():
    p = json.loads(PLAN.read_text())
    if (p['repo'], p['revision'], p['data_license'], p['source_path'], p['git_blob_sha'], p['source_bytes']) != (
            REPO, REVISION, 'CC0-1.0', SOURCE, BLOB, SIZE):
        raise ValueError('Unreviewed public annotation index identity or data grant')
    if p['cache'] != '.collection-work/source-checks/sac-annotations-001' or p['maximum_source_file_bytes'] != 64 * 1024**2:
        raise ValueError('Unreviewed annotation cache path or bound')
    if p['minimum_free_bytes'] != 6 * 1024**3 or p['archive_package_bytes_added'] != 0:
        raise ValueError('Cloud reserve or metadata-only cache scope differs')
    notice = ROOT / p['grant_cache'] / p['grant_git_blob_sha']
    checksum(notice, p['grant_bytes'], p['grant_git_blob_sha'], p['grant_sha256']); text = notice.read_text()
    start = text.index('each user agreed to release all of their work with the bot: prompts, outputs,')
    end = text.index('\nThe result', start)
    if 'ratings, completely public domain under the [CC0 1.0 Universal Public Domain Dedication]' not in text[start:end]:
        raise ValueError('Explicit dataset prompts/outputs/ratings grant differs')
    return p


def collect(offline=False):
    p = checked_plan(); cache = ROOT / p['cache']; cache.mkdir(parents=True, exist_ok=True)
    path = cache / BLOB; receipt = cache / 'source.json'
    previous = json.loads(receipt.read_text()) if receipt.exists() else None
    if previous and (previous['repo'], previous['revision'], previous['path'], previous['git_blob_sha']) != (REPO, REVISION, SOURCE, BLOB):
        raise ValueError('Existing annotation-index receipt has a different identity')
    downloaded = 0
    if path.exists():
        strong = checksum(path, SIZE, BLOB, previous['sha256'] if previous else None)
    else:
        if offline:
            raise FileNotFoundError('Fixed annotation index not cached; offline mode performs no downloads')
        if SIZE > p['maximum_source_file_bytes'] or shutil.disk_usage(ROOT).free < p['minimum_free_bytes'] + SIZE:
            raise RuntimeError('Reviewed metadata bound or cloud reserve reached')
        temporary = cache / (BLOB + '.collecting')
        if temporary.exists():
            raise FileExistsError('Preserve and inspect the existing partial index before another collection attempt')
        url = 'https://raw.githubusercontent.com/' + REPO + '/' + REVISION + '/' + SOURCE
        print(json.dumps({'state': 'collecting_one_fixed_public_annotation_index', 'expected_bytes': SIZE, 'images_requested': 0}), flush=True)
        with requests.get(url, stream=True, timeout=(20, 60), headers={'Accept-Encoding': 'identity'}) as response:
            if response.status_code != 200:
                raise RuntimeError('Fixed annotation index HTTP ' + str(response.status_code))
            length = response.headers.get('Content-Length')
            if length is not None and length != str(SIZE) or response.headers.get('Content-Encoding', 'identity').lower() not in ('', 'identity'):
                raise ValueError('Original annotation response length/encoding differs')
            with temporary.open('xb') as f:
                for block in response.iter_content(1024 * 1024):
                    downloaded += len(block)
                    if downloaded > SIZE:
                        raise ValueError('Original annotation response exceeded its fixed byte bound')
                    f.write(block)
        strong = checksum(temporary, SIZE, BLOB)
        with temporary.open('rb') as f:
            if f.read(16) != b'SQLite format 3\0':
                raise ValueError('Expected a plain SQLite annotation index')
        temporary.rename(path)
    result = {'repo': REPO, 'revision': REVISION, 'path': SOURCE, 'git_blob_sha': BLOB, 'bytes': SIZE, 'sha256': strong,
        'collection_plan_sha256': hashlib.sha256(PLAN.read_bytes()).hexdigest(), 'data_license': 'CC0-1.0',
        'grant_git_blob_sha': p['grant_git_blob_sha'], 'grant_sha256': p['grant_sha256'],
        'native_images_or_model_files_downloaded': 0, 'historical_queue_recovered_or_promoted': False,
        'archive_package_bytes_added': 0, 'source_instructions_executed': False}
    if previous and previous != result:
        raise ValueError('Existing verified annotation receipt differs; preserve it for review')
    if previous is None:
        tmp = receipt.with_suffix('.verified.tmp'); tmp.write_text(json.dumps(result, indent=2) + '\n'); tmp.replace(receipt)
    print(json.dumps({'state': 'fixed_annotation_index_git_blob_and_sha256_verified', 'bytes': SIZE,
        'sha256': strong, 'new_annotation_cache_bytes_downloaded': downloaded, 'images_or_models_downloaded': 0,
        'archive_package_bytes_added': 0, 'native_material_counters_advanced': False}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--offline', action='store_true'); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); collect(args.offline)
