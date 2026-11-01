import json
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_variable_web_source import BASE,NATIVE_IDS,original_benchmark_table,original_loose_list,original_palette_context,select_new_module,structured_variable_web_article


class OriginalVariableWebSourceGuards(unittest.TestCase):
    def plan(self):return json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-variable-web-foundations-001-plan.json').read_bytes())

    def table_fixture(self):
        b=dict(self.plan()['source_table_boundaries'][0]);text='Original 🧪 context.\n\n'+b['source_table_markup_original'];a=text.index('|');b['source_span']=span(text,a,len(text));return text,b

    def test_absent_five_field_module_selects_only_first_two_and_preserves_three_pending_targets(self):
        fields=literal_fields('name: "Original variable web"\n'+''.join('lessons: "'+sid+'"\n' for sid in NATIVE_IDS));ids=NATIVE_IDS[:2]
        self.assertEqual(select_new_module(BASE+'module.textproto',fields,[],[],ids,set(ids)),set(ids))
        for paths,old,selected in [([BASE+'module.textproto'],[],ids),([],[ids[0]],ids),([],[],ids[::-1]),([],[],NATIVE_IDS)]:
            with self.assertRaises(ValueError):select_new_module(BASE+'module.textproto',fields,paths,old,selected,set(selected))

    def test_loose_item_paragraphs_keep_double_newline_gaps_and_cannot_be_flattened(self):
        text='## Finesse\n\n- First 🧪 original item.\n\n- Second original item.\n\n- Third original item.';blocks=original_blocks(text);items=blocks[1:];gaps=[{'source_span':span(text,left[1],right[0]),'source_lexeme_original':text[left[1]:right[0]]} for left,right in zip(items,items[1:])]
        b={'source_span':span(text,items[0][0],items[-1][1]),'source_item_block_spans_in_original_order':[span(text,a,z) for a,z in items],'source_blank_line_gaps_in_original_order':gaps,'kind':'original_variable_web_loose_finesse_guidance_list','source_item_count':3,'source_list_markup_original':text[items[0][0]:items[-1][1]],'source_section_heading_span':span(text,*blocks[0]),'source_section_heading_title_original':'Finesse'}
        r=original_loose_list(text,b,set(blocks));self.assertEqual(len(r['source_items_original_in_order']),3);self.assertEqual([i['source_following_blank_line_gap_original'] for i in r['source_items_original_in_order']],['\n\n','\n\n','']);self.assertIsNone(r['source_items_original_in_order'][2]['source_following_blank_line_gap_span'])
        with self.assertRaises(ValueError):original_loose_list(text,{**b,'source_blank_line_gaps_in_original_order':[dict(gaps[0],source_lexeme_original='\n'),gaps[1]]},set(blocks))

    def test_benchmark_keeps_literal_empty_header_alignment_units_percentages_and_zero_length_utf8_content_span(self):
        text,b=self.table_fixture();r=original_benchmark_table(text,b);rows=r['source_rows_original_in_order'];cell=rows[0]['source_cells_original_in_order'][0];self.assertTrue(cell['source_cell_is_literal_empty_header']);self.assertEqual(cell['source_cell_content_without_ascii_delimiter_padding'],'');self.assertEqual(cell['source_cell_lexeme_between_pipes_original'],'  ');sp=cell['source_cell_content_span'];self.assertEqual(sp['unicode_start'],sp['unicode_end']);self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']],b'');self.assertEqual([c['source_cell_content_without_ascii_delimiter_padding'] for c in rows[1]['source_cells_original_in_order']],[':--']*5);self.assertIn('47%',rows[-1]['source_row_markup_original'])

    def test_empty_header_imputation_or_alignment_normalization_cannot_pass_same_reviewed_scope(self):
        text,b=self.table_fixture();a=b['source_span']['unicode_start']
        for changed in [text.replace('|  |','| Metric |',1),text.replace(':--','---')]:
            bad={**b,'source_span':span(changed,a,len(changed)),'source_table_markup_original':changed[a:]}
            with self.assertRaises(ValueError):original_benchmark_table(changed,bad)

    def test_three_line_palette_keeps_variant_and_config_lines_as_metadata_after_single_heading(self):
        p=self.plan();pb=dict(p['source_palette_context_boundaries'][0]);tb=dict(p['source_table_boundaries'][0]);heading='## '+pb['source_heading_title_markup_original'];variant=pb['source_variant_labels_line_original'];descriptor=pb['source_declared_variants_axes_sources_line_original'];block=heading+'\n'+variant+'\n'+descriptor;text=block+'\n\n'+tb['source_table_markup_original'];ta=len(block)+2;hs=span(text,0,len(heading));va=len(heading)+1;da=va+len(variant)+1;tb['source_span']=span(text,ta,len(text));pb.update(source_block_span=span(text,0,len(block)),source_heading_span=hs,source_variant_labels_line_span=span(text,va,va+len(variant)),source_declared_variants_axes_sources_line_span=span(text,da,da+len(descriptor)),source_following_table_span=tb['source_span'],source_palette_to_table_gap_span=span(text,len(block),ta))
        prose,heads,lists,palettes,tables=structured_variable_web_article(text,[],[pb],[tb]);self.assertEqual(prose,[]);self.assertEqual(len(heads),1);self.assertEqual(heads[0]['source_span'],hs);self.assertEqual(palettes[0]['source_variant_labels_line_original'],'Regular, Bold');self.assertEqual((len(lists),len(tables)),(0,1))
        with self.assertRaises(ValueError):original_palette_context(text,{**pb,'source_variant_labels_line_original':'Regular'},set(original_blocks(text)),[tb['source_span']])


if __name__=='__main__':unittest.main()
