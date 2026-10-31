#!/usr/bin/env python3
"""Read the two reviewed grouping evaluation JSON files, without media or train."""
import fcntl
import json
import shutil

import requests

from collect_rico_train_metadata import ROOT, atomic_json, bounded_response, checked, sha

PLAN = ROOT / 'intake/discovery/20261031-rico-grouping-eval-plan.json'
IDENTITY = ('google-research-datasets/rico_semantics', '6e1a71f1490a68cc1f4f3109397adeca7c6b58df', 'CC-BY-SA-4.0')
FILES = {'README.md': ['38d8c64ba7084630b554c3eba4aa6002bfd0d1d7', 5471],
         'LICENSE': ['e100aff6acc25dad98b144f76c4903419c5e99c1', 20139],
         'data/grouping/val.json': ['fd318f8250bf7d9923203835445563d54d1c91ee', 7612718],
         'data/grouping/test.json': ['f26a7b38d6b5022c96ad1ed15c009cb6b634a26a', 7616926]}
BUDGET = 16 * 1024**2


def reviewed_plan():
    p = json.loads(PLAN.read_text())
    if (p['repo'], p['revision'], p['data_license']) != IDENTITY or p['files'] != FILES or p['maximum_new_text_bytes'] != BUDGET:
        raise ValueError('Grouping annotation allowlist or data license differs')
    return p


def collect():
    p = reviewed_plan()
    cache, reuse = ROOT / p['cache'], ROOT / p['reuse_notice_cache']
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + BUDGET:
        raise RuntimeError('Cloud disk reserve reached')
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / 'sources.json'
    receipts = json.loads(path.read_text()) if path.exists() else []
    seen = set()
    for r in receipts:
        if r['path'] in seen or r['path'] not in FILES:
            raise ValueError('Grouping cache file paths differ')
        blob, size = FILES[r['path']]
        raw = (cache / blob).read_bytes()
        checked(raw, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (p['repo'], p['revision'], blob, size, sha(raw)):
            raise ValueError('Grouping cache identity or checksum differs')
        seen.add(r['path'])
    downloaded, reused = 0, 0
    for source_path, (blob, size) in FILES.items():
        if source_path in seen:
            continue
        target = cache / blob
        if target.exists():
            raw = target.read_bytes()
        elif source_path in ('README.md', 'LICENSE') and (reuse / blob).exists():
            raw = (reuse / blob).read_bytes(); reused += len(raw)
        else:
            if size + downloaded > BUDGET:
                raise ValueError('Grouping metadata byte allowance exceeded')
            url = f"https://raw.githubusercontent.com/{p['repo']}/{p['revision']}/{source_path}"
            with requests.get(url, stream=True, timeout=(20, 60), headers={'Accept-Encoding': 'identity'}) as response:
                raw = bounded_response(response, size)
            downloaded += len(raw)
        checked(raw, blob, size)
        if not target.exists():
            temporary = target.with_suffix('.verified.tmp'); temporary.write_bytes(raw); temporary.replace(target)
        receipts.append({'repo': p['repo'], 'revision': p['revision'], 'path': source_path,
                         'git_blob_sha': blob, 'bytes': size, 'sha256': sha(raw)})
        atomic_json(path, receipts)
    return {'source': 'rico-grouping-val-test', 'verified_text_files': len(receipts), 'new_text_bytes': downloaded,
            'verified_notice_bytes_reused': reused, 'native_media_downloaded': 0, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        print(json.dumps(collect()), flush=True)
