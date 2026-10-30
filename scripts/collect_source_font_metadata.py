#!/usr/bin/env python3
"""Collect bounded pinned family metadata/notices only; never fetch font binaries."""
import argparse
import base64
import fcntl
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path
from read_rapidata_parquet_metadata import atomic_json
ROOT=Path(__file__).resolve().parents[1]
PIN='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def checked(data,row):
    if len(data)!=row['bytes'] or hashlib.sha256(data).hexdigest()!=row['sha256'] or hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=row['git_blob_sha']:
        raise ValueError('Pinned text size/content hash mismatch')


def collect(cache,directories):
    if not 1<=len(directories)<=3 or len(set(directories))!=len(directories) or any(not re.fullmatch('ofl/[a-z0-9]+',d) for d in directories):raise ValueError('Expected at most three explicit OFL family directories')
    cache.mkdir(parents=True,exist_ok=True);entries=json.loads((cache/'sources.json').read_text()) if (cache/'sources.json').exists() else []
    for row in entries:
        if row['repo']!='google/fonts' or row['revision']!=PIN or str(Path(row['path']).parent) not in directories or Path(row['path']).name not in ('METADATA.pb','OFL.txt'):raise ValueError('Existing cache belongs to a different batch')
        checked((cache/row['git_blob_sha']).read_bytes(),row)
    seen={(r['revision'],r['path']) for r in entries};remaining=65536;downloaded=0
    for directory in directories:
        if all((PIN,directory+'/'+name) in seen for name in ('METADATA.pb','OFL.txt')):continue
        result=subprocess.check_output(['gh','api',f'repos/google/fonts/contents/{directory}?ref={PIN}'])
        if len(result)>256*1024:raise ValueError('Family listing exceeds metadata bound')
        items=json.loads(result);wanted=[r for r in items if r['name'] in ('METADATA.pb','OFL.txt')]
        if len(wanted)!=2:raise ValueError('Family metadata or adjacent notice is missing')
        for item in wanted:
            if item['type']!='file' or not 0<item['size']<=16384 or item['path']!=directory+'/'+item['name']:raise ValueError('Unbounded or unexpected metadata member')
            if (PIN,item['path']) in seen:continue
            blob=item['sha']
            if not re.fullmatch('[0-9a-f]{40}',blob):raise ValueError('Invalid Git blob identity')
            path=cache/blob
            if path.exists():data=path.read_bytes()
            else:
                response=json.loads(subprocess.check_output(['gh','api',f'repos/google/fonts/git/blobs/{blob}']))
                if response['encoding']!='base64':raise ValueError('Unexpected blob encoding')
                data=base64.b64decode(response['content']);remaining-=len(data);downloaded+=len(data)
                if remaining<0:raise ValueError('Metadata byte allowance reached')
            row={'repo':'google/fonts','revision':PIN,'path':item['path'],'git_blob_sha':blob,'bytes':item['size'],'sha256':hashlib.sha256(data).hexdigest()}
            checked(data,row)
            if not path.exists():path.write_bytes(data)
            entries.append(row);seen.add((PIN,row['path']));atomic_json(cache/'sources.json',entries)
    print(json.dumps({'state':'source_metadata_verified','source_files':len(entries),'text_bytes_downloaded_this_run':downloaded,'font_binaries_downloaded':0}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--cache',type=Path,default=ROOT/'.collection-work/source-checks/font-metadata-001');parser.add_argument('--directory',action='append');args=parser.parse_args()
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Disk reserve reached')
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        collect(args.cache,args.directory or ['ofl/poppins','ofl/montserrat','ofl/opensans'])
