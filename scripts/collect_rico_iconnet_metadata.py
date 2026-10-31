#!/usr/bin/env python3
"""Collect reviewed iconnet evaluation text only; preserve frozen earlier adapters."""
import fcntl
import json
import shutil

import requests

from collect_rico_train_metadata import ROOT, atomic_json, bounded_response, checked, sha

PLAN = ROOT / 'intake/discovery/20261031-rico-iconnet-eval-plan.json'
FILES = {'README.md': ['38d8c64ba7084630b554c3eba4aa6002bfd0d1d7', 5471],
         'LICENSE': ['e100aff6acc25dad98b144f76c4903419c5e99c1', 20139],
         'data/iconnet/val.json': ['cae0eaae20ae3406291871f237cf147662da0375', 6802205],
         'data/iconnet/test.json': ['48931f778b66a26c28d31da0a32327f548c8db99', 6947097]}
BUDGET = 16 * 1024**2


def reviewed_plan():
    p = json.loads(PLAN.read_text())
    if ((p['repo'], p['revision'], p['data_license']) != ('google-research-datasets/rico_semantics', '6e1a71f1490a68cc1f4f3109397adeca7c6b58df', 'CC-BY-SA-4.0') or
            p['files'] != FILES or p['maximum_new_text_bytes'] != BUDGET):
        raise ValueError('Iconnet evaluation identity/license/file allowance differs')
    return p


def collect():
    p = reviewed_plan()
    cache, reuse = ROOT / p['cache'], ROOT / p['reuse_notice_cache']
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + BUDGET:
        raise RuntimeError('Cloud free-disk reserve reached')
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / 'sources.json'
    receipts = json.loads(path.read_text()) if path.exists() else []
    seen = set()
    for r in receipts:
        if r['path'] not in FILES or r['path'] in seen:
            raise ValueError('Iconnet cached path set differs')
        blob, size = FILES[r['path']]
        data = (cache / blob).read_bytes(); checked(data, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (p['repo'], p['revision'], blob, size, sha(data)):
            raise ValueError('Iconnet cache identity or SHA differs')
        seen.add(r['path'])
    downloaded, reused = 0, 0
    for name, (blob, size) in FILES.items():
        if name in seen: continue
        target = cache / blob
        if target.exists(): data = target.read_bytes()
        elif name in ('README.md', 'LICENSE') and (reuse / blob).exists():
            data = (reuse / blob).read_bytes(); reused += len(data)
        else:
            if downloaded + size > BUDGET: raise ValueError('Iconnet text allowance exceeded')
            url = f"https://raw.githubusercontent.com/{p['repo']}/{p['revision']}/{name}"
            with requests.get(url, stream=True, timeout=(20, 60), headers={'Accept-Encoding': 'identity'}) as response:
                data = bounded_response(response, size)
            downloaded += len(data)
        checked(data, blob, size)
        if not target.exists():
            temporary = target.with_suffix('.verified.tmp'); temporary.write_bytes(data); temporary.replace(target)
        receipts.append({'repo': p['repo'], 'revision': p['revision'], 'path': name, 'git_blob_sha': blob, 'bytes': size, 'sha256': sha(data)})
        atomic_json(path, receipts)
    return {'source': 'rico-iconnet-val-test', 'verified_text_files': len(receipts), 'new_text_bytes': downloaded,
            'verified_notice_bytes_reused': reused, 'native_media_downloaded': 0, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        print(json.dumps(collect()), flush=True)
