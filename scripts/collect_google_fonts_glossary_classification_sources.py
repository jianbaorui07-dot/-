#!/usr/bin/env python3
"""Collect eight fixed original glossary text members; never enter image directories."""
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

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-006'
FILES={'serif/content.md': ['45ead4261616f66da6ebd4d5f7e78b255012cc29', 1374], 'serif/term.textproto': ['211fcc2fd2f8335cbc7fca23351574cfc46d76aa', 311], 'sans_serif/content.md': ['8c941a1d3a7c1fa4a7b68bd9a3ee450b8839cfa6', 1344], 'sans_serif/term.textproto': ['76b333212dfd1a47f70c286c034875a3070d4c20', 276], 'slab_serif_egyptian_clarendon/content.md': ['d85b399829b9d8c28ba7a9e89d9916ad51ccdaa8', 1781], 'slab_serif_egyptian_clarendon/term.textproto': ['9e9156b324f870aaf2b527a557a2045b39557a0b', 342], 'monospaced/content.md': ['838484d06e96b0d8f95a2542866560fc69c2523d', 992], 'monospaced/term.textproto': ['e5569e2159ea40a954b2b076d63693301a91c2dd', 194]}
PREFIX='cc-by-sa/knowledge/glossary/terms/'



def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==6614 and len(FILES)==8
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
    assert len(records)==8 and sum(row['bytes'] for row in records.values())==6614
    print(json.dumps({'state':'eight_fixed_original_glossary_text_members_verified','source_text_members':8,'source_text_bytes':6614,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
