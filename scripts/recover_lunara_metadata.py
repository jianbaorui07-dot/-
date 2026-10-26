#!/usr/bin/env python3
"""Recover archived record JSON through bounded, non-image Parquet column reads."""
import argparse
import collections
import fcntl
import hashlib
import io
import json
import re
import shutil
import struct
import tempfile
from pathlib import Path
from urllib.parse import quote

import pyarrow as pa
import pyarrow.parquet as pq
import requests
from catalog_io import read_jsonl
from distill_pamela import digest, encoded
from distill_imagereward import require_formal_package

ROOT = Path(__file__).resolve().parents[1]
MAX_RANGE = 1024**2
MAX_METADATA_BYTES = 4*1024**2


class SparseMetadataFile(io.RawIOBase):
    """A virtual file whose only real bytes are pre-fetched metadata ranges."""
    def __init__(self, size, spans):
        super().__init__()
        self.size, self.spans, self.position = size, spans, 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        if whence not in (0, 1, 2):
            raise ValueError('Invalid metadata seek origin')
        position = offset if whence == 0 else self.position+offset if whence == 1 else self.size+offset
        if position < 0:
            raise ValueError('Negative metadata seek')
        self.position = position
        return position

    def read(self, size=-1):
        if size < 0 or size > 2*MAX_RANGE:
            raise ValueError('Unbounded or oversized virtual metadata read')
        end = max(self.position, min(self.size, self.position+size))
        data = bytearray(end-self.position)
        for start, block in self.spans:
            left, right = max(start, self.position), min(start+len(block), end)
            if right > left:
                data[left-self.position:right-self.position] = block[left-start:right-start]
        self.position = end
        return bytes(data)


class RangeSource:
    def __init__(self, url, size, remaining, directory):
        self.url, self.size, self.remaining, self.directory = url, size, remaining, directory
        self.receipts = []

    def read(self, start, end, kind, column=None):
        length = end-start+1
        if start < 0 or end >= self.size or length <= 0 or length > MAX_RANGE or length > self.remaining[0]:
            raise ValueError('Metadata HTTP range exceeds its verified bound')
        try:
            with requests.get(self.url, headers={'Range': f'bytes={start}-{end}', 'Accept-Encoding': 'identity',
                                               'Cache-Control': 'no-cache'}, stream=True, timeout=(20, 60)) as response:
                if response.status_code != 206:
                    raise RuntimeError('Metadata source HTTP status '+str(response.status_code))
                if response.headers.get('Content-Range') != f'bytes {start}-{end}/{self.size}':
                    raise ValueError('Metadata source returned a different byte range')
                data = bytearray()
                for chunk in response.iter_content(16384):
                    data.extend(chunk)
                    if len(data) > length:
                        raise ValueError('Metadata range response exceeds its byte bound')
        except requests.RequestException:
            raise RuntimeError('Metadata HTTP range request failed before verification') from None
        if len(data) != length:
            raise ValueError('Truncated source metadata range')
        self.remaining[0] -= length
        name = f'{start}-{end}.bin'; (self.directory/name).write_bytes(data)
        self.receipts.append({'start': start, 'end': end, 'bytes': length, 'kind': kind, 'column': column,
                              'path': name, 'sha256': hashlib.sha256(data).hexdigest()})
        return bytes(data)


def metadata_projection(metadata):
    schema = metadata.schema.to_arrow_schema()
    image_fields = []
    for field in schema:
        if pa.types.is_struct(field.type) and {c.name for c in field.type} == {'bytes', 'path'}:
            if not pa.types.is_binary(field.type.field('bytes').type) or not pa.types.is_string(field.type.field('path').type):
                raise ValueError('Unexpected source image structure')
            image_fields.append(field.name)
    if not image_fields:
        raise ValueError('No recognized source image structure')
    columns = []
    for i in range(metadata.num_columns):
        leaf = metadata.schema.column(i)
        path = metadata.row_group(0).column(i).path_in_schema
        top = path.split('.')[0]
        if top in image_fields and path != top+'.path':
            continue
        if leaf.physical_type in ('BYTE_ARRAY', 'FIXED_LEN_BYTE_ARRAY') and str(leaf.logical_type) != 'String':
            raise ValueError('Unrecognized binary field cannot be fetched as metadata')
        columns.append(i)
    projection = [field.name+'.path' if field.name in image_fields else field.name for field in schema]
    return schema, image_fields, columns, projection


