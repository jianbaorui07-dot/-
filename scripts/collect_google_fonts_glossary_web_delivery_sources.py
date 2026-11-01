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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-023'
FILES={'licensing/content.md': ['8582851d73b5d5d4db61a04d8594da8649f864cf', 2068], 'licensing/term.textproto': ['353b6744c9458a01d416963d286885826ce94098', 372], 'web_font/content.md': ['8bf288764d06b35b9c014da6816d777636aa483c', 1238], 'web_font/term.textproto': ['26010e1f231f1cda861e333c23a87f53d3a16d00', 380], 'system_font_web_safe_font/content.md': ['f8e2c5924bc583bbe6c0e22f18c6dd961eb2846b', 1198], 'system_font_web_safe_font/term.textproto': ['79ce155f8bcf5f6b710874ed7566e073ce90b8af', 201], 'foit/content.md': ['9491a6049cbd9287da73aee53f5dc091a99db0e3', 1090], 'foit/term.textproto': ['f0f4ae8f7ba8d0d775075053e3ead27ebaf0335f', 205], 'fout/content.md': ['8a8e5204951048384c069295ccdef1464a8088cc', 705], 'fout/term.textproto': ['a5e486b447c6d59c80b99b76f38a60c7ab617938', 235], 'font_picker/content.md': ['f5f70d9513368d9a925652462343c2c9ab3bc5d1', 1214], 'font_picker/term.textproto': ['27e0740d0aec14b8a5aaaa2d26285ff1da7d0658', 207], 'file_size/content.md': ['c0ea208452fee36442fcef3a23a454a4df21da18', 1242], 'file_size/term.textproto': ['8dd576d19239854d3e8e28f72ca4f1857118fa41', 265], 'subsetting/content.md': ['2c83f7b2c8fd8bb9ff1a023fd61f866e31cd920e', 1372], 'subsetting/term.textproto': ['90b0a2e615018020a5d188f36df2dc094a109716', 220]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==12212 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==12212
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':12212,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
