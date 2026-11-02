"""Real fixed-source context, duplicate/provenance failures and immutable offline reuse."""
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
import distill_w3c_css_fonts_original as producer
import validate_w3c_css_fonts_original as audit
PLAN=ROOT/producer.FIRST_PLAN;OUTPUT=ROOT/producer.output_name(1);NEXT=ROOT/'intake/discovery/20261102-w3c-css-fonts4-typography-original-002-plan.json'
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class FontsOriginalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,_,_,cls.files,_,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-text3/boundary-shaping-001',cls.verified)

    def test_actual_complete_source_all_prior_corpus_document_grant_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified']),(118,2166));self.assertEqual(v['counts_checked']['new_unique_original_typography_units'],2);self.assertEqual(v['forbidden_comment_style_script_pre_WPT_figure_table_list_ranges_checked'],405);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.p['full_notice']['cache']).read_bytes()))

    def test_whole_glyph_subsection_marker_both_categories_required_script_and_font_selection_exceptions(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),2);body=k[1]['derived_plain_text'];self.assertTrue(body.startswith('This section is non-normative Simple fonts'));self.assertIn('not just based on the codepoint',body);self.assertIn('two broad categories',body);self.assertIn('They do not control features that are required',body);self.assertIn('Arabic or Indic',body);self.assertIn('do not affect font selection',body);self.assertIn('except in cases required for compatibility with CSS 2.1',body);self.assertIn('are normative.',body);self.assertIn('these should be used as a guideline',body);self.assertEqual(len(k[1]['source_raw_unit_original'].split('\n\n')),6);self.assertFalse(k[1]['source_blocks_or_examples_are_independent_training_samples'])

    def test_actual_Fonts_ED_Revising_current_former_editors_At_Risk_and_heading_marker_not_Text_Grid(self):
        for c in rows('document-contexts.jsonl'):
            self.assertEqual(c['document_title_original'],'CSS Fonts Module Level 4');self.assertEqual((c['document_status_original'],c['work_status_original']),('ED','Revising'));self.assertEqual(len(c['document_editor_lines_original']),1);self.assertEqual(len(c['document_former_editor_lines_original']),2);self.assertEqual(len(c['document_at_risk_lines_original']),3);self.assertFalse(c['per_unit_human_authorship_or_formal_approval_verified'])
        self.assertIsNone(rows('document-contexts.jsonl')[0]['section_informative_marker_original']);self.assertEqual(rows('document-contexts.jsonl')[1]['section_informative_marker_original'],'\tThis section is non-normative');self.assertEqual(len(rows('document-contexts.jsonl')[1]['section_heading_chain_original']),2)

    def test_global_raw_UTF8_spans_full_seven_blocks_and_inert_literal_markup_not_native_files(self):
        data=self.text.encode();k=rows('original-knowledge.jsonl')
        for o,unit in zip(rows('source-occurrences.jsonl'),k):
            s=o['source_selector_original'];self.assertEqual(data[s['utf8_byte_start']:s['utf8_byte_end']],unit['source_raw_unit_original'].encode());self.assertEqual(self.text[s['unicode_start']:s['unicode_end']],unit['source_raw_unit_original'])
        self.assertEqual(len(rows('source-block-relations.jsonl')),7);self.assertEqual([m['source_token_original'] for m in rows('literal-markup-relations.jsonl')],['<a>','</a>']);self.assertTrue(all(not r['source_markup_interpreted_or_executed'] for r in rows('literal-markup-relations.jsonl')));self.assertTrue(all(not r['human_preference_vote'] for r in k));self.assertFalse(read(OUTPUT/'manifest.json')['whole_Fonts_document_or_continuous_task_completed'])

    def test_all_recent_Text_corpus_required_and_existing_raw_or_plain_text_not_recounted(self):
        old=list(producer.prior.inputs(ROOT/self.p['frozen_Text_boundary_plan']['path']));old[4]=dict(old[4]);old[4].pop('catalog/distilled/w3c-css-text3/cursive-context-001/original-knowledge.jsonl')
        with patch.object(producer.prior,'inputs',return_value=tuple(old)):
            with self.assertRaisesRegex(ValueError,'All prior Text'):producer.inputs(PLAN)
        original=producer.prior.corpus_reader.verify_complete_corpus
        for value in (self.units[0][1],self.units[0][2]):
            def altered(files):
                known,records=original(files);return known|{sha(value.encode())},records
            with patch.object(producer.prior.corpus_reader,'verify_complete_corpus',side_effect=altered):
                with self.assertRaisesRegex(ValueError,'Exact existing raw/derived'):producer.inputs(PLAN)

    def test_source_script_style_image_comment_and_event_instructions_remain_inert_rejected(self):
        self.assertIn('document.addEventListener',self.text)
        for raw in ('<script>document.addEventListener("DOMContentLoaded",run)</script>','<span style="font-size:12px">quote</span>','<img src="images/locl-1.png">','<!-- previously in level 3, now moved to Level 4 -->','<a onclick="run()">quote</a>','<wpt>language-specific-01.html</wpt>'):
            with self.subTest(raw=raw),self.assertRaises(ValueError):producer.source.parse_unit(raw,0)

    def test_next_version_old_corpus_once_and_strict_bounded_version_prefix(self):
        p,_,_,files,records,n,_,units=producer.inputs(NEXT);self.assertEqual((len(files),records,n,len(units)),(119,2168,2,3));self.assertIn('If a writing system has been explicitly specified, it must take precedence',units[1][2]);self.assertIn('Turkish',units[0][2]);self.assertIn('Larger text often has a more delicate figure',units[2][2]);self.assertTrue(all(s['section_informative_marker_original'] is None for s,_,_,_ in units))
        for version,previous in [(True,[]),(9,[]),(2,[]),(2,p['previous_typography_original_manifests']*2)]:
            with tempfile.TemporaryDirectory() as folder:
                bad=copy.deepcopy(p);bad.update(typography_original_version=version,previous_typography_original_manifests=previous);path=Path(folder)/'plan.json';path.write_text(json.dumps(bad)+'\n')
                with self.assertRaises(ValueError):producer.inputs(path)

    def test_full_document_corruption_and_stale_handoff_rejected_without_writing(self):
        target=ROOT/self.p['cache']/self.p['source_document']['git_blob_sha'];original=Path.read_bytes
        with patch.object(Path,'read_bytes',lambda p:original(p)[:-1]+b'X' if p==target else original(p)):
            with self.assertRaisesRegex(ValueError,'Complete fixed Fonts document bytes'):producer.inputs(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.FIRST_PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest exact handoff plan'):producer.build(plan,root/producer.output_name(1))

    def test_read_only_repeat_retains_source_NOTICE_all_prior_outputs_and_script_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.p['cache']/self.p['source_document']['git_blob_sha'],ROOT/self.p['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_text_boundary_shaping.py',ROOT/'scripts/validate_w3c_css_text_boundary_shaping.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_rehashed_missing_limits_marker_editors_risk_corpus_grant_vote_and_native_count_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[1].update(derived_plain_text=r[1]['derived_plain_text'].replace('This section is non-normative ',''))),('original-knowledge.jsonl',lambda r:r[1].update(derived_plain_text=r[1]['derived_plain_text'].split(' They do not control')[0])),('original-knowledge.jsonl',lambda r:r[1].update(derived_plain_text=r[1]['derived_plain_text'].replace('(except in cases required for compatibility with CSS 2.1).',''))),('original-knowledge.jsonl',lambda r:r[0].update(human_preference_vote=True)),('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(utf8_byte_start=1)),('document-contexts.jsonl',lambda r:r[0].update(work_status_original='Testing')),('document-contexts.jsonl',lambda r:r[0].update(document_former_editor_lines_original=[])),('document-contexts.jsonl',lambda r:r[0].update(document_at_risk_lines_original=[])),('document-contexts.jsonl',lambda r:r[1].update(section_informative_marker_original=None)),('source-block-relations.jsonl',lambda r:r.pop()),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(exact_prior_raw_or_rendered_unit_matches=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=117),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
