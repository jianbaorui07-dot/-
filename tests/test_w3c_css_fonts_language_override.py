"""Whole active source paragraph, inactive comment quarantine and existing context safety."""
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
import distill_w3c_css_fonts_language_override as producer
import validate_w3c_css_fonts_language_override as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class LanguageOverrideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.raw,cls.plain,_=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/original-002',cls.verified)

    def test_actual_source_all_original_corpus_grant_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(120,2171,5));self.assertTrue(v['whole_original_blank_line_envelope_partition_verified']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_complete_active_paragraph_retains_both_override_cases_and_property(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);self.assertIn('in some cases it may be necessary',k[0]['derived_plain_text']);self.assertIn('typographic conventions of another language',k[0]['derived_plain_text']);self.assertIn('font does not explicitly support a given language',k[0]['derived_plain_text']);self.assertIn('shares common typographic conventions',k[0]['derived_plain_text']);self.assertTrue(k[0]['derived_plain_text'].endswith("The 'font-language-override!!property' property is used for this purpose."));self.assertNotIn('previously in level 3',(OUTPUT/'original-knowledge.jsonl').read_text());self.assertFalse(k[0]['inactive_migration_comment_is_active_or_training_knowledge'])

    def test_exact_envelope_partition_raw_UTF8_and_inactive_comment_only_in_provenance(self):
        s=self.p['selected_complete_active_original_paragraph'];env=self.p['source_blank_line_envelope'];g=rows('quarantined-inactive-comment-prefix.jsonl')[0];self.assertEqual(self.text.encode()[s['utf8_byte_start']:s['utf8_byte_end']],self.raw.encode());self.assertEqual(g['source_raw_prefix_original']+self.raw,self.text[env['unicode_start']:env['unicode_end']]);self.assertEqual(len(g['source_raw_prefix_original'].encode()),54);self.assertEqual(g['source_inactive_comment_original'],'<!-- previously in level 3, now moved to Level 4 -->');self.assertFalse(g['training_prose']);self.assertFalse(g['comment_promoted_to_active_original_knowledge'])

    def test_existing_language_examples_and_known_language_priority_references_not_copies(self):
        refs=rows('related-existing-source-contexts.jsonl');self.assertEqual(len(refs),2);self.assertEqual(len({r['original_knowledge_sample_id'] for r in refs}),2)
        for ref in refs:
            self.assertFalse(ref['copied_or_recounted_as_new_knowledge']);self.assertEqual(ref['manifest_sha256'],sha((ROOT/ref['manifest']).read_bytes()));self.assertTrue(any(r['sample_id']==ref['original_knowledge_sample_id'] for r in map(json.loads,(ROOT/ref['manifest']).with_name('original-knowledge.jsonl').read_text().splitlines())))

    def test_actual_draft_current_former_editors_At_Risk_property_and_remaining_optical_case(self):
        c=rows('document-contexts.jsonl')[0];self.assertEqual((c['document_status_original'],c['work_status_original']),('ED','Revising'));self.assertEqual((len(c['document_editor_lines_original']),len(c['document_former_editor_lines_original'])),(1,2));self.assertTrue(any("'font-language-override!!property'" in v for v in c['document_at_risk_lines_original']));self.assertFalse(c['per_unit_human_authorship_or_formal_approval_verified']);q=read(ROOT/self.p['source_scope_qualification']['path']);self.assertEqual(len(q['remaining_reviewed_cases_held_not_materialized']),1);self.assertEqual(q['remaining_reviewed_cases_held_not_materialized'][0]['section_id_original'],'font-optical-sizing-def');self.assertFalse(q['whole_document_or_continuous_task_completed'])

    def test_old_ordinary_source_parser_still_rejects_comment_containing_block(self):
        env=self.p['source_blank_line_envelope'];whole=self.text[env['unicode_start']:env['unicode_end']]
        with self.assertRaisesRegex(ValueError,'Commented source excluded'):producer.prior.source.parse_unit(whole,env['unicode_start'])
        for raw in ('<script>run()</script>','<span style="font-size:12px">quote</span>','<img src="images/locl-1.png">'):
            with self.assertRaises(ValueError):producer.prior.source.parse_unit(raw,0)

    def test_source_context_corpus_omission_and_exact_plan_or_version_change_rejected(self):
        old=list(producer.prior.inputs(ROOT/self.p['frozen_Fonts_original_plan']['path']));old[3]=dict(old[3]);old[3].pop('catalog/distilled/w3c-css-fonts4/original-001/original-knowledge.jsonl')
        with patch.object(producer.prior,'inputs',return_value=tuple(old)):
            with self.assertRaisesRegex(ValueError,'All prior original corpus'):producer.inputs(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted language-override plan'):producer.inputs(path)

    def test_read_only_repeat_preserves_all_source_notice_output_and_old_adapter_bytes_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_original.py',ROOT/'scripts/validate_w3c_css_fonts_original.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_latest_exact_handoff_required_for_new_materialization(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_omitted_cases_comment_leakage_reference_At_Risk_grant_and_native_counts_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].split(' or when')[0])),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text='previously in level 3 '+r[0]['derived_plain_text'])),('original-knowledge.jsonl',lambda r:r[0].update(human_preference_vote=True)),('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(utf8_byte_start=1)),('quarantined-inactive-comment-prefix.jsonl',lambda r:r[0].update(training_prose=True)),('related-existing-source-contexts.jsonl',lambda r:r.pop()),('related-existing-source-contexts.jsonl',lambda r:r[0].update(copied_or_recounted_as_new_knowledge=True)),('document-contexts.jsonl',lambda r:r[0].update(document_at_risk_lines_original=[])),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_comment_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=119),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
