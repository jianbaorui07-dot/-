#!/usr/bin/env python3
"""Only five fixed, small public annotation tables; never designs, HTML or scripts."""
import argparse,fcntl,hashlib,json,shutil
from pathlib import Path
import requests
from read_rapidata_parquet_metadata import atomic_json
ROOT=Path(__file__).resolve().parents[1]
REPO='Kombai/design-creativity-bench'
PIN='422a9d3717b9087340f849731d14f5eb5dc20abf'
EXPECTED={
 'models.parquet':(3174,'e6d4c6bb1d159e1146977d57728a470876d4d38347604a6977ae800f65647502'),
 'paper_ladders.parquet':(6389,'926c0bf99c32ba7a808922c5f889b2f2d831e70ad2ee5d710a55668124919740'),
 'paper_scores.parquet':(5072,'cdca6af8001b599cef171dfcfa97697b1e47e0b45ab164c4903d579c9fe040b9'),
 'prompts.parquet':(32451,'f5a74058228a2b38022298ef991d8b881119772e95b7957dc6751987684285c7'),
 'subset_scores.parquet':(6109,'a4138e393124b0e71b881cea8267efa44d6f8533dcd98a6c5d80a523ea22a431'),
}
def collect(cache):
    assert sum(x[0] for x in EXPECTED.values())<=65536
    cache.mkdir(parents=True,exist_ok=True);sources=[];downloaded=0
    for name,(size,sha) in EXPECTED.items():
        p=cache/name
        if p.exists():data=p.read_bytes()
        else:
            response=requests.get(f'https://huggingface.co/datasets/{REPO}/resolve/{PIN}/data/{name}',stream=True,timeout=30)
            response.raise_for_status();buffer=bytearray()
            for chunk in response.iter_content(65536):
                buffer.extend(chunk)
                if len(buffer)>size:raise ValueError('Annotation size bound exceeded')
            data=bytes(buffer);downloaded+=len(data)
        if len(data)!=size or hashlib.sha256(data).hexdigest()!=sha:raise ValueError('Pinned annotation hash differs')
        if not p.exists():p.write_bytes(data)
        sources.append({'repo':REPO,'revision':PIN,'path':'data/'+name,'bytes':size,'sha256':sha})
    atomic_json(cache/'sources.json',sources)
    print(json.dumps({'files':len(sources),'new_bytes':downloaded,'html_designs_downloaded':0}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);a=p.parse_args()
    if shutil.disk_usage(ROOT).free<6*1024**3+65536:raise RuntimeError('Disk reserve reached')
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);collect(a.cache)
