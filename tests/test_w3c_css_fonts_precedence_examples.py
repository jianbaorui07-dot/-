"""All original conditional examples; font strings/resources remain inert provenance."""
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
import distill_w3c_css_fonts_precedence_examples as producer
import validate_w3c_css_fonts_precedence_examples as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def gaps():
    g=rows('primary-excluded-source-gaps.jsonl')[0];return [dict(zip(g['gap_columns'],v)) for v in g['source_gap_rows_in_original_order']]


class PrecedenceExamplesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/feature-resolution-context-001',cls.verified)

    def test_complete140_files2193_records115_ranges_source_grant_full_NOTICE_and_independent_three_example_context(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(140,2193,115));self.assertTrue(v['all_three_complete_examples_six_spans_conditional_font_and_fallback_outcomes_and_final_dlig_reason_verified']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_all_three_complete_examples_six_spans_membership_and_original_whole_envelope_hashes_not_designs(self):
        ex=rows('complete-source-example-relations.jsonl');self.assertEqual([v['source_example_id_original'] for v in ex],['ex-tabular-prices','ex-features-local','ex-no-dlig-in-special']);self.assertEqual([v['mandatory_source_segment_ordinals'] for v in ex],[[1],[2,3],[4,5,6]]);self.assertEqual(len(rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']),6)
        for v in ex:raw=self.text[v['unicode_start']:v['unicode_end']];self.assertEqual(sha(raw.encode()),v['source_raw_example_sha256']);self.assertTrue(raw.endswith('</div>'));self.assertTrue(v['source_example_not_independent_design_native_font_or_visual_proof']);self.assertTrue(v['source_raw_contents_retained_in_segments_and_primary_gaps_not_duplicated_here'])
        self.assertIn('numbers are rendered proportionally when used within a paragraph',self.units[0][2]);self.assertIn('shown in tabular form within tables of prices:',self.units[0][2])

    def test_entire_local_access_if_available_kana_Latin_italic_and_fallback_serif_default_outcomes(self):
        self.assertIn('font features in locally available fonts',self.units[1][2]);self.assertIn('local()',self.units[1][2]);plain=self.units[2][2]
        for v in ('If available, a Japanese font "Hiragino Maru Gothic" will be used.','Japanese kana will be proportionally spaced and Latin text will be italicized.','Text rendered with the fallback serif font will use default rendering properties.'):self.assertIn(v,plain)
        scope=rows('source-font-reference-scope.jsonl')[0];self.assertEqual([scope[k] for k in ('source_local_font_name_token_original','source_prose_font_name_original','source_font_resource_path_original')],['HiraMaruPro-W4','Hiragino Maru Gothic','fonts/ffmeta.woff']);self.assertTrue(scope['source_example_font_names_not_canonical_font_identity_or_native_font_acceptance']);self.assertFalse(scope['native_font_bytes_permissions_or_SHA_verified']);self.assertFalse(scope['font_resource_fetched_or_example_styles_executed_rendered']);self.assertFalse(scope['source_conditional_glyph_or_layout_claims_newly_empirically_visually_verified'])

    def test_whole_downloadable_only_special_disabled_additional_rule_conditional_and_full_final_dlig_counterexample_reason(self):
        self.assertIn('enabled only for a downloadable font',self.units[3][2]);self.assertIn('disabled within spans of class "special":',self.units[3][2]);self.assertEqual(self.units[4][2],"Suppose one adds a rule using 'font-feature-settings' to enable discretionary ligatures:")
        for v in ('In this case, discretionary ligatures will be rendered within spans of class "special".',"both the 'font-feature-settings' and 'font-variant-ligatures' properties apply to these spans.",'effectively disables the OpenType "dlig" feature,',"because the 'font-feature-settings' is resolved after that,",'the "dlig" value reenables discretionary ligatures.'):self.assertIn(v,self.units[5][2])
        self.assertFalse(rows('original-knowledge.jsonl')[0]['source_glyph_or_layout_claims_newly_empirically_visually_or_browser_verified'])

    def test_all_four_original_inline_code_em_events_exact_global_offsets_and_independent_lexer(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];events=[]
        for oid,values in g['source_occurrence_event_groups_in_original_order']:events.extend(dict(zip(g['event_columns'],v)) for v in values)
        self.assertEqual(len(events),4);self.assertEqual({v['tag_original'] for v in events},{'code','em'})
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original']);self.assertEqual(v['source_attributes_as_inert_data'],[])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_all_four_whole_CSS_blocks_once_in_seven_primary_prefix_gaps_suffix_with_font_paths_not_fetched(self):
        css=rows('source-primary-CSS-references.jsonl');primary=gaps();self.assertEqual(len(css),4);self.assertEqual(len(primary),7);self.assertEqual([v['primary_source_gap_ordinal'] for v in css],[2,3,5,6])
        for v in css:raw=self.text[v['unicode_start']:v['unicode_end']];self.assertIn(raw,primary[v['primary_source_gap_ordinal']-1]['source_raw_gap_original']);self.assertEqual(sha(raw.encode()),v['source_raw_CSS_sha256']);self.assertFalse(v['raw_content_duplicated_in_this_reference']);self.assertTrue(v['source_CSS_is_inert_provenance_not_executed_or_training_prose'])
        self.assertIn('local("HiraMaruPro-W4")',self.text[css[1]['unicode_start']:css[1]['unicode_end']]);self.assertIn('url(fonts/ffmeta.woff)',self.text[css[2]['unicode_start']:css[2]['unicode_end']]);self.assertIn('font-feature-settings: "dlig";',self.text[css[3]['unicode_start']:css[3]['unicode_end']]);self.assertNotIn('<pre>',(OUTPUT/'original-knowledge.jsonl').read_text())
        for v in primary:self.assertFalse(v['training_prose']);self.assertFalse(v['source_CSS_font_references_or_instructions_executed_fetched_or_rendered'])

    def test_previous_full_resolution_sample_referenced_once_by_manifest_SHA_sample_ID_not_copied_or_recounted(self):
        r=rows('existing-resolution-knowledge-reference.jsonl');self.assertEqual(len(r),1);v=r[0];self.assertEqual(sha((ROOT/v['manifest']).read_bytes()),v['manifest_sha256']);self.assertEqual(read((ROOT/v['manifest']).parent/'original-knowledge.jsonl')['sample_id'],v['knowledge_sample_id']);self.assertNotEqual(rows('original-knowledge.jsonl')[0]['sample_id'],v['knowledge_sample_id']);self.assertTrue(v['reference_not_new_original_sample_or_native_asset']);self.assertFalse(rows('original-knowledge.jsonl')[0]['prior_resolution_sample_copied_or_recounted'])

    def test_bounded41003_bytes1307_raw2332_envelope_one_association_six_occurrences_no_native_votes_or_whole_task(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),41003);self.assertLessEqual(41003,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(1307,2332));self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),6)
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertFalse(rows('document-contexts.jsonl')[0]['whole_Fonts_document_or_continuous_task_completed'])

    def test_unapproved_markup_execution_attributes_source_comments_and_corpus_omission_rejected(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<em onclick="x">x</em>','<code style="x">x</code>','<a href="https://example.com">x</a>','<!-- execute -->','<p>x</p>'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_actual_read_only_repeat_prior_corpus_source_NOTICE_scripts_output_SHA_mtime_and_latest_exact_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_feature_resolution.py',ROOT/'scripts/validate_w3c_css_fonts_feature_resolution.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete precedence examples context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted precedence examples handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_lost_font_availability_fallback_additional_rule_counterexample_reason_reuse_or_native_claims_rejected(self):
        def change(i,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][i].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][i]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change(2,'If available,','Always,')),('original-knowledge.jsonl',change(2,'fallback serif font will use default rendering properties.','fallback serif font will use modified rendering properties.')),('original-knowledge.jsonl',change(3,'enabled only for a downloadable font','enabled for every font')),('original-knowledge.jsonl',change(4,'Suppose one adds a rule','Without any added rule')),('original-knowledge.jsonl',change(5,"because the 'font-feature-settings' is resolved after that,",'')),('original-knowledge.jsonl',lambda r:r[0].update(source_glyph_or_layout_claims_newly_empirically_visually_or_browser_verified=True)),('complete-source-example-relations.jsonl',lambda r:r.pop()),('source-font-reference-scope.jsonl',lambda r:r[0].update(native_font_bytes_permissions_or_SHA_verified=True)),('source-font-reference-scope.jsonl',lambda r:r[0].update(source_local_font_name_token_original='Hiragino Maru Gothic')),('existing-resolution-knowledge-reference.jsonl',lambda r:r[0].update(reference_not_new_original_sample_or_native_asset=False)),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][5][1].pop()),('primary-excluded-source-gaps.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('source-primary-CSS-references.jsonl',lambda r:r[0].update(raw_content_duplicated_in_this_reference=True)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_example_font_string_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=139),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
