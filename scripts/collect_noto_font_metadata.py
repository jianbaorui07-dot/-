#!/usr/bin/env python3
"""Collect four explicitly reviewed Noto text blobs; no binaries or generic cap change."""
import argparse
import base64
import fcntl
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from collect_source_font_metadata import PIN, ROOT, checked
from read_rapidata_parquet_metadata import atomic_json

EXPECTED = {
    'ofl/notoserifdisplay/METADATA.pb': ('9d5c80f402214b2af2e4056749213f75e8ba48fe', 18029),
    'ofl/notoserifdisplay/OFL.txt': ('94d1bf7b52481343e2983fb7751e8b7abe1ea07b', 4350),
    'ofl/notosans/METADATA.pb': ('87f93924f3fa3dbdfd2a5e38329d409159fa5126', 32340),
    'ofl/notosans/OFL.txt': ('6843f31878c9945e1e71e1baa275546b4eefead8', 4396),
}
BUDGET = 65536


def validate_plan(items):
    selected = [item for item in items if item['path'] in EXPECTED]
    if len(selected) != len(EXPECTED) or {r['path'] for r in selected} != set(EXPECTED):
        raise ValueError('Missing or duplicate reviewed text member')
    for item in selected:
        if item['type'] != 'file' or (item['sha'], item['size']) != EXPECTED[item['path']]:
            raise ValueError('Reviewed member identity changed')
    if sum(item['size'] for item in selected) > BUDGET:
        raise ValueError('Reviewed text budget exceeded')
    return selected


def collect(cache):
    cache.mkdir(parents=True, exist_ok=True)
    source_path = cache / 'sources.json'
    entries = json.loads(source_path.read_text()) if source_path.exists() else []
    seen = set()
    for row in entries:
        if row['repo'] != 'google/fonts' or row['revision'] != PIN or row['path'] not in EXPECTED:
            raise ValueError('Cache source identity changed')
        if (row['git_blob_sha'], row['bytes']) != EXPECTED[row['path']] or row['path'] in seen:
            raise ValueError('Duplicate or changed cached member')
        checked((cache / row['git_blob_sha']).read_bytes(), row)
        seen.add(row['path'])
    if seen == set(EXPECTED):
        print(json.dumps({'state': 'source_metadata_verified', 'source_files': 4, 'text_bytes_downloaded_this_run': 0})); return
    items = []
    for directory in sorted({str(Path(path).parent) for path in EXPECTED}):
        listing = subprocess.check_output(['gh', 'api', f'repos/google/fonts/contents/{directory}?ref={PIN}'])
        if len(listing) > 262144: raise ValueError('Directory response exceeds bound')
        items.extend(json.loads(listing))
    plan = validate_plan(items)
    downloaded = 0
    for item in plan:
        if item['path'] in seen: continue
        blob = item['sha']; target = cache / blob
        if target.exists(): data = target.read_bytes()
        else:
            response = subprocess.check_output(['gh', 'api', f'repos/google/fonts/git/blobs/{blob}'])
            if len(response) > 65536: raise ValueError('Blob response exceeds text bound')
            payload = json.loads(response)
            if payload['encoding'] != 'base64' or payload['sha'] != blob or payload['size'] != item['size']:
                raise ValueError('Blob response identity changed')
            data = base64.b64decode(payload['content']); downloaded += len(data)
            if downloaded > BUDGET: raise ValueError('Text budget exceeded')
        row = {'repo': 'google/fonts', 'revision': PIN, 'path': item['path'], 'git_blob_sha': blob,
               'bytes': item['size'], 'sha256': hashlib.sha256(data).hexdigest()}
        checked(data, row)
        if not target.exists(): target.write_bytes(data)
        entries.append(row); seen.add(row['path']); atomic_json(source_path, entries)
    print(json.dumps({'state': 'source_metadata_verified', 'source_files': len(entries),
                      'text_bytes_downloaded_this_run': downloaded, 'font_binaries_downloaded': 0}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--cache', type=Path, required=True); args = parser.parse_args()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + BUDGET: raise RuntimeError('Disk reserve reached')
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); collect(args.cache)
