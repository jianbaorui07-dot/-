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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-021'
FILES={'writing_system/content.md': ['6b7ab499df827937c85db07d8465003a951050c2', 1359], 'writing_system/term.textproto': ['f9f0a3102727056464ab99083a9f7c7e9407f2cd', 346], 'script/content.md': ['8b33e709a8cf389788c4c5f49f2bd408bc64b175', 1402], 'script/term.textproto': ['84783a6ba281e474d34713b30d6773c61d79213b', 380], 'alphabet/content.md': ['80e09f58cfe3abb3d2356caf67431a0022e9c2a7', 1091], 'alphabet/term.textproto': ['fb6a0ba3a4c17be4cac5b007c624ab54262fd054', 212], 'letters/content.md': ['9f5515da785eb1db718aec6153cea99dae7c9ff8', 1256], 'letters/term.textproto': ['34afe9d9528bb126bda03ea1efe671503d8af860', 222], 'latin/content.md': ['f35ac370c2a4fd9219de21da6857332d3c7aa16f', 956], 'latin/term.textproto': ['4f5c3e8cdf76f875bd07750b1cfe75c9446c9af3', 169], 'greek_script/content.md': ['09f204ec4e23f0e7a8ea8bf5da37cb1867714c76', 1406], 'greek_script/term.textproto': ['f13293830c05a177e8668e84659ba01849ac4935', 310], 'cyrillic/content.md': ['518ca90083bfa7f43970eaa30ef20ca1160bf364', 709], 'cyrillic/term.textproto': ['c13d150369c444fbac2a437baf8811a0764c382a', 232], 'cjk/content.md': ['af28b405a586e8484350394bd5c1175ba440808a', 1182], 'cjk/term.textproto': ['f4fa094d3a2d639e0c49dd9876585deca905915e', 154]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==11386 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==11386
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':11386,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
