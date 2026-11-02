"""Whole painting-order paragraph and actual note, without invented source markup or samples."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import distill_w3c_css_grid_painting_note as producer
import validate_w3c_css_grid_painting_note as audit
PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class GridPaintingNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.s,cls.raw,cls.main,cls.note=cls.inputs
        cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_fixed_source_grant_all_99_prior_files_and_complete_passage_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual(v['all_prior_original_knowledge_files_verified'],99);self.assertEqual(v['all_prior_original_knowledge_records_verified'],2130);self.assertEqual(v['counts_checked']['new_unique_complete_original_Grid_source_passages'],1);self.assertEqual(v['counts_checked']['source_raw_passage_bytes'],785);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_complete_overlap_order_modified_document_order_and_static_position_exception(self):
        k=rows('original-knowledge.jsonl')[0];main=k['derived_original_main_paragraph_plain_text']
        self.assertIn('non-intersecting areas because of negative margins or positioning',main);self.assertIn('order-modified document order',main);self.assertIn("'z-index' values other than auto create a stacking context even if 'position' is ''static''",main);self.assertIn("as if 'position' were ''relative''",main);self.assertTrue(main.endswith('control the z-axis order of grid items.'))

    def test_actual_outside_descendant_note_is_retained_with_main_not_a_second_sample(self):
        k=rows('original-knowledge.jsonl');r=rows('note-member-relations.jsonl');self.assertEqual(len(k),1);self.assertEqual(len(r),1);self.assertFalse(k[0]['note_is_independent_training_sample']);self.assertFalse(r[0]['note_is_independent_training_sample']);self.assertEqual(r[0]['knowledge_sample_id'],k[0]['sample_id'])
        self.assertEqual(k[0]['derived_actual_note_plain_text'],'Note: Descendants that are positioned outside a grid item still participate in any stacking context established by the grid item.')
        self.assertTrue(k[0]['derived_plain_text'].endswith(k[0]['derived_actual_note_plain_text']))

    def test_original_omitted_p_end_tag_preserved_and_following_example_excluded(self):
        k=rows('original-knowledge.jsonl')[0];r=rows('note-member-relations.jsonl')[0];self.assertIn("<p class='note'>",k['source_raw_passage_original']);self.assertNotIn('</p>',k['source_raw_passage_original']);self.assertTrue(k['original_note_explicit_closing_tag_omitted']);self.assertFalse(r['original_source_closing_tag_inserted'])
        for token in ('<div','<figure','<img','<pre','drawing-order.png'):self.assertNotIn(token,k['source_raw_passage_original'])
        parser=audit.ActualNote();parser.feed(r['source_note_block_original']);parser.close();self.assertEqual(parser.starts,[('p',[('class','note')])]);self.assertEqual(parser.ends,[])

    def test_global_raw_passage_note_UTF8_line_and_z_order_context_provenance(self):
        raw=(ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha']).read_bytes();text=raw.decode();s=self.s;r=rows('note-member-relations.jsonl')[0]
        self.assertEqual(raw[s['utf8_byte_start']:s['utf8_byte_end']],self.raw.encode());self.assertEqual(text.count('\n',0,s['unicode_start'])+1,s['source_start_line']);self.assertEqual(text[r['source_unicode_start']:r['source_unicode_end']],r['source_note_block_original']);self.assertEqual(raw[r['source_utf8_byte_start']:r['source_utf8_byte_end']],r['source_note_block_original'].encode())
        c=rows('document-contexts.jsonl')[0];self.assertEqual(c['section_id_original'],'z-order');self.assertEqual(c['document_status_original'],'CRD');self.assertIsNone(c['section_informative_marker_original'])

    def test_parser_rejects_missing_note_fabricated_end_tag_extra_example_or_script(self):
        self.assertEqual(producer.parse_passage(self.raw),(self.main,self.note))
        cases=[self.raw.split('\n\n')[0],self.raw+'</p>',self.raw+'\n\n<div class="example">',self.raw.replace("<p class='note'>",'<p>'),self.raw.replace('any stacking context established by the grid item.','any stacking context.'),self.raw.replace('Note: Descendants','<script>alert(1)</script>Note: Descendants')]
        for raw in cases:
            with self.subTest(raw=raw[-50:]),self.assertRaises(ValueError):producer.parse_passage(raw)

    def test_repeat_preserves_current_prior_sources_and_accepted_code_bytes_and_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]
        for i in range(1,7):paths+=list((ROOT/f'catalog/distilled/w3c-css-grid1/original-{i:03}').iterdir())
        paths+=list((ROOT/self.p['execution_anchor_manifest']['path']).parent.iterdir())+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/'scripts/distill_w3c_css_grid_token_paragraph.py',ROOT/'scripts/validate_w3c_css_grid_token_paragraph.py',ROOT/'tests/test_w3c_css_grid_token_paragraph.py']
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_exact_plan_latest_next_work_full_notice_and_ten_other_holds(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact qualified'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.OUTPUT)
        notice=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes();self.assertTrue(notice.endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()));self.assertTrue(all(line==line.rstrip() for line in notice.splitlines()));self.assertEqual(len(read(ROOT/self.p['source_scope_qualification']['path'])['remaining_held_source_blocks_not_materialized']),10)

    def test_rehashed_payload_cannot_drop_caveat_insert_markup_inflate_samples_or_claim_approval(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0].update(derived_actual_note_plain_text='')),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_original_main_paragraph_plain_text'])),('original-knowledge.jsonl',lambda r:r[0].update(source_raw_passage_original=r[0]['source_raw_passage_original']+'</p>')),('original-knowledge.jsonl',lambda r:r[0].update(note_is_independent_training_sample=True)),('note-member-relations.jsonl',lambda r:r[0].update(original_source_closing_tag_inserted=True)),('note-member-relations.jsonl',lambda r:r[0].update(source_utf8_byte_start=0)),('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(source_end_line=1233)),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='ED')),('document-contexts.jsonl',lambda r:r[0].update(per_passage_human_authorship_or_formal_approval_verified=True)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for key,value in [('new_unique_complete_original_Grid_source_passages',2),('new_independent_note_training_samples',1),('remaining_held_source_blocks',0),('exact_prior_raw_or_rendered_passage_matches',False)]:
            with self.subTest(key=key),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');m['counts'][key]=value;(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
