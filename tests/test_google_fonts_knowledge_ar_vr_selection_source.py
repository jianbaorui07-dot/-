import json
import re
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_ar_vr_selection_source import NATIVE_IDS,original_spatial_classification_table,original_spatial_figure,original_remaining_list,select_remaining_module,structured_remaining_spatial_article


class RemainingOriginalSpatialSourceGuards(unittest.TestCase):
    def table_fixture(self):
        p=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-ar-vr-selection-classification-001-plan.json').read_bytes());b=dict(p['source_table_boundaries'][0]);raw=b['source_table_markup_original'];text='Original 🧪 prefix.\n\n'+raw;a=text.index('|');b['source_span']=span(text,a,len(text));return text,b

    def test_existing_native_module_requires_first_two_old_ids_and_only_three_new_remaining_targets(self):
        fields=literal_fields('name: "Original AR/VR"\n'+''.join('lessons: "'+sid+'"\n' for sid in NATIVE_IDS));selected=NATIVE_IDS[2:]
        self.assertEqual(select_remaining_module(fields,NATIVE_IDS[:2],selected,set(selected)),set(selected))
        for old,ids in [([],selected),(NATIVE_IDS[:3],selected),(NATIVE_IDS[:2],selected[::-1]),(NATIVE_IDS[:2],NATIVE_IDS)]:
            with self.assertRaises(ValueError):select_remaining_module(fields,old,ids,set(ids))

    def test_original_table_preserves_42_data_header_cells_separator_syntax_spaces_quotes_and_utf8_positions(self):
        text,b=self.table_fixture();row=original_spatial_classification_table(text,b);rows=row['source_rows_original_in_order'];self.assertEqual(len(rows),8);self.assertEqual(rows[1]['source_row_role'],'original_separator_syntax_only');self.assertEqual(sum(len(r['source_cells_original_in_order']) for r in [rows[0]]+rows[2:]),42)
        c=rows[2]['source_cells_original_in_order'][0];self.assertEqual(c['source_cell_content_without_ascii_delimiter_padding'],'“Text in HUD”');self.assertTrue(c['source_cell_lexeme_between_pipes_original'].startswith(' '));sp=c['source_cell_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']].decode(),c['source_cell_lexeme_between_pipes_original']);self.assertIn('Stationary, moving',rows[2]['source_row_markup_original'])

    def test_extra_table_column_or_collapsed_duplicate_category_cannot_be_accepted_as_same_source_shape(self):
        text,b=self.table_fixture();a=b['source_span']['unicode_start'];changed=text[:a]+text[a:].replace('| HUD region |','| HUD region | extra |',1);bad={**b,'source_span':span(changed,a,len(changed)),'source_table_markup_original':changed[a:]}
        with self.assertRaises(ValueError):original_spatial_classification_table(changed,bad)
        changed=text.replace('“Text for long reading”','“Text in HUD”');bad={**b,'source_span':span(changed,a,len(changed)),'source_table_markup_original':changed[a:]}
        with self.assertRaises(ValueError):original_spatial_classification_table(changed,bad)

    def test_caption_absence_is_literal_and_source_ticket_alt_is_not_repaired_or_promoted_to_caption(self):
        figure='<figure>\n\n![Original ticket text highlighted.](images/source.png)\n\n</figure>';m=re.search(r'<figure>[\s\S]*?</figure>',figure);row=original_spatial_figure(figure,m);self.assertIsNone(row['source_caption_text_original']);self.assertIsNone(row['source_caption_span']);self.assertIn('ticket',row['source_alt_text_original']);self.assertNotIn('Ticker',row['source_alt_text_original'])
        prose,_,images,_,_=structured_remaining_spatial_article('Original eye rotation paragraph.\n\n'+figure,[],[],[]);self.assertEqual(len(prose),1);self.assertIsNone(images[0]['source_caption_span'])
        with self.assertRaises(ValueError):structured_remaining_spatial_article(figure+'\nAdjoining original prose without a blank separator.',[],[],[])

    def test_complete_guidance_and_in_block_resources_keep_source_markers_scopes_and_line_endings(self):
        text='- Original observation with  double space.\r\n- Headset instruction is inert.\r\n- Original third condition.';b={'source_span':span(text,0,len(text)),'kind':'original_counter_aperture_guidance','source_item_count':3,'source_lead_original':None};row=original_remaining_list(text,0,len(text),b);self.assertIn('  double',row['source_items_original_in_order'][0]['source_item_text_original']);self.assertEqual(row['source_items_original_in_order'][0]['source_following_line_ending_original'],'\r\n');self.assertIsNone(row['source_items_original_in_order'][0]['source_explicit_number_original'])
        with self.assertRaises(ValueError):original_remaining_list(text,0,len(text),{**b,'source_item_count':4})
        resource='Useful links:\n- Original source URL one.\n- Original source URL two.';rb={'source_span':span(resource,0,len(resource)),'kind':'original_remaining_ar_vr_useful_links_provenance_only','source_item_count':2,'source_lead_original':'Useful links:'};rr=original_remaining_list(resource,0,len(resource),rb);self.assertEqual(rr['source_lead_span'],span(resource,0,len('Useful links:')))


if __name__=='__main__':unittest.main()
