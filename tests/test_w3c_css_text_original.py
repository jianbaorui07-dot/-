"""Actual ED typography, unknown-language semantics, script examples and inert raw markup."""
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
import distill_w3c_css_text_original as producer
import validate_w3c_css_text_original as audit
PLAN=ROOT/producer.FIRST_PLAN
OUTPUT=ROOT/producer.output_name(1)
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class OriginalTextTypographyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,_,_,cls.files,_,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_fixed_Text_ED_document_grant_103_prior_files_and_complete_units(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual(v['all_prior_original_knowledge_files_verified'],103);self.assertEqual(v['all_prior_original_knowledge_records_verified'],2134);self.assertEqual(v['counts_checked']['new_unique_original_typography_units'],2);self.assertEqual(v['counts_checked']['source_raw_unit_bytes'],3932);self.assertEqual(v['forbidden_style_script_pre_WPT_figure_ranges_checked'],352);self.assertFalse(v['producer_imported_or_executed_by_auditor'])
        self.assertTrue(all(c['document_status_original']=='ED' and c['work_status_original']=='Testing' and len(c['document_editor_lines_original'])==3 for c in rows('document-contexts.jsonl')))

    def test_known_declared_and_unknown_language_and_written_form_conditions_complete(self):
        k=rows('original-knowledge.jsonl')[1];text=k['derived_plain_text']
        self.assertIn('language-specific typographic tailorings are only applied when the [=content language=] is known (declared).',text);self.assertIn('possible for the [=content language=] of an element to be unknown--',text);self.assertIn('does not have a language-tagging facility',text);self.assertIn('is considered to have an unknown [=content language=].',text);self.assertIn('specific written form of that language',text);self.assertIn('content writing system',text);self.assertIn('This information',text.replace('this information','This information'))
        self.assertIn('xml:lang',text);self.assertIn('[[XML10]]',text);self.assertFalse(k['universal_aesthetic_rule']);self.assertFalse(k['human_preference_vote'])

    def test_all_three_original_language_script_examples_stay_in_one_grounded_passage(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),2);text=k[1]['derived_plain_text']
        for token in ['Korean (ko)','Hangul (-Hang)','Hanja (-Hani)','ko-Hani','zh-Hant','Japanese (ja)','Hiragana (-Hira)','Katakana (-Kana)','-Japn','-Latn','contemporary Mongolian','Cyrillic (-Cyrl, officially used in Mongolia)','Mongolian (-Mong, more common in Inner Mongolia, part of China)']:self.assertIn(token,text)
        self.assertTrue(text.endswith('Mongolian deriving from both Arabic and Chinese writing conventions.'));self.assertFalse(k[1]['source_blocks_or_examples_are_independent_training_samples']);self.assertEqual(sum(r['ordinal_in_source_unit']==1 for r in rows('source-block-relations.jsonl')),2)

    def test_original_markup_null_attributes_omitted_p_end_and_no_closure_scope_inference(self):
        k=rows('original-knowledge.jsonl')[1];events=rows('literal-markup-relations.jsonl');self.assertEqual(len(events),53);self.assertIn('<p class="advisement">',k['source_raw_unit_original']);self.assertNotIn('</p>',k['source_raw_unit_original']);self.assertTrue(any(['export',None] in e['source_attributes_as_inert_data'] for e in events));self.assertTrue(any(['for','Node'] in e['source_attributes_as_inert_data'] for e in events));self.assertTrue(all(not e['source_markup_interpreted_or_executed'] for e in events))
        self.assertTrue(all(c['literal_tag_events_do_not_infer_paragraph_closure_or_advisement_scope'] and not c['per_unit_human_authorship_or_formal_approval_verified'] for c in rows('document-contexts.jsonl')))

    def test_all_units_blocks_markup_have_exact_original_UTF8_and_line_provenance(self):
        raw=self.text.encode();units={k['sample_id']:k for k in rows('original-knowledge.jsonl')}
        for o in rows('source-occurrences.jsonl'):
            s=o['source_selector_original'];self.assertEqual(raw[s['utf8_byte_start']:s['utf8_byte_end']],units[o['knowledge_sample_id']]['source_raw_unit_original'].encode());self.assertEqual(self.text.count('\n',0,s['unicode_start'])+1,s['source_start_line'])
        for name,fragment in [('source-block-relations.jsonl','source_raw_block_original'),('literal-markup-relations.jsonl','source_token_original')]:
            for r in rows(name):self.assertEqual(self.text[r['source_unicode_start']:r['source_unicode_end']],r[fragment]);self.assertEqual(raw[r['source_utf8_byte_start']:r['source_utf8_byte_end']],r[fragment].encode())

    def test_independent_renderer_matches_and_executable_or_unqualified_markup_rejected(self):
        for s,raw,plain,events in self.units:self.assertEqual((plain,events),audit.independent_unit(raw,s['unicode_start']))
        for raw in ['<script>alert(1)</script>','<style>p{color:red}</style>','<wpt>Tests not needed.</wpt>','<img src="image.png">','<pre>run code</pre>','<p class="advisement" onclick="bad()">text','<span style="color:red">text</span>']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):producer.parse_unit(raw,0)

    def test_version_exact_plan_prefix_dedup_and_latest_handoff_fail_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json'
            for n in (True,0,9):
                p=copy.deepcopy(self.p);p['typography_original_version']=n;path.write_text(json.dumps(p)+'\n')
                with self.assertRaisesRegex(ValueError,'Typed bounded'):producer.inputs(path)
            path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted first'):producer.inputs(path)
            p=copy.deepcopy(self.p);p['typography_original_version']=2;path.write_text(json.dumps(p)+'\n')
            with self.assertRaisesRegex(ValueError,'Every prior typography'):producer.inputs(path)
            p['previous_typography_original_manifests']=[producer.output_name(1)+'/manifest.json'];p['execution_anchor_manifest']={'path':producer.output_name(1)+'/manifest.json','sha256':sha((OUTPUT/'manifest.json').read_bytes())};path.write_text(json.dumps(p)+'\n')
            with self.assertRaisesRegex(ValueError,'Existing raw/rendered'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.FIRST_PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.output_name(1))

    def test_repeat_full_notices_no_duplicate_document_candidate_and_no_old_bytes_times_changed(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]
        for i in range(1,7):paths+=list((ROOT/f'catalog/distilled/w3c-css-grid1/original-{i:03}').iterdir())
        paths+=list((ROOT/self.p['execution_anchor_manifest']['path']).parent.iterdir())+[ROOT/self.p['cache']/self.p['source_document']['git_blob_sha'],ROOT/'scripts/distill_w3c_css_grid_ordered.py',ROOT/'scripts/validate_w3c_css_grid_ordered.py',ROOT/'tests/test_w3c_css_grid_ordered.py']
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        notice=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes();self.assertTrue(notice.endswith((ROOT/self.p['full_notice']['cache']).read_bytes()));self.assertTrue(all(line==line.rstrip() for line in notice.splitlines()));m=read(OUTPUT/'manifest.json');self.assertEqual(m['new_document_source_candidates'],0);self.assertTrue(m['source_document_candidate_previously_qualified_not_new_again']);self.assertEqual(m['new_original_images_archived'],0);self.assertEqual(m['model_training'],'not_performed')

    def test_rehashed_payload_cannot_drop_unknown_language_examples_or_rewrite_nulls_status_scope(self):
        def replace_null(r):
            target=next(e for e in r if ['export',None] in e['source_attributes_as_inert_data']);target['source_attributes_as_inert_data']=[['export',''] if pair==['export',None] else pair for pair in target['source_attributes_as_inert_data']]
        cases=[('original-knowledge.jsonl',lambda r:r[1].update(derived_plain_text=r[1]['derived_plain_text'].split(' Note that it is possible')[0])),('original-knowledge.jsonl',lambda r:r[1].update(derived_plain_text=r[1]['derived_plain_text'].split(' As another example')[0])),('original-knowledge.jsonl',lambda r:r[1].update(source_raw_unit_original=r[1]['source_raw_unit_original']+'</p>')),('original-knowledge.jsonl',lambda r:r[1].update(human_preference_vote=True)),('source-block-relations.jsonl',lambda r:r[1].update(source_block_is_independent_training_sample=True)),('literal-markup-relations.jsonl',replace_null),('literal-markup-relations.jsonl',lambda r:r[0].update(source_markup_interpreted_or_executed=True)),('literal-markup-relations.jsonl',lambda r:r[0].update(source_utf8_byte_start=0)),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='CRD')),('document-contexts.jsonl',lambda r:r[1].update(literal_tag_events_do_not_infer_paragraph_closure_or_advisement_scope=False)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_unique_original_typography_units=10),lambda m:m['counts'].update(new_independent_block_or_example_samples=9),lambda m:m['counts'].update(exact_prior_raw_or_rendered_unit_matches=False),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_human_preference_votes=1)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
