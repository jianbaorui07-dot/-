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
from read_rapidata_parquet_metadata import atomic_json

CACHE=ROOT/'.collection-work/source-checks/google-fonts-knowledge-glossary-001'
FILES={
    'alignment_justification/content.md':('d77d6d03f85ba6a07643b1876e515f8963316c51',1536),
    'alignment_justification/term.textproto':('b01e620c7d8c3384a9879bb0350cdc20c4daa5d4',360),
    'hierarchy/content.md':('bda0032227be6d2cb6afdac4bc6bc5147626639a',999),
    'hierarchy/term.textproto':('9cf8b662b559f9d211e99a921f73d5b0b6c6d368',219),
    'color/content.md':('7e76af5b9cda8eac51f884d17412d8fc3bfa51ae',706),
    'color/term.textproto':('e3e13e9134125507c686d2a952b0e9b145823a6a',222),
    'contrast/content.md':('82addb11927141092c5080b2ded008c8858dc66f',1112),
    'contrast/term.textproto':('192cb383c05ee0ed41009fd3af6dfb96df57adf5',243),
}
PREFIX='cc-by-sa/knowledge/glossary/terms/'


def existing_text(blob,size):
    for receipt in sorted((ROOT/'.collection-work/source-checks').glob('google-fonts-knowledge-*/source-files.json')):
        records=json.loads(receipt.read_bytes())
        if not isinstance(records,dict):
            raise ValueError('Unreviewed original knowledge cache schema')
        for source_path,row in records.items():
            if not isinstance(row,dict) or row.get('git_blob_sha')!=blob:continue
            if row.get('repo','google/fonts')!='google/fonts' or not source_path.startswith('cc-by-sa/'):
                raise ValueError('Unreviewed existing knowledge source scope')
            target=receipt.parent/blob
            if not target.exists() and 'cache' in row:
                original=(ROOT/row['cache']).resolve();cache_root=(ROOT/'.collection-work/source-checks').resolve()
                if not original.is_relative_to(cache_root):raise ValueError('Existing text locator leaves source caches')
                target=original/blob if original.is_dir() else original
                if target.name!=blob:raise ValueError('Existing text locator differs from blob identity')
            if not target.exists():continue
            raw=target.read_bytes();checked(raw,row)
            if len(raw)!=size:raise ValueError('Earlier source text differs from fixed size')
            return raw
    return None


def collect():
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Required free disk reserve reached')
    assert sum(size for _,size in FILES.values())==5397 and len(FILES)==8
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
    assert len(records)==8 and sum(row['bytes'] for row in records.values())==5397
    print(json.dumps({'state':'eight_fixed_original_glossary_text_members_verified','source_text_members':8,'source_text_bytes':5397,'text_bytes_downloaded_this_run':downloaded,'verified_cache_bytes_reused_this_run':reused,'native_image_font_model_files_downloaded':0}))


if __name__=='__main__':
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect()
