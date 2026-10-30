#!/usr/bin/env python3
"""Recover only allowlisted small annotation JSON members, without image payloads."""
import argparse
import binascii
import fcntl
import hashlib
import json
import shutil
import struct
import zlib
from pathlib import Path
from inspect_scipostlayout_zip import ROOT, members
from read_rapidata_parquet_metadata import DurableRangeSource, covered, atomic_json, MAX_RANGE

ALLOWED={f'scipostlayout/poster/png/{split}.json' for split in ('dev','test')}
MAX_JSON=12*1024**2


def decompress_annotation(data,member,require_object=True):
    if member['compression_method']!=8 or member['uncompressed_bytes']>MAX_JSON:
        raise ValueError('Unsupported compression or unbounded annotation member')
    decoder=zlib.decompressobj(-15)
    value=decoder.decompress(data,MAX_JSON+1)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail or len(value)!=member['uncompressed_bytes']:
        raise ValueError('Annotation compressed size/stream mismatch')
    if f'{binascii.crc32(value)&0xffffffff:08x}'!=member['crc32']:
        raise ValueError('Annotation member CRC mismatch')
    try:
        document=json.loads(value)
    except json.JSONDecodeError:
        if require_object:raise
        document=[json.loads(line) for line in value.splitlines() if line.strip()]
        if not document or not all(isinstance(row,dict) for row in document):raise ValueError('Invalid metadata JSONL rows')
    if require_object and not isinstance(document,dict):raise ValueError('Expected annotation JSON object')
    if not isinstance(document,(dict,list)):raise ValueError('Expected metadata JSON container')
    return value


def verified_directory(directory):
    report=json.loads((directory/'directory.json').read_text());blocks=[]
    for receipt in report['range_receipts']:
        if Path(receipt['path']).name!=receipt['path']:raise ValueError('Invalid receipt path')
        data=(directory/receipt['path']).read_bytes()
        if len(data)!=receipt['bytes'] or hashlib.sha256(data).hexdigest()!=receipt['sha256']:
            raise ValueError('Directory receipt checksum mismatch')
        blocks.append((receipt['start'],data))
    plan=report['directory'];start=plan['start'];end=start+plan['bytes']
    chunks=[];cursor=start
    for left,data in sorted(blocks):
        right=left+len(data)
        if right<=cursor or left>=end:continue
        if left>cursor:raise ValueError('Missing saved directory bytes')
        chunks.append(data[cursor-left:min(right,end)-left]);cursor=min(right,end)
    value=b''.join(chunks)
    if cursor!=end or hashlib.sha256(value).hexdigest()!=plan['sha256']:
        raise ValueError('Directory content hash mismatch')
    entries=members(value,plan['entries'],start)
    if entries!=report['members']:raise ValueError('Directory index differs from original bytes')
    return report,entries


def recover(directory,cache,allowlist=ALLOWED,require_object=True):
    report,entries=verified_directory(directory);identity=report['source']
    if identity['repo']!='omron-sinicx/scipostlayout_v2' or identity['revision']!='67808fc99dd97a146023fb4ff00b27e9a8dd0468':
        raise ValueError('Unexpected source identity')
    remote=DurableRangeSource(identity,[4*1024**2],cache);remote.allowed=[];outputs=[]
    selected=[e for e in entries if e['path'] in allowlist]
    if len(selected)!=len(allowlist):raise ValueError('Missing/duplicate allowlisted split member')
    for member in selected:
        start=member['local_header_offset'];remote.allowed.append((start,start+29))
        header=remote.read(start,start+29,'annotation_local_header')
        sig,_,flags,method,_,_,crc,compressed,size,nlen,xlen=struct.unpack('<4s5H3I2H',header)
        if sig!=b'PK\x03\x04' or flags or method!=8 or compressed!=member['compressed_bytes'] or size!=member['uncompressed_bytes'] or f'{crc:08x}'!=member['crc32']:
            raise ValueError('Local annotation header differs from directory')
        if nlen+xlen>65535 or nlen==0:raise ValueError('Unbounded annotation header')
        meta_start=start+30;meta_end=meta_start+nlen+xlen-1;remote.allowed.append((meta_start,meta_end))
        metadata=remote.read(meta_start,meta_end,'annotation_local_name_extra')
        if metadata[:nlen].decode('utf-8')!=member['path']:raise ValueError('Local member name differs')
        payload_start=meta_end+1;payload_end=payload_start+compressed-1
        if payload_end>=report['directory']['start'] or compressed>2*1024**2:
            raise ValueError('Annotation payload exceeds allowed bounds')
        remote.allowed.append((payload_start,payload_end))
        compressed_data=b''.join(remote.read(left,min(payload_end,left+MAX_RANGE-1),'annotation_json_payload')
                                 for left in range(payload_start,payload_end+1,MAX_RANGE))
        data=decompress_annotation(compressed_data,member,require_object);path=cache/Path(member['path']).name
        if path.exists() and path.read_bytes()!=data:raise ValueError('Existing original annotation changed')
        path.write_bytes(data)
        outputs.append(dict(member,sha256=hashlib.sha256(data).hexdigest(),compressed_sha256=hashlib.sha256(compressed_data).hexdigest(),local_path=path.name))
    if any(not covered(r['start'],r['end'],remote.allowed) for r in remote.receipts):raise ValueError('Cached ranges leave selected annotation plan')
    receipt={'state':'annotation_members_crc_and_sha256_verified','source':identity,'data_license':'CC-BY-4.0',
             'directory_sha256':report['directory']['sha256'],'members':outputs,'range_receipts':remote.receipts,
             'image_payload_bytes_read':0,'whole_archive_sha256_verified':False,'raw_material_counters_advanced':False}
    atomic_json(cache/'annotations.json',receipt)
    print(json.dumps({'state':receipt['state'],'members':outputs,'verified_range_bytes':sum(r['bytes'] for r in remote.receipts)}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--provenance',action='store_true');args=parser.parse_args()
    allowlist=({'scipostlayout/poster/pdf/meta.json','scipostlayout/paper/meta_license_ok_with_paper_dev.json',
                'scipostlayout/paper/meta_license_ok_with_paper_test.json'} if args.provenance else ALLOWED)
    cache=ROOT/'.collection-work/metadata-cache'/('scipostlayout-provenance' if args.provenance else 'scipostlayout-annotations')
    cache.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(ROOT).free<6*1024**3+len(allowlist)*MAX_JSON:raise RuntimeError('Disk reserve reached')
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        recover(ROOT/'.collection-work/metadata-cache/scipostlayout-zip-directory',cache,allowlist,not args.provenance)
