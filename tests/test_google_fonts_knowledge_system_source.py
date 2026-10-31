import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_system_source import asset_path, original_language_table, structured_system_article


class OriginalSystemSourceGuards(unittest.TestCase):
    def test_adjacent_heading_and_prose_remain_separate_exact_original_source_spans(self):
        text='前缀🧪\n\n## Alignment\nA complete original paragraph.';a=text.index('##');h=text.index('\n',a);b=len(text)
        boundary={'source_block_span':span(text,a,b),'source_heading_level':2,'source_heading_title_markup_original':'Alignment','source_heading_span':span(text,a,h),'source_following_unblanked_complete_prose_span':span(text,h+1,b)}
        prose,headings,_,_,_=structured_system_article(text,[],[],[],[boundary]);self.assertEqual(headings[0]['title_markup_original'],'Alignment');self.assertEqual(prose[-1]['decoded_source_text_original'],'A complete original paragraph.')
        with self.assertRaises(ValueError): structured_system_article(text,[],[],[])
        with self.assertRaises(ValueError): structured_system_article(text,[],[],[],[{**boundary,'source_heading_level':3}])

    def test_original_language_cells_unicode_padding_iw_and_optional_pipe_are_preserved(self):
        prefix = '前缀🧪\n\n'; raw = '|Code | Description | Category |\n| --- | --- | --- |\n| iw | Hebrew | Tall |\n| vi | Tiếng Việt Ớ | Tall'
        text = prefix + raw; b = {'kind': 'original_language_code_description_category_reference_table', 'source_span': span(text,len(prefix),len(text)), 'original_columns':3,'original_data_rows':2}
        rows = original_language_table(text,b)['source_rows_original_in_order']
        self.assertEqual(rows[2]['source_cells_original_in_order'][0]['source_cell_content_without_ascii_delimiter_padding'],'iw')
        self.assertFalse(rows[3]['source_row_has_trailing_pipe_original']); cell=rows[3]['source_cells_original_in_order'][1];sp=cell['source_cell_span']
        self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']].decode(),' Tiếng Việt Ớ ')
        self.assertEqual(rows[1]['source_row_role'],'original_separator_syntax_only')
        self.assertEqual(rows[0]['source_cells_original_in_order'][0]['source_cell_lexeme_between_pipes_original'],'Code ')

    def test_duplicate_codes_or_broken_columns_cannot_be_normalized_away(self):
        for raw in ['|Code | Description | Category |\n| --- | --- | --- |\n| iw | Hebrew | Tall |\n| iw | Other | Dense |',
                    '|Code | Description | Category |\n| --- | --- | --- |\n| iw | Hebrew | Tall |\n| vi | Vietnamese |']:
            b={'kind':'original_language_code_description_category_reference_table','source_span':span(raw,0,len(raw)),'original_columns':3,'original_data_rows':2}
            with self.assertRaises(ValueError): original_language_table(raw,b)

    def test_unblanked_designer_lead_and_numbered_clash_list_keep_all_items(self):
        text='When I’m sketching, I’m aiming for a few things:\n- first\n- second\n- third\n\n1. one\n2. two\n3. three\n4. four';split=text.index('\n\n')
        boundaries=[{'kind':'original_designer_sketch_goals_with_source_lead','source_span':span(text,0,split),'source_lead_original':'When I’m sketching, I’m aiming for a few things:','source_item_count':3},
            {'kind':'original_four_stylistic_set_clash_observations','source_span':span(text,split+2,len(text)),'source_lead_original':None,'source_item_count':4}]
        lists=structured_system_article(text,[],boundaries,[])[3];self.assertEqual([len(r['source_items_original_in_order']) for r in lists],[3,4]);self.assertEqual(lists[0]['source_lead_original'],text[:text.index('\n')])
        with self.assertRaises(ValueError): structured_system_article(text,[],boundaries[:1],[])

    def test_inert_jpg_path_stays_article_qualified_and_unknown_tables_do_not_become_prose(self):
        path='cc-by-sa/knowledge/modules/using_type/lessons/fictional/content.md'
        self.assertEqual(asset_path(path,'images/mock.jpg'),path[:-len('content.md')]+'images/mock.jpg')
        for target in ['../mock.jpg','images/sub/mock.jpg','images/mock.mp4','https://example.com/a.jpg']:
            with self.assertRaises(ValueError): asset_path(path,target)
        with self.assertRaises(ValueError): structured_system_article('|Code|Description|Category|',[],[],[])
