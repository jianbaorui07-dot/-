import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_web_variable_source import (
    source_axis_table,source_feature_reference,structured_variable_article,
    FENCE_SCOPE,COMMENT_SCOPE,QUOTE_SCOPE,TABLE_ROLE,FEATURE_ROLE,
)


class OriginalWebVariableSourceGuards(unittest.TestCase):
    def test_axis_table_preserves_unicode_padding_and_separator_is_not_a_data_row(self):
        prefix='🧪 Source\n\n';raw='| Axis & Abbreviation: | CSS attribute: |\n| --- | --- |\n| Italic (ital) | font-style |\n| Optical size (opsz) | font-optical-sizing |\n| Slant (slnt) | font-style |\n| Weight (wght) | font-weight |\n| Width (wdth)  | font-stretch |';text=prefix+raw;a=len(prefix)
        boundary={'kind':TABLE_ROLE,'source_span':span(text,a,len(text)),'source_data_row_count':5,'source_column_count':2,'source_header_cell_count':2,'source_separator_cells_are_syntax_only':True}
        result=source_axis_table(text,boundary);rows=result['source_rows_original_in_order']
        self.assertEqual(len(rows),7);self.assertEqual(rows[1]['source_row_role'],'original_separator_syntax_only');self.assertEqual(rows[-1]['source_cells_original_in_order'][0]['source_cell_lexeme_between_pipes_original'],' Width (wdth)  ')
        cell=rows[-1]['source_cells_original_in_order'][0];sp=cell['source_cell_content_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']].decode(),'Width (wdth)');self.assertNotEqual(sp['unicode_start'],sp['utf8_byte_start'])
        truncated=text[:text.rindex('\n')]
        with self.assertRaises(ValueError):source_axis_table(truncated,{**boundary,'source_span':span(truncated,a,len(truncated))})

    def test_feature_range_expression_is_one_literal_line_not_twenty_generated_codes(self):
        names=['Oldstyle Figures (onum)','Lining Figures (lnum)','Tabular Figures (tnum)','Slashed Zero (zero)','Fractions (frac)','Superscript (sups)','Subscript (subs)','Ordinal (ordn)','Small Caps (smcp)','Small Caps from Capitals (c2sc)','Case-Sensitive Forms (case)','Standard Ligatures (liga)','Discretionary Ligatures (dlig)','Historical Ligatures (hlig)','Contextual Alternates (calt)','Swash (swsh)','Historical Forms (hist)','Stylistic Sets (ss01 to ss20)','Kerning (kern)','Localised Forms (locl)']
        raw='```\n'+'\n'.join(names)+'\n```';text='Before🧪.\n\n'+raw;a=text.index('```');boundary={'kind':FEATURE_ROLE,'source_span':span(text,a,len(text)),'source_feature_line_count':20,'source_fence_info_string_original':'','reference_lines_are_not_executable_css':True}
        rows=source_feature_reference(text,boundary);self.assertEqual(len(rows),20);self.assertEqual(rows[12]['source_code_expression_original'],'dlig');self.assertEqual(rows[17]['source_code_expression_original'],'ss01 to ss20');self.assertFalse(rows[17]['source_range_expression_expanded_or_code_corrected'])
        with self.assertRaises(ValueError):source_feature_reference(text.replace('```\n','```css\n',1),boundary)

    def test_whole_code_quote_comment_and_standalone_figure_do_not_become_author_prose(self):
        text='Before🧪.\n\n```css\np { source: inert; }\n\n/* source blank line */\n```\n\n[//]: # (Source TODO only.)\n\n> The issue with using font-feature-settings for everything is source quotation.\n>\n\n![source diagram](images/thumbnail.svg)\n\nAfter.'
        f=re.search(r'```css[\s\S]*?```',text);comment=re.search(r'\[//\]:[^\n]+',text);quote=re.search(r'> The issue[\s\S]*?\n>',text)
        holds=[{'source_span':span(text,f.start(),f.end()),'scope':FENCE_SCOPE,'source_fence_info_string_original':'css'}, {'source_span':span(text,comment.start(),comment.end()),'scope':COMMENT_SCOPE}, {'source_span':span(text,quote.start(),quote.end()),'scope':QUOTE_SCOPE}]
        prose,_,images,_,_=structured_variable_article(text,holds,[],[]);self.assertEqual([r['decoded_source_text_original'] for r in prose],['Before🧪.','After.']);self.assertEqual(images[0]['source_reference_syntax_original'],'standalone_markdown_image')
        with self.assertRaises(ValueError):structured_variable_article(text,holds[1:],[],[])

    def test_two_source_italic_conditions_remain_flat_dash_items_not_unconditional_prose(self):
        text='- If the source file is italic-only.\n- If the source file has a slant axis without an italic one.';boundary={'kind':'original_two_conditional_font_style_scenarios','source_span':span(text,0,len(text)),'source_item_count':2,'source_lead_original':None}
        prose,_,_,lists,_=structured_variable_article(text,[],[boundary],[]);self.assertEqual(prose,[]);self.assertTrue(all(i['source_item_text_original'].startswith('If ') for i in lists[0]['source_items_original_in_order']))
        with self.assertRaises(ValueError):structured_variable_article(text,[],[],[])


if __name__=='__main__':unittest.main()
