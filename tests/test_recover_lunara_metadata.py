import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from recover_lunara_metadata import SparseMetadataFile, RangeSource, metadata_projection, archived_record_json, MAX_RANGE


class Response:
    def __init__(self, status=206, content_range='bytes 0-3/100', body=b'PAR1'):
        self.status_code = status; self.headers = {'Content-Range': content_range}; self.body = body; self.iterated = False
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def iter_content(self, size):
        self.iterated = True
        yield self.body


class MetadataRecoveryTests(unittest.TestCase):
    def fixture(self):
        schema = pa.schema([('image', pa.struct([('bytes', pa.binary()), ('path', pa.string())])),
                            ('prompt', pa.string()), ('changes', pa.list_(pa.string())), ('value', pa.float32()), ('optional', pa.string())])
        table = pa.Table.from_pylist([{'image': {'bytes': b'\x89PNG'+b'not_metadata'*10000, 'path': 'original.png'}, 'prompt': 'Original text', 'changes': [], 'value': 1.1, 'optional': None}], schema=schema)
        out = io.BytesIO(); pq.write_table(table, out, compression='NONE', use_dictionary=False)
        payload = out.getvalue(); metadata = pq.read_metadata(io.BytesIO(payload))
        return table, payload, metadata

    def test_projection_excludes_image_bytes_and_sparse_reader_decodes_only_real_metadata(self):
        table, payload, metadata = self.fixture(); schema, images, indices, projection = metadata_projection(metadata)
        self.assertEqual(images, ['image']); self.assertIn('image.path', projection); self.assertNotIn('image.bytes', projection)
        size = len(payload); footer_length = int.from_bytes(payload[-8:-4], 'little'); spans = [(0, payload[:4]), (size-footer_length-8, payload[-footer_length-8:])]
        paths = []
        for i in indices:
            column = metadata.row_group(0).column(i);paths.append(column.path_in_schema)
            start = column.dictionary_page_offset if column.has_dictionary_page else column.data_page_offset
            spans.append((start, payload[start:start+column.total_compressed_size]))
        self.assertNotIn('image.bytes', paths)
        with SparseMetadataFile(size, spans) as sparse:
            result = pq.ParquetFile(sparse, metadata=metadata, pre_buffer=False).read_row_group(0, columns=projection).to_pylist()[0]
        self.assertEqual(result['image'], {'path': 'original.png'})
        self.assertEqual(result['prompt'], 'Original text'); self.assertEqual(result['changes'], []); self.assertIsNone(result['optional'])
        self.assertEqual(result['value'], table.to_pylist()[0]['value'])

    def test_unknown_binary_payload_is_not_treated_as_text_metadata(self):
        table, _, _ = self.fixture(); table = table.append_column('binary_blob', pa.array([b'do not fetch'], type=pa.binary()))
        out = io.BytesIO(); pq.write_table(table, out)
        with self.assertRaisesRegex(ValueError, 'binary field'):
            metadata_projection(pq.read_metadata(io.BytesIO(out.getvalue())))

    def test_reconstructed_json_requires_exact_archived_path_nulls_float_and_byte_format(self):
        table, _, metadata = self.fixture(); schema, images, _, _ = metadata_projection(metadata)
        full = table.to_pylist()[0];full['image']['bytes'] = {'asset': '0-0/record-image-bytes.png'}
        data = json.dumps(full, ensure_ascii=False, default=str).encode()
        record = {'source_record_id': '0-0', 'assets': [{'source_path': '0-0/record-image-bytes.png'},
                  {'source_path': '0-0/record.json', 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}]}
        partial = {**full, 'image': {'path': 'original.png'}}
        actual, _ = archived_record_json(partial, schema, images, record)
        self.assertEqual(actual, data)
        partial['image']['path'] = None
        with self.assertRaisesRegex(ValueError, 'exact archived bytes'):
            archived_record_json(partial, schema, images, record)

    def test_range_non206_rejected_before_response_body_is_read(self):
        with tempfile.TemporaryDirectory() as directory:
            response = Response(status=200)
            with patch('recover_lunara_metadata.requests.get', return_value=response):
                with self.assertRaisesRegex(RuntimeError, 'HTTP status 200'):
                    RangeSource('https://example.org/data', 100, [100], Path(directory)).read(0, 3, 'header')
            self.assertFalse(response.iterated);self.assertEqual(list(Path(directory).iterdir()), [])

    def test_wrong_range_oversized_or_truncated_body_cannot_be_cached(self):
        with tempfile.TemporaryDirectory() as directory:
            for response in (Response(content_range='bytes 1-4/100'), Response(body=b'PAR12'), Response(body=b'PAR')):
                with patch('recover_lunara_metadata.requests.get', return_value=response):
                    with self.assertRaises(ValueError):
                        RangeSource('https://example.org/data', 100, [100], Path(directory)).read(0, 3, 'header')
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_global_and_per_request_bounds_prevent_network_reads(self):
        with tempfile.TemporaryDirectory() as directory:
            for start, end, budget in ((0, 3, 3), (0, MAX_RANGE, 2*MAX_RANGE), (-1, 3, 100), (0, 100, 1000)):
                with patch('recover_lunara_metadata.requests.get') as request:
                    with self.assertRaises(ValueError):
                        RangeSource('https://example.org/data', 100, [budget], Path(directory)).read(start, end, 'metadata')
                    request.assert_not_called()

    def test_successful_range_receipt_has_exact_bytes_and_decrements_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            remaining = [100]
            with patch('recover_lunara_metadata.requests.get', return_value=Response()):
                source = RangeSource('https://example.org/data', 100, remaining, Path(directory))
                self.assertEqual(source.read(0, 3, 'header'), b'PAR1')
            self.assertEqual(remaining, [96]);self.assertEqual(source.receipts[0]['sha256'], hashlib.sha256(b'PAR1').hexdigest())

    def test_sparse_unknown_regions_are_zero_and_unbounded_reads_fail(self):
        with SparseMetadataFile(100000000, [(4, b'metadata')]) as sparse:
            self.assertEqual(sparse.read(4), b'\0'*4);self.assertEqual(sparse.read(8), b'metadata')
            with self.assertRaises(ValueError):sparse.read()
            with self.assertRaises(ValueError):sparse.read(3*MAX_RANGE)
            with self.assertRaises(ValueError):sparse.seek(-1)


if __name__ == '__main__':
    unittest.main()
