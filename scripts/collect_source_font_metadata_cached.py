#!/usr/bin/env python3
"""Pinned small metadata collection with verified reuse across existing font caches."""
import argparse
import base64
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from collect_source_font_metadata import PIN, ROOT, checked
from read_rapidata_parquet_metadata import atomic_json


def existing_verified_blob(cache_root, blob, size):
    if not re.fullmatch('[0-9a-f]{40}', blob) or not 0 < size <= 16384:
        raise ValueError('Unreviewed metadata cache lookup identity or size')
    for receipt in sorted(cache_root.glob('font-metadata-*/sources.json')):
        for row in json.loads(receipt.read_bytes()):
            if row.get('git_blob_sha') != blob:
                continue
            if row.get('repo') != 'google/fonts' or not re.fullmatch('[0-9a-f]{40}', row.get('revision', '')) or not re.fullmatch(r'ofl/[a-z0-9]+/(METADATA\.pb|OFL\.txt)', row.get('path', '')):
                raise ValueError('Unreviewed cached font source provenance')
            if row['bytes'] != size:
                raise ValueError('Cached metadata size differs from pinned listing')
            candidate = receipt.parent / blob
            if not candidate.exists():
                continue
            raw = candidate.read_bytes()
            checked(raw, row)
            return raw, {'cached_source_receipt': str(receipt.relative_to(cache_root)), 'cached_source_reference': row}
    return None


def collect(cache, directories):
    if not 1 <= len(directories) <= 3 or len(set(directories)) != len(directories) or any(not re.fullmatch('ofl/[a-z0-9]+', directory) for directory in directories):
        raise ValueError('Expected at most three explicit OFL directories')
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + 65536:
        raise RuntimeError('Required free disk reserve reached')
    cache.mkdir(parents=True, exist_ok=True)
    entries = json.loads((cache / 'sources.json').read_bytes()) if (cache / 'sources.json').exists() else []
    for row in entries:
        if (row['repo'], row['revision']) != ('google/fonts', PIN) or str(Path(row['path']).parent) not in directories or Path(row['path']).name not in ('METADATA.pb', 'OFL.txt'):
            raise ValueError('Existing cache belongs to another batch')
        checked((cache / row['git_blob_sha']).read_bytes(), row)
    seen = {(row['revision'], row['path']) for row in entries}
    if len(seen) != len(entries):
        raise ValueError('Duplicate existing source path identity')
    reused = {}; downloaded = 0
    proofs_path = cache / 'cross-batch-cache-reuse.json'
    proofs = json.loads(proofs_path.read_bytes()) if proofs_path.exists() else []
    for directory in directories:
        if all((PIN, directory + '/' + name) in seen for name in ('METADATA.pb', 'OFL.txt')):
            continue
        listing = subprocess.check_output(['gh', 'api', f'repos/google/fonts/contents/{directory}?ref={PIN}'])
        if len(listing) > 256 * 1024:
            raise ValueError('Metadata listing exceeds its bound')
        wanted = [item for item in json.loads(listing) if item['name'] in ('METADATA.pb', 'OFL.txt')]
        if len(wanted) != 2:
            raise ValueError('Family metadata or adjacent notice missing')
        for item in wanted:
            path, blob, size = item['path'], item['sha'], item['size']
            if item['type'] != 'file' or path != directory + '/' + item['name'] or not re.fullmatch('[0-9a-f]{40}', blob) or not 0 < size <= 16384:
                raise ValueError('Unbounded or unexpected metadata member')
            if (PIN, path) in seen:
                continue
            target = cache / blob
            proof = None
            if target.exists():
                raw = target.read_bytes()
            else:
                old = existing_verified_blob(ROOT / '.collection-work/source-checks', blob, size)
                if old is not None:
                    raw, proof = old
                    reused[blob] = len(raw)
                else:
                    response = json.loads(subprocess.check_output(['gh', 'api', f'repos/google/fonts/git/blobs/{blob}']))
                    if response['encoding'] != 'base64' or response['sha'] != blob:
                        raise ValueError('Unexpected pinned metadata response')
                    raw = base64.b64decode(response['content'])
                    downloaded += len(raw)
            row = {'repo': 'google/fonts', 'revision': PIN, 'path': path, 'git_blob_sha': blob, 'bytes': size, 'sha256': hashlib.sha256(raw).hexdigest()}
            checked(raw, row)
            raw.decode('utf8')
            if downloaded > 65536 or sum(entry['bytes'] for entry in entries) + len(raw) > 65536:
                raise ValueError('Bounded small-text batch allowance reached')
            if not target.exists():
                target.write_bytes(raw)
            if proof is not None:
                proofs.append({**proof, 'destination_source_reference': row, 'source_path_identity_equated': False, 'content_bytes_reused_after_git_blob_and_sha256_verification': True})
                atomic_json(proofs_path, proofs)
            entries.append(row)
            seen.add((PIN, path))
            atomic_json(cache / 'sources.json', entries)
    print(json.dumps({'state': 'source_metadata_verified_with_cross_batch_cache_reuse', 'source_paths': len(entries), 'text_bytes_downloaded_this_run': downloaded, 'unique_cached_blobs_reused_this_run': len(reused), 'unique_cached_bytes_reused_this_run': sum(reused.values()), 'native_files_downloaded': 0}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--directory', action='append', required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect(args.cache, args.directory)
