"""Exact Bikeshed token and complete Grid fragmentation clause, without general tag exemptions."""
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
import distill_w3c_css_grid_token_paragraph as producer
import validate_w3c_css_grid_token_paragraph as audit
PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class GridTokenParagraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.s,cls.raw,cls.derived=cls.inputs
        cls.verified={};audit.prior.prior.prior.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_fixed_source_grant_all_98_prior_files_and_complete_token_audit(self):
        v=audit.validate(OUTPUT,self.verified)
        self.assertEqual(v['all_prior_original_knowledge_files_verified'],98);self.assertEqual(v['all_prior_original_knowledge_records_verified'],2129)
        self.assertEqual(v['counts_checked']['new_unique_original_Grid_knowledge_samples'],1);self.assertEqual(v['counts_checked']['original_raw_paragraph_bytes'],395)
        self.assertTrue(v['remaining_12_original_held_blocks_verified_without_promotion']);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_literal_quoted_token_is_present_in_raw_plain_and_reference(self):
        k=rows('original-knowledge.jsonl')[0];r=rows('literal-token-relations.jsonl')[0]
        self.assertIn(producer.TOKEN,k['source_raw_block_original']);self.assertIn(producer.TOKEN,k['derived_plain_text']);self.assertNotIn('&lt;content-distribution&gt;',k['derived_plain_text'])
        self.assertEqual(r['source_literal_token_original'],producer.TOKEN);self.assertFalse(r['token_interpreted_as_HTML_or_executed']);self.assertFalse(r['token_reference_target_resolved'])
        self.assertEqual(k['derived_plain_text'][r['derived_literal_token_unicode_start']:r['derived_literal_token_unicode_end']],producer.TOKEN)

    def test_spacing_resizing_values_and_full_fragmentation_suppression_clause(self):
        text=rows('original-knowledge.jsonl')[0]['derived_plain_text']
        for token in ["''justify-content/space-around''","''justify-content/space-between''","''justify-content/space-evenly''",producer.TOKEN]:self.assertIn(token,text)
        self.assertTrue(text.endswith('If the grid is fragmented between tracks, any such additional spacing between those tracks must be suppressed.'))
        self.assertIn('can cause the tracks to be spaced apart',text);self.assertIn('or to be resized',text)

    def test_two_independent_renderers_agree_and_other_tags_do_not_gain_exemption(self):
        self.assertEqual(producer.render_literal_token(self.raw),audit.independent_render(self.raw))
        for raw in [self.raw.replace('<content-distribution>','<other-token>'),self.raw+producer.TOKEN,self.raw.replace(producer.TOKEN,'stretch'),self.raw+'<script>alert(1)</script>']:
            with self.subTest(raw=raw[-50:]),self.assertRaises((ValueError,AssertionError)):producer.render_literal_token(raw)

    def test_global_original_raw_token_utf8_line_and_context_provenance(self):
        raw=(ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha']).read_bytes();text=raw.decode();s=self.s;r=rows('literal-token-relations.jsonl')[0]
        self.assertEqual(raw[s['utf8_byte_start']:s['utf8_byte_end']],self.raw.encode());self.assertEqual(text.count('\n',0,s['unicode_start'])+1,s['source_start_line'])
        self.assertEqual(text[r['source_unicode_start']:r['source_unicode_end']],producer.TOKEN);self.assertEqual(raw[r['source_utf8_byte_start']:r['source_utf8_byte_end']],producer.TOKEN.encode())
        c=rows('document-contexts.jsonl')[0];self.assertEqual(c['section_id_original'],'grid-align');self.assertEqual(c['document_status_original'],'CRD');self.assertIsNone(c['section_informative_marker_original'])

    def test_repeat_preserves_all_current_prior_source_and_accepted_code_bytes_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]
        for i in range(1,7):paths+=list((ROOT/f'catalog/distilled/w3c-css-grid1/original-{i:03}').iterdir())
        paths+=list((ROOT/self.p['execution_anchor_manifest']['path']).parent.iterdir())+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/'scripts/distill_w3c_css_grid_structured.py',ROOT/'scripts/validate_w3c_css_grid_structured.py',ROOT/'tests/test_w3c_css_grid_structured.py']
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_exact_plan_and_latest_next_work_gate(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact qualified'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_payload_cannot_strip_token_caveat_or_invent_target_or_status(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace(producer.TOKEN,'stretch'))),('original-knowledge.jsonl',lambda r:r[0].update(source_raw_block_original=r[0]['source_raw_block_original'].replace('<content-distribution>','&lt;content-distribution&gt;'))),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].split(' If the grid')[0])),('original-knowledge.jsonl',lambda r:r[0].update(human_preference_vote=True)),('literal-token-relations.jsonl',lambda r:r[0].update(token_reference_target_resolved=True)),('literal-token-relations.jsonl',lambda r:r[0].update(token_interpreted_as_HTML_or_executed=True)),('literal-token-relations.jsonl',lambda r:r[0].update(source_utf8_byte_start=0)),('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(source_end_line=3685)),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='ED')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for key,value in [('new_unique_original_Grid_knowledge_samples',3),('remaining_held_source_blocks',0),('exact_prior_raw_or_rendered_text_matches',False)]:
            with self.subTest(key=key),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');m['counts'][key]=value;(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)

    def test_full_notice_explicit_document_grant_and_other_twelve_holds_preserved(self):
        notice=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes();self.assertTrue(notice.endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()));self.assertTrue(all(line==line.rstrip() for line in notice.splitlines()))
        licence=rows('license-context.jsonl')[0];self.assertIn('All documents in this Repository',licence['repository_original_notice_text']);self.assertFalse(licence['source_images_fonts_external_quotes_or_program_permissions_inferred'])
        q=read(ROOT/self.p['source_scope_qualification']['path']);self.assertEqual(len(q['remaining_held_source_blocks_not_materialized']),12);m=read(OUTPUT/'manifest.json');self.assertEqual(m['new_original_images_archived'],0);self.assertEqual(m['new_human_preference_votes'],0);self.assertFalse(m['raw_material_counters_advanced']);self.assertEqual(m['model_training'],'not_performed')


if __name__=='__main__':unittest.main()
