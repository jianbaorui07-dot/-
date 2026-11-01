import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_latin_history_source import BASE,NATIVE_IDS,QUOTE_SCOPE,QUOTES,asset_path,select_new_module,structured_history_article


class OriginalHistoryBoundaries(unittest.TestCase):
    def test_nine_native_fields_six_new_bodies_and_three_unmaterialized(self):
        fields=literal_fields('name: "History of Latin type"\n'+''.join('lessons: "'+sid+'"\n' for sid in NATIVE_IDS))
        selected=NATIVE_IDS[:6]
        self.assertEqual(select_new_module(BASE+'module.textproto',fields,[],[],selected,set(selected)),set(selected))
        for module,oldpaths,oldids,chosen,available in [(BASE+'module.textproto',[BASE+'module.textproto'],[],selected,set(selected)),(BASE+'module.textproto',[],[selected[0]],selected,set(selected)),(BASE+'module.textproto',[],[],selected[::-1],set(selected)),(BASE+'module.textproto',[],[],selected,set(NATIVE_IDS))]:
            with self.subTest(chosen=chosen,oldids=oldids),self.assertRaises(ValueError):select_new_module(module,fields,oldpaths,oldids,chosen,available)

    def test_entire_inline_quotation_paragraph_is_a_provenance_gap(self):
        marker='horrible mass of books which keeps on growing.';quote='Original author introduction. Gottfried Leibniz said “'+marker+'” Retain the complete context.'
        text='Leading author α.\n\n'+quote+'\n\nFollowing author β.  ';a=text.index(quote);hold={'source_span':span(text,a,a+len(quote)),'scope':QUOTE_SCOPE,'attribution_original':QUOTES[marker],'source_inline_quotation_marker_original':marker}
        prose,heads,figs,lists=structured_history_article(text,[hold],[])
        self.assertEqual([r['decoded_source_text_original'] for r in prose],['Leading author α.','Following author β.  ']);self.assertEqual((heads,figs,lists),([],[],[]));self.assertEqual(prose[1]['source_span'],span(text,text.index('Following'),len(text)))
        with self.assertRaises(ValueError):structured_history_article(text,[],[])
        with self.assertRaises(ValueError):structured_history_article(text,[{**hold,'source_span':span(text,a,a+len(quote)-1)}],[])
        with self.assertRaises(ValueError):structured_history_article(text,[{**hold,'attribution_original':'Another person'}],[])
        with self.assertRaises(ValueError):structured_history_article(text,[hold,hold],[])

    def test_inert_anchor_caption_and_null_caption_preserve_exact_spans(self):
        alt='The word “Didone” with its bracketed serifs highlighted.';cap='<a href="https://fonts.google.com/specimen/Abril+Fatface">Abril Fatface</a>, original source.'
        text='## Original heading\n\n<figure>\n\n![α](images/a.svg)\n\n<figcaption>'+cap+'</figcaption>\n\n</figure>\n\n<figure>\n\n!['+alt+'](images/b.svg)\n\n</figure>\n\nOriginal unbracketed, or very nearly so context.  '
        prose,heads,figs,lists=structured_history_article(text,[],[])
        self.assertEqual(len(heads),1);self.assertEqual(len(figs),2);self.assertEqual(figs[0]['source_caption_text_original'],cap);self.assertIsNone(figs[1]['source_caption_text_original']);self.assertIsNone(figs[1]['source_caption_span']);self.assertEqual(figs[1]['source_alt_text_original'],alt)
        a=text.index(alt);self.assertEqual(figs[1]['source_alt_span'],span(text,a,a+len(alt)));self.assertTrue(prose[0]['decoded_source_text_original'].endswith('  '));self.assertEqual(lists,[])

    def test_unreviewed_markup_list_and_adjoining_prose_never_disappear(self):
        for text in ['- Unreviewed item','```css\nbody{}\n```','<figure>\n![x](images/x.svg)\n</figure>\nAdjacent original prose','<figcaption>outside caption</figcaption>']:
            with self.subTest(text=text),self.assertRaises(ValueError):structured_history_article(text,[],[])
        with self.assertRaises(ValueError):structured_history_article('Original.',[],[{'unreviewed':True}])

    def test_only_literal_svg_paths_and_original_whitespace_are_accepted(self):
        path=BASE+'lessons/modern_type/content.md';self.assertEqual(asset_path(path,'images/GFKhistoftype4.1.svg'),BASE+'lessons/modern_type/images/GFKhistoftype4.1.svg')
        for relative in ['../secret.svg','images/../x.svg','https://host/x.svg','images/x.gif','images/a b.svg']:
            with self.subTest(relative=relative),self.assertRaises(ValueError):asset_path(path,relative)
        prose,_,_,_=structured_history_article(' Original  spelling reigned in.  \n\nSecond α.',[],[])
        self.assertEqual([r['decoded_source_text_original'] for r in prose],[' Original  spelling reigned in.  ','Second α.'])


if __name__=='__main__':unittest.main()
