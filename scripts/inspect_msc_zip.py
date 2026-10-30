#!/usr/bin/env python3
"""Inspect a public fixed-version MSC ZIP directory, refusing full-file responses."""
import fcntl
import hashlib
import json
import shutil
from pathlib import Path
from inspect_scipostlayout_zip import ROOT, directory_plan, members, MAX_DIRECTORY
from read_rapidata_parquet_metadata import DurableRangeSource, covered, atomic_json, MAX_RANGE


def inspect():
    evidence=ROOT/'.collection-work/source-checks/msc'
    files=json.loads((evidence/'files.json').read_text());node=json.loads((evidence/'node.json').read_text())['data']
    license=json.loads((evidence/'license.json').read_text())['data'];versions=json.loads((evidence/'versions.json').read_text())['data']
    if node['id']!='zgsvj' or node['relationships']['license']['data']['id']!=license['id'] or license['attributes']['name']!='CC0 1.0 Universal':raise ValueError('MSC node data license evidence differs')
    file=next(f for f in files['data'] if f['id']=='689732d55b06941ffacd8ed6')
    version=next(v for v in versions if v['id']=='1');size=version['attributes']['size']
    expected='00559fd4621246275b6bed41156be0530d232250c84d790f0bc5b83e3332ed5d'
    if file['attributes']['extra']['hashes']['sha256']!=expected or size!=1022157930 or version['links']['download']!='https://osf.io/download/esabz/?revision=1':raise ValueError('MSC pinned file identity changed')
    identity={'repo':'osf:zgsvj','revision':'1','path':'MSC_database.zip','bytes':size,'publisher_lfs_sha256':expected,
              'provider':'OSF','osf_file_id':file['id'],'download_url':version['links']['download'],
              'hash_semantics':'Publisher OSF archive SHA256; reused cache identity slot is not a Git LFS assertion.'}
    cache=ROOT/'.collection-work/metadata-cache/msc-zip-directory';cache.mkdir(parents=True,exist_ok=True)
    remote=DurableRangeSource(identity,[MAX_DIRECTORY+100],cache)
    remote.url=identity['download_url']  # The cache helper never makes requests during construction.
    remote.allowed=[(size-22,size-1)];tail=remote.read(size-22,size-1,'zip_footer');plan=directory_plan(tail,size)
    if plan is None:
        remote.allowed.append((size-42,size-23));locator=remote.read(size-42,size-23,'zip64_locator')
        location=directory_plan(tail,size,locator)['zip64_offset'];remote.allowed.append((location,location+55))
        record=remote.read(location,location+55,'zip64_footer');plan=directory_plan(tail,size,locator,record)
    start=plan['start'];end=start+plan['bytes']-1;remote.allowed.append((start,end))
    if any(not covered(r['start'],r['end'],remote.allowed) for r in remote.receipts):raise ValueError('Cached source bytes leave directory plan')
    data=b''.join(remote.read(left,min(end,left+MAX_RANGE-1),'zip_central_directory') for left in range(start,end+1,MAX_RANGE))
    entries=members(data,plan['entries'],start)
    report={'source':identity,'directory':dict(plan,sha256=hashlib.sha256(data).hexdigest()),'members':entries,
            'data_license':'CC0-1.0','range_receipts':remote.receipts,'metadata_evidence_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in evidence.glob('*.json')},
            'image_payload_bytes_read':0,'whole_archive_sha256_verified':False,'raw_material_counters_advanced':False}
    atomic_json(cache/'directory.json',report)
    print(json.dumps({'members':len(entries),'metadata_candidates':[e for e in entries if Path(e['path']).suffix.lower() in ('.csv','.json','.xlsx','.txt')],
                      'verified_range_bytes':sum(r['bytes'] for r in remote.receipts)}))


if __name__=='__main__':
    if shutil.disk_usage(ROOT).free<6*1024**3+MAX_DIRECTORY:raise RuntimeError('Disk reserve reached')
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        inspect()
