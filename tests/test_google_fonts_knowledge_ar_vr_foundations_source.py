import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_ar_vr_foundations_source import BASE,NATIVE_IDS,LEAD_SCOPE,THESIS_SCOPE,RESOURCE_ROLE,select_new_module,spatial_figure,spatial_list,structured_spatial_article


class OriginalSpatialSourceGuards(unittest.TestCase):
    def test_exact_five_field_module_two_selected_ids_and_three_pending_targets_keep_native_order(self):
        fields=literal_fields('name: "AR / VR"\n'+''.join('lessons: "'+sid+'"\n' for sid in NATIVE_IDS));selected=NATIVE_IDS[:2]
        self.assertEqual(select_new_module(BASE+'module.textproto',fields,[],[],selected,set(selected)),set(selected));self.assertEqual([f['decoded_value_original'] for f in fields if f['source_field_original']=='lessons'][2:],NATIVE_IDS[2:])
        for paths,old,ids in [([BASE+'module.textproto'],[],selected),([],[selected[0]],selected),([],[],selected[::-1]),([],[],NATIVE_IDS)]:
            with self.assertRaises(ValueError):select_new_module(BASE+'module.textproto',fields,paths,old,ids,set(ids))

    def test_separate_resource_lead_requires_its_exact_blank_line_and_own_metadata_span(self):
        text='Useful links:\n\n'+'\n'.join('- Original inert link '+str(i) for i in range(4));a=text.index('- ');lead=span(text,0,len('Useful links:'));h={'scope':LEAD_SCOPE,'source_span':lead,'source_resource_lead_original':'Useful links:','attribution_original':None};b={'source_span':span(text,a,len(text)),'kind':RESOURCE_ROLE,'source_lead_original':None,'source_separate_resource_lead_span':lead,'source_item_count':4}
        prose,_,_,lists=structured_spatial_article(text,[h],[b],[]);self.assertEqual(prose,[]);self.assertIsNone(lists[0]['source_lead_original']);self.assertEqual(lists[0]['source_separate_resource_lead_span'],lead)
        with self.assertRaises(ValueError):structured_spatial_article(text,[],[b],[])
        with self.assertRaises(ValueError):spatial_list(text,a,len(text),{**b,'source_separate_resource_lead_span':span(text,0,len('Useful links:')-1)},[h])

    def test_same_block_resource_lead_remains_inside_ten_item_interval_without_separate_ref(self):
        text='Useful links:\n'+'\n'.join('- Original resource '+str(i) for i in range(10));b={'source_span':span(text,0,len(text)),'kind':RESOURCE_ROLE,'source_lead_original':'Useful links:','source_separate_resource_lead_span':None,'source_item_count':10};row=spatial_list(text,0,len(text),b,[])
        self.assertEqual(row['source_lead_span'],span(text,0,len('Useful links:')));self.assertIsNone(row['source_separate_resource_lead_span']);self.assertEqual(len(row['source_items_original_in_order']),10)
        with self.assertRaises(ValueError):spatial_list(text,0,len(text),{**b,'source_item_count':9},[])

    def test_inside_external_thesis_caption_requires_its_complete_provenance_hold_and_figure_context(self):
        text='Original 🧪 paragraph.\n\n<figure>\n\n![Source stimulus](images/stimulus.png)\n<figcaption>Source: Chlumsky, V. Original thesis, 2015</figcaption>\n\n</figure>';f=re.search(r'<figure>[\s\S]*?</figure>',text);image=spatial_figure(text,f);h={'scope':THESIS_SCOPE,'source_span':image['source_caption_span'],'attribution_original':'Chlumsky, V. Original thesis, 2015'};b={'source_figure_span':image['source_figure_span'],'source_caption_span':image['source_caption_span'],'source_caption_text_original':image['source_caption_text_original'],'scope':THESIS_SCOPE,'native_research_stimulus_or_thesis_rights_inferred':False}
        prose,_,figures,_=structured_spatial_article(text,[h],[],[b]);self.assertEqual(len(prose),1);self.assertEqual(figures[0]['source_caption_text_original'],image['source_caption_text_original']);sp=image['source_caption_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']].decode(),image['source_caption_text_original'])
        with self.assertRaises(ValueError):structured_spatial_article(text,[],[],[b])
        with self.assertRaises(ValueError):structured_spatial_article(text,[h],[],[{**b,'native_research_stimulus_or_thesis_rights_inferred':True}])

    def test_guidance_keeps_unrepaired_spacing_source_formats_and_adjoining_prose_cannot_be_lost(self):
        text='- Perspective distortion can corrected.\n- Text  seen from an angle.\n- Third original item.';b={'source_span':span(text,0,len(text)),'kind':'original_three_spatial_variable_axis_examples','source_lead_original':None,'source_separate_resource_lead_span':None,'source_item_count':3};row=spatial_list(text,0,len(text),b,[]);self.assertIn('can corrected',row['source_items_original_in_order'][0]['source_item_text_original']);self.assertIn('Text  seen',row['source_items_original_in_order'][1]['source_item_text_original'])
        for ext in ['svg','jpg','png']:
            figure='<figure>\n\n![Original inert visual](images/source.'+ext+')\n<figcaption>Original caption.</figcaption>\n\n</figure>';_,_,images,_=structured_spatial_article(figure,[],[],[]);self.assertTrue(images[0]['image_path_original'].endswith('.'+ext))
            with self.assertRaises(ValueError):structured_spatial_article(figure+'\nAdjacent author prose without a blank line.',[],[],[])


if __name__=='__main__':unittest.main()
