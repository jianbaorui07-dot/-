#!/usr/bin/env python3
"""Batch fixed text-blob reads to reduce API calls; retain one collector and exact hash checks."""
import argparse
import fcntl
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from collect_slideaudit_metadata import checked_plan, REPO, REVISION, LIMIT
from collect_rico_annotation_metadata import checked
from read_rapidata_parquet_metadata import ROOT, atomic_json

GROUP = 32
sha = lambda data: hashlib.sha256(data).hexdigest()


def decode_nodes(paths, plan, body):
    if body.get('errors') or not isinstance((body.get('data') or {}).get('repository'), dict):
        raise ValueError('GraphQL source read failed; no auth/config change or endpoint retry')
    repository = body['data']['repository']
    verified = {}
    for i, path in enumerate(paths):
        blob, size = plan['files'][path]
        node = repository.get(f'blob{i}')
        if (not isinstance(node, dict) or node.get('oid') != blob or node.get('byteSize') != size or
                node.get('isBinary') is not False or not isinstance(node.get('text'), str)):
            raise ValueError('Pinned source blob text identity differs')
        data = node['text'].encode()
        checked(data, blob, size)
        verified[path] = data
    return verified


def fetch(paths, plan):
    if not 0 < len(paths) <= GROUP:
        raise ValueError('Text read group exceeds bound')
    fields = ' '.join(f'blob{i}: object(expression: {json.dumps(REVISION + ":" + path)}) '
                      '{ ... on Blob { oid byteSize isBinary text } }' for i, path in enumerate(paths))
    query = 'query { repository(owner:"zhuohaouw", name:"SlideAudit") { ' + fields + ' } }'
    response = subprocess.check_output(['gh', 'api', 'graphql', '-f', 'query=' + query])
    if len(response) > 4 * 1024**2:
        raise ValueError('Text response exceeds bound')
    return decode_nodes(paths, plan, json.loads(response))


def collect(plan, cache, reuse_caches):
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / 'sources.json'
    entries = json.loads(target.read_text()) if target.exists() else []
    seen = set()
    for r in entries:
        if r['path'] not in plan['files'] or r['path'] in seen:
            raise ValueError('Unexpected/repeated cached source path')
        blob, size = plan['files'][r['path']]
        data = (cache / blob).read_bytes()
        checked(data, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (REPO, REVISION, blob, size, sha(data)):
            raise ValueError('Cached source receipt differs')
        seen.add(r['path'])
    reused, downloaded = 0, 0
    def accept(path, data):
        blob, size = plan['files'][path]
        checked(data, blob, size)
        (cache / blob).write_bytes(data)
        entries.append({'repo': REPO, 'revision': REVISION, 'path': path, 'git_blob_sha': blob,
                        'bytes': size, 'sha256': sha(data)})
        atomic_json(target, entries)
        seen.add(path)
    pending = []
    for path, (blob, size) in plan['files'].items():
        if path in seen:
            continue
        cached = next((folder / blob for folder in [cache, *reuse_caches] if (folder / blob).exists()), None)
        if cached is not None:
            data = cached.read_bytes()
            checked(data, blob, size)
            accept(path, data)
            reused += len(data)
        else:
            pending.append(path)
    for start in range(0, len(pending), GROUP):
        paths = pending[start:start + GROUP]
        verified = fetch(paths, plan)
        for path in paths:
            downloaded += len(verified[path])
            if downloaded > LIMIT:
                raise ValueError('Fixed plan allowance exceeded')
            accept(path, verified[path])
        print(json.dumps({'state': 'source_text_group_verified', 'verified_plan_files': len(entries),
                          'expected_plan_files': len(plan['files']), 'new_text_bytes': downloaded}), flush=True)
    print(json.dumps({'state': 'complete', 'source_files_verified': len(entries), 'new_text_bytes': downloaded,
                      'verified_cached_blob_bytes_reused': reused, 'images_downloaded': 0}))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--plan', type=Path, required=True)
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--reuse-cache', type=Path, action='append', default=[])
    a = p.parse_args()
    plan = checked_plan(a.plan)
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + LIMIT:
        raise RuntimeError('Disk reserve reached')
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect(plan, a.cache, a.reuse_cache)
