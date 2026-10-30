import binascii
import sys
import unittest
import zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from recover_scipostlayout_annotations import decompress_annotation,MAX_JSON

class AnnotationRecoveryTests(unittest.TestCase):
    def fixture(self):
        value=b'{"images":[],"annotations":[],"categories":[]}'
        c=zlib.compressobj(wbits=-15);data=c.compress(value)+c.flush()
        return value,data,{'compression_method':8,'uncompressed_bytes':len(value),'crc32':f'{binascii.crc32(value)&0xffffffff:08x}'}

    def test_exact_original_bytes_verified(self):
        value,data,m=self.fixture();self.assertEqual(decompress_annotation(data,m),value)

    def test_crc_wrong_and_truncated_or_appended_stream_rejected(self):
        value,data,m=self.fixture()
        for compressed,member in [(data,dict(m,crc32='00000000')),(data[:-1],m),(data+b'junk',m)]:
            with self.assertRaises(ValueError):decompress_annotation(compressed,member)

    def test_uncompressed_bound_and_wrong_declared_size_rejected(self):
        value,data,m=self.fixture()
        for member in [dict(m,uncompressed_bytes=MAX_JSON+1),dict(m,uncompressed_bytes=len(value)-1)]:
            with self.assertRaises(ValueError):decompress_annotation(data,member)

    def test_provenance_jsonl_keeps_exact_bytes_and_default_rejects(self):
        value=b'{"id":1}\n{"id":2}\n'
        c=zlib.compressobj(wbits=-15);data=c.compress(value)+c.flush()
        m={'compression_method':8,'uncompressed_bytes':len(value),'crc32':f'{binascii.crc32(value)&0xffffffff:08x}'}
        self.assertEqual(decompress_annotation(data,m,False),value)
        with self.assertRaises(ValueError):decompress_annotation(data,m)
