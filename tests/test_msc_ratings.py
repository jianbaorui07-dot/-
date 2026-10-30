import binascii
import csv
import io
import sys
import unittest
import zlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_msc_ratings import project
from recover_msc_annotations import decode_csv

class MscRatingTests(unittest.TestCase):
    def row(self):
        row=['']*26;row[0]='a.jpg ';row[1:6]=['25','25','25','15','10'];row[7]='-1'
        row[13:18]=['2.5','','0.1','1','20'];row[19:26]=['0','1','0','0','0','0','1'];return row

    def test_tied_peak_empty_fit_and_overlapping_roles_preserved(self):
        row=self.row();sample=project(row,4,'a'*64,'dataset/a.jpg')
        self.assertEqual(sample['source_reference']['original_filename'],'a.jpg ')
        self.assertEqual(sample['source_peak_cells'],['-1','','','',''])
        self.assertEqual(sample['source_fit_cells']['Sigma'],'')
        self.assertEqual(sample['source_active_modification_roles'],['uglified_orig','unmodified'])
        self.assertEqual(sample['empirical_rating_distribution'],[.25,.25,.25,.15,.10])
        self.assertFalse(sample['individual_ballot_records_available'])
        self.assertFalse(sample['eligible_for_training'])

    def test_negative_counts_and_unknown_roles_rejected(self):
        row=self.row();row[1]='-1'
        with self.assertRaises(ValueError):project(row,4,'a'*64,'dataset/a.jpg')
        row=self.row();row[19]='unknown'
        with self.assertRaises(ValueError):project(row,4,'a'*64,'dataset/a.jpg')

    def fixture(self):
        rows=[['']*26 for _ in range(4)]+[self.row()];rows[1][0]='Filename';rows[2][1:6]=list('12345')
        b=io.StringIO();csv.writer(b).writerows(rows);value=b.getvalue().encode('utf-8-sig')
        c=zlib.compressobj(wbits=-15);data=c.compress(value)+c.flush()
        member={'compression_method':8,'uncompressed_bytes':len(value),'crc32':f'{binascii.crc32(value)&0xffffffff:08x}'}
        return value,data,member

    def test_multirow_csv_header_does_not_collapse_repeated_empty_columns(self):
        value,data,member=self.fixture();raw,rows=decode_csv(data,member)
        self.assertEqual(raw,value);self.assertEqual(len(rows),5);self.assertEqual(rows[4],self.row())
        self.assertTrue(all(len(row)==26 for row in rows))

    def test_crc_and_truncated_stream_rejected(self):
        _,data,m=self.fixture()
        for compressed,member in [(data,dict(m,crc32='00000000')),(data[:-1],m),(data+b'extra',m)]:
            with self.assertRaises(ValueError):decode_csv(compressed,member)
