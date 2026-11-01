import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_rico_annotation_metadata import digest,sha
from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields
from google_fonts_knowledge_existing_module import exact_existing_module
from google_fonts_knowledge_syllabics_local_source import BASE,NATIVE_IDS,COMPOUND,ENDNOTE_SCOPE,PRIOR_SCOPE,WORKS_KIND,asset_path,select_remaining_module,structured_local_syllabics_article


class OriginalLocalSyllabicsBoundaries(unittest.TestCase):
    def test_exact_existing_module_and_four_remaining_native_ids(self):
        fields=literal_fields('name: "Syllabics"\n'+''.join('lessons: "'+x+'"\n' for x in NATIVE_IDS));selected=NATIVE_IDS[1:];self.assertEqual(select_remaining_module(fields,NATIVE_IDS[:1],selected,set(selected)),set(selected))
        for old,chosen,available in [([],selected,set(selected)),(NATIVE_IDS,selected,set(selected)),(NATIVE_IDS[:1],selected[::-1],set(selected)),(NATIVE_IDS[:1],selected,set(NATIVE_IDS))]:
            with self.assertRaises(ValueError):select_remaining_module(fields,old,chosen,available)
        row={'source_path':BASE+'module.textproto','sample_id':'original-module','fields':fields};ref={'record_id':'original-module','record_sha256':digest(row)};self.assertEqual(exact_existing_module(row,[(row,ref)]),ref)
        for candidates in [[],[(row,ref),(row,ref)],[({**row,'fields':[]},ref)]]:
            with self.assertRaises(ValueError):exact_existing_module(row,candidates)

    def test_unblanked_heading_and_leading_invisible_characters_stay_original(self):
        h='## In summary';body='\u200b\u200bOriginal ᖕ and ᶣ.  ';text=h+'\n'+body;a=len(h)+1;b=len(text);boundary={'source_span':span(text,0,b),'kind':COMPOUND,'source_heading_span':span(text,0,len(h)),'source_heading_markup_original':h,'source_gap_span':span(text,len(h),a),'source_gap_lexeme_original':'\n','source_author_paragraph_span':span(text,a,b)}
        prose,heads,images,lists=structured_local_syllabics_article(text,[],[boundary],[]);self.assertEqual(prose[0]['decoded_source_text_original'],body);self.assertEqual(prose[0]['source_span'],span(text,a,b));self.assertEqual(heads[0]['title_markup_original'],'In summary');self.assertEqual((images,lists),([],[]))
        with self.assertRaises(ValueError):structured_local_syllabics_article(text,[],[],[])
        with self.assertRaises(ValueError):structured_local_syllabics_article(text,[],[{**boundary,'source_gap_lexeme_original':'\n\n'}],[])

    def test_unnumbered_endnote_keeps_separate_exact_previous_paragraph(self):
        first='\\[1\\] Complete original external words.';second='Dennis Cumberland and Francois Prince; original discussion.';text='## Endnotes\n\n'+first+'\n\n'+second;a=text.index(first);b=a+len(first);c=text.index(second);path='fixed-source';filehash='fixed-sha'
        h1={'source_path':path,'source_file_sha256':filehash,'source_span':span(text,a,b),'scope':ENDNOTE_SCOPE,'source_endnote_label_lexeme_original':'\\[1\\]','source_prior_endnote_paragraph_context':None,'external_contact_resource_download_or_actual_preference_vote_inferred':False};prior={'source_path':path,'source_file_sha256':filehash,'source_span':h1['source_span'],'source_gap_span':span(text,b,c),'source_gap_lexeme_original':'\n\n','scope':PRIOR_SCOPE};h2={**h1,'source_span':span(text,c,len(text)),'source_endnote_label_lexeme_original':None,'source_prior_endnote_paragraph_context':prior}
        self.assertEqual(structured_local_syllabics_article(text,[h1,h2],[],[])[0],[]);self.assertIsNone(h2['source_endnote_label_lexeme_original'])
        for holds in [[h1,{**h2,'source_prior_endnote_paragraph_context':None}],[h2],[h1,{**h2,'source_endnote_label_lexeme_original':'\\[2\\]'}],[h1,h1,h2]]:
            with self.assertRaises(ValueError):structured_local_syllabics_article(text,holds,[],[])
        with self.assertRaises(ValueError):structured_local_syllabics_article(text,[h1],[],[])

    def test_whole_unbulleted_citation_uses_exact_text_sha_without_normalization(self):
        one='Louise Perrault, *catéchisme*, 1857.';two='Louise Perrault, *catechisme*, 1857.';text='## Works sourced\n\n'+one+'\n\n'+two;works=[]
        for value in (one,two):
            a=text.index(value);works.append({'source_span':span(text,a,a+len(value)),'kind':WORKS_KIND,'source_entry_exact_text_sha256':sha(value.encode()),'source_entry_is_provenance_only_not_author_prose':True,'reuse_exact_existing_works_sourced_paragraph_ref':{'original':'existing-ref'}})
        self.assertEqual(structured_local_syllabics_article(text,[],[],works)[0],[]);self.assertNotEqual(works[0]['source_entry_exact_text_sha256'],works[1]['source_entry_exact_text_sha256'])
        with self.assertRaises(ValueError):structured_local_syllabics_article(text,[],[],[{**works[0],'source_entry_exact_text_sha256':works[1]['source_entry_exact_text_sha256']},works[1]])
        with self.assertRaises(ValueError):structured_local_syllabics_article(text,[],[],works[:1])

    def test_inert_svg_png_and_unknown_footer_or_adjoining_prose(self):
        text='<figure>\n![ᖕ](images/x.png)\n<figcaption>Original local glyph claim.</figcaption>\n</figure>\n\nOriginal author.';parts=structured_local_syllabics_article(text,[],[],[]);self.assertEqual(parts[2][0]['source_caption_text_original'],'Original local glyph claim.');self.assertEqual(len(parts[0]),1)
        for raw in ['- unknown item','## Endnotes\n\nUnreviewed external discussion.','<figure>![x](images/x.svg)</figure>\nAdjoining prose','```js\nunknown\n```']:
            with self.assertRaises(ValueError):structured_local_syllabics_article(raw,[],[],[])
        path=BASE+'lessons/inuktut_syllabics/content.md'
        for relative in ['../x.png','images/../x.svg','https://host/x.svg','images/x.gif']:
            with self.assertRaises(ValueError):asset_path(path,relative)

    def test_four_summary_occurrences_reuse_one_old_record_without_new_sample(self):
        root=Path(__file__).resolve().parents[1];out=root/'catalog/distilled/google-fonts-knowledge/syllabics-local-traditions-001';m=json.loads((out/'manifest.json').read_bytes());occ=[json.loads(line) for line in (out/'knowledge-occurrences.jsonl').read_text().splitlines()];knowledge=[json.loads(line) for line in (out/'original-knowledge.jsonl').read_text().splitlines()];reused=[r for r in occ if r['original_knowledge_ref']['source_manifest']!='catalog/distilled/google-fonts-knowledge/syllabics-local-traditions-001/manifest.json'];self.assertEqual((len(occ),len(knowledge),len(reused)),(36,32,4));self.assertEqual(len({digest(r['original_knowledge_ref']) for r in reused}),1);self.assertEqual(m['counts']['new_unique_works_sourced_texts'],0);self.assertFalse((out/'source-works-sourced-paragraphs.jsonl').exists())

    def test_all_new_and_old_artifact_reference_paths_and_record_sha_resolve(self):
        root=Path(__file__).resolve().parents[1];mf='catalog/distilled/google-fonts-knowledge/syllabics-local-traditions-001/manifest.json';m=json.loads((root/mf).read_bytes());cache={};seen=[]
        def records(path):
            p=(root/path).resolve();self.assertTrue(p.is_relative_to(root) and path.startswith('catalog/') and path.endswith('.jsonl'),'Unexpected reference path '+path)
            if path not in cache:cache[path]={r['sample_id']:r for line in p.read_text().splitlines() for r in [json.loads(line)]}
            return cache[path]
        def visit(value):
            if isinstance(value,dict):
                if 'source_manifest' in value and 'record_id' in value:
                    rows=records(value['path']);self.assertTrue(value['record_id'] in rows,'Missing record '+value['record_id']);self.assertEqual(digest(rows[value['record_id']]),value['record_sha256']);seen.append(value)
                for child in value.values():visit(child)
            elif isinstance(value,list):
                for child in value:visit(child)
        for entry in m['outputs']:
            for row in records(str(Path(mf).parent/entry['path'])).values():visit(row)
        self.assertGreater(len(seen),200)


if __name__=='__main__':unittest.main()
