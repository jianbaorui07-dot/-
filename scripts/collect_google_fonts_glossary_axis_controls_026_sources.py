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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-026'
FILES={'width_axis/content.md': ['d565319c062fda0afd2765486ad57b7204179964', 2107], 'width_axis/term.textproto': ['023744681ac1d75658cb9008772366a3098d15dc', 297], 'optical_size_axis/content.md': ['d476711661fe1b341b105dc9353a69f477af5485', 2903], 'optical_size_axis/term.textproto': ['93405da251b4e8ed9dd93ec90fdd507e0346d1d8', 315], 'grade_axis/content.md': ['33c54b37aa345230c16a98fbe59c33fc32c09f73', 2076], 'grade_axis/term.textproto': ['9bb4b7d6cefe679552cfe1944d238589b01e1840', 341], 'italic_axis/content.md': ['160c5558e66e4f593ba6937f78b9722472da28f1', 2095], 'italic_axis/term.textproto': ['18549c647afc141ad67be3e94d6e4ab4e3e41a7d', 306], 'slant_axis/content.md': ['fcaf466fd121f7a228d9519bfb82fc5e1456cc78', 2338], 'slant_axis/term.textproto': ['17c0f4cd66a8bd52c0e8a9b0d6e4c25c5a2b95ef', 316], 'monospace_axis/content.md': ['c8e73dbc8733a1219e6fb9ce5d19a82c0fa1be68', 1545], 'monospace_axis/term.textproto': ['6b49ba0be2cb9cdef2bc3bfd3d37fabf72f7a382', 320], 'fill_axis/content.md': ['cd5619c96286b0608f47fc41c193d99064ba8000', 1470], 'fill_axis/term.textproto': ['a24fdc0142e9e44c798e66569778e741df5ae61a', 344], 'contrast_axis/content.md': ['adb25f6f82e7cdce0beaad7990583a5a597fae93', 1597], 'contrast_axis/term.textproto': ['6be69860a7f2d838e92393e7913d2833e0d7b06f', 356]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==18726 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==18726
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':18726,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
