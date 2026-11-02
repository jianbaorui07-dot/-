"""All modal conditions/cases, any-of semantics, exact source partition and inactive quarantine."""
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
import distill_w3c_css_text_boundary_shaping as producer
import validate_w3c_css_text_boundary_shaping as audit
PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class BoundaryShapingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units,cls.gaps,cls.derived=cls.inputs;cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_fixed_source_117_prior_files_43_ranges_grant_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['all_prior_Text_source_occurrence_ranges_verified']),(117,2165,43));self.assertEqual(v['counts_checked']['new_unique_original_knowledge_associations'],1);self.assertEqual(v['counts_checked']['new_original_source_occurrences'],9);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_all_nine_full_rules_condition_members_and_practical_cases_mandatory(self):
        k=rows('original-knowledge.jsonl')[0];self.assertTrue(k['all_nine_original_rule_member_and_case_segments_mandatory']);self.assertEqual(len(k['source_segments_original']),9);self.assertEqual([x['role_in_association'] for x in k['source_segments_original']],producer.ROLES)
        for phrase in ('must be broken','any of the following',"'margin'/'border'/'padding'",'non-zero',"'vertical-align'",'bidi isolation boundary','must not be broken','no effective change in formatting','do not affect the glyphs','should not be broken','reasonable and possible','limitations of the font technology'):self.assertIn(phrase,k['derived_plain_text'])
        self.assertFalse(k['universal_shaping_prohibition']);self.assertTrue(all(r['original_segment_mandatory'] and not r['segment_is_independent_training_sample'] for r in rows('mandatory-source-segment-relations.jsonl')))

    def test_three_unordered_any_conditions_not_all_simultaneous_or_a_procedure(self):
        k=rows('original-knowledge.jsonl')[0];conditions=rows('original-unordered-any-condition-relations.jsonl');self.assertTrue(k['all_original_condition_descriptions_mandatory_for_context']);self.assertTrue(k['any_one_original_condition_sufficient_for_must_break_rule']);self.assertFalse(k['must_break_rule_requires_all_conditions_simultaneously']);self.assertFalse(k['condition_order_is_procedural_sequence']);self.assertEqual(len(conditions),3)
        for r in conditions:self.assertTrue(r['any_one_original_condition_sufficient']);self.assertFalse(r['rule_requires_all_conditions_simultaneously']);self.assertFalse(r['member_order_is_procedural_sequence']);self.assertFalse(r['condition_is_independent_training_sample']);self.assertFalse(r['source_list_selector_original']['source_list_is_numbered'])

    def test_all_reasonable_possible_unreasonable_and_impossible_case_qualifications_preserved(self):
        cases=rows('original-practical-case-relations.jsonl');self.assertEqual([r['source_case_description_kind'] for r in cases],['reasonable_and_possible','possible_but_not_reasonable','impossible']);text=rows('original-knowledge.jsonl')[0]['derived_plain_text']
        for phrase in ('font engine','U+200D','U+200C','initial/medial/final/isolated','20 characters of context','not required to','font weight','ampersand glyph'):self.assertIn(phrase,text)
        self.assertTrue(all(r['complete_original_case_and_qualifications_mandatory'] and not r['source_case_is_independent_sample_vote_or_current_font_engine_assessment'] for r in cases))

    def test_five_WPT_blocks_and_one_inactive_comment_strictly_outside_training(self):
        m=read(OUTPUT/'manifest.json');k=rows('original-knowledge.jsonl')[0];gaps=rows('excluded-source-gap-provenance.jsonl');self.assertEqual(m['training_prose_payload_files'],['original-knowledge.jsonl']);self.assertEqual(len(gaps),9);self.assertEqual(sum('<wpt' in r['source_gap_raw_original_as_provenance_only'] for r in gaps),5);self.assertEqual(sum('<!--' in r['source_gap_raw_original_as_provenance_only'] for r in gaps),1);self.assertNotIn('<wpt',json.dumps(k));self.assertNotIn('<!--',json.dumps(k));self.assertNotIn('partway-bold single glyph',k['derived_plain_text']);self.assertIn('partway-bold single glyph',gaps[-1]['source_gap_raw_original_as_provenance_only']);self.assertFalse(gaps[-1]['commented_text_promoted_as_active_knowledge']);self.assertTrue(all(not r['training_prose'] and not r['source_instructions_tests_or_styles_executed'] for r in gaps))

    def test_exact_envelope_partition_all_segments_gaps_and_UTF8_line_spans(self):
        e=self.p['source_envelope'];data=self.text.encode();self.assertEqual(len(data[e['utf8_byte_start']:e['utf8_byte_end']]),4532);self.assertEqual(sum(len(raw.encode()) for _,raw,_,_ in self.units)+sum(len(raw.encode()) for _,raw in self.gaps),4532);self.assertEqual(sum(len(raw.encode()) for _,raw,_,_ in self.units),2290)
        for s,raw,_,_ in self.units:self.assertEqual(data[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode());self.assertEqual(self.text.count('\n',0,s['unicode_start'])+1,s['source_start_line'])
        for s,raw in self.gaps:self.assertEqual(data[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode())

    def test_independent_member_and_original_markup_rendering_without_inserted_li_or_div_ends(self):
        for index,(s,raw,plain,events) in enumerate(self.units):
            self.assertEqual(producer.parse_prose(raw,s['unicode_start']),(plain,events));self.assertEqual(audit.independent_prose(raw,s['unicode_start']),(plain,events))
            if index in (1,2,3):self.assertTrue(raw.startswith('<li>'));self.assertNotIn('</li>',raw)
        self.assertTrue(self.units[6][1].startswith('\t<div class="example">'));self.assertIn('</div>',self.gaps[-1][1]);self.assertEqual(rows('document-contexts.jsonl')[0]['document_status_original'],'ED');self.assertIsNone(rows('document-contexts.jsonl')[0]['section_informative_marker_original'])

    def test_gap_and_markup_parsers_reject_omitted_prose_native_code_or_activated_comment(self):
        for index,(g,raw) in enumerate(self.gaps[:-1]):producer.exact_gap(raw,g['gap_kind'],index)
        for raw,kind,index in [('\n\nOmitted original condition\n\n','original_blank_line_separator',6),('<ol>','literal_original_unordered_list_opening_not_training_prose',0),('<wpt>file</wpt>Active original prose','complete_original_WPT_metadata_outside_training_prose',1),('<wpt>file</wpt><img src="asset.png">','complete_original_WPT_metadata_outside_training_prose',1),('<!-- inactive -->','original_blank_line_separator',6)]:
            with self.subTest(raw=raw),self.assertRaises(ValueError):producer.exact_gap(raw,kind,index)
        for raw in ('<li></li>invented ending','<script>alert(1)</script>','<!-- inactive source -->','<li onclick="run()">condition'):
            with self.assertRaises(ValueError):producer.parse_prose(raw,0)

    def test_existing_adjacency_exception_link_verified_without_new_copy_or_count(self):
        r=rows('related-existing-source-reference-relations.jsonl')[0];ref=r['related_existing_adjacency_exception_reference'];self.assertEqual(sha((ROOT/ref['manifest']).read_bytes()),ref['manifest_sha256']);k=[json.loads(s) for s in (ROOT/ref['manifest']).with_name('original-knowledge.jsonl').read_text().splitlines()];self.assertTrue(any(x['sample_id']==ref['original_knowledge_sample_id'] and '[[#boundary-shaping]]' in x['derived_plain_text'] for x in k));self.assertTrue(r['related_source_manifest_and_original_sample_available_and_verified']);self.assertFalse(r['related_original_prose_copied_or_counted_as_new']);self.assertFalse(r['relation_is_independent_knowledge_sample_or_preference_vote'])

    def test_local_held_set_resolves_without_completing_whole_document_or_task(self):
        q=read(ROOT/self.p['source_scope_qualification']['path']);self.assertEqual(q['remaining_reviewed_source_cases_held_not_materialized'],[]);self.assertFalse(q['whole_document_or_continuous_task_completed']);self.assertFalse(read(OUTPUT/'manifest.json')['whole_Text_document_or_continuous_task_completed'])

    def test_read_only_repeat_exact_plan_handoff_full_notice_and_all_prior_bytes_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache']]+list((ROOT/'catalog/distilled/w3c-css-text3/cursive-context-001').iterdir());before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths});self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact qualified'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_omitted_condition_case_limits_any_semantics_WPT_comment_and_counter_mutations_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['source_segments_original'].pop()),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('not required to','required to'))),('original-knowledge.jsonl',lambda r:r[0].update(must_break_rule_requires_all_conditions_simultaneously=True)),('original-knowledge.jsonl',lambda r:r[0].update(inactive_comment_promoted_as_active_knowledge=True)),('original-unordered-any-condition-relations.jsonl',lambda r:r[0].update(member_order_is_procedural_sequence=True)),('original-unordered-any-condition-relations.jsonl',lambda r:r[1].update(any_one_original_condition_sufficient=False)),('original-practical-case-relations.jsonl',lambda r:r.pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[1].update(training_prose=True)),('excluded-source-gap-provenance.jsonl',lambda r:r[-1].update(commented_text_promoted_as_active_knowledge=True)),('related-existing-source-reference-relations.jsonl',lambda r:r[0].update(related_original_prose_copied_or_counted_as_new=True)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_unique_original_knowledge_associations=9),lambda m:m['counts'].update(new_independent_condition_case_gap_or_reference_samples=False),lambda m:m['training_prose_payload_files'].append('excluded-source-gap-provenance.jsonl'),lambda m:m.update(whole_Text_document_or_continuous_task_completed=True),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=3)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
