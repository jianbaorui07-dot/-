import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_punctuation_colour_source import structured_punctuation_colour_article,FENCE_SCOPE,LIST_ROLE


class OriginalPunctuationColourSourceGuards(unittest.TestCase):
    def test_complete_html_fence_keeps_literal_entity_spellings_and_actual_thin_space_bytes_inert(self):
        text='Before🧪.\n\n```html\n&thinsp; or &#8201; or &x2009;\n\n&hairsp; or &#8202; or &x200A;\n```\n\nAfter.';m=re.search(r'```html[\s\S]*?```',text);hold={'source_span':span(text,m.start(),m.end()),'scope':FENCE_SCOPE,'source_fence_info_string_original':'html'}
        prose,_,_,_=structured_punctuation_colour_article(text,[hold],[]);self.assertEqual([r['decoded_source_text_original'] for r in prose],['Before🧪.','After.']);sp=hold['source_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']].decode(),m.group());self.assertIn('&x2009;',m.group());self.assertIn('\u2009',m.group())
        with self.assertRaises(ValueError):structured_punctuation_colour_article(text,[],[])

    def test_png_and_absent_caption_remain_metadata_without_rendering_or_inventing_caption(self):
        text='<figure>\n\n![Original gradient sample](images/color_fonts_1.png)\n\n</figure>';_,_,images,_=structured_punctuation_colour_article(text,[],[]);self.assertEqual(images[0]['image_path_original'],'images/color_fonts_1.png');self.assertIsNone(images[0]['source_caption_text_original']);self.assertIsNone(images[0]['source_caption_span'])

    def test_source_prime_body_seconds_and_caption_minutes_are_preserved_as_distinct_original_fields(self):
        body='Double primes represent inches and seconds.';caption='Double primes can represent inches and minutes.';text=body+'\n\n<figure>\n\n![Original source primes](images/primes.svg)\n<figcaption>'+caption+'</figcaption>\n\n</figure>';prose,_,images,_=structured_punctuation_colour_article(text,[],[]);self.assertEqual(prose[0]['decoded_source_text_original'],body);self.assertEqual(images[0]['source_caption_text_original'],caption);sp=images[0]['source_caption_span'];self.assertEqual(text[sp['unicode_start']:sp['unicode_end']],caption)

    def test_six_playground_links_keep_original_flat_order_and_code_info_strings_are_not_guessed(self):
        text='\n'.join('- [Original '+str(i)+'](https://example.invalid/'+str(i)+')' for i in range(6));boundary={'kind':LIST_ROLE,'source_span':span(text,0,len(text)),'source_item_count':6,'source_lead_original':None};prose,_,_,lists=structured_punctuation_colour_article(text,[],[boundary]);self.assertEqual(prose,[]);self.assertEqual(len(lists[0]['source_items_original_in_order']),6)
        with self.assertRaises(ValueError):structured_punctuation_colour_article(text,[],[])
        code='```css\nbase-palette: 3;\noverride-colors: 6 #FFB978;\n```';hold={'source_span':span(code,0,len(code)),'scope':FENCE_SCOPE,'source_fence_info_string_original':'css'};self.assertEqual(structured_punctuation_colour_article(code,[hold],[])[0],[])
        with self.assertRaises(ValueError):structured_punctuation_colour_article(code,[{**hold,'source_fence_info_string_original':'html'}],[])


if __name__=='__main__':unittest.main()
