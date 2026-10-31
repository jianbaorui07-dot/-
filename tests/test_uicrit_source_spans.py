import sys,unittest,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from index_uicrit_source_spans import spans
class SourceSpanTests(unittest.TestCase):
    def test_unicode_source_offsets_keep_original_text_and_hashes(self):
        text='评价 The expected standard is that exact 原文. In the current design actual. To fix this proposed. Bounding Box: [0,0,1,1]'
        rows,state=spans(text);self.assertEqual(state,'exact_original_spans_indexed');self.assertEqual(len(rows),3)
        for r in rows:self.assertEqual(r['exact_text_sha256'],hashlib.sha256(text[r['start']:r['end']].encode()).hexdigest())
    def test_missing_duplicate_or_reordered_markers_do_not_get_guessed_spans(self):
        for text in ['plain critique','The expected standard is that x In the current design y To fix this z To fix this q Bounding Box: []','To fix this x The expected standard is that y In the current design z Bounding Box: []']:
            rows,state=spans(text);self.assertEqual(rows,[]);self.assertNotEqual(state,'exact_original_spans_indexed')
