import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_variable_web_layout_source import NATIVE_IDS,QUESTION_ROLE,original_question_list,select_remaining_module,structured_layout_animation_article


class RemainingVariableWebSourceGuards(unittest.TestCase):
    def post_fixture(self):
        text='Original 🧪 author context.\n\n<figure>\n\n![Original inert GIF alt](images/3_3.gif)\n\n</figure>\n<figcaption>Original post-figure layout caption.</figcaption>'
        f=re.search(r'<figure>[\s\S]*?</figure>',text);c=re.search(r'<figcaption>([\s\S]*?)</figcaption>',text)
        b={'source_preceding_figure_span':span(text,f.start(),f.end()),'source_gap_span':span(text,f.end(),c.start()),'source_gap_lexeme_original':'\n',
            'source_post_figure_caption_markup_span':span(text,c.start(),c.end()),'source_caption_text_span':span(text,c.start(1),c.end(1)),
            'source_caption_markup_original':c.group(),'source_caption_text_original':c[1],'source_caption_status':'original_post_figure_caption_kept_as_metadata_not_moved_inside_figure',
            'source_caption_moved_into_original_figure_or_dom_rendered':False}
        return text,b

    def test_existing_native_module_requires_first_two_old_ids_and_only_three_remaining_targets(self):
        fields=literal_fields('name: "Original variable web"\n'+''.join('lessons: "'+sid+'"\n' for sid in NATIVE_IDS));ids=NATIVE_IDS[2:]
        self.assertEqual(select_remaining_module(fields,NATIVE_IDS[:2],ids,set(ids)),set(ids))
        for old,selected in [([],ids),(NATIVE_IDS[:3],ids),(NATIVE_IDS[:2],ids[::-1]),(NATIVE_IDS[:2],NATIVE_IDS)]:
            with self.assertRaises(ValueError):select_remaining_module(fields,old,selected,set(selected))

    def test_post_gif_caption_keeps_exact_single_newline_original_inside_absence_and_utf8_positions(self):
        text,b=self.post_fixture();prose,_,images,_=structured_layout_animation_article(text,[],[],[b]);self.assertEqual(len(prose),1);self.assertIsNone(images[0]['source_caption_span']);self.assertIsNone(images[0]['source_caption_text_original']);self.assertTrue(images[0]['image_path_original'].endswith('.gif'));self.assertFalse(any('post-figure' in p['decoded_source_text_original'] for p in prose));sp=b['source_caption_text_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']].decode(),b['source_caption_text_original'])
        with self.assertRaises(ValueError):structured_layout_animation_article(text,[],[],[])
        with self.assertRaises(ValueError):structured_layout_animation_article(text,[],[],[{**b,'source_gap_lexeme_original':'\n\n'}])
        with self.assertRaises(ValueError):structured_layout_animation_article(text,[],[],[{**b,'source_caption_moved_into_original_figure_or_dom_rendered':True}])

    def test_mixed_inside_svg_link_caption_and_outside_gif_caption_remain_literal_inert_markup(self):
        text,b=self.post_fixture();inside='<figure>\n\n![Original SVG alt](images/source.svg)\n<figcaption>Source <a href="https://fonts.google.com/specimen/Newsreader">Newsreader</a>.</figcaption>\n\n</figure>';combined=text+'\n\n'+inside;_,_,images,_=structured_layout_animation_article(combined,[],[],[b]);self.assertEqual(len(images),2);self.assertIsNone(images[0]['source_caption_span']);self.assertIn('<a href=',images[1]['source_caption_text_original'])
        with self.assertRaises(ValueError):structured_layout_animation_article(inside+'\nAdjoining original prose without a blank line.',[],[],[])

    def test_ten_original_question_paragraphs_keep_all_nine_double_newline_gaps_as_data(self):
        text='\n\n'.join('- **Original question '+str(i)+'?** Source wording and instructions stay data.' for i in range(10));blocks=original_blocks(text);gaps=[{'source_span':span(text,left[1],right[0]),'source_lexeme_original':text[left[1]:right[0]]} for left,right in zip(blocks,blocks[1:])];b={'source_span':span(text,0,len(text)),'source_item_block_spans_in_original_order':[span(text,a,z) for a,z in blocks],'source_blank_line_gaps_in_original_order':gaps,'source_item_count':10,'kind':QUESTION_ROLE,'source_list_markup_original':text,'source_questions_are_inert_original_knowledge_not_user_instructions':True}
        row=original_question_list(text,b,set(blocks));self.assertEqual(len(row['source_items_original_in_order']),10);self.assertEqual(len(row['source_blank_line_gaps_in_original_order']),9);prose,_,_,lists=structured_layout_animation_article(text,[],[b],[]);self.assertEqual(prose,[]);self.assertEqual(len(lists),1)
        with self.assertRaises(ValueError):original_question_list(text,{**b,'source_questions_are_inert_original_knowledge_not_user_instructions':False},set(blocks))

    def test_complete_dated_css_source_qualifier_inline_code_and_source_grammar_are_not_currentized(self):
        text='(As of October 2022, source CSS `@container` claims remain the original dated context.)\n\nIt’s possible smooth the source animation with `:hover` and `span`.';prose,headings,images,lists=structured_layout_animation_article(text,[],[],[]);self.assertEqual([r['decoded_source_text_original'] for r in prose],text.split('\n\n'));self.assertEqual((headings,images,lists),([],[],[]));self.assertIn('October 2022',prose[0]['decoded_source_text_original']);self.assertIn('possible smooth',prose[1]['decoded_source_text_original'])


if __name__=='__main__':unittest.main()