def archived_record_json(partial, schema, image_fields, record):
    result = {}
    for field in schema:
        if field.name not in partial:
            raise ValueError('A source metadata field is missing from the projection')
        value = partial[field.name]
        if field.name in image_fields:
            candidates = [a for a in record['assets'] if a['source_path'].startswith(record['source_record_id']+'/record-'+field.name+'-bytes.')]
            if len(candidates) != 1 or not isinstance(value, dict) or 'path' not in value:
                raise ValueError('Source image metadata lacks a unique formal binary placeholder or path value')
            value = {child.name: {'asset': candidates[0]['source_path']} if child.name == 'bytes' else value[child.name] for child in field.type}
        result[field.name] = value
    data = json.dumps(result, ensure_ascii=False, default=str).encode()
    expected = next(a for a in record['assets'] if a['source_path'] == record['source_record_id']+'/record.json')
    if len(data) != expected['bytes'] or hashlib.sha256(data).hexdigest() != expected['sha256']:
        raise ValueError('Recovered record JSON differs from the exact archived bytes')
    return data, expected


def recover_table(spec, records, cache, remaining):
    directory = cache/'ranges'/spec['publisher_lfs_sha256']; directory.mkdir(parents=True)
    url = 'https://huggingface.co/datasets/'+spec['repo']+'/resolve/'+spec['revision']+'/'+quote(spec['path'])
    remote = RangeSource(url, spec['bytes'], remaining, directory)
    header = remote.read(0, 3, 'file_header')
    tail = remote.read(spec['bytes']-8, spec['bytes']-1, 'footer_length_and_magic')
    if header != b'PAR1' or tail[4:] != b'PAR1':
        raise ValueError('Unsupported Parquet source framing')
    length = struct.unpack('<I', tail[:4])[0]
    footer = remote.read(spec['bytes']-8-length, spec['bytes']-9, 'file_metadata_footer')
    metadata = pq.read_metadata(io.BytesIO(b'PAR1'+footer+tail))
    schema, image_fields, columns, projection = metadata_projection(metadata)
    by_row = {r['metadata']['row']: r for r in records}
    if len(by_row) != len(records) or any(not isinstance(r, int) or isinstance(r, bool) or r < 0 or r >= metadata.num_rows for r in by_row):
        raise ValueError('Invalid or ambiguous archived source row index')
    spans = [(0, header), (spec['bytes']-8, tail), (spec['bytes']-8-length, footer)]
    selected_groups = []; row_start = 0
    for group_index in range(metadata.num_row_groups):
        group = metadata.row_group(group_index)
        wanted = {row: record for row, record in by_row.items() if row_start <= row < row_start+group.num_rows}
        if wanted:
            for i in columns:
                column = group.column(i)
                start = column.dictionary_page_offset if column.has_dictionary_page else column.data_page_offset
                block = remote.read(start, start+column.total_compressed_size-1, 'non_image_column', column.path_in_schema)
                spans.append((start, block))
            selected_groups.append({'group': group_index, 'row_start': row_start, 'wanted': wanted})
        row_start += group.num_rows
    output = []
    with SparseMetadataFile(spec['bytes'], spans) as sparse:
        parquet = pq.ParquetFile(sparse, metadata=metadata, pre_buffer=False)
        for info in selected_groups:
            rows = parquet.read_row_group(info['group'], columns=projection, use_threads=False).to_pylist()
            for row_index, record in sorted(info['wanted'].items()):
                data, asset = archived_record_json(rows[row_index-info['row_start']], schema, image_fields, record)
                relative = 'records/'+record['source']+'/'+asset['sha256']+'.json'
                target = cache/relative; target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(data)
                output.append({'source': record['source'], 'source_record_id': record['source_record_id'], 'source_parquet': spec['path'],
                               'source_row': row_index, 'path': relative, 'bytes': len(data), 'sha256': asset['sha256']})
        parquet.close()
    receipt = {'source': spec['source'], 'repo': spec['repo'], 'revision': spec['revision'], 'path': spec['path'],
               'source_object_bytes': spec['bytes'], 'publisher_lfs_sha256': spec['publisher_lfs_sha256'],
               'whole_source_parquet_sha256_verified': False, 'source_rows': metadata.num_rows,
               'selected_record_rows': len(output), 'selected_row_groups': [g['group'] for g in selected_groups],
               'projected_columns': projection, 'image_byte_columns_requested': [],
               'range_directory': 'ranges/'+spec['publisher_lfs_sha256'], 'ranges': remote.receipts,
               'metadata_range_bytes': sum(r['bytes'] for r in remote.receipts)}
    return output, receipt


