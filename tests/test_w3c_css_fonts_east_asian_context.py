"""Full East Asian typography conditions and source preservation, without glyph/rights inference."""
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
import distill_w3c_css_fonts_east_asian_context as producer
import validate_w3c_css_fonts_east_asian_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def unpack(name,columns,values):
    g=rows(name)[0];return [dict(zip(g[columns],r)) for r in g[values]]


class EastAsianContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/feature-values-syntax-context-001',cls.verified)

    def test_complete135_files2188_records90_ranges_fixed_source_grant_full_NOTICE_and_independent_whole_context_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(135,2188,90));self.assertTrue(v['both_full_spans_and_all_ten_definitions_with_entire_JIS_font_context_width_ruby_conditions_verified_independently']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_all_ten_whole_values_exact_feature_tokens_null_normal_and_original_missing_dt_simplified_dd_ends(self):
        members=unpack('source-value-definition-relations.jsonl','member_columns','source_definition_member_rows_in_original_order');self.assertEqual([(v['source_value_name_original'],v['source_feature_tag_token_original']) for v in members],[('normal',None),('jis78','jp78'),('jis83','jp83'),('jis90','jp90'),('jis04','jp04'),('simplified','smpl'),('traditional','trad'),('full-width','fwid'),('proportional-width','pwid'),('ruby','&#x0072;uby')]);self.assertEqual(members[-1]['derived_feature_tag_text'],'ruby');self.assertIsNone(members[0]['derived_feature_tag_text']);self.assertEqual(sum(v['source_explicit_dt_end_count'] for v in members),0);self.assertEqual(sum(v['source_explicit_dd_end_count'] for v in members),9);self.assertEqual(members[5]['source_explicit_dd_end_count'],0)
        for v in members:self.assertFalse(v['source_missing_end_tags_repaired']);self.assertFalse(v['definition_member_is_independent_training_sample']);self.assertIn(self.text[v['unicode_start']:v['unicode_end']],self.units[1][1])

    def test_full_JIS_standards_signage_simplified_traditional_font_design_context_and_both_width_values_retained(self):
        plain=self.units[1][2]
        for v in ('different Japanese national standards.','Fonts generally include glyphs defined by the most recent national standard,',"but it's sometimes necessary to use older variants, to match signage for example.",'older, traditional form is still used in some contexts.','The exact set of characters and glyph forms will vary to some degree by the context for which a given font was designed.','Enables rendering of full-width variants','Enables rendering of proportionally-spaced variants'):self.assertIn(v,plain)
        self.assertEqual(self.units[0][2],'Allows control of glyph substitution and sizing in East Asian text.');self.assertEqual(len(rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']),2)

    def test_entire_ruby_only_glyph_selection_no_scaling_no_line_layout_and_full_source_example_readability_claims(self):
        plain=self.units[1][2]
        for v in ('font designers can design special glyphs for use with ruby that are more readable than scaled down versions of the default glyphs.','Only glyph selection is affected, there is no associated font scaling or other change that affects line layout.','The red ruby text below is shown with default glyphs (top) and with ruby variant glyphs (bottom).','Note the slight difference in stroke thickness.'):self.assertIn(v,plain)
        k=rows('original-knowledge.jsonl')[0];self.assertFalse(k['source_readability_red_text_stroke_cultural_or_glyph_claims_newly_verified']);self.assertFalse(k['human_preference_vote']);self.assertFalse(k['universal_aesthetic_rule'])

    def test_all89_literal_markup_events_original_numeric_entity_global_offsets_and_independent_non_DOM_lexer(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];events=[]
        for oid,values in g['source_occurrence_event_groups_in_original_order']:events.extend(dict(zip(g['event_columns'],v)) for v in values)
        self.assertEqual(len(events),89);self.assertEqual(sum(v['event_kind']=='end_tag' and v['tag_original']=='dt' for v in events),0);self.assertEqual(sum(v['event_kind']=='end_tag' and v['tag_original']=='dd' for v in events),9);self.assertIn('<span class="tag">&#x0072;uby</span>',self.units[1][1]);self.assertIn('OpenType feature: ruby',self.units[1][2])
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_four_exact_reference_images_actual_null_captions_no_native_rights_cultural_or_visual_inference(self):
        images=rows('reference-only-image-context.jsonl');self.assertEqual([v['source_definition_member_ordinal'] for v in images],[2,7,9,10]);self.assertEqual([v['source_path_original'] for v in images],['images/jp78.png','images/trad.png','images/pwid.png','images/rubyshinkansen.png']);self.assertEqual([(v['source_width_attribute_original'],v['source_height_attribute_original']) for v in images],[('350','78'),('350','74'),('700','64'),('226','272')])
        for v in images:self.assertIsNone(v['source_caption_selector']);self.assertFalse(v['native_image_bytes_or_SHA_verified']);self.assertFalse(v['native_image_permissions_inferred_from_document_grant']);self.assertFalse(v['image_fetched_embedded_rendered_or_executed']);self.assertFalse(v['source_color_readability_cultural_or_glyph_claims_newly_visually_or_empirically_verified']);self.assertTrue(v['source_image_is_reference_only_not_accepted_native_asset'])
        self.assertNotIn('caption',self.units[1][1]);self.assertTrue(rows('document-contexts.jsonl')[0]['all_four_original_image_captions_are_null_no_caption_elements_in_context'])

    def test_complete_eight_property_fields14_WPT_paths_both_grammars_once_in_primary_gap_outside_training(self):
        prop=rows('source-property-metadata.jsonl')[0];fields=prop['source_property_fields_in_original_order'];self.assertEqual(len(fields),8);self.assertEqual(fields[1]['source_value_after_colon_original'],'\tnormal | [ <<east-asian-variant-values>> || <<east-asian-width-values>> || ruby ]');self.assertIn('\tName: font-variant-east-asian',prop['source_raw_property_definition_original']);self.assertTrue(prop['property_syntax_metadata_not_original_training_prose']);w=rows('source-WPT-provenance.jsonl')[0];self.assertEqual(len(w['source_WPT_paths_in_original_order']),14);self.assertTrue(w['source_WPT_paths_are_provenance_not_tests_executed']);gap=unpack('primary-excluded-source-gaps.jsonl','gap_columns','source_gap_rows_in_original_order')[0];grammar=rows('source-primary-grammar-references.jsonl');self.assertEqual(len(grammar),2)
        for v in grammar:self.assertIn(self.text[v['unicode_start']:v['unicode_end']],gap['source_raw_gap_original']);self.assertEqual(v['primary_source_gap_ordinal'],1);self.assertFalse(v['raw_content_duplicated_in_this_reference']);self.assertEqual(v['primary_raw_file'],'primary-excluded-source-gaps.jsonl');self.assertTrue(v['source_grammar_is_inert_provenance_not_executed_or_training_prose'])
        self.assertFalse(gap['training_prose']);self.assertNotIn('<pre>',self.units[1][1]);self.assertNotIn('<wpt>',self.units[1][1]);self.assertIn('&lt;east-asian-width-values&gt;',gap['source_raw_gap_original'])

    def test_bounded48831_bytes3194_raw3499_envelope_one_association_two_occurrences_no_native_votes_or_whole_task_completion(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),48831);self.assertLessEqual(48831,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(3194,3499));self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),2)
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertFalse(rows('document-contexts.jsonl')[0]['whole_Fonts_document_or_continuous_task_completed'])

    def test_unapproved_markup_end_tag_repairs_execution_attributes_comments_and_old_corpus_omission_rejected(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<p onclick="x">x</p>','<img src="x">','<dfn title="other">x</dfn>','<div class="caption">x</div>','<!-- execute -->','</dt>','</img>'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_actual_read_only_repeat_prior_corpus_source_NOTICE_scripts_output_hash_mtime_and_exact_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_feature_values_syntax.py',ROOT/'scripts/validate_w3c_css_fonts_feature_values_syntax.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete East Asian context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted East Asian handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_lost_font_context_ruby_limits_entity_missing_tag_repairs_image_rights_or_vote_claims_rejected(self):
        def change(old,new):return lambda r:r[0]['mandatory_complete_original_segments'][1].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][1]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change('by the context for which a given font was designed.','universally.')),('original-knowledge.jsonl',change('there is no associated font scaling','there is associated font scaling')),('original-knowledge.jsonl',change('or other change that affects line layout.','and line layout is changed.')),('original-knowledge.jsonl',lambda r:r[0].update(source_readability_red_text_stroke_cultural_or_glyph_claims_newly_verified=True)),('source-value-definition-relations.jsonl',lambda r:r[0]['source_definition_member_rows_in_original_order'][5].__setitem__(r[0]['member_columns'].index('source_explicit_dd_end_count'),1)),('source-value-definition-relations.jsonl',lambda r:r[0]['source_definition_member_rows_in_original_order'][9].__setitem__(r[0]['member_columns'].index('source_feature_tag_token_original'),'ruby')),('reference-only-image-context.jsonl',lambda r:r[0].update(source_caption_selector={})),('reference-only-image-context.jsonl',lambda r:r[0].update(native_image_permissions_inferred_from_document_grant=True)),('primary-excluded-source-gaps.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('source-primary-grammar-references.jsonl',lambda r:r[0].update(raw_content_duplicated_in_this_reference=True)),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][1][1].pop()),('source-WPT-provenance.jsonl',lambda r:r[0].update(source_WPT_paths_are_provenance_not_tests_executed=False)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(source_explicit_dt_end_tags=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=134),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
