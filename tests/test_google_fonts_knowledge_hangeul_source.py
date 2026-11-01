import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_hangeul_source import BASE,BIB_ROLE,QUOTE_SCOPE,bibliography_list,select_new_module,structured_hangeul_article


class OriginalHangeulSourceGuards(unittest.TestCase):
    def test_exact_absent_module_and_native_order_reject_old_paths_ids_and_reordered_fields(self):
        ids=['source_'+str(i) for i in range(5)];fields=literal_fields('name: "한글🧪"\n'+''.join('lessons: "'+sid+'"\n' for sid in ids))
        self.assertEqual(select_new_module(BASE+'module.textproto',fields,[],[],ids,set(ids)),set(ids))
        for paths,old,selected in [([BASE+'module.textproto'],[],ids),([],['source_1'],ids),([],[],ids[::-1])]:
            with self.assertRaises(ValueError):select_new_module(BASE+'module.textproto',fields,paths,old,selected,set(ids))

    def test_complete_inline_scholarly_quote_is_a_source_gap_and_missing_or_partial_hold_fails(self):
        q='Original source paragraph with “instrument of social control” (Coulmas, 1989).';text=q+'\n\nOriginal unquoted author context.'
        h={'source_span':span(text,0,len(q)),'scope':QUOTE_SCOPE,'attribution_original':'Coulmas, 1989','source_inline_quotation_marker_original':'instrument of social control'}
        prose,_,_,_=structured_hangeul_article(text,[h],[]);self.assertEqual([r['decoded_source_text_original'] for r in prose],['Original unquoted author context.'])
        with self.assertRaises(ValueError):structured_hangeul_article(text,[],[])
        with self.assertRaises(ValueError):structured_hangeul_article(text,[{**h,'source_span':span(text,1,len(q))}],[])

    def test_bibliography_is_complete_provenance_not_prose_with_exact_item_year_and_crlf_spans(self):
        text='한글🧪\r\n\r\n- Lee, S.-O. (1997). Original reference.\r\n- Other, A. (1989). Original reference.';a=text.index('- ');b=len(text)
        boundary={'source_span':span(text,a,b),'kind':BIB_ROLE,'source_item_count':2,'source_lead_original':None};row=bibliography_list(text,a,b,boundary);items=row['source_items_original_in_order']
        self.assertEqual(items[0]['source_following_line_ending_original'],'\r\n');self.assertIsNone(items[0]['source_explicit_number_original']);self.assertIn('(1997)',items[0]['source_item_text_original']);sp=items[0]['source_item_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']].decode(),items[0]['source_item_markup_original'])
        prose,_,_,lists=structured_hangeul_article(text,[],[boundary]);self.assertEqual([p['decoded_source_text_original'] for p in prose],['한글🧪']);self.assertEqual(len(lists),1)
        with self.assertRaises(ValueError):structured_hangeul_article(text,[],[])
        with self.assertRaises(ValueError):bibliography_list(text,a,b,{**boundary,'source_item_count':3})

    def test_unclosed_source_parenthesis_double_spaces_and_literal_terminology_bracket_stay_original(self):
        text='Original source *G*  is described (see [A Note About Terminology]: ';prose,heads,images,lists=structured_hangeul_article(text,[],[])
        self.assertEqual(prose[0]['decoded_source_text_original'],text);self.assertEqual((heads,images,lists),([],[],[]));self.assertEqual(prose[0]['source_span'],span(text,0,len(text)))

    def test_inert_inside_caption_preserved_and_adjacent_nonwhitespace_prose_cannot_be_dropped(self):
        figure='<figure>\n\n![Original Korean letter stimulus](images/source.svg)\n\n<figcaption>Source experiment description; unverified native stimulus.</figcaption>\n\n</figure>'
        _,_,images,_=structured_hangeul_article(figure,[],[]);self.assertIn('unverified native stimulus',images[0]['source_caption_text_original'])
        with self.assertRaises(ValueError):structured_hangeul_article(figure+'\nAdjacent original prose without a blank separator.',[],[])


if __name__=='__main__':unittest.main()
