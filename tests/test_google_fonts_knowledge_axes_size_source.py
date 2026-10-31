import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_axes_size_source import structured_axes_size_article
from google_fonts_knowledge_source import literal_fields


class OriginalAxesSizeSourceGuards(unittest.TestCase):
    def test_whole_indented_comment_and_attributed_quotes_are_exact_inert_gaps(self):
        blocks=['前缀🧪',' [//]: # (TO-DO: source only)','Source defines a reference pixel as “a quoted definition”.','W3C’s own explanation says “quoted explanation”.','After.'];text='\n\n'.join(blocks);holds=[]
        for raw,scope,name in [(blocks[1],'complete_original_indented_editorial_todo_comment_held_not_executed',None),
            (blocks[2],'complete_paragraph_with_external_w3c_reference_pixel_definition_quotation_held','W3C specification'),
            (blocks[3],'complete_paragraph_with_external_w3c_backwards_compatibility_quotation_held','W3C explanation')]:
            a=text.index(raw);holds.append({'scope':scope,'source_span':span(text,a,a+len(raw)),'attribution_original':name})
        self.assertEqual([r['decoded_source_text_original'] for r in structured_axes_size_article(text,holds,[])[0]],['前缀🧪','After.'])
        with self.assertRaises(ValueError):structured_axes_size_article(text,holds[1:],[])
        with self.assertRaises(ValueError):structured_axes_size_article(text,[{**holds[0],'source_span':span(text,holds[0]['source_span']['unicode_start']+1,holds[0]['source_span']['unicode_end'])}]+holds[1:],[])

    def test_original_sizing_lead_and_external_action_words_remain_literal_list_data(self):
        lead='Source considerations:';items=['- Experiment with APIs.','- Try source font sizes.','- Submit feature requests.','- Consider viewing distance.','- Observe fonts.','- Test screens.'];text='前言\r\n\r\n'+lead+'\r\n'+'\r\n'.join(items);a=text.index(lead)
        boundary={'kind':'original_six_sizing_considerations_with_source_lead_and_inert_external_action_words','source_span':span(text,a,len(text)),'source_lead_original':lead,'source_item_count':6}
        row=structured_axes_size_article(text,[],[boundary])[3][0];self.assertEqual([r['source_item_markup_original'] for r in row['source_items_original_in_order']],items);self.assertEqual(row['source_lead_original'],lead)
        with self.assertRaises(ValueError):structured_axes_size_article(text,[],[])

    def test_absent_reviewer_fields_and_two_original_author_occurrences_stay_distinct(self):
        fields=literal_fields('name: "Original"\nauthors: "First author"\nauthors: "Second author"\ntopics: "readability"\n')
        self.assertEqual([f['decoded_value_original'] for f in fields if f['source_field_original']=='authors'],['First author','Second author'])
        self.assertEqual([f for f in fields if f['source_field_original']=='reviewers'],[])
