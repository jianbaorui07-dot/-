"""Whole ligature defaults, covered-feature scope, designer warning and required-script exception."""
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
import distill_w3c_css_fonts_ligatures_context as producer
import validate_w3c_css_fonts_ligatures_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class LigaturesContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/kerning-context-001',cls.verified)

    def test_all_actual_source_prior127_files2180_records33_ranges_grant_NOTICE_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(127,2180,33));self.assertTrue(v['all_ten_values_defaults_designer_scope_may_performance_and_required_script_even_none_exemption_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_one_association_three_whole_original_spans_ten_values_and_original_mixed_endings(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);self.assertEqual(len(k[0]['mandatory_complete_original_segments']),3);members=rows('source-ligature-definition-members.jsonl')[0]['source_ligature_definition_members'];self.assertEqual([v['source_value_original'] for v in members],['normal',"''font-variant-ligatures/none''",'common-ligatures','no-common-ligatures','discretionary-ligatures','no-discretionary-ligatures','historical-ligatures','no-historical-ligatures','contextual','no-contextual']);self.assertTrue(all(v['source_explicit_dt_end_tag_present'] is False for v in members));self.assertEqual([v['ordinal_in_original_definition_list'] for v in members if v['source_explicit_dd_end_tag_present']],[1,2,10]);self.assertEqual(members[0]['source_dfn_attributes_original'],' id="font-variant-ligatures-normal-value" title="normal!!font-variant-ligatures"');self.assertEqual(members[2]['source_dfn_attributes_original'],'')

    def test_normal_defaults_and_none_limited_to_covered_features_may_speed_claim_not_benchmark(self):
        k=rows('original-knowledge.jsonl')[0];plain=self.units[1][2]
        for v in ('common ligatures and contextual forms are on by default, discretionary and historical ligatures are not.','all types of ligatures and contextual forms covered by this property','In situations where ligatures are not considered necessary, this may improve the speed of text rendering.'):
            self.assertIn(v,plain)
        self.assertIn('href="#font-feature-variation-resolution"',self.units[1][1]);self.assertFalse(k['source_may_performance_claim_independently_benchmarked']);self.assertFalse(k['human_preference_vote']);self.assertFalse(k['universal_aesthetic_rule'])

    def test_all_feature_tags_type_designer_documentation_warning_contextual_not_strictly_ligature(self):
        plain=self.units[1][2]
        for v in ('liga, clig','dlig','hlig','calt','Which ligatures are discretionary or optional is decided by the type designer, so authors will need to refer to the documentation of a given font to understand which ligatures are considered discretionary.','Although not strictly a ligature feature, like ligatures this feature is commonly used to harmonize the shapes of glyphs with the surrounding context.','this feature is on by default.'):
            self.assertIn(v,plain)
        self.assertFalse(rows('original-knowledge.jsonl')[0]['source_designer_statements_are_new_human_votes'])

    def test_entire_required_complex_script_ligatures_rule_even_none_never_omitted_or_inverted(self):
        raw,plain=self.units[2][1:3];self.assertTrue(raw.startswith('\t<p id="rlig-unaffected"><em>Required</em>'));self.assertEqual(plain,"Required ligatures, needed for correctly rendering complex scripts, are not affected by the settings above, including ''font-variant-ligatures/none'' (OpenType feature: rlig).");self.assertEqual(len(rows('mandatory-segment-relations.jsonl')),3)

    def test_all_four_image_refs_associated_with_actual_members_exact_alt_string_dimensions_no_native_rights(self):
        images=rows('reference-only-image-contexts.jsonl');self.assertEqual([v['source_definition_ordinal'] for v in images],[3,5,7,9]);self.assertEqual([(v['source_path_original'],v['source_width_attribute_original'],v['source_height_attribute_original']) for v in images],[('images/liga.png','300','69'),('images/dlig.png','432','62'),('images/hlig.png','300','87'),('images/calt.png','500','66')]);self.assertEqual(self.units[1][1].count('<img '),4)
        for v in images:
            self.assertEqual(self.text[v['unicode_start']:v['unicode_end']],v['source_image_tag_original']);self.assertNotIn(v['source_alt_original'],self.units[1][2]);self.assertTrue(v['source_image_is_reference_only_not_accepted_native_asset']);self.assertFalse(v['native_image_bytes_or_SHA_verified']);self.assertFalse(v['image_fetched_embedded_rendered_or_executed']);self.assertFalse(v['native_image_permissions_inferred_from_document_grant']);self.assertFalse(v['source_image_is_new_vote_or_current_visual_grounding'])

    def test_all87_original_events_keep_implicit_dt_three_dd_void_images_full_attributes_and_global_offsets(self):
        events=[]
        for v in rows('compact-literal-markup-provenance.jsonl'):events.extend(dict(zip(v['event_columns'],entry)) for entry in v['source_literal_event_rows'])
        self.assertEqual(len(events),87);self.assertEqual(sum(v['tag_original']=='dt' and v['event_kind']=='end_tag' for v in events),0);self.assertEqual(sum(v['tag_original']=='dd' and v['event_kind']=='end_tag' for v in events),3);self.assertEqual(sum(v['tag_original']=='img' and v['event_kind']=='start_tag' for v in events),4);self.assertFalse(any(v['tag_original']=='img' and v['event_kind']=='end_tag' for v in events))
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        p,e=producer.parse_rich(self.units[1][1],self.units[1][0]['unicode_start']);p2,e2=audit.independent_rich(self.units[1][1],self.units[1][0]['unicode_start']);self.assertEqual((p,e),(p2,e2))

    def test_full_5133_UTF8_envelope_3339_raw_bytes_and_grammar_property18_WPT_outside_sole_training(self):
        m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(3339,5133));grammars=rows('source-grammar-provenance.jsonl');self.assertEqual([v['source_production_id_original'] for v in grammars],['common-lig-values','discretionary-lig-values','historical-lig-values','contextual-alt-values']);self.assertIn('&lt;common-lig-values&gt;',grammars[0]['source_raw_grammar_original']);self.assertIn('[ common-ligatures | no-common-ligatures ]',grammars[0]['source_raw_grammar_original']);self.assertEqual(len(rows('source-property-metadata.jsonl')[0]['fields']),8);self.assertEqual(len(rows('source-WPT-provenance.jsonl')[0]['source_raw_WPT_metadata_original'].splitlines()[1:-1]),18);self.assertNotIn('<pre ',(OUTPUT/'original-knowledge.jsonl').read_text());self.assertNotIn('<wpt>',(OUTPUT/'original-knowledge.jsonl').read_text());self.assertEqual(len(rows('excluded-source-gap-provenance.jsonl')),3)

    def test_parser_rejects_execution_synthetic_closures_new_image_attributes_and_old_corpus_omission(self):
        for raw in ('<script>x</script>','<object data="x"></object>','<p style="color:red">x</p>','<a href="https://unapproved.example">x</a>','<img alt="common ligature example" src="images/liga.png" width="300" height="69" onload="x">','</dt>','</img>','<!-- hidden -->'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        with self.assertRaises(ValueError):producer.prior.parse_rich(self.units[1][1],0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_read_only_repeat_keeps_all_accepted_sources_outputs_scripts_NOTICE_hashes_and_mtimes(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_kerning_context.py',ROOT/'scripts/validate_w3c_css_fonts_kerning_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_plan_fingerprint_and_latest_exact_handoff_required_for_new_work(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact whole ligature'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted ligature handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_missing_required_exemption_defaults_designer_scope_may_claim_members_grammar_images_or_rights_rejected(self):
        def change_plain(old,new):return lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change_plain('are not affected','are affected')),('original-knowledge.jsonl',change_plain('covered by this property','')),('original-knowledge.jsonl',change_plain('on by default, discretionary and historical ligatures are not.','on by default.')),('original-knowledge.jsonl',change_plain('this may improve','this will improve')),('original-knowledge.jsonl',change_plain('decided by the type designer','universal')),('original-knowledge.jsonl',lambda r:r[0].update(source_may_performance_claim_independently_benchmarked=True)),('source-ligature-definition-members.jsonl',lambda r:r[0]['source_ligature_definition_members'].pop()),('source-ligature-definition-members.jsonl',lambda r:r[0]['source_ligature_definition_members'][0].update(source_explicit_dt_end_tag_present=True)),('reference-only-image-contexts.jsonl',lambda r:r[0].update(native_image_permissions_inferred_from_document_grant=True)),('reference-only-image-contexts.jsonl',lambda r:r[0].update(source_definition_ordinal=5)),('reference-only-image-contexts.jsonl',lambda r:r[0].update(source_width_attribute_original=300)),('source-grammar-provenance.jsonl',lambda r:r.pop()),('source-WPT-provenance.jsonl',lambda r:r[0].update(source_WPT_executed_or_promoted_to_training=True)),('compact-literal-markup-provenance.jsonl',lambda r:r[1]['source_literal_event_rows'].pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[1].update(training_prose=True)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(original_explicit_dt_end_tags=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=126),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=4),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
