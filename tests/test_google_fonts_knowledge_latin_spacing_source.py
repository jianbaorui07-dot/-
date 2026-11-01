import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_rico_annotation_metadata import digest
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_existing_module import exact_existing_module
from google_fonts_knowledge_latin_spacing_source import BASE,NATIVE_IDS,QUOTE_SCOPE,PRIOR_SCOPE,asset_path,select_remaining_module,structured_spacing_history_article


class OriginalSpacingHistoryBoundaries(unittest.TestCase):
    def test_exact_old_module_and_only_last_three_native_body_ids(self):
        fields=literal_fields('name: "History"\n'+''.join('lessons: "'+sid+'"\n' for sid in NATIVE_IDS));selected=NATIVE_IDS[6:]
        self.assertEqual(select_remaining_module(fields,NATIVE_IDS[:6],selected,set(selected)),set(selected))
        for old,chosen,available in [(NATIVE_IDS[:5],selected,set(selected)),(NATIVE_IDS,selected,set(selected)),(NATIVE_IDS[:6],selected[::-1],set(selected)),(NATIVE_IDS[:6],selected,set(NATIVE_IDS))]:
            with self.subTest(old=old,chosen=chosen),self.assertRaises(ValueError):select_remaining_module(fields,old,chosen,available)
        row={'source_path':BASE+'module.textproto','sample_id':'original-module','fields':fields};ref={'record_id':row['sample_id'],'record_sha256':digest(row)}
        self.assertEqual(exact_existing_module(row,[(row,ref)]),ref)
        for candidates in [[],[(row,ref),(row,ref)],[({**row,'fields':[]},ref)]]:
            with self.assertRaises(ValueError):exact_existing_module(row,candidates)

    def test_whole_quotation_and_absent_attribution_keep_exact_earlier_context(self):
        first='According to Named Author, “original quoted words.” Full original context.';second='The user “repeats quoted words” without naming a speaker.';text=first+'\n\n'+second+'\n\nOriginal author α.  ';path=BASE+'lessons/the_tight_not_touching_style/content.md';filehash='fixed-source-sha';a=text.index(second)
        h1={'source_path':path,'source_file_sha256':filehash,'source_span':span(text,0,len(first)),'scope':QUOTE_SCOPE,'source_quotation_evidence_marker_original':'original quoted words','source_attribution_lexemes_present_in_paragraph_original':['Named Author'],'source_prior_quotation_attribution_context':None,'external_work_downloaded_or_independent_attribution_inferred':False}
        prior={'source_path':path,'source_file_sha256':filehash,'source_span':h1['source_span'],'scope':PRIOR_SCOPE};h2={**h1,'source_span':span(text,a,a+len(second)),'source_quotation_evidence_marker_original':'repeats quoted words','source_attribution_lexemes_present_in_paragraph_original':[],'source_prior_quotation_attribution_context':prior}
        prose,headings,figures,lists=structured_spacing_history_article(text,[h1,h2],[]);self.assertEqual([r['decoded_source_text_original'] for r in prose],['Original author α.  ']);self.assertEqual(h2['source_attribution_lexemes_present_in_paragraph_original'],[]);self.assertEqual((headings,figures,lists),([],[],[]))
        for holds in [[h1,{**h2,'source_prior_quotation_attribution_context':None}],[h2],[h1,{**h2,'source_attribution_lexemes_present_in_paragraph_original':['Named Author']}],[h1,h2,h1]]:
            with self.assertRaises(ValueError):structured_spacing_history_article(text,holds,[])
        bad={**h2,'source_prior_quotation_attribution_context':{**prior,'source_span':span(text,1,len(first))}}
        with self.assertRaises(ValueError):structured_spacing_history_article(text,[h1,bad],[])

    def test_missing_whole_quote_boundary_cannot_fragment_or_leak(self):
        text='Named Author said “quoted text.” Following original words.';h={'source_path':'x','source_file_sha256':'x','source_span':span(text,0,len(text)),'scope':QUOTE_SCOPE,'source_quotation_evidence_marker_original':'quoted text','source_attribution_lexemes_present_in_paragraph_original':['Named Author'],'source_prior_quotation_attribution_context':None,'external_work_downloaded_or_independent_attribution_inferred':False}
        self.assertEqual(structured_spacing_history_article(text,[h],[])[0],[])
        with self.assertRaises(ValueError):structured_spacing_history_article(text,[{**h,'source_span':span(text,0,len(text)-1)}],[])
        with self.assertRaises(ValueError):structured_spacing_history_article(text+'\n\nquoted text leaked.',[h],[])

    def test_mixed_svg_jpg_gif_null_caption_and_literal_html_anchor(self):
        cap='<a href="https://fonts.google.com/specimen/Fraunces">Fraunces</a>';text='## Heading\n\n'+''.join('<figure>\n\n![α '+suffix+'](images/x.'+suffix+')\n'+('' if suffix=='gif' else '<figcaption>'+cap+'</figcaption>\n')+'</figure>\n\n' for suffix in ['svg','jpg','gif'])+'Original wght and width author context.'
        prose,heads,figs,lists=structured_spacing_history_article(text,[],[]);self.assertEqual(len(heads),1);self.assertEqual([r['image_path_original'] for r in figs],['images/x.svg','images/x.jpg','images/x.gif']);self.assertEqual(figs[0]['source_caption_text_original'],cap);self.assertIsNone(figs[2]['source_caption_text_original']);self.assertIsNone(figs[2]['source_caption_span']);self.assertEqual(prose[0]['decoded_source_text_original'],'Original wght and width author context.');self.assertEqual(lists,[])

    def test_unknown_grammar_adjoining_prose_and_unsafe_paths_fail(self):
        for text in ['- unknown list','<figure>![x](images/x.jpg)</figure>\nAuthor prose','```html\nignored\n```','<figcaption>outside caption</figcaption>']:
            with self.assertRaises(ValueError):structured_spacing_history_article(text,[],[])
        path=BASE+'lessons/fitting_the_line/content.md'
        for relative in ['images/../x.jpg','../x.gif','https://host/x.svg','images/a b.jpg','images/x.png']:
            with self.assertRaises(ValueError):asset_path(path,relative)
        self.assertTrue(asset_path(path,'images/a_ANIMA.gif').endswith('/images/a_ANIMA.gif'))
        with self.assertRaises(ValueError):structured_spacing_history_article('Original.',[],[{'unknown':True}])


if __name__=='__main__':unittest.main()
