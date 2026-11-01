#!/usr/bin/env python3
"""Collect sixteen fixed original glossary text members; never enter image directories."""
import base64
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from collect_source_font_metadata import PIN, ROOT, checked
from collect_google_fonts_glossary_sources import existing_text
from read_rapidata_parquet_metadata import atomic_json

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-020'
FILES={'classification/content.md': ['f32aaeb9930a1c916bb70150df750bd783d65d86', 615], 'classification/term.textproto': ['72513852a42dfc0dc5c0617e8d7b3ca8b1bfd6cf', 241], 'geometric/content.md': ['99cbd22c24b6365b1a5eb23a5b00dc60ef05fd43', 1446], 'geometric/term.textproto': ['baf965b26c6b6263391dac5a6d65411425603a59', 209], 'grotesque_neo_grotesque/content.md': ['ef00fc5858e5b99c8c08e9c7e1b6941bacca126a', 788], 'grotesque_neo_grotesque/term.textproto': ['dd8685ac75f8b43c26383b908a25a4990edeb5f2', 257], 'humanist_old_style/content.md': ['4831fdeb556320265663ab1050999e5f7b8a9690', 1574], 'humanist_old_style/term.textproto': ['ee8648419d1eaa75f337c1b808d899675aa2da74', 260], 'transitional_neo_classical/content.md': ['937aaaa448d87279f2abf7e28398af90822236e2', 1169], 'transitional_neo_classical/term.textproto': ['78d3027c1445cd8f465be5be9fa58c49109d89e5', 249], 'blackletter/content.md': ['dcd5ff275a99ca2a43777ccae32ce613d2cca6f6', 696], 'blackletter/term.textproto': ['36e6f26b848f07581010ad1e54b80b0c5524b371', 215], 'script_typeface_style/content.md': ['b08ee63817df16f8f71d41b7132c5ebe4785dd90', 1033], 'script_typeface_style/term.textproto': ['d1bb5e5a0805519bd88f07e98b226138fb36605e', 286], 'bespoke_custom_type/content.md': ['8253943c6f4ed51501a8767a66cf0b7e21fafac3', 1085], 'bespoke_custom_type/term.textproto': ['f321d007d199bed52e8280c8b8dbd006119f193a', 314]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==10437 and len(FILES)==16
    CACHE.mkdir(parents=True,exist_ok=True);target=CACHE/'source-files.json';records=json.loads(target.read_bytes()) if target.exists() else {}
    for path,row in records.items():
        if not path.startswith(PREFIX) or path[len(PREFIX):] not in FILES or (row['repo'],row['revision'])!=('google/fonts',PIN):raise ValueError('Existing glossary cache scope differs')
        checked((CACHE/row['git_blob_sha']).read_bytes(),row)
    downloaded=reused=0
    for relative,(blob,size) in FILES.items():
        path=PREFIX+relative
        if path in records:continue
        term,name=relative.split('/');tree=json.loads((CACHE/(term+'-tree.json')).read_bytes());item=next(item for item in tree['tree'] if item['path']==name)
        if (item['type'],item['sha'],item['size'])!=('blob',blob,size) or not 0<size<=16384:raise ValueError('Unexpected fixed glossary text member')
        local=CACHE/blob
        raw=local.read_bytes() if local.exists() else existing_text(blob,size)
        if raw is None:
            response=json.loads(subprocess.check_output(['gh','api',f'repos/google/fonts/git/blobs/{blob}']))
            if response['encoding']!='base64' or response['sha']!=blob:raise ValueError('Unexpected fixed text response')
            raw=base64.b64decode(response['content']);downloaded+=len(raw)
        else:reused+=len(raw)
        row={'repo':'google/fonts','revision':PIN,'git_blob_sha':blob,'bytes':size,'sha256':hashlib.sha256(raw).hexdigest(),'data_license':'CC-BY-SA-4.0','source':'GitHub_fixed_ref'}
        checked(raw,row);raw.decode('utf8')
        if downloaded>65536 or sum(row['bytes'] for row in records.values())+len(raw)>65536:raise ValueError('Bounded original text allowance reached')
        if not local.exists():local.write_bytes(raw)
        records[path]=row;atomic_json(target,records)
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==10437
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':10437,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
