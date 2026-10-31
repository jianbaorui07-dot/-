import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_introducing_source import BASE,COMMENT_SCOPE,select_new_module,structured_introducing_article


class OriginalIntroducingSourceGuards(unittest.TestCase):
    def test_new_module_requires_exact_absent_path_eleven_unique_fields_and_original_selection_order(self):
        names=['lesson_'+str(i) for i in range(11)];fields=literal_fields('name: "原文🧪"\n'+''.join('lessons: "'+n+'"\n' for n in names));selected=[names[0],names[3]]
        self.assertEqual(select_new_module(BASE+'module.textproto',fields,[],[],selected,set(selected)),set(selected))
        with self.assertRaises(ValueError):select_new_module(BASE+'module.textproto',fields,[BASE+'module.textproto'],[],selected,set(selected))
        with self.assertRaises(ValueError):select_new_module(BASE+'module.textproto',fields,[],[],selected[::-1],set(selected))
        duplicate=fields+[fields[-1]]
        with self.assertRaises(ValueError):select_new_module(BASE+'module.textproto',duplicate,[],[],selected,set(selected))

    def test_only_reviewed_literal_h2_is_a_heading_and_unknown_html_never_becomes_prose(self):
        text='Before🧪.\n\n<h2>The importance of a brief</h2>\n\nAfter.';raw='<h2>The importance of a brief</h2>';a=text.index(raw);boundary={'source_span':span(text,a,a+len(raw)),'source_heading_level':2,'source_heading_title_original':'The importance of a brief','source_heading_markup_original':raw,'source_html_or_dom_executed':False}
        prose,heads,_,_=structured_introducing_article(text,[],[],[],[boundary]);self.assertEqual([r['decoded_source_text_original'] for r in prose],['Before🧪.','After.']);self.assertEqual(heads[0]['source_heading_storage_kind_original'],'literal_html_h2');self.assertEqual(heads[0]['source_heading_markup_original'],raw)
        with self.assertRaises(ValueError):structured_introducing_article(text,[],[],[],[])
        with self.assertRaises(ValueError):structured_introducing_article('<script>source only</script>',[],[],[],[])

    def test_inactive_comment_immediately_before_list_keeps_all_items_without_activation(self):
        comment='[//]: # (Didone / modern)';body='- [Humanist/Old Style](/glossary/humanist_old_style)\n- [Slab serif/Egyptian/Clarendon](/glossary/slab_serif_egyptian_clarendon)\n- [Transitional/neoclassical](/glossary/transitional_neo_classical)';text=comment+'\n'+body;a=len(comment)+1
        adjacent={'source_block_span':span(text,0,len(text)),'source_comment_span':span(text,0,len(comment)),'source_following_unblanked_complete_list_span':span(text,a,len(text)),'source_comment_markup_original':comment,'source_separator_original':'\n'}
        hold={'source_span':adjacent['source_comment_span'],'scope':COMMENT_SCOPE,'source_comment_markup_original':comment};boundary={'kind':'original_historical_serif_classification_terms_after_inactive_comment','source_span':adjacent['source_following_unblanked_complete_list_span'],'source_item_count':3,'source_item_marker_original':'-','source_lead_original':None}
        prose,_,_,lists=structured_introducing_article(text,[hold],[boundary],[adjacent],[]);self.assertEqual(prose,[]);self.assertEqual(len(lists[0]['source_items_original_in_order']),3);self.assertNotIn('Didone',lists[0]['source_list_markup_original'])
        with self.assertRaises(ValueError):structured_introducing_article(text,[hold],[],[adjacent],[])
        with self.assertRaises(ValueError):structured_introducing_article(text,[],[boundary],[adjacent],[])

    def test_bibliography_trailing_spaces_and_literal_labels_are_retained_without_following_links(self):
        text='\n'.join('- [Book '+str(i)+'](https://example.invalid/source) by Author'+('  ' if i==1 else '') for i in range(5));boundary={'kind':'original_five_type_design_bibliography_entries_not_book_content_or_fetch_instructions','source_span':span(text,0,len(text)),'source_item_count':5,'source_item_marker_original':'-','source_lead_original':None}
        _,_,_,lists=structured_introducing_article(text,[],[boundary],[],[]);self.assertTrue(lists[0]['source_items_original_in_order'][1]['source_item_text_original'].endswith('  '));self.assertEqual(lists[0]['source_list_markup_original'],text)
        with self.assertRaises(ValueError):structured_introducing_article(text,[],[{**boundary,'source_item_marker_original':'*'}],[],[])


if __name__=='__main__':unittest.main()
