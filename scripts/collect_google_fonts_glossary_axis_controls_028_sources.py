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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-028'
FILES={'ytlc_axis/content.md': ['42e6f82d37c960d9c87c09cd269fb461326260b3', 1842], 'ytlc_axis/term.textproto': ['6a5dc7f4480747273629132ddf1b15930eb1d37c', 211], 'ytuc_axis/content.md': ['a91ff43d32e3824329fae68da4246dcca0c62ad1', 1408], 'ytuc_axis/term.textproto': ['fbec1eac68d80a9437efab5c52abbff2092df402', 220], 'arrr_axis/content.md': ['4c40b032a7bc9bfbaf3f62ce24f0d2df7f72d3a1', 1390], 'arrr_axis/term.textproto': ['5afbc5b81c385b4dde8d7b1d0ebb437a3917ddef', 338], 'bled_axis/content.md': ['e8c5d0cc3ff94a54b130258218cdd9658e594598', 1537], 'bled_axis/term.textproto': ['1657b34850a352a50ab6562651fcd2e5c43bd80d', 375], 'bnce_axis/content.md': ['dde79f8c6a35e00c608ef6c55968e981b4b864b0', 1604], 'bnce_axis/term.textproto': ['049b30bc93fb38680e25a3dd5dcb961adf08830a', 374], 'edpt_axis/content.md': ['e1d9590d561287517ae7125a381e0732e79e37d7', 1553], 'edpt_axis/term.textproto': ['4727ccd58e6f09618f6081a9f40819bbb0854698', 330], 'ehlt_axis/content.md': ['759486c76c96159738a0f7367a951cfc2af38b9c', 1645], 'ehlt_axis/term.textproto': ['8016e3bb351ce0ae2b9ff174c20b0d11da40c4e4', 366], 'elgr_axis/content.md': ['e5704949ac27cee6f2b3a2f96b0b5e73dedccc37', 1945], 'elgr_axis/term.textproto': ['bb690edf00e4112f2979809c5cea70ef13d75316', 337]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==15475 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==15475
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':15475,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
