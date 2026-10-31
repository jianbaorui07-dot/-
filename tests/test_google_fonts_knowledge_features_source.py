import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_features_source import checked_opinion_source,structured_features_article,COMMENT_SCOPE


class OriginalTypographicFeatureSourceGuards(unittest.TestCase):
    def opinion_source(self):
        text='A source family has regular italic* and bold italic.\n\n_*It’s a personal frustration of your author that naming is confusing. 原文🧪_';a=text.index('_*');ma=text.index('regular italic*')+len('regular italic')
        return text,{'kind':'original_author_personal_opinion_italic_naming_footnote_not_rater_vote','source_footnote_span':span(text,a,len(text)),'source_footnote_markup_original':text[a:],
            'source_marker_lexeme_original':'*','source_in_body_marker_span':span(text,ma,ma+1),'source_footnote_marker_span':span(text,a+1,a+2),'source_italic_markup_lexeme_original':'_','source_author_opinion_rewritten_or_generalized':False}

    def test_explicit_personal_footnote_keeps_both_markers_and_original_unicode_paragraph(self):
        text,boundary=self.opinion_source();self.assertEqual(checked_opinion_source(text,boundary),boundary)
        prose,_,_,_=structured_features_article(text,[],[]);self.assertEqual(len(prose),2);self.assertEqual(prose[1]['decoded_source_text_original'],boundary['source_footnote_markup_original'])
        sp=boundary['source_footnote_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']].decode(),boundary['source_footnote_markup_original'])
        with self.assertRaises(ValueError):checked_opinion_source(text,{**boundary,'source_author_opinion_rewritten_or_generalized':True})

    def test_a_different_asterisk_cannot_replace_the_original_footnote_marker(self):
        text,boundary=self.opinion_source();body=boundary['source_in_body_marker_span']
        with self.assertRaises(ValueError):checked_opinion_source(text,{**boundary,'source_footnote_marker_span':body})
        with self.assertRaises(ValueError):checked_opinion_source(text,{**boundary,'source_marker_lexeme_original':'1'})

    def test_numbered_variants_keep_original_order_and_reference_links_remain_a_separate_flat_list(self):
        text='\n'.join(str(i+1)+'. Source numeral variant '+str(i+1) for i in range(4));b={'kind':'original_four_numbered_numeral_variant_descriptions_not_human_ranks','source_span':span(text,0,len(text)),'source_item_count':4,'source_item_marker_original':'source_explicit_numbers_1_to_4','source_lead_original':None}
        prose,_,_,lists=structured_features_article(text,[],[b]);self.assertEqual(prose,[]);self.assertEqual([r['source_explicit_number_original'] for r in lists[0]['source_items_original_in_order']],['1','2','3','4'])
        bad=text.replace('2. Source','4. Source')
        with self.assertRaises(ValueError):structured_features_article(bad,[],[{**b,'source_span':span(bad,0,len(bad))}])
        refs='- https://example.invalid/one\n- http://example.invalid/two\n- https://example.invalid/three';rb={'kind':'original_three_external_open_type_reference_links_not_fetch_instructions','source_span':span(refs,0,len(refs)),'source_item_count':3,'source_item_marker_original':'-','source_lead_original':None}
        self.assertTrue(all(r['source_explicit_number_original'] is None for r in structured_features_article(refs,[],[rb])[3][0]['source_items_original_in_order']))

    def test_editorial_todo_is_not_extra_variants_and_wrapped_standalone_images_stay_separate(self):
        text='Before.\n\n[//]: # (TO-DO: ten kinds; source text only.)\n\n<figure>\n\n![wrapped](images/one.svg)\n\n</figure>\n\n![standalone](images/two.svg)\n\nAfter.';a=text.index('[//]:');b=text.index('\n\n',a);hold={'source_span':span(text,a,b),'scope':COMMENT_SCOPE}
        prose,_,images,_=structured_features_article(text,[hold],[]);self.assertEqual([r['decoded_source_text_original'] for r in prose],['Before.','After.']);self.assertEqual([r['source_reference_syntax_original'] for r in images],['html_figure','standalone_markdown_image'])
        with self.assertRaises(ValueError):structured_features_article(text,[],[])


if __name__=='__main__':unittest.main()
