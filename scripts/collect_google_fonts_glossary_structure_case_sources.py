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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-016'
FILES={'ascenders_descenders/content.md': ['2bee9470f9a7ef3c1a8ee895fc9f9e08a311a1e9', 1392], 'ascenders_descenders/term.textproto': ['080500b412a456401114b8db1a3493be5d81b533', 311], 'cap_height/content.md': ['e34c99a6c6251bb7961aa26774bcf2eda894c359', 760], 'cap_height/term.textproto': ['33b0d329766cf08d1ac829aac09512c37861f265', 239], 'counter/content.md': ['c46d7381662cd3370c10f74c383e41596984f25e', 613], 'counter/term.textproto': ['a70bbcca16194972795588eedb5386673f6e47e7', 219], 'terminal/content.md': ['6f446e6711315f5af02df92cf60a248d23ccd679', 781], 'terminal/term.textproto': ['a99ff934cbff95673b5b9cfd9b84979700be2f50', 171], 'uppercase_lowercase/content.md': ['830dd955c88a17702fd4873b6fca70cb8d45cb70', 1216], 'uppercase_lowercase/term.textproto': ['3810cfb7883d922f823072759ec2690344678141', 248], 'small_caps/content.md': ['0933aa66eae3c13995cd368e9f679f5857ad2df0', 1446], 'small_caps/term.textproto': ['5a189626eef476056d78fc61d46da869d803d137', 248], 'alternates/content.md': ['d511178064a8f4c2a2807ea6231decc5be2b1a70', 1084], 'alternates/term.textproto': ['84e2fc675610cf60db6a9c5ccdcf38c61d9ac27c', 216], 'diacritic_accent_marks/content.md': ['5845dadbd05c1d6514069b261869aa49a14d16ee', 1294], 'diacritic_accent_marks/term.textproto': ['1d4a6de2db91941bcf9d74c9ab199be5db5e3acb', 182]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==10420 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==10420
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':10420,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
