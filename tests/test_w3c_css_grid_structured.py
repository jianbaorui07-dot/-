"""Complete actual auto-margin list, source identity, unordered members and rejection tests."""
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
import distill_w3c_css_grid_structured as producer
import validate_w3c_css_grid_structured as audit
PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class GridStructuredTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.selector,cls.raw,cls.lead,cls.members=cls.inputs
        cls.verified={};audit.prior.prior.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_fixed_source_grant_all_97_prior_files_and_full_list_audit(self):
        v=audit.validate(OUTPUT,self.verified)
        self.assertEqual(v['all_prior_original_knowledge_files_verified'],97)
        self.assertEqual(v['all_prior_original_knowledge_records_verified'],2128)
        self.assertEqual(v['counts_checked']['new_unique_complete_original_Grid_source_passages'],1)
        self.assertEqual(v['counts_checked']['literal_unordered_list_member_relations'],3)
        self.assertTrue(v['remaining_13_original_held_blocks_verified_without_promotion'])
        self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_ul_is_unordered_source_positions_are_not_steps_or_separate_samples(self):
        k=rows('original-knowledge.jsonl');r=rows('list-member-relations.jsonl')
        self.assertEqual(len(k),1);self.assertEqual(len(r),3)
        self.assertEqual(k[0]['source_list_tag_original'],'ul');self.assertFalse(k[0]['source_list_is_numbered'])
        self.assertTrue(k[0]['implicit_li_closing_tags_originally_omitted']);self.assertNotIn('</li>',k[0]['source_raw_passage_original'])
        self.assertEqual([x['ordinal_in_source'] for x in r],[1,2,3])
        self.assertTrue(all(not x['member_is_standalone_training_sample'] and not x['derived_member_order_is_procedural_sequence'] for x in r))
        self.assertEqual(len({x['knowledge_sample_id'] for x in r}),1)

    def test_track_sizing_free_space_self_alignment_and_overflow_conditions_complete(self):
        texts=rows('original-knowledge.jsonl')[0]['literal_members_in_source_order']
        self.assertIn("''margin/auto'' margins are treated as ''0''.",texts[0])
        self.assertIn('positive free space prior to alignment',texts[1]);self.assertIn('disabling the effects of any [=self-alignment properties=] in that axis.',texts[1]);self.assertIn('CSS2§10.3.3',texts[1])
        self.assertEqual(texts[2],"Overflowing [=grid items=] resolve their ''margin/auto'' margins to zero and overflow as specified by their box alignment properties.")
        self.assertIn('&sect;',self.raw);self.assertIn('https://www.w3.org/TR/CSS2/visudet.html#blockwidth',self.raw)

    def test_global_raw_passage_member_spans_and_original_context(self):
        doc=(ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();s=self.selector
        self.assertEqual(doc[s['utf8_byte_start']:s['utf8_byte_end']],self.raw.encode());self.assertEqual(s['source_blank_line_block_count'],4)
        for m in rows('list-member-relations.jsonl'):
            self.assertEqual(doc[m['source_utf8_byte_start']:m['source_utf8_byte_end']],m['source_content_fragment_original'].encode())
            self.assertEqual(text[m['source_unicode_start']:m['source_unicode_end']],m['source_content_fragment_original'])
            self.assertEqual(text.count('\n',0,m['source_unicode_start'])+1,m['source_start_line'])
        c=rows('document-contexts.jsonl')[0];self.assertEqual(c['document_status_original'],'CRD');self.assertEqual(c['work_status_original'],'Testing');self.assertIsNone(c['section_informative_marker_original']);self.assertEqual(c['section_id_original'],'auto-margins')

    def test_parser_rejects_numbered_nested_incomplete_or_executable_markup(self):
        actual_lead,items=producer.parse_passage(self.raw,148183);self.assertEqual(actual_lead,self.lead);self.assertEqual(len(items),3)
        cases=[self.raw.replace('<ul>','<ol>').replace('</ul>','</ol>'),self.raw.replace('<ul>',"<ul style='display:none'>"),self.raw.replace('</ul>',''),self.raw.replace('<li>','<li><script>alert(1)</script>',1),self.raw.replace('<li>','<li></li>',1),self.raw.replace('<ul>','<ul><ul>'),self.raw[:self.raw.rfind('<li>')]+'</ul>']
        for raw in cases:
            with self.subTest(raw=raw[:40]),self.assertRaises(ValueError):producer.parse_passage(raw,148183)

    def test_repeat_preserves_current_prior_source_and_accepted_code_bytes_and_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]
        for i in range(1,7):paths+=list((ROOT/f'catalog/distilled/w3c-css-grid1/original-{i:03}').iterdir())
        paths+=list((ROOT/self.p['execution_anchor_manifest']['path']).parent.iterdir())+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/'scripts/distill_w3c_css_grid_original.py',ROOT/'scripts/distill_w3c_css_grid_occurrence_reuse.py',ROOT/'tests/test_w3c_css_grid_occurrence_reuse.py']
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

    def test_rehashed_semantics_cannot_drop_overflow_reorder_list_or_invent_sequence(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['literal_members_in_source_order'].pop()),('original-knowledge.jsonl',lambda r:r[0].update(source_list_tag_original='ol',source_list_is_numbered=True)),('original-knowledge.jsonl',lambda r:r[0].update(derived_member_order_is_procedural_sequence=True)),('original-knowledge.jsonl',lambda r:r[0].update(source_raw_passage_original=r[0]['source_raw_passage_original'].replace('&sect;','§'))),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].split(' Overflowing')[0])),('list-member-relations.jsonl',lambda r:r.reverse()),('list-member-relations.jsonl',lambda r:r[1].update(derived_plain_text='Auto margins always override alignment.')),('list-member-relations.jsonl',lambda r:r[0].update(member_is_standalone_training_sample=True)),('list-member-relations.jsonl',lambda r:r[0].update(source_utf8_byte_start=0)),('document-contexts.jsonl',lambda r:r[0].update(section_informative_marker_original='This section is not normative.')),('document-contexts.jsonl',lambda r:r[0].update(per_passage_human_authorship_or_formal_approval_verified=True)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for key,value in [('new_unique_complete_original_Grid_source_passages',4),('new_independent_list_member_training_samples',3),('remaining_held_source_blocks',0),('exact_prior_raw_or_rendered_passage_matches',False)]:
            with self.subTest(key=key),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');m['counts'][key]=value;(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)

    def test_full_official_notice_exact_original_grant_and_immutable_other_holds(self):
        notice=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes();full=(ROOT/self.bp['full_notice']['cache']).read_bytes();self.assertTrue(notice.endswith(full));self.assertTrue(all(line==line.rstrip() for line in notice.splitlines()))
        licence=rows('license-context.jsonl')[0];self.assertIn('All documents in this Repository',licence['repository_original_notice_text']);self.assertFalse(licence['source_images_fonts_external_quotes_or_program_permissions_inferred'])
        q=read(ROOT/self.p['source_scope_qualification']['path']);self.assertEqual(len(q['remaining_held_source_blocks_not_materialized']),13);m=read(OUTPUT/'manifest.json');self.assertEqual(m['new_human_preference_votes'],0);self.assertEqual(m['new_original_images_archived'],0);self.assertFalse(m['raw_material_counters_advanced']);self.assertEqual(m['model_training'],'not_performed')


if __name__=='__main__':unittest.main()
