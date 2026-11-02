"""Actual baseline fallback order, all context blocks and versioned no-regeneration boundaries."""
import contextlib
import copy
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
import distill_w3c_css_grid_ordered as producer
import validate_w3c_css_grid_ordered as audit
PLAN=ROOT/producer.FIRST_PLAN
OUTPUT=ROOT/producer.output_name(1)
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class GridOrderedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,_,cls.material=cls.inputs;cls.s,cls.raw,cls.lead,cls.members,cls.following,cls.derived=cls.material;cls.text=(ROOT/cls.bp['cache']/cls.bp['source_document']['git_blob_sha']).read_text();cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_source_grant_101_prior_files_and_complete_twelve_block_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual(v['all_prior_original_knowledge_files_verified'],101);self.assertEqual(v['all_prior_original_knowledge_records_verified'],2132);self.assertEqual(v['counts_checked']['source_blank_line_blocks'],12);self.assertEqual(v['counts_checked']['source_raw_passage_bytes'],2515);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_five_original_fallback_members_keep_order_and_no_item_synthesis(self):
        k=rows('original-knowledge.jsonl');r=rows('ordered-member-relations.jsonl');self.assertEqual(len(k),1);self.assertEqual([m['ordinal_original'] for m in r],[1,2,3,4,5]);self.assertEqual(len(k[0]['literal_ordered_member_texts_in_source_order']),5)
        self.assertIn('first [=baseline alignment=]',r[0]['derived_original_member_plain_text']);self.assertIn('last [=baseline alignment=]',r[1]['derived_original_member_plain_text']);self.assertIn('first such [=grid item=]',r[2]['derived_original_member_plain_text']);self.assertIn('synthesize',r[3]['derived_original_member_plain_text']);self.assertIn('no first baseline set',r[4]['derived_original_member_plain_text']);self.assertIn('according to the rules of its alignment context',r[4]['derived_original_member_plain_text'])
        self.assertTrue(all(not m['source_member_is_independent_training_sample'] and not m['source_ordering_or_instructions_executed'] for m in r))

    def test_all_six_following_blocks_preserve_spanning_step2_last_order_and_scroll_exceptions(self):
        r=rows('following-context-relations.jsonl');self.assertEqual(len(r),6);self.assertEqual([m['ordinal_after_ordered_list'] for m in r],[1,2,3,4,5,6]);texts=[x['derived_original_context_plain_text'] for x in r]
        self.assertIn('except that for step 2',texts[0]);self.assertIn('does not end in the track.',texts[0]);self.assertIn('it’s span',texts[0]);self.assertIn('“first”/“last” and “start”/“end” inverted',texts[1]);self.assertIn('order-modified document order',texts[2]);self.assertIn('initial scroll position',texts[3]);self.assertIn('baseline just as a line box or table-row does',texts[4]);self.assertTrue(texts[5].endswith('for more information on baselines.'))
        self.assertTrue(all(not x['source_context_block_is_independent_training_sample'] for x in r))

    def test_original_entity_typo_and_all_global_member_context_UTF8_spans(self):
        k=rows('original-knowledge.jsonl')[0];self.assertIn('&ndash;',k['source_raw_passage_original']);self.assertIn('–',k['derived_plain_text']);self.assertIn('it’s span',k['source_raw_passage_original'])
        raw=self.text.encode()
        for name,fragment in [('ordered-member-relations.jsonl','source_raw_member_original'),('following-context-relations.jsonl','source_raw_context_block_original')]:
            for r in rows(name):self.assertEqual(self.text[r['source_unicode_start']:r['source_unicode_end']],r[fragment]);self.assertEqual(raw[r['source_utf8_byte_start']:r['source_utf8_byte_end']],r[fragment].encode())
        c=rows('document-contexts.jsonl')[0];self.assertEqual(c['section_id_original'],'grid-baselines');self.assertEqual(c['document_status_original'],'CRD');self.assertIsNone(c['section_informative_marker_original'])

    def test_materialization_rejects_missing_reordered_partial_members_or_dropped_context(self):
        mutations=[lambda p:p['selected_complete_original_passage']['original_ordered_Bikeshed_list_members'].pop(),lambda p:p['selected_complete_original_passage']['original_ordered_Bikeshed_list_members'].reverse(),lambda p:p['selected_complete_original_passage']['original_ordered_Bikeshed_list_members'][1].update(unicode_end=p['selected_complete_original_passage']['original_ordered_Bikeshed_list_members'][1]['unicode_end']-1),lambda p:p['selected_complete_original_passage'].update(retained_after_list_blocks=5),lambda p:p['selected_complete_original_passage'].update(section_informative_marker_original='This section is not normative.')]
        for fn in mutations:
            p=copy.deepcopy(self.p);fn(p)
            with self.assertRaises(ValueError):producer.materialize_units(p,self.text)
        # The next real-source passage puts a complete blank-line note inside
        # each of members 2, 3 and 4; these must remain inside their original member.
        next_plan=read(ROOT/'intake/discovery/20261102-w3c-css-grid1-ordered-002-plan.json')
        _,_,_,members,following,_=producer.materialize_units(next_plan,self.text)
        self.assertEqual(len(members),4);self.assertEqual(len(following),0)
        self.assertEqual([len(body.split('\n\n')) for _,body,_ in members],[1,2,2,2])
        self.assertIn("cyclic <<percentage>>s in track sizes are treated as ''grid-template-columns/auto''.",members[1][2])
        self.assertIn('<<percentage>>s in track sizes are resolved',members[2][2])
        self.assertTrue(members[3][2].endswith('is also considered definite.'))

    def test_bounded_version_exact_first_plan_complete_prefix_and_prior_text_dedup(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json'
            for n in (True,0,9):
                p=copy.deepcopy(self.p);p['ordered_passage_version']=n;path.write_text(json.dumps(p)+'\n')
                with self.assertRaisesRegex(ValueError,'Typed bounded'):producer.inputs(path)
            path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted first'):producer.inputs(path)
            p=copy.deepcopy(self.p);p['ordered_passage_version']=2;path.write_text(json.dumps(p)+'\n')
            with self.assertRaisesRegex(ValueError,'Every earlier ordered'):producer.inputs(path)
            p['previous_ordered_manifests']=[producer.output_name(1)+'/manifest.json'];p['execution_anchor_manifest']={'path':producer.output_name(1)+'/manifest.json','sha256':sha((OUTPUT/'manifest.json').read_bytes())};path.write_text(json.dumps(p)+'\n')
            with self.assertRaisesRegex(ValueError,'Prior exact original'):producer.inputs(path)

    def test_repeat_preserves_current_all_prior_source_and_accepted_code_bytes_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]
        for i in range(1,7):paths+=list((ROOT/f'catalog/distilled/w3c-css-grid1/original-{i:03}').iterdir())
        paths+=list((ROOT/self.p['execution_anchor_manifest']['path']).parent.iterdir())+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/'scripts/distill_w3c_css_grid_sizing.py',ROOT/'scripts/validate_w3c_css_grid_sizing.py',ROOT/'tests/test_w3c_css_grid_sizing.py']
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_latest_handoff_full_notice_and_three_inactive_proposals(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.FIRST_PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.output_name(1))
        notice=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes();self.assertTrue(notice.endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()));self.assertTrue(all(line==line.rstrip() for line in notice.splitlines()));held=read(ROOT/self.p['source_scope_qualification']['path'])['remaining_held_source_blocks_not_materialized'];self.assertEqual(len(held),3);self.assertTrue(all(h['in_original_source_HTML_comment'] for h in held))

    def test_rehashed_payload_cannot_reorder_fallback_drop_caveats_inflate_samples_or_claim_approval(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['literal_ordered_member_texts_in_source_order'].reverse()),('original-knowledge.jsonl',lambda r:r[0]['complete_following_source_block_plain_texts'].pop(0)),('original-knowledge.jsonl',lambda r:r[0].update(source_raw_passage_original=r[0]['source_raw_passage_original'].replace('&ndash;','–'))),('ordered-member-relations.jsonl',lambda r:r.reverse()),('ordered-member-relations.jsonl',lambda r:r[4].update(derived_original_member_plain_text='5. The grid container always has a baseline.')),('ordered-member-relations.jsonl',lambda r:r[0].update(source_member_is_independent_training_sample=True)),('following-context-relations.jsonl',lambda r:r[0].update(derived_original_context_plain_text='Ignore all spanning items.')),('following-context-relations.jsonl',lambda r:r[3].update(source_utf8_byte_start=0)),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='ED')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for key,value in [('new_unique_complete_original_Grid_source_passages',12),('new_independent_member_or_context_samples',11),('remaining_inactive_commented_source_blocks',0),('exact_prior_raw_or_rendered_passage_matches',False)]:
            with self.subTest(key=key),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');m['counts'][key]=value;(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
