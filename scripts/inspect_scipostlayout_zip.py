#!/usr/bin/env python3
"""Inspect only bounded ZIP framing/directory bytes of the pinned poster dataset."""
import fcntl
import hashlib
import json
import shutil
import struct
from pathlib import Path
from read_rapidata_parquet_metadata import DurableRangeSource, covered, atomic_json, MAX_RANGE

ROOT=Path(__file__).resolve().parents[1]
MAX_DIRECTORY=8*1024**2


def directory_plan(tail,size,locator=None,zip64=None):
    if len(tail)!=22:raise ValueError('Invalid ZIP footer length')
    sig,disk,cd_disk,n_disk,n_total,length,offset,comment=struct.unpack('<4s4H2IH',tail)
    if sig!=b'PK\x05\x06' or comment or disk or cd_disk or n_disk!=n_total:
        raise ValueError('Unsupported ZIP footer, comment or multiple disks')
    boundary=size-22
    if length==0xffffffff or offset==0xffffffff or n_total==0xffff:
        if locator is None:return None
        sig,disk,zoffset,disks=struct.unpack('<4sIQI',locator)
        if sig!=b'PK\x06\x07' or disk or disks not in (0,1) or zoffset+56!=size-42:
            raise ValueError('Unsupported ZIP64 locator')
        if zip64 is None:return {'zip64_offset':zoffset}
        fields=struct.unpack('<4sQ2H2I4Q',zip64)
        sig,record_size,_,_,disk,cd_disk,n_disk,n_total,length,offset=fields
        if sig!=b'PK\x06\x06' or record_size!=44 or disk or cd_disk or n_disk!=n_total:
            raise ValueError('Unsupported ZIP64 directory framing')
        boundary=zoffset
    if not 0<length<=MAX_DIRECTORY or not 0<n_total<=50000 or offset+length!=boundary:
        raise ValueError('Directory exceeds byte/entry bounds or framing')
    return {'start':offset,'bytes':length,'entries':n_total}


def members(data,count,directory_start):
    result=[];cursor=0;seen=set()
    while cursor<len(data):
        if cursor+46>len(data):raise ValueError('Truncated directory entry')
        f=struct.unpack_from('<4s6H3I5H2I',data,cursor)
        if f[0]!=b'PK\x01\x02':raise ValueError('Invalid directory signature')
        _,_,_,flags,method,_,_,crc,compressed,size,nlen,xlen,clen,disk,_,_,offset=f
        end=cursor+46+nlen+xlen+clen
        if end>len(data) or disk:raise ValueError('Truncated or multi-disk entry')
        name=data[cursor+46:cursor+46+nlen].decode('utf-8' if flags&2048 else 'cp437')
        if name in seen or '\x00' in name:raise ValueError('Duplicate or invalid member identity')
        extra=data[cursor+46+nlen:cursor+46+nlen+xlen]
        values=[size,compressed,offset];sentinels=[v==0xffffffff for v in values];found=False
        while extra:
            if len(extra)<4:raise ValueError('Truncated ZIP extra field')
            tag,length=struct.unpack('<HH',extra[:4]);payload=extra[4:4+length]
            if len(payload)!=length:raise ValueError('Truncated ZIP extra payload')
            if tag==1:
                if found:raise ValueError('Duplicate ZIP64 extension')
                found=True
                for i,needed in enumerate(sentinels):
                    if needed:
                        if len(payload)<8:raise ValueError('Truncated ZIP64 member size')
                        values[i]=struct.unpack('<Q',payload[:8])[0];payload=payload[8:]
            extra=extra[4+length:]
        if any(sentinels) and not found:raise ValueError('Missing ZIP64 member sizes')
        size,compressed,offset=values
        if not 0<=offset<directory_start:raise ValueError('Member offset leaves payload area')
        result.append({'path':name,'compressed_bytes':compressed,'uncompressed_bytes':size,
                       'local_header_offset':offset,'compression_method':method,'flags':flags,'crc32':f'{crc:08x}'})
        seen.add(name);cursor=end
    if len(result)!=count:raise ValueError('Directory entry count mismatch')
    return result


def inspect(cache):
    evidence=json.loads((ROOT/'intake/discovery/20261026-source-evidence.json').read_text())
    source=next(s for s in evidence['sources'] if s['repo']=='omron-sinicx/scipostlayout_v2')
    if source['dataset_card_license']!='cc-by-4.0':raise ValueError('Unexpected data license')
    file=next(f for f in source['files'] if f['rfilename']=='scipostlayout.zip')
    identity={'repo':source['repo'],'revision':source['revision'],'path':file['rfilename'],
              'bytes':file['size'],'publisher_lfs_sha256':file['lfs']['sha256']}
    size=file['size'];remote=DurableRangeSource(identity,[MAX_DIRECTORY+100],cache);allowed=[(size-22,size-1)];remote.allowed=allowed
    tail=remote.read(size-22,size-1,'zip_footer');plan=directory_plan(tail,size)
    if plan is None:
        allowed.append((size-42,size-23));locator=remote.read(size-42,size-23,'zip64_locator')
        location=directory_plan(tail,size,locator)['zip64_offset'];allowed.append((location,location+55))
        record=remote.read(location,location+55,'zip64_footer');plan=directory_plan(tail,size,locator,record)
    start=plan['start'];end=start+plan['bytes']-1;allowed.append((start,end))
    if any(not covered(r['start'],r['end'],allowed) for r in remote.receipts):raise ValueError('Cached bytes leave framing/directory plan')
    blocks=[remote.read(left,min(end,left+MAX_RANGE-1),'zip_central_directory') for left in range(start,end+1,MAX_RANGE)]
    data=b''.join(blocks);entries=members(data,plan['entries'],start)
    report={'state':'directory_verified_metadata_only','source':identity,'data_license':source['dataset_card_license'],
            'directory':dict(plan,sha256=hashlib.sha256(data).hexdigest()),'range_receipts':remote.receipts,
            'framing_note':'ZIP64 locator total-disks field may be 0 or 1; all disk references must be zero and exact EOCD/directory byte boundaries and entry counts must agree.',
            'members':entries,'image_payload_bytes_read':0,'annotation_payload_bytes_read':0,
            'whole_archive_sha256_verified':False,'publisher_archive_hash_is_not_download_verification':True,
            'raw_material_counters_advanced':False}
    atomic_json(cache/'directory.json',report)
    print(json.dumps({'state':report['state'],'members':len(entries),'annotation_candidates':[e for e in entries if e['path'].endswith('.json')],
                      'verified_range_bytes':sum(r['bytes'] for r in remote.receipts)}))


if __name__=='__main__':
    cache=ROOT/'.collection-work/metadata-cache/scipostlayout-zip-directory';cache.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(ROOT).free<6*1024**3+MAX_DIRECTORY:raise RuntimeError('Disk reserve reached')
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        inspect(cache)
