#!/usr/bin/env python3
"""Fetch only pinned Parquet framing and six non-HTML controlled-edit columns."""
import argparse,fcntl,hashlib,io,json,shutil,struct
from pathlib import Path
import pyarrow.parquet as pq
from read_rapidata_parquet_metadata import DurableRangeSource,merge_ranges,covered,atomic_json,ROOT
from recover_lunara_metadata import SparseMetadataFile,MAX_RANGE
COLUMNS=['study','variant','role','facets','level','spec']
IDENTITY={'repo':'Kombai/design-creativity-bench','revision':'422a9d3717b9087340f849731d14f5eb5dc20abf',
          'path':'data/ladders.parquet','bytes':214797,'publisher_lfs_sha256':'bbed17cdc11bcafa1988c1483c5640b68895dc5a88282630b129bb8ca32c57c3'}

def plan_ranges(columns,framing):
    selected=[(c['start'],c['end']) for c in columns if c['name'] in COLUMNS]
    forbidden=[(c['start'],c['end']) for c in columns if c['name'] not in COLUMNS]
    if {c['name'] for c in columns if c['name'] in COLUMNS}!=set(COLUMNS):raise ValueError('Missing reference column')
    for left,right in selected+framing:
        if any(left<=b and a<=right for a,b in forbidden):raise ValueError('Metadata/framing overlaps excluded column payload')
    return merge_ranges(selected+framing),merge_ranges(selected)

def read(cache):
    remaining=[131072];remote=DurableRangeSource(IDENTITY,remaining,cache)
    size=IDENTITY['bytes'];header=remote.read(0,3,'file_header');tail=remote.read(size-8,size-1,'footer_length_and_magic')
    if header!=b'PAR1' or tail[4:]!=b'PAR1':raise ValueError('Unexpected Parquet framing')
    length=struct.unpack('<I',tail[:4])[0];start=size-8-length
    if start<4 or length>65536:raise ValueError('Footer exceeds annotation bound')
    footer=remote.read(start,size-9,'file_metadata_footer');metadata=pq.read_metadata(io.BytesIO(header+footer+tail))
    if set(metadata.schema.names)!=set(COLUMNS)|{'html'}:raise ValueError('Unexpected source schema')
    columns=[]
    for g in range(metadata.num_row_groups):
        group=metadata.row_group(g)
        for c in range(group.num_columns):
            col=group.column(c);offset=min(v for v in [col.dictionary_page_offset,col.data_page_offset] if v is not None and v>=0)
            if col.path_in_schema in COLUMNS and col.path_in_schema!='level' and str(metadata.schema.column(c).logical_type)!='String':raise ValueError('Reference is not textual')
            columns.append({'row_group':g,'name':col.path_in_schema,'start':offset,'end':offset+col.total_compressed_size-1})
    remote.allowed,selected=plan_ranges(columns,[(0,3),(start,size-1)])
    if sum(b-a+1 for a,b in remote.allowed)>131072:raise ValueError('Projection exceeds total range bound')
    for r in remote.receipts:
        if not covered(r['start'],r['end'],remote.allowed):raise ValueError('Prior receipt leaves non-HTML plan')
    for a,b in selected:
        for first in range(a,b+1,MAX_RANGE):remote.read(first,min(b,first+MAX_RANGE-1),'selected_non_html_reference_columns',COLUMNS)
    table=pq.ParquetFile(SparseMetadataFile(size,remote.blocks),metadata=metadata,pre_buffer=False).read(columns=COLUMNS,use_threads=False)
    rows=table.to_pylist()
    if len(rows)!=metadata.num_rows:raise ValueError('Source row total differs')
    data=''.join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n' for r in rows).encode();target=cache/'controlled-edit-rows.jsonl'
    if target.exists() and target.read_bytes()!=data:raise ValueError('Changed metadata projection')
    if not target.exists():target.write_bytes(data)
    result={'identity':IDENTITY,'rows':len(rows),'columns':COLUMNS,'column_plan':columns,'allowed_ranges':remote.allowed,
            'projection_sha256':hashlib.sha256(data).hexdigest(),'projection_bytes':len(data),'range_bytes_downloaded_this_run':131072-remaining[0],
            'total_cached_range_bytes':sum(r['bytes'] for r in remote.receipts),'html_column_payload_bytes_read':0,
            'whole_parquet_sha256_verified':False,'raw_material_counters_advanced':False}
    atomic_json(cache/'projection.json',result);print(json.dumps({k:result[k] for k in ['rows','projection_bytes','range_bytes_downloaded_this_run','total_cached_range_bytes','html_column_payload_bytes_read']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);a=p.parse_args()
    if shutil.disk_usage(ROOT).free<6*1024**3+131072:raise RuntimeError('Disk reserve reached')
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);read(a.cache)
