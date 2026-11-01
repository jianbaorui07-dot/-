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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-027'
FILES={'casual_axis/content.md': ['69991abc2b163b4233d76a1b870a0622f81c876d', 1623], 'casual_axis/term.textproto': ['1e14289f84fc81b44044b326587e09a6a2fa682e', 336], 'cursive_axis/content.md': ['b3426fdfa844066e03a7949c173c40dae5ae9f2b', 1520], 'cursive_axis/term.textproto': ['54b5ca8520e0077701ae725221abe5307e282cef', 299], 'softness_axis/content.md': ['38f186e7dad8588c6f6d78ecd9be9af1a2ec6478', 1642], 'softness_axis/term.textproto': ['b88ac6583e413407ae0f427e2165d74a87ebd2c0', 319], 'wonky_axis/content.md': ['3dd392d00965221cb96d8295eeba32f8c84212ca', 1661], 'wonky_axis/term.textproto': ['cd17fd70dc1ad992357bde07906afd72af1a8d5b', 301], 'xtra_axis/content.md': ['c0acbbfdffdd07c75d58991e1809d55a517de3bd', 1934], 'xtra_axis/term.textproto': ['5228e03f1f515505f719d133fdc7d99650e92d20', 214], 'ytas_axis/content.md': ['d469583b04b2d9a8be320282c214953b2717ee7c', 1473], 'ytas_axis/term.textproto': ['6fda1f844798ee5709eef4c4e1cbf6dbb04010d9', 216], 'ytde_axis/content.md': ['aaf76af1ba7d096e140f19bcabde5a90aa8aacb4', 1436], 'ytde_axis/term.textproto': ['d698a4fe06bf6277fa299977b8e038f361c49862', 216], 'ytfi_axis/content.md': ['7917623223109e4d8a1d663995e996d926294af7', 1308], 'ytfi_axis/term.textproto': ['9244525a0edeb10ef59156de3d14bc75ff00d6c3', 202]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==14700 and len(FILES)==16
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
    assert len(records)==16 and sum(row['bytes'] for row in records.values())==14700
    print(json.dumps({'state':'sixteen_fixed_original_glossary_text_members_verified','source_text_members':16,'source_text_bytes':14700,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
