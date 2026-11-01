#!/usr/bin/env python3
"""Collect bounded fixed original glossary text members; never enter image directories."""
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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-031'
FILES={'xrot_axis/content.md': ['dfb816c1cd7f4186b6be0f689269b04ee79dbcd3', 1447], 'xrot_axis/term.textproto': ['250832892aba63a6d6495f32b008acc5967482d0', 348], 'year_axis/content.md': ['43cc901a9b9f68ef0a127d3f7e252b6ffc2909c2', 1748], 'year_axis/term.textproto': ['f3c63e12872726e8861c997f36282068ccbf4bc2', 347], 'yela_axis/content.md': ['ddb64b39dd8d1e6722a6377e81b5a4c2930514a9', 1375], 'yela_axis/term.textproto': ['2b379840978febb55ef3e945e1df29ede3106311', 382], 'yrot_axis/content.md': ['6715717292e8364b05e90ff1219b85c315ae8cf1', 1441], 'yrot_axis/term.textproto': ['555cbc5fcc67217babc8e70d9cac1aee6f613572', 348], 'zrot_axis/content.md': ['822fe4cec0a3a780252a2b4658f7c4b4a652af7b', 1345], 'zrot_axis/term.textproto': ['6707965d65f88469ed834b4b8c980f743cc1ccc4', 348]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==9129 and len(FILES)==10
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
    assert len(records)==10 and sum(row['bytes'] for row in records.values())==9129
    print(json.dumps({'state':'bounded_fixed_original_glossary_text_members_verified','source_text_members':10,'source_text_bytes':9129,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
