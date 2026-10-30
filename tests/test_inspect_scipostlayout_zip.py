import io
import struct
import sys
import unittest
import zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from inspect_scipostlayout_zip import directory_plan,members,MAX_DIRECTORY

class ZipDirectoryTests(unittest.TestCase):
    def archive(self):
        b=io.BytesIO()
        with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('poster/png/dev.json','{"images":[],"annotations":[]}')
            z.writestr('poster/png/dev/image.png',b'not read as pixels')
        return b.getvalue()

    def test_directory_lists_metadata_without_reading_member_payloads(self):
        data=self.archive();p=directory_plan(data[-22:],len(data))
        rows=members(data[p['start']:p['start']+p['bytes']],p['entries'],p['start'])
        self.assertEqual([r['path'] for r in rows],['poster/png/dev.json','poster/png/dev/image.png'])
        self.assertTrue(all(r['local_header_offset']<p['start'] for r in rows))

    def test_comment_and_large_directory_rejected(self):
        tail=bytearray(self.archive()[-22:]);tail[-2:]=struct.pack('<H',1)
        with self.assertRaises(ValueError):directory_plan(tail,100)
        tail=struct.pack('<4s4H2IH',b'PK\x05\x06',0,0,1,1,MAX_DIRECTORY+1,0,0)
        with self.assertRaises(ValueError):directory_plan(tail,MAX_DIRECTORY+23)

    def test_truncated_directory_and_wrong_count_rejected(self):
        data=self.archive();p=directory_plan(data[-22:],len(data));cd=data[p['start']:p['start']+p['bytes']]
        for content,count in [(cd[:-1],2),(cd,3)]:
            with self.assertRaises(ValueError):members(content,count,p['start'])

    def test_zip64_locator_and_directory_bounds(self):
        size=200;offset=size-42-56;length=20;start=offset-length
        tail=struct.pack('<4s4H2IH',b'PK\x05\x06',0,0,65535,65535,0xffffffff,0xffffffff,0)
        locator=struct.pack('<4sIQI',b'PK\x06\x07',0,offset,1)
        record=struct.pack('<4sQ2H2I4Q',b'PK\x06\x06',44,45,45,0,0,1,1,length,start)
        self.assertEqual(directory_plan(tail,size,locator,record),{'start':start,'bytes':length,'entries':1})
        with self.assertRaises(ValueError):directory_plan(tail,size,locator[:-1]+b'\x01',record)
