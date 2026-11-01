import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_cjk_source import BASE,BOOK_SCOPE,select_new_module,structured_cjk_article


class OriginalCJKSourceGuards(unittest.TestCase):
    def post_source(self,external=False):
        caption='Source book sketch attribution. Ahn Graphics 2014.' if external else 'Original source system-font caption.'
        text='Before🧪.\n\n<figure>\n\n![Original sketch](images/source.jpg)\n\n</figure>\n<figcaption>'+caption+'</figcaption>\n\nAfter.'
        f=re.search(r'<figure>[\s\S]*?</figure>',text);c=re.search(r'<figcaption>([\s\S]*?)</figcaption>',text)
        boundary={'source_preceding_figure_span':span(text,f.start(),f.end()),'source_gap_span':span(text,f.end(),c.start()),'source_gap_lexeme_original':'\n',
            'source_post_figure_caption_markup_span':span(text,c.start(),c.end()),'source_caption_text_span':span(text,c.start(1),c.end(1)),
            'source_caption_markup_original':c.group(),'source_caption_text_original':caption,
            'source_caption_status':'external_book_attribution_provenance_only_native_scan_rights_unverified' if external else 'original_post_figure_caption_kept_as_metadata_not_moved_inside_figure',
            'source_caption_moved_into_original_figure_or_dom_rendered':False}
        return text,boundary

    def test_absent_six_field_module_keeps_original_order_unicode_and_no_terminating_newline(self):
        ids=['source_'+str(i) for i in range(6)];text='name: "宋体／明朝体"\n'+''.join('lessons: "'+i+'"\n' for i in ids)+'excerpt: "原文🧪"';fields=literal_fields(text)
        self.assertFalse(text.endswith('\n'));self.assertEqual(fields[-1]['source_field_span']['unicode_end'],len(text));self.assertGreater(fields[-1]['source_field_span']['utf8_byte_end'],fields[-1]['source_field_span']['unicode_end']);self.assertEqual(select_new_module(BASE+'module.textproto',fields,[],[],ids,set(ids)),set(ids))
        with self.assertRaises(ValueError):select_new_module(BASE+'module.textproto',fields,[BASE+'module.textproto'],[],ids,set(ids))
        with self.assertRaises(ValueError):select_new_module(BASE+'module.textproto',fields,[],[],ids[::-1],set(ids))

    def test_post_caption_keeps_original_single_newline_and_inside_figure_caption_absence(self):
        text,boundary=self.post_source();prose,_,images,_=structured_cjk_article(text,[],[boundary]);self.assertEqual([r['decoded_source_text_original'] for r in prose],['Before🧪.','After.']);self.assertIsNone(images[0]['source_caption_text_original']);self.assertIsNone(images[0]['source_caption_span'])
        with self.assertRaises(ValueError):structured_cjk_article(text,[],[])
        with self.assertRaises(ValueError):structured_cjk_article(text,[],[{**boundary,'source_gap_lexeme_original':'\n\n'}])

    def test_external_book_post_caption_requires_its_whole_provenance_hold_and_is_not_author_prose(self):
        text,boundary=self.post_source(True);hold={'source_span':boundary['source_post_figure_caption_markup_span'],'scope':BOOK_SCOPE,'attribution_original':boundary['source_caption_text_original']}
        prose,_,_,_=structured_cjk_article(text,[hold],[boundary]);self.assertFalse(any('Ahn Graphics' in r['decoded_source_text_original'] for r in prose))
        with self.assertRaises(ValueError):structured_cjk_article(text,[],[boundary])

    def test_original_heading_trailing_space_and_leading_space_paragraph_are_not_normalized(self):
        text='## Tsume and Proportional Metrics (palt) \n\n Please read 原文 850–970, not a computed metric. ';prose,heads,_,_=structured_cjk_article(text,[],[]);self.assertTrue(heads[0]['title_markup_original'].endswith(' '));self.assertTrue(prose[0]['decoded_source_text_original'].startswith(' Please'));self.assertTrue(prose[0]['decoded_source_text_original'].endswith(' '))
        sp=prose[0]['source_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']].decode(),prose[0]['decoded_source_text_original'])


if __name__=='__main__':unittest.main()
