#!/usr/bin/env python3
"""Finish one reviewed fixed small-text batch; no native font or configurable URL input."""
import base64
import fcntl
import json
from pathlib import Path
import shutil
import subprocess

from collect_source_font_metadata import PIN, ROOT, checked
from read_rapidata_parquet_metadata import atomic_json

REVIEWED = [
    ('ofl/notoserif/METADATA.pb', '5e878ae462bf8dca275c79b27ed821bef65f32a4', 29397),
    ('ofl/notoserif/OFL.txt', '6843f31878c9945e1e71e1baa275546b4eefead8', 4396),
]
CACHE = ROOT / '.collection-work/source-checks/font-metadata-085'


def collect():
    import hashlib
    entries = json.loads((CACHE / 'sources.json').read_bytes())
    allowed = {f'ofl/{family}/{filename}' for family in ('playfair', 'intertight', 'notoserif') for filename in ('METADATA.pb', 'OFL.txt')}
    seen = set()
    for row in entries:
        if (row['repo'], row['revision']) != ('google/fonts', PIN) or row['path'] not in allowed or row['path'] in seen:
            raise ValueError('Existing cache differs from this reviewed batch')
        checked((CACHE / row['git_blob_sha']).read_bytes(), row)
        seen.add(row['path'])
    assert {f'ofl/{family}/{filename}' for family in ('playfair', 'intertight') for filename in ('METADATA.pb', 'OFL.txt')} <= seen
    assert sum(size for _, _, size in REVIEWED) == 33793
    assert sum(row['bytes'] for row in entries if row['path'].split('/')[1] != 'notoserif') == 11866
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + 33793:
        raise RuntimeError('Required free disk reserve reached')
    downloaded = 0
    for path, blob, size in REVIEWED:
        if path in seen:
            row = next(row for row in entries if row['path'] == path)
            assert row['git_blob_sha'] == blob and row['bytes'] == size
            continue
        assert 0 < size <= 32768
        original_listing = json.loads((CACHE / 'notoserif-listing.json').read_bytes())
        item = next(item for item in original_listing if item['path'] == path)
        assert (item['type'], item['sha'], item['size']) == ('file', blob, size)
        target = CACHE / blob
        if target.exists():
            raw = target.read_bytes()
        else:
            response = json.loads(subprocess.check_output(['gh', 'api', f'repos/google/fonts/git/blobs/{blob}']))
            assert response['sha'] == blob and response['encoding'] == 'base64'
            raw = base64.b64decode(response['content'], validate=False)
            downloaded += len(raw)
        row = {'repo': 'google/fonts', 'revision': PIN, 'path': path, 'git_blob_sha': blob, 'bytes': size, 'sha256': hashlib.sha256(raw).hexdigest()}
        checked(raw, row)
        raw.decode('utf8')
        assert downloaded <= 33793 and sum(entry['bytes'] for entry in entries) + len(raw) <= 65536
        if not target.exists():
            target.write_bytes(raw)
        entries.append(row)
        seen.add(path)
        atomic_json(CACHE / 'sources.json', entries)
    assert seen == allowed and len(entries) == 6 and sum(row['bytes'] for row in entries) == 45659
    print(json.dumps({'state': 'six_fixed_small_metadata_notice_texts_verified', 'source_files': 6, 'total_text_bytes': 45659, 'bytes_downloaded_this_run': downloaded, 'native_files_downloaded': 0}))


if __name__ == '__main__':
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        collect()
