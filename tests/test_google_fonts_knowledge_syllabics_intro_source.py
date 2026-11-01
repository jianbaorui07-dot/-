import sys
import unittest
import json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from distill_rico_annotation_metadata import digest
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_syllabics_intro_source import BASE,NATIVE_IDS,COMPOUND,MAP_LIST,CAPTION_SCOPE,asset_path,select_new_module,source_grouping,structured_syllabics_article


class OriginalSyllabicsBoundaries(unittest.TestCase):
    def test_every_new_artifact_record_reference_resolves_with_exact_sha(self):
        root=Path(__file__).resolve().parents[1];mf='catalog/distilled/google-fonts-knowledge/syllabics-introduction-001/manifest.json';manifest=json.loads((root/mf).read_bytes());records={}
        for e in manifest['outputs']:
            path=str(Path(mf).parent/e['path']);rows=[json.loads(line) for line in (root/path).read_text().splitlines()];records[path]={row['sample_id']:row for row in rows}
        checked=[]
        def visit(value):
            if isinstance(value,dict):
                if value.get('source_manifest')==mf and 'record_id' in value:
                    self.assertTrue(value['path'] in records,'Missing artifact reference path: '+value['path']);self.assertTrue(value['record_id'] in records[value['path']],'Missing artifact record: '+value['record_id']);self.assertEqual(digest(records[value['path']][value['record_id']]),value['record_sha256']);checked.append(value)
                for child in value.values():visit(child)
            elif isinstance(value,list):
                for child in value:visit(child)
        for by_id in records.values():
            for row in by_id.values():visit(row)
        self.assertGreater(len(checked),100)

    def test_new_module_five_native_fields_one_body_four_unmaterialized(self):
        fields=literal_fields('name: "Syllabics"\n'+''.join('lessons: "'+x+'"\n' for x in NATIVE_IDS));chosen=NATIVE_IDS[:1];self.assertEqual(select_new_module(BASE+'module.textproto',fields,[],[],chosen,set(chosen)),set(chosen))
        for oldpaths,oldids,selected,available in [([BASE+'module.textproto'],[],chosen,set(chosen)),([],[chosen[0]],chosen,set(chosen)),([],[],NATIVE_IDS[1:2],set(NATIVE_IDS[1:2])),([],[],chosen,set(NATIVE_IDS))]:
            with self.assertRaises(ValueError):select_new_module(BASE+'module.textproto',fields,oldpaths,oldids,selected,available)

    def test_single_newline_heading_followed_by_complete_unicode_paragraph(self):
        heading='## Syllabic';body='Original ᕓ=ve, ᕕ=vi.  ';text=heading+'\n'+body;a=len(heading)+1;b=len(text);boundary={'source_span':span(text,0,b),'kind':COMPOUND,'source_heading_span':span(text,0,len(heading)),'source_heading_markup_original':heading,'source_gap_span':span(text,len(heading),a),'source_gap_lexeme_original':'\n','source_author_paragraph_span':span(text,a,b)}
        prose,heads,images,lists=structured_syllabics_article(text,[],[boundary],[]);self.assertEqual(prose,[{'source_span':span(text,a,b),'decoded_source_text_original':body}]);self.assertEqual(heads[0]['title_markup_original'],'Syllabic');self.assertEqual((images,lists),([],[]))
        with self.assertRaises(ValueError):structured_syllabics_article(text,[],[{**boundary,'source_gap_lexeme_original':'\n\n'}],[])
        with self.assertRaises(ValueError):structured_syllabics_article(text,[],[],[])

    def test_same_and_separate_group_leads_keep_unicode_trailing_spaces(self):
        for gap,same in [('\n',True),('\n\n',False)]:
            label='Original community (𑪴ᓪᓚᕆ)';items='- First (ᐊᓂ)\u2003\n- Second\u2009/\u2009Name';text=label+gap+items;a=0 if same else len(label)+len(gap);b=len(text);bound={'source_span':span(text,a,b),'kind':MAP_LIST,'source_group_label_span':span(text,0,len(label)),'source_group_label_original':label,'source_lead_in_same_block':same,'source_list_markup_original':text[a:b],'source_item_count':2,'source_item_line_lexemes_original':items.splitlines(),'source_tradition_heading_span':{'original':'heading'},'source_grouping_is_original_layout_only_not_verified_ontology':True}
            row=source_grouping(text,a,b,bound);self.assertEqual(row['source_lead_to_items_gap_lexeme_original'],gap);self.assertTrue(row['source_items_original_in_order'][0]['source_item_text_original'].endswith('\u2003'));self.assertIn('\u2009',row['source_items_original_in_order'][1]['source_item_text_original']);self.assertFalse(row['source_names_or_characters_normalized_merged_reparented_or_transliterated'])
            prose,heads,figures,rows=structured_syllabics_article(text,[],[bound],[]);self.assertEqual((prose,heads,figures),([],[],[]));self.assertEqual(rows,[row])

    def test_unbulleted_bibliography_and_acknowledgement_are_not_author_prose(self):
        first='Original source, *cité*, 1857.';second='Original source, *cite*, 1857.';ack='The author owes much gratitude to 𑪴ᓪᓚᕆ.';text=first+'\n\n'+second+'\n\n'+ack;works=[]
        for value in (first,second):
            a=text.index(value);works.append({'source_span':span(text,a,a+len(value)),'kind':'complete_original_works_sourced_paragraph_provenance_only','source_entry_text_original':value,'native_cited_work_rights_or_independent_work_identity_inferred':False})
        a=text.index(ack);hold={'source_span':span(text,a,len(text)),'scope':'complete_original_source_acknowledgements_provenance_only_not_independent_people_or_votes','source_instructions_executed':False};self.assertEqual(structured_syllabics_article(text,[hold],[],works)[0],[]);self.assertEqual(len(works),2)
        with self.assertRaises(ValueError):structured_syllabics_article(text,[],[],works)

    def test_exact_external_caption_and_whole_email_endnote_provenance(self):
        cap='From External Letter, 2020.';fig='<figure>\n![ᐊ](images/x.png)\n<figcaption>'+cap+'</figcaption>\n</figure>';endnote='\\[1\\] Bill Jancewicz notes (in email correspondence with the author) “original words.”';text=fig+'\n\n'+endnote;ca=text.index(cap);ea=text.index(endnote)
        caption={'source_span':span(text,ca,ca+len(cap)),'scope':CAPTION_SCOPE,'source_figure_span':span(text,0,len(fig)),'source_caption_text_original':cap,'attribution_original':'External Letter','native_letter_text_or_image_rights_inferred':False};note={'source_span':span(text,ea,len(text)),'scope':'complete_original_endnote_with_external_email_quotation_provenance_only','source_instructions_executed':False}
        prose,heads,images,lists=structured_syllabics_article(text,[caption,note],[],[]);self.assertEqual(prose,[]);self.assertEqual(images[0]['source_caption_text_original'],cap)
        with self.assertRaises(ValueError):structured_syllabics_article(text,[{**caption,'source_span':span(text,ca,ca+len(cap)-1)},note],[],[])
        with self.assertRaises(ValueError):structured_syllabics_article(text,[caption],[],[])

    def test_unknown_lists_adjoining_text_and_native_paths_fail(self):
        for text in ['- not a reviewed group','<figure>![x](images/x.svg)</figure>\nAdjoining prose','```css\nfont{}\n```']:
            with self.assertRaises(ValueError):structured_syllabics_article(text,[],[],[])
        path=BASE+'lessons/'+NATIVE_IDS[0]+'/content.md'
        for relative in ['../x.svg','images/../x.png','https://example/x.svg','images/x.jpg']:
            with self.assertRaises(ValueError):asset_path(path,relative)
        self.assertTrue(asset_path(path,'images/article_01_figure_01_png.png').endswith('.png'))


if __name__=='__main__':unittest.main()