def verify_cache(cache, fingerprint):
    receipt = json.loads((cache/'receipt.json').read_text())
    if receipt['input_fingerprint'] != fingerprint:
        raise ValueError('Metadata recovery inputs changed; use a new cache directory')
    for record in receipt['records']:
        path = cache/record['path']
        if path.stat().st_size != record['bytes'] or digest(path) != record['sha256']:
            raise ValueError('Recovered record cache differs from its archived checksum')
    for table in receipt['tables']:
        for item in table['ranges']:
            path = cache/table['range_directory']/item['path']
            if path.stat().st_size != item['bytes'] or digest(path) != item['sha256']:
                raise ValueError('Cached source metadata range differs from its receipt')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, required=True)
    args = parser.parse_args()
    evidence_path = ROOT/'intake/discovery/20261026-lunara-source-versions.json'
    evidence = json.loads(evidence_path.read_text())
    catalog_paths = {name: ROOT/path for name, path in evidence['catalogs'].items()}
    grouped = collections.defaultdict(list); packages = {}
    for source, path in catalog_paths.items():
        for record in read_jsonl(path):
            for asset in record['assets']:
                if asset['archive'] not in packages:
                    packages[asset['archive']] = json.loads((ROOT/'catalog/packages'/(asset['archive']+'.json')).read_text())
                require_formal_package(asset, packages[asset['archive']])
            grouped[(source, record['metadata']['parquet'])].append(record)
    if set(grouped) != {(s['source'], s['path']) for s in evidence['tables']}:
        raise ValueError('Fixed table evidence does not cover formal source metadata')
    inputs = {source: digest(path) for source, path in catalog_paths.items()}
    inputs.update({'source_evidence': digest(evidence_path), 'recovery_builder': digest(Path(__file__)), 'pyarrow_version': pa.__version__,
                   'material_gate': digest(Path(__file__).with_name('distill_imagereward.py')),
                   'verification_helper': digest(Path(__file__).with_name('distill_pamela.py')),
                   'packages': {name: hashlib.sha256(encoded(value).encode()).hexdigest() for name, value in sorted(packages.items())}})
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.cache.exists():
        saved = verify_cache(args.cache, fingerprint)
        print(encoded({'state': 'verified_cache_reused', 'records': len(saved['records'])})); return
    args.cache.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(args.cache.parent).free < 6*1024**3 + 16*1024**2:
        raise RuntimeError('Cloud free-disk reserve reached')
    lock_path = ROOT/'.collection-work/staging/collector.lock'; lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with tempfile.TemporaryDirectory(prefix='.lunara-metadata-', dir=args.cache.parent) as directory:
            stage = Path(directory)/'verified'; stage.mkdir(); remaining = [MAX_METADATA_BYTES]; records = []; tables = []
            for spec in evidence['tables']:
                recovered, table = recover_table(spec, grouped[(spec['source'], spec['path'])], stage, remaining)
                records.extend(recovered); tables.append(table)
                print(encoded({'source': spec['source'], 'table': spec['path'], 'verified_records': len(recovered), 'metadata_range_bytes': table['metadata_range_bytes']}), flush=True)
            receipt = {'input_fingerprint': fingerprint, 'inputs': inputs, 'records': records, 'tables': tables,
                       'selected_archived_record_hashes_all_matched': True, 'image_byte_columns_requested': [],
                       'whole_parquet_files_downloaded': 0, 'raw_material_counters_advanced': False}
            (stage/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n'); stage.rename(args.cache)
    print(encoded({'state': 'archived_metadata_recovered', 'records': len(records), 'metadata_range_bytes': MAX_METADATA_BYTES-remaining[0]}))


if __name__ == '__main__':
    main()
