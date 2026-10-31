#!/usr/bin/env python3
"""Collect reviewed guidance text only; source commands, templates and assets are data."""
import fcntl
import json
import shutil

import requests

from collect_rico_train_metadata import ROOT, atomic_json, bounded_response, checked, sha

PLAN = ROOT / 'intake/discovery/20261031-govuk-guidance-prose-plan.json'
FILES = {
    'README.md': ['8019ac084e9ba11038d867c3fd75585e98d5b509', 3951],
    'LICENSE': ['add5463120684a333be3ccb5d61f816180d1f98b', 1101],
    'views/partials/_footer.njk': ['cd969a5bb6a8d972f74f1d8b4bf9b9e318ef325c', 723],
    'src/styles/typeface/index.md': ['507dbed627d2467bf5a4705f084b0d82c2705a6f', 1047],
    'src/styles/type-scale/index.md': ['b3b4c872e1463fe8ce2fcf3a964de80e64c76d57', 6436],
    'src/styles/headings/index.md': ['8afa3eaa6692e5b49240762bc401cbe3a1080371', 2137],
    'src/styles/paragraphs/index.md': ['6b88475d1f96aab972f3d40e53ed9daa0a01b038', 1126],
    'src/styles/spacing/index.md': ['3bfeefa4044f7d9b41d6a64480111f40b759bfab', 8374],
    'src/styles/layout/index.md': ['a2c0ed9e3de87ba5fa90d82a7974131ff00e508f', 7391],
    'src/styles/colour/index.md': ['cb48482796ee7aeecdc67298e6325493ffc6ad6a', 3941],
}
BUDGET = 256 * 1024


def reviewed_plan():
    p = json.loads(PLAN.read_text())
    if ((p['repo'], p['revision'], p['prose_license']) != ('alphagov/govuk-design-system', 'cafbeeac22fcbaadd0112d90c777322e31cd439c', 'OGL-UK-3.0') or
            p['files'] != FILES or p['maximum_new_text_bytes'] != BUDGET):
        raise ValueError('Guidance text version/license/allowlist differs')
    if p['primary_license_evidence']['statement'] != 'All content is available under the Open Government Licence v3.0, except where otherwise stated':
        raise ValueError('Explicit website content license evidence differs')
    return p


def verified_standard(cache):
    r = json.loads((cache / 'license-standard/source.json').read_text())
    raw = (cache / 'license-standard/OGL-UK-3.0.txt').read_bytes()
    checked(raw, r['git_blob_sha'], r['bytes'])
    if sha(raw) != r['sha256'] or r['git_blob_sha'] != 'febac4164b8129279b128c5eabaca5de70d1170c':
        raise ValueError('Captured public standard license text differs')
    if b'Contains public sector information licensed under the Open Government Licence v3.0.' not in raw:
        raise ValueError('Original attribution condition differs')
    return r


def collect():
    p = reviewed_plan(); cache = ROOT / p['cache']
    verified_standard(cache)
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + BUDGET:
        raise RuntimeError('Cloud disk reserve reached')
    cache.mkdir(parents=True, exist_ok=True)
    receipt_path = cache / 'sources.json'
    receipts = json.loads(receipt_path.read_text()) if receipt_path.exists() else []
    seen = set()
    for r in receipts:
        if r['path'] in seen or r['path'] not in FILES:
            raise ValueError('Guidance cache file paths differ')
        blob, size = FILES[r['path']]; raw = (cache / blob).read_bytes(); checked(raw, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (p['repo'], p['revision'], blob, size, sha(raw)):
            raise ValueError('Existing connected-source receipt differs')
        seen.add(r['path'])
    downloaded = 0
    for path, (blob, size) in FILES.items():
        if path in seen: continue
        target = cache / blob
        if target.exists(): raw = target.read_bytes()
        else:
            if downloaded + size > BUDGET: raise ValueError('Guidance text allowance exceeded')
            url = f"https://raw.githubusercontent.com/{p['repo']}/{p['revision']}/{path}"
            with requests.get(url, stream=True, timeout=(20, 60), headers={'Accept-Encoding': 'identity'}) as response:
                raw = bounded_response(response, size)
            downloaded += len(raw)
        checked(raw, blob, size)
        if not target.exists():
            temporary = target.with_suffix('.verified.tmp'); temporary.write_bytes(raw); temporary.replace(target)
        receipts.append({'repo': p['repo'], 'revision': p['revision'], 'path': path, 'git_blob_sha': blob,
                         'bytes': size, 'sha256': sha(raw), 'read_transport': 'fixed_public_raw_github_text'})
        atomic_json(receipt_path, receipts)
    return {'source': 'govuk-original-guidance-prose', 'verified_small_text_files': len(receipts),
            'total_verified_source_text_bytes': sum(r['bytes'] for r in receipts), 'new_text_bytes': downloaded,
            'source_candidate_already_qualified_in_parent': True, 'native_assets_downloaded': 0, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        print(json.dumps(collect()), flush=True)
