import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from uicrit_reviewed_header_variants import sections


class UicritReviewedHeaderVariantTests(unittest.TestCase):
    def test_observed_typo_wrapping_and_fix_it_preserve_original_text(self):
        text='Comment 1\nThe expected tandard is to preserve café.\nIn the\n current design, 中文 is small.\nTo fix it, enlarge it.\nBounding Box: []'
        ss,ms,state=sections(text);self.assertEqual(state,'exact_reviewed_header_variant_sections_indexed')
        self.assertEqual([m['text_original'] for m in ms[:3]],['The expected tandard is','In the\n current design','To fix it'])
        self.assertEqual(text[ss[0]['start']:ss[0]['end']],' to preserve café.\n')
        self.assertEqual(text[ss[1]['start']:ss[1]['end']],', 中文 is small.\n')

    def test_scope_words_after_standard_and_double_spaces_remain_source(self):
        text='The expected standard for icons is to be clear. In the current layout, weak. To address this, enlarge. Bounding Box: []'
        ss,ms,state=sections(text);self.assertEqual(state,'exact_reviewed_header_variant_sections_indexed')
        self.assertEqual(ms[0]['text_original'],'The expected standard')
        self.assertEqual(text[ss[0]['start']:ss[0]['end']],' for icons is to be clear. ')
        t=text.replace('The expected standard for icons is','The expected  standard is')
        self.assertEqual(sections(t)[1][0]['text_original'],'The expected  standard is')

    def test_multiple_embedded_variants_prefix_and_empty_sections_stay_held(self):
        text='Comment 1\nThe standard is to read. In this current design, weak. To fix it, enlarge. Bounding Box: []'
        for modified,state in [(text.replace('enlarge.','enlarge. To address this again.'),'missing_or_multiple_reviewed_source_markers'),
            (text.replace('Comment 1\n','Comment 1\nShow drafts\n'),'unreviewed_source_prefix'),
            (text.replace(' to read. ',' '),'empty_original_source_section')]:
            ss,ms,actual=sections(modified);self.assertEqual(actual,state);self.assertEqual(ss,[]);self.assertEqual(ms,[])

    def test_parent_prefix_reader_remains_unchanged(self):
        from uicrit_literal_marker_variants import sections as prior_sections
        text='The expected  standard is to read. In the current design, weak. To fix it, enlarge. Bounding Box: []'
        self.assertEqual(prior_sections(text)[2],'missing_or_multiple_exact_source_markers')
        self.assertEqual(sections(text)[2],'exact_reviewed_header_variant_sections_indexed')
