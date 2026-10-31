#!/usr/bin/env python3
"""Collect reviewed fixed RICO-derived annotation text only; never screenshot assets."""
import argparse,base64,fcntl,hashlib,json,shutil,subprocess
from pathlib import Path
from read_rapidata_parquet_metadata import atomic_json,ROOT
PLANS={
 'screen-annotation-valid':{
  'repo':'google-research-datasets/screen_annotation','revision':'053a4a1c4737969def99fd36084d7adf3715798f',
  'files':{'README.md':('a95bdd4812c1af7b29eed7817f62063d1a5ffe04',2191),
           'valid.csv':('31f6a97b26a665ed86e521b35543fcc99bd14b01',2904772)}},
 'rico-semantics-val':{
  'repo':'google-research-datasets/rico_semantics','revision':'6e1a71f1490a68cc1f4f3109397adeca7c6b58df',
  'files':{'README.md':('38d8c64ba7084630b554c3eba4aa6002bfd0d1d7',5471),
           'LICENSE':('e100aff6acc25dad98b144f76c4903419c5e99c1',20139),
           'data/semantics/val.json':('1de49e77fc81509412f1fce74bf9494b25494b0a',1785762)}}}
PLANS['screen-annotation-test']={
 'repo':'google-research-datasets/screen_annotation','revision':'053a4a1c4737969def99fd36084d7adf3715798f',
 'files':{'README.md':('a95bdd4812c1af7b29eed7817f62063d1a5ffe04',2191),
          'test.csv':('8b300ad9f221f33e78cf2b61fcfd8529b7696013',5323569)}}
PLANS['rico-semantics-test']={
 'repo':'google-research-datasets/rico_semantics','revision':'6e1a71f1490a68cc1f4f3109397adeca7c6b58df',
 'files':{'README.md':('38d8c64ba7084630b554c3eba4aa6002bfd0d1d7',5471),
          'LICENSE':('e100aff6acc25dad98b144f76c4903419c5e99c1',20139),
          'data/semantics/test.json':('e95e7132b3030a1f359ec3b44c141f428b2363d2',1822693)}}
BUDGET=8*1024**2

def checked(data,blob,size):
    if len(data)!=size or hashlib.sha1(b'blob '+str(size).encode()+b'\0'+data).hexdigest()!=blob:
        raise ValueError('Pinned annotation size/Git blob differs')

def collect(source,cache,reuse_cache=None):
    plan=PLANS[source]
    if sum(size for blob,size in plan['files'].values())>BUDGET:raise ValueError('Annotation plan exceeds budget')
    cache.mkdir(parents=True,exist_ok=True);manifest=cache/'sources.json';entries=json.loads(manifest.read_text()) if manifest.exists() else []
    seen=set()
    for s in entries:
        if s['repo']!=plan['repo'] or s['revision']!=plan['revision'] or s['path'] not in plan['files'] or s['path'] in seen:raise ValueError('Cache identity differs')
        blob,size=plan['files'][s['path']];data=(cache/blob).read_bytes();checked(data,blob,size)
        if (s['git_blob_sha'],s['bytes'],s['sha256'])!=(blob,size,hashlib.sha256(data).hexdigest()):raise ValueError('Cache receipt differs')
        seen.add(s['path'])
    downloaded=0;reused=0
    for path,(blob,size) in plan['files'].items():
        if path in seen:continue
        target=cache/blob
        if target.exists():data=target.read_bytes()
        elif reuse_cache is not None and (reuse_cache/blob).exists():
            data=(reuse_cache/blob).read_bytes();checked(data,blob,size);reused+=len(data)
        else:
            response=subprocess.check_output(['gh','api',f"repos/{plan['repo']}/git/blobs/{blob}"])
            if len(response)>12*1024**2:raise ValueError('Annotation response exceeds bound')
            body=json.loads(response)
            if body['encoding']!='base64' or body['sha']!=blob or body['size']!=size:raise ValueError('Blob response differs')
            data=base64.b64decode(body['content']);downloaded+=len(data)
            if downloaded>BUDGET:raise ValueError('New annotation allowance exceeded')
        checked(data,blob,size)
        if not target.exists():target.write_bytes(data)
        entries.append({'repo':plan['repo'],'revision':plan['revision'],'path':path,'git_blob_sha':blob,'bytes':size,'sha256':hashlib.sha256(data).hexdigest()})
        atomic_json(manifest,entries)
    print(json.dumps({'source':source,'text_files':len(entries),'new_text_bytes':downloaded,'verified_cached_blob_bytes_reused':reused,'screenshots_downloaded':0}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',choices=PLANS,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--reuse-cache',type=Path);a=p.parse_args()
    if shutil.disk_usage(ROOT).free<6*1024**3+BUDGET:raise RuntimeError('Disk reserve reached')
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect(a.source,a.cache,a.reuse_cache)
