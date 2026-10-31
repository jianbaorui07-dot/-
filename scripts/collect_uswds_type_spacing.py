#!/usr/bin/env python3
"""Collect the fixed original documentation/token text allowlist; never run source code."""
import argparse
import fcntl
import json
import shutil

import requests

from collect_rico_train_metadata import ROOT, atomic_json, bounded_response, checked, sha

PLAN = ROOT / 'intake/discovery/20261031-uswds-type-spacing-qualified-plan.json'
FILES = {
    'LICENSE.md': ('73c9c4969023909cdf1843235a2baf3942fe1a3f',1327),
    '_data/tokens/spacing.yml': ('93e7a53af1d76b7ce29ea1471e01a7148f9a4d70',1734),
    '_data/tokens/typesetting/letterspacing.yml': ('c17ae22d90c3ff5c5585f142de9bcfb693c8c1cc',208),
    '_data/tokens/typesetting/line-height.yml': ('4798dfd0a91667d3f42a0e3f2ca479ae6630cdb6',670),
    '_data/tokens/typesetting/measure.yml': ('cfcb544627227736f19fb36889f4b82b76581a6e',605),
    '_data/tokens/typesetting/size.yml': ('a24035dc2b2a55a62f5d57b709ce22e34ab6857b',909),
    'pages/design-tokens/spacing-units.md': ('1af24a8222daa50fa3848498aef9774157da9bdd',7391),
    'pages/design-tokens/typesetting/font-size.md': ('e3e15c5b8b826dea5c5112d345bd7f2849040684',8357),
    'pages/design-tokens/typesetting/letterspacing.md': ('d8c8453d3be1bb29feabdc89c982d51fd7be14cd',4276),
    'pages/design-tokens/typesetting/line-height.md': ('df096b5d35fa4ab7bb756a0f2a4921ab11228fd4',5995),
    'pages/design-tokens/typesetting/measure.md': ('7c9e90bdb1d65b3eb9bd0aeb755d214b8a0cb0ed',5819),
    'pages/design-tokens/typesetting/overview.md': ('13da8981e178a4d77ce61da418377313898d35cf',21836),
}


def reviewed_plan():
    p = json.loads(PLAN.read_text())
    if (p['repo'],p['revision'],p['data_license']) != ('uswds/uswds-site','af13d80f071c3d897bee422f51954d9d7d156474','CC0-1.0'):
        raise ValueError('Unreviewed original content identity or grant')
    if {k:(v['git_blob_sha'],v['bytes']) for k,v in p['files'].items()} != FILES:
        raise ValueError('Fixed source file allowlist differs')
    if p['maximum_new_text_bytes'] != 65536 or p['maximum_file_bytes'] != 32768:
        raise ValueError('Source text bounds differ')
    return p


def collect(offline=False):
    p = reviewed_plan(); cache = ROOT / p['cache']; cache.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(ROOT).free < 6*1024**3 + 65536: raise RuntimeError('Cloud disk reserve reached')
    old_path = cache / 'sources.json'; old = json.loads(old_path.read_text()) if old_path.exists() else []
    known = set()
    for r in old:
        if r['path'] in known or r['path'] not in FILES: raise ValueError('Repeated/unreviewed cache receipt')
        blob,size = FILES[r['path']]; raw = (cache / blob).read_bytes(); checked(raw,blob,size)
        if (r['repo'],r['revision'],r['git_blob_sha'],r['bytes'],r['sha256']) != (p['repo'],p['revision'],blob,size,sha(raw)):
            raise ValueError('Cached source receipt differs')
        known.add(r['path'])
    license_raw = (cache / FILES['LICENSE.md'][0]).read_bytes(); checked(license_raw,*FILES['LICENSE.md'])
    if b'worldwide through the CC0 1.0 Universal public domain dedication.' not in license_raw:
        raise ValueError('Explicit original documentation project grant differs')
    downloaded = 0
    for path,(blob,size) in FILES.items():
        if path in known: continue
        target = cache / blob
        if target.exists(): raw = target.read_bytes()
        else:
            if offline: raise FileNotFoundError('Offline source text missing: ' + path)
            if size > 32768 or downloaded + size > 65536: raise ValueError('Small source text allowance exceeded')
            url=f"https://raw.githubusercontent.com/{p['repo']}/{p['revision']}/{path}"
            with requests.get(url,stream=True,timeout=(20,60),headers={'Accept-Encoding':'identity'}) as response:
                raw=bounded_response(response,size)
            downloaded += len(raw)
        checked(raw,blob,size)
        if p['files'][path].get('sha256',sha(raw)) != sha(raw): raise ValueError('Connected source SHA differs')
        if not target.exists():
            temporary=target.with_suffix('.verified.tmp');temporary.write_bytes(raw);temporary.replace(target)
        old.append({'repo':p['repo'],'revision':p['revision'],'path':path,'git_blob_sha':blob,'bytes':size,'sha256':sha(raw)})
        atomic_json(old_path,old)
    return {'source':'uswds-original-type-spacing','verified_source_text_files':len(old),
        'total_verified_source_text_bytes':sum(r['bytes'] for r in old),'new_text_bytes':downloaded,
        'source_candidate_already_qualified':True,'native_assets_downloaded':0,'raw_material_counters_advanced':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--offline',action='store_true');a=p.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);print(json.dumps(collect(a.offline)),flush=True)
