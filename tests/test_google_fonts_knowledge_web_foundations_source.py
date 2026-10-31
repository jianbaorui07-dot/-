import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_metadata_comments import article_literal_fields
from google_fonts_knowledge_web_foundations_source import structured_web_article,FENCE_SCOPE


class OriginalWebFoundationsSourceGuards(unittest.TestCase):
    def test_comment_stays_inactive_and_active_repeated_field_ordinals_do_not_skip(self):
        text='name: "原文🧪"\nnext_lessons: "first"\n# next_lessons: "to_do_styling_type_on_the_web"\nnext_lessons: "second"\n';raw='# next_lessons: "to_do_styling_type_on_the_web"';a=text.index('#')
        boundary={'source_span':span(text,a,a+len(raw)),'scope':'original_commented_textproto_next_lesson_not_an_active_field_or_edge','source_comment_markup_original':raw,'commented_source_field_activated':False}
        fields,comments=article_literal_fields(text,[boundary]);nexts=[f for f in fields if f['source_field_original']=='next_lessons']
        self.assertEqual([f['decoded_value_original'] for f in nexts],['first','second']);self.assertEqual([f['source_field_occurrence_ordinal'] for f in nexts],[0,1]);self.assertEqual(comments,[boundary])
        with self.assertRaises(ValueError):article_literal_fields(text,[])
        with self.assertRaises(ValueError):article_literal_fields(text,[{**boundary,'commented_source_field_activated':True}])

    def test_separate_numbered_scenarios_keep_both_interleaved_standalone_images(self):
        text='Original lead.\n\n1. First scenario.\n\n![first gap](images/one.svg)\n\n2. Second scenario.\n\n![second gap](images/two.svg)\n\n3. Third scenario.\n\n4. Fourth scenario.';boundaries=[]
        for number,name in [('1','First'),('2','Second'),('3','Third'),('4','Fourth')]:
            raw=number+'. '+name+' scenario.';a=text.index(raw);boundaries.append({'kind':'original_variable_font_app_support_scenario_item','source_explicit_number_original':number,'source_span':span(text,a,a+len(raw))})
        prose,_,images,_,items=structured_web_article(text,[],[],boundaries);self.assertEqual([r['decoded_source_text_original'] for r in prose],['Original lead.']);self.assertEqual(len(images),2);self.assertEqual([r['source_explicit_number_original'] for r in items],['1','2','3','4']);self.assertTrue(all(r['source_reference_syntax_original']=='standalone_markdown_image' for r in images))
        with self.assertRaises(ValueError):structured_web_article(text,[],[],boundaries[:3])

    def test_nested_loading_branches_preserve_original_indent_and_parent_step(self):
        text='\n'.join([str(i)+'. Source step '+str(i) for i in range(1,6)]+['    - If fonts arrive','    - If fonts do not arrive'])
        boundary={'kind':'original_five_browser_loading_steps_and_two_source_indented_font_arrival_branches','source_span':span(text,0,len(text)),'source_lead_original':None,'source_item_count':7}
        row=structured_web_article(text,[],[boundary],[])[3][0];self.assertEqual([r['source_parent_item_ordinal_from_indentation'] for r in row['source_items_original_in_order']],[None]*5+[4,4]);self.assertEqual(row['source_items_original_in_order'][5]['source_indentation_spaces_original'],4)
        bad=text.replace('    - If fonts arrive','  - If fonts arrive')
        with self.assertRaises(ValueError):structured_web_article(bad,[],[{**boundary,'source_span':span(bad,0,len(bad))}],[])

    def test_complete_unlabelled_and_html_fences_are_inert_and_not_author_prose(self):
        text='Before🧪.\n\n```\nhttps://fonts.googleapis.com/source\n\nsource data\n```\n\n```html\n<link href="source">\n```\n\nAfter.';holds=[];cursor=0
        for info in ['', 'html']:
            a=text.index('```'+info,cursor);b=text.index('```',a+3)+3;cursor=b;holds.append({'source_span':span(text,a,b),'scope':FENCE_SCOPE,'source_fence_info_string_original':info})
        self.assertEqual([r['decoded_source_text_original'] for r in structured_web_article(text,holds,[],[])[0]],['Before🧪.','After.'])
        with self.assertRaises(ValueError):structured_web_article(text,holds[:1],[],[])
