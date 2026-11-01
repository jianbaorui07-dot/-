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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-024'
FILES={'abugidas_alphasyllabary/content.md': ['072f2c21521b928936ff3a32697ef9849679c3e3', 1347], 'abugidas_alphasyllabary/term.textproto': ['b749e63a550bf7dd6d592c9239f9ced03bf16dff', 250], 'shaping/content.md': ['0e02df6d8a0e65224172d40547af02185a415409', 2449], 'shaping/term.textproto': ['b666f2c230d5ea45d94451f850e5e91aaf3e1faf', 205], 'homoglyph/content.md': ['bb15925fd3fe0b83d7a94bfb8d65d78223287627', 1593], 'homoglyph/term.textproto': ['f2e5a6f2471bf957c9a1264c074b1c42dff5fecd', 205], 'tofu/content.md': ['8238a6b3d4d248adc111646996c5ba0e69fa1cf0', 1073], 'tofu/term.textproto': ['e34004c74840495ea8094267ba84f4c29d9a331e', 208], 'placeholder_text/content.md': ['72eabecbcde3e3f3015ed198b72bc7fd6d1bc005', 1085], 'placeholder_text/term.textproto': ['50d4cd76e5102e2a4a23a733938380f3a2e39189', 207], 'emoji/content.md': ['0faba87d26c0f6ad0a0bfe2ddb0ae0546bb54fa4', 1575], 'emoji/term.textproto': ['031a68d7b6530523785d8639870bf392530d842d', 183], 'icon_font/content.md': ['c2af22a71442a0bca9160ba9ed0bdc2645b7bc84', 1185], 'icon_font/term.textproto': ['a573130903fa93e7756620785c9dae336b186790', 170], 'icon_symbol/content.md': ['de7d3f93309c8e0a0788735a8014cabf8057dc98', 957], 'icon_symbol/term.textproto': ['43f69547ba38a22be6781ca83bba53022f5fca5b', 237]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==12929 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==12929
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':12929,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
