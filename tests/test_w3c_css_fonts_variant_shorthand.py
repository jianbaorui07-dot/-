"""Whole shorthand reset scope and all exceptions, with exact source provenance."""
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
import distill_w3c_css_fonts_variant_shorthand as producer
import validate_w3c_css_fonts_variant_shorthand as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class VariantShorthandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/east-asian-context-001',cls.verified)

    def test_complete136_files2189_records92_ranges_actual_source_grant_full_NOTICE_and_independent_whole_context(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(136,2189,92));self.assertTrue(v['both_entire_paragraphs_all_seven_subproperties_normal_none_unspecified_reset_and_three_exceptions_verified']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_all_seven_original_subproperties_list_order_and_full_normal_none_unspecified_reset_conditions(self):
        rel=rows('source-subproperty-relations.jsonl');self.assertEqual([v['source_subproperty_name_original'] for v in rel],['font-variant-ligatures','font-variant-position','font-variant-caps','font-variant-numeric','font-variant-alternates','font-variant-east-asian','font-variant-emoji']);self.assertEqual([v['ordinal_in_source_list'] for v in rel],list(range(1,8)));plain=self.units[0][2]
        for v in ("normal resets all subproperties of 'font-variant!!property' to their initial value.","none value sets 'font-variant-ligatures' to 'font-variant-ligatures/none' and resets all other font feature properties to their initial value.","Like other shorthands, using 'font-variant' resets unspecified 'font-variant' subproperties to their initial values."):self.assertIn(v,plain)
        self.assertEqual(len(rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']),2)

    def test_entire_does_not_reset_exception_paragraph_all_three_tokens_together_no_browser_proof(self):
        self.assertEqual(self.units[1][2],"It does not reset the values of 'font-language-override', 'font-feature-settings!!property' or 'font-variation-settings!!property'.");rel=rows('source-reset-exception-relations.jsonl');self.assertEqual([v['source_exception_property_token_original'] for v in rel],['font-language-override','font-feature-settings!!property','font-variation-settings!!property']);self.assertTrue(all(v['source_explicitly_says_not_reset'] for v in rel));self.assertTrue(all(v['source_exception_is_not_independent_sample_or_browser_behavior_proof'] for v in rel));self.assertFalse(rows('original-knowledge.jsonl')[0]['source_reset_rules_empirically_or_browser_verified'])

    def test_all20_markup_events_original_multiline_dfns_ids_titles_scope_attributes_and_global_offsets(self):
        dfns=rows('source-value-definition-provenance.jsonl');self.assertEqual([v['source_value_name_original'] for v in dfns],['normal','none'])
        for v in dfns:self.assertIn('\n\tdfn-for="font-variant" dfn-type="value">',self.text[v['unicode_start']:v['unicode_end']]);self.assertTrue(v['source_value_is_not_independent_sample_or_native_font'])
        g=rows('compact-literal-markup-provenance.jsonl')[0];events=[]
        for oid,values in g['source_occurrence_event_groups_in_original_order']:events.extend(dict(zip(g['event_columns'],v)) for v in values)
        self.assertEqual(len(events),20);self.assertEqual({v['tag_original'] for v in events},{'p','span','dfn'})
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_whole_eight_property_fields_seven_WPT_paths_outside_training_and_exact_whitespace_partition(self):
        prop=rows('source-property-metadata.jsonl')[0];self.assertEqual(len(prop['source_property_fields_in_original_order']),8);self.assertEqual(prop['source_property_fields_in_original_order'][0]['source_value_after_colon_original'],' font-variant');self.assertIn('<<east-asian-variant-values>>',prop['source_raw_property_definition_original']);self.assertIn('<<font-feature-value-name>>',prop['source_raw_property_definition_original']);self.assertTrue(prop['property_syntax_metadata_not_original_training_prose']);w=rows('source-WPT-provenance.jsonl')[0];self.assertEqual(len(w['source_WPT_paths_in_original_order']),7);self.assertTrue(w['source_WPT_paths_are_provenance_not_tests_executed']);gap=rows('excluded-source-gap-provenance.jsonl')[0];self.assertEqual(gap['source_raw_gap_original'],'\n\n');self.assertFalse(gap['training_prose']);self.assertNotIn('<pre',self.units[0][1]);self.assertNotIn('<wpt>',self.units[0][1])

    def test_bounded38369_bytes1306_raw1308_envelope_one_association_two_occurrences_relations_not_new_samples_or_assets(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),38369);self.assertLessEqual(38369,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(1306,1308));self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),2)
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertFalse(rows('document-contexts.jsonl')[0]['whole_Fonts_document_or_continuous_task_completed']);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_segments_subproperties_values_or_exceptions_are_independent_samples_or_native_fonts'])

    def test_unapproved_markup_execution_attributes_wrong_title_scope_comments_and_old_corpus_omission_rejected(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<p onclick="x">x</p>','<img src="x">','<dfn title="other">x</dfn>','<span title="font-kerning">x</span>','<!-- execute -->','</dt>'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_actual_read_only_repeat_source_corpus_NOTICE_scripts_output_SHA_mtime_and_latest_exact_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_east_asian_context.py',ROOT/'scripts/validate_w3c_css_fonts_east_asian_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete variant shorthand context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted variant shorthand handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_dropped_reset_conditions_missing_exception_wrong_list_or_empirical_native_vote_claims_rejected(self):
        def change(i,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][i].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][i]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change(0,'normal resets all subproperties','normal preserves all subproperties')),('original-knowledge.jsonl',change(0,"and resets all other font feature properties to their initial value.",'')),('original-knowledge.jsonl',change(0,'resets unspecified','preserves unspecified')),('original-knowledge.jsonl',change(1,'does not reset','resets')),('original-knowledge.jsonl',lambda r:r[0].update(source_reset_rules_empirically_or_browser_verified=True)),('source-subproperty-relations.jsonl',lambda r:r.pop()),('source-reset-exception-relations.jsonl',lambda r:r.pop()),('source-reset-exception-relations.jsonl',lambda r:r[0].update(source_explicitly_says_not_reset=False)),('source-value-definition-provenance.jsonl',lambda r:r[0].update(source_title_original='none!!font-variant')),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][0][1].pop()),('source-WPT-provenance.jsonl',lambda r:r[0].update(source_WPT_paths_are_provenance_not_tests_executed=False)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_subproperty_value_exception_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=135),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
