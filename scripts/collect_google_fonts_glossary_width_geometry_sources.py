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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-019'
FILES={'condensed_narrow_compressed/content.md': ['86cf95d7b3510d87bb4d7f4da6b9489d617c7a99', 1099], 'condensed_narrow_compressed/term.textproto': ['9d9b06b0e15382bd1de954cd8901cb8f1772fd53', 363], 'wide_extended/content.md': ['3a060f1367f0cac60c4746efb488b7c0ef80e63d', 755], 'wide_extended/term.textproto': ['6f30885ab3e7874849f410a9fb3d29bae35d8daa', 364], 'multiplexed_duplexed_uniwidth/content.md': ['d0b31861897a666f58c3783f2d7557817c5aa2e4', 945], 'multiplexed_duplexed_uniwidth/term.textproto': ['17bf11fa7e7eef224b6ac50a36d0f04dcf0e5088', 181], 'point_size/content.md': ['47f150d96d72e47523d64766687c346d666c9ea1', 1479], 'point_size/term.textproto': ['fd5442cd0ac159a3e5dd18b78775ae9301623cc7', 271], 'spacing/content.md': ['407d9d03a0af2f197a12ba6916641167d093eca1', 1337], 'spacing/term.textproto': ['549406c6ff0de5a7fb1e9983978c6c390e1a6b0e', 216], 'scale/content.md': ['9641719d2e30c07be51a6f0643719027fb481617', 1890], 'scale/term.textproto': ['ed1208126925441b655def70ed73906ab3811be3', 156], 'overshoot/content.md': ['15e8ec0abcc7b4a016639c2cbb6b09768996fbe2', 1409], 'overshoot/term.textproto': ['0c7bd09586551bc6aeb22a96c1b24a856647a840', 281], 'ink_trap/content.md': ['c8b2db9d7b7d2483fae98abb5f1bfb301154be61', 972], 'ink_trap/term.textproto': ['be60556aec309fc6f9ed294f9a0811077b8d3d72', 206]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==11924 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==11924
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':11924,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
