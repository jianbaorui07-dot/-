#!/usr/bin/env python3
"""Resume bounded metadata-only Parquet reads with durable range receipts."""
import argparse
import fcntl
import hashlib
import io
import json
import re
import shutil
import struct
from pathlib import Path

import pyarrow.parquet as pq
from recover_lunara_metadata import MAX_RANGE, RangeSource, SparseMetadataFile

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ['prompt', 'votes_image1', 'votes_image2', 'model1', 'model2',
           'detailed_results', 'image1_path', 'image2_path']


def atomic_json(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(path)


def merge_ranges(ranges):
    result = []
    for start, end in sorted(ranges):
        if start < 0 or end < start:
            raise ValueError('Invalid metadata interval')
        if result and start <= result[-1][1] + 1:
            result[-1] = (result[-1][0], max(end, result[-1][1]))
        else:
            result.append((start, end))
    return result


def covered(start, end, ranges):
    return any(left <= start <= end <= right for left, right in merge_ranges(ranges))


class DurableRangeSource(RangeSource):
    def __init__(self, identity, remaining, directory, legacy=None):
        directory.mkdir(parents=True, exist_ok=True)
        url = 'https://huggingface.co/datasets/' + identity['repo'] + '/resolve/' + identity['revision'] + '/' + identity['path']
        super().__init__(url, identity['bytes'], remaining, directory)
        self.identity = identity
        self.allowed = None
        self.blocks = []
        manifest = directory / 'ranges.json'
        prior = {}
        if manifest.exists():
            saved = json.loads(manifest.read_text())
            if saved['identity'] != identity:
                raise ValueError('Range cache belongs to a different pinned source')
            prior = {r['path']: r for r in saved['ranges']}
        if legacy and legacy.exists():
            for path in legacy.glob('*.bin'):
                destination = directory / path.name
                if destination.exists():
                    if destination.read_bytes() != path.read_bytes():
                        raise ValueError('Recovered cache conflicts with a saved range')
                else:
                    shutil.copyfile(path, destination)
        for path in sorted(directory.glob('*.bin')):
            match = re.fullmatch(r'([0-9]+)-([0-9]+)\.bin', path.name)
            if match is None:
                raise ValueError('Unexpected range cache filename')
            start, end = map(int, match.groups())
            data = path.read_bytes()
            if not 0 <= start <= end < self.size or len(data) != end-start+1:
                raise ValueError('Cached range size or position mismatch')
            digest = hashlib.sha256(data).hexdigest()
            receipt = prior.get(path.name)
            if receipt and (receipt['sha256'] != digest or receipt['bytes'] != len(data)
                            or receipt['start'] != start or receipt['end'] != end):
                raise ValueError('Cached range checksum mismatch')
            receipt = receipt or {'path': path.name, 'start': start, 'end': end, 'bytes': len(data),
                'sha256': digest, 'kind': 'recovered_same_workspace_cache',
                'prior_checksum_manifest_available': False}
            self.receipts.append(receipt)
            self.blocks.append((start, data))
        # Reject contradictory overlapping cache ranges before any decoding.
        for index, (start, data) in enumerate(self.blocks):
            for other, block in self.blocks[:index]:
                left, right = max(start, other), min(start+len(data), other+len(block))
                if left < right and data[left-start:right-start] != block[left-other:right-other]:
                    raise ValueError('Overlapping cached ranges disagree')
        self.persist()

    def persist(self):
        atomic_json(self.directory / 'ranges.json', {'identity': self.identity,
            'whole_file_sha256_verified': False,
            'ranges': sorted(self.receipts, key=lambda r:(r['start'],r['end']))})

    def read(self, start, end, kind, column=None):
        if not 0 <= start <= end < self.size or end-start+1 > MAX_RANGE:
            raise ValueError('Metadata interval exceeds its bound')
        if self.allowed is None:
            if kind not in ('file_header', 'footer_length_and_magic', 'file_metadata_footer'):
                raise ValueError('Data columns require a footer-validated metadata plan')
        elif not covered(start, end, self.allowed):
            raise ValueError('Requested interval leaves selected non-image metadata')
        cursor = start
        gaps = []
        for left, block in sorted(self.blocks):
            right = left+len(block)-1
            if right < cursor or left > end:
                continue
            if left > cursor:
                gaps.append((cursor, left-1))
            cursor = max(cursor, right+1)
        if cursor <= end:
            gaps.append((cursor, end))
        for left, right in gaps:
            data = super().read(left, right, kind, column)
            self.blocks.append((left, data))
            self.persist()  # Each verified response survives interruption independently.
        result = bytearray(end-start+1)
        for left, block in self.blocks:
            first, last = max(left, start), min(left+len(block), end+1)
            if first < last:
                result[first-start:last-start] = block[first-left:last-left]
        return bytes(result)


def read_file(source, file, cache, remaining, legacy=None):
    identity = {'repo': source['canonical_repo'], 'revision': source['revision'],
                'path': file['rfilename'], 'bytes': file['size'],
                'publisher_lfs_sha256': file['lfs']['sha256']}
    directory = cache / file['lfs']['sha256']
    remote = DurableRangeSource(identity, remaining, directory, legacy)
    initial_budget = remaining[0]
    header = remote.read(0, 3, 'file_header')
    tail = remote.read(file['size']-8, file['size']-1, 'footer_length_and_magic')
    if header != b'PAR1' or tail[4:] != b'PAR1':
        raise ValueError('Unexpected Parquet framing')
    length = struct.unpack('<I', tail[:4])[0]
    footer_start = file['size']-8-length
    if footer_start < 4 or length > MAX_RANGE:
        raise ValueError('Unbounded or invalid Parquet footer')
    footer = remote.read(footer_start, file['size']-9, 'file_metadata_footer')
    metadata = pq.read_metadata(io.BytesIO(b'PAR1'+footer+tail))
    schema = metadata.schema.to_arrow_schema()
    if set(COLUMNS) - set(schema.names):
        raise ValueError('Missing qualified source annotation columns')
    selected, image_bytes = [], []
    for group_index in range(metadata.num_row_groups):
        group = metadata.row_group(group_index)
        for index in range(group.num_columns):
            column = group.column(index)
            offsets = [v for v in (column.dictionary_page_offset, column.data_page_offset) if v is not None and v >= 0]
            start = min(offsets); end = start+column.total_compressed_size-1
            name = column.path_in_schema
            if name in COLUMNS:
                if metadata.schema.column(index).physical_type in ('BYTE_ARRAY', 'FIXED_LEN_BYTE_ARRAY') and str(metadata.schema.column(index).logical_type) != 'String':
                    raise ValueError('Selected column is not declared textual annotation metadata')
                selected.append((start, end))
            elif name.endswith('.bytes'):
                image_bytes.append((start, end))
    framing = [(0, 3), (footer_start, file['size']-1)]
    remote.allowed = merge_ranges(framing + selected)
    for start, end in selected:
        if any(start <= right and left <= end for left, right in image_bytes):
            raise ValueError('Metadata plan overlaps image payload bytes')
    for receipt in remote.receipts:
        if not covered(receipt['start'], receipt['end'], remote.allowed):
            raise ValueError('Recovered range leaves the allowed metadata/framing plan')
    for start, end in merge_ranges(selected):
        for left in range(start, end+1, MAX_RANGE):
            remote.read(left, min(end, left+MAX_RANGE-1), 'selected_non_image_annotation_columns', COLUMNS)
    table = pq.ParquetFile(SparseMetadataFile(file['size'], remote.blocks), metadata=metadata, pre_buffer=False).read(columns=COLUMNS, use_threads=False)
    rows = table.to_pylist()
    if len(rows) != metadata.num_rows:
        raise ValueError('Decoded row total differs from the source footer')
    data = ''.join(json.dumps(row, ensure_ascii=False, sort_keys=True)+'\n' for row in rows).encode()
    target = directory / 'non-image-rows.jsonl'
    if target.exists() and target.read_bytes() != data:
        raise ValueError('Existing metadata projection differs; preserve it for review')
    if not target.exists():
        target.write_bytes(data)
    result = {'identity': identity, 'rows': len(rows), 'row_groups': metadata.num_row_groups,
        'source_split': 'train', 'selected_non_image_columns': COLUMNS,
        'decoded_projection_sha256': hashlib.sha256(data).hexdigest(), 'decoded_projection_bytes': len(data),
        'range_bytes_downloaded_this_run': initial_budget-remaining[0],
        'total_cached_range_bytes': sum(r['bytes'] for r in remote.receipts),
        'recovered_ranges_without_prior_checksum_manifest': sum(r.get('prior_checksum_manifest_available') is False for r in remote.receipts),
        'image_payload_ranges_read': 0, 'whole_parquet_sha256_verified': False,
        'raw_material_counters_advanced': False}
    atomic_json(directory / 'projection.json', result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--legacy-probe-cache', type=Path)
    parser.add_argument('--start-shard', type=int, default=0)
    parser.add_argument('--files-per-source', type=int, default=1)
    parser.add_argument('--max-new-bytes', type=int, default=4*1024**2)
    args = parser.parse_args()
    if not 0 <= args.start_shard < 53 or not 1 <= args.files_per_source <= 3 or not 0 < args.max_new_bytes <= 16*1024**2:
        raise ValueError('Invalid bounded metadata intake parameters')
    if shutil.disk_usage(ROOT).free < 6*1024**3 + args.max_new_bytes*3:
        raise RuntimeError('Cloud free-disk reserve reached')
    args.cache.mkdir(parents=True, exist_ok=True)
    with (args.cache / 'intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        sources = json.loads((ROOT / 'intake/discovery/20261026-rapidata-evidence.json').read_text())['sources']
        plan = json.loads((ROOT / 'catalog/source-expansion-20261026.json').read_text())
        qualified = {s['repo']:s for s in plan['priority_sources'] if s.get('criterion') in
                     ('style_preference', 'visual_coherence', 'text_image_alignment')}
        remaining = [args.max_new_bytes]
        for source in sources:
            approved = qualified.get(source['canonical_repo'])
            if (approved is None or approved['revision'] != source['revision']
                    or approved['data_license'].lower() != 'cdla-permissive-2.0'
                    or source['license'].lower() != 'cdla-permissive-2.0'):
                raise ValueError('Source version or annotation data license is not qualified')
            files = sorted((f for f in source['files'] if re.fullmatch(r'data/train-[0-9]{5}-of-00053\.parquet', f['rfilename'])), key=lambda f:f['rfilename'])
            for index in range(args.start_shard, min(len(files), args.start_shard+args.files_per_source)):
                legacy = args.legacy_probe_cache / source['canonical_repo'].split('/')[-1] if args.legacy_probe_cache and index == 0 else None
                result = read_file(source, files[index], args.cache, remaining, legacy)
                print(json.dumps(result), flush=True)
