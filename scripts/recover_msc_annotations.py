#!/usr/bin/env python3
"""Recover the single small MSC rating CSV, without reading image bytes."""
import binascii
import csv
import fcntl
import hashlib
import io
import json
import shutil
import struct
import zlib
from pathlib import Path
from recover_scipostlayout_annotations import verified_directory
from read_rapidata_parquet_metadata import DurableRangeSource, covered, atomic_json
from inspect_scipostlayout_zip import ROOT


def decode_csv(data,member):
    if member['compression_method']!=8 or not 0<member['uncompressed_bytes']<=2*1024**2:raise ValueError('Unbounded MSC CSV')
    decoder=zlib.decompressobj(-15);value=decoder.decompress(data,2*1024**2+1)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail or len(value)!=member['uncompressed_bytes']:raise ValueError('CSV deflate stream mismatch')
    if f'{binascii.crc32(value)&0xffffffff:08x}'!=member['crc32']:raise ValueError('CSV member CRC mismatch')
    rows=list(csv.reader(io.StringIO(value.decode('utf-8-sig'))))
    if not 4<len(rows)<=20004 or any(len(row)!=26 for row in rows):raise ValueError('Unexpected CSV row structure')
    if rows[1][0]!='Filename' or rows[2][1:6]!=['1','2','3','4','5'] or any(rows[3]):raise ValueError('Unrecognized publisher CSV preamble')
    return value,rows


def recover():
    report,entries=verified_directory(ROOT/'.collection-work/metadata-cache/msc-zip-directory');source=report['source']
    if source['download_url']!='https://osf.io/download/esabz/?revision=1' or source['bytes']!=1022157930 or source['publisher_lfs_sha256']!='00559fd4621246275b6bed41156be0530d232250c84d790f0bc5b83e3332ed5d':raise ValueError('Unexpected pinned MSC identity')
    member=next(e for e in entries if e['path']=='MSC_database_info.csv')
    if member['compressed_bytes']>1024**2:raise ValueError('CSV compressed byte allowance exceeded')
    cache=ROOT/'.collection-work/metadata-cache/msc-annotations';cache.mkdir(parents=True,exist_ok=True)
    remote=DurableRangeSource(source,[1024**2],cache);remote.url=source['download_url'];start=member['local_header_offset'];remote.allowed=[(start,start+29)]
    header=remote.read(start,start+29,'csv_member_header');sig,_,flags,method,_,_,crc,compressed,size,nlen,xlen=struct.unpack('<4s5H3I2H',header)
    if sig!=b'PK\x03\x04' or flags or method!=8 or compressed!=member['compressed_bytes'] or size!=member['uncompressed_bytes'] or f'{crc:08x}'!=member['crc32']:raise ValueError('CSV local header differs')
    if not nlen or nlen+xlen>65535:raise ValueError('Unbounded CSV member header')
    first=start+30;last=first+nlen+xlen-1;remote.allowed.append((first,last));name=remote.read(first,last,'csv_member_name')
    if name[:nlen].decode('utf-8')!=member['path']:raise ValueError('CSV local name differs')
    first=last+1;last=first+compressed-1
    if last>=report['directory']['start']:raise ValueError('CSV payload leaves member area')
    remote.allowed.append((first,last));compressed_data=remote.read(first,last,'csv_rating_payload');data,rows=decode_csv(compressed_data,member)
    if any(not covered(r['start'],r['end'],remote.allowed) for r in remote.receipts):raise ValueError('Cached ranges leave selected CSV plan')
    path=cache/'MSC_database_info.csv'
    if path.exists() and path.read_bytes()!=data:raise ValueError('Existing original CSV changed')
    path.write_bytes(data)
    receipt={'source':source,'member':dict(member,sha256=hashlib.sha256(data).hexdigest(),compressed_sha256=hashlib.sha256(compressed_data).hexdigest()),
             'directory_sha256':report['directory']['sha256'],'range_receipts':remote.receipts,'data_license':'CC0-1.0','source_rows':len(rows)-4,'physical_csv_rows':len(rows),'preamble_rows':4,
             'image_payload_bytes_read':0,'whole_archive_sha256_verified':False,'raw_material_counters_advanced':False}
    atomic_json(cache/'annotations.json',receipt);print(json.dumps({'data_rows':len(rows)-4,'physical_rows':len(rows),'column_count':len(rows[0]),'first_data_row':rows[4],
        'verified_range_bytes':sum(r['bytes'] for r in remote.receipts)}))


if __name__=='__main__':
    if shutil.disk_usage(ROOT).free<6*1024**3+3*1024**2:raise RuntimeError('Disk reserve reached')
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        recover()
