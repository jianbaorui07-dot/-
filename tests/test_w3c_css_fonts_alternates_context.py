"""Complete alternates name/index scope, undefined behavior, literal types and semantic limits."""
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
import distill_w3c_css_fonts_alternates_context as producer
import validate_w3c_css_fonts_alternates_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def unpack(name,columns,values):
    g=rows(name)[0];return [dict(zip(g[columns],r)) for r in g[values]]


class AlternatesContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/numeric-context-001',cls.verified)

    def test_all132_prior_original_files2185_records73_ranges_fixed_source_grant_full_NOTICE_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(132,2185,73));self.assertTrue(v['full_font_specific_scope_undefined_computed_vs_glyph_fallback_range_generic_exclusion_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_one_three_span_association_eight_complete_values_literal_function_hash_syntax_and_original_endings(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);self.assertEqual(len(k[0]['mandatory_complete_original_segments']),3);values=unpack('source-alternates-definition-members.jsonl','source_definition_columns','source_definition_rows_in_original_order');self.assertEqual(values,self.p['source_alternates_definition_members']);self.assertEqual([v['source_value_original'] for v in values],['normal','historical-forms','stylistic(<<font-feature-value-name>>)','styleset(<<font-feature-value-name>>#)','character-variant(<<font-feature-value-name>>#)','swash(<<font-feature-value-name>>)','ornaments(<<font-feature-value-name>>)','annotation(<<font-feature-value-name>>)']);self.assertTrue(all(v['source_explicit_dt_end_tag_present'] is False and v['source_explicit_dd_end_tag_present'] is True for v in values));self.assertIn('normal!!font-variant-alternates',values[0]['source_dfn_attributes_original']);self.assertFalse(k[0]['human_preference_vote'])

    def test_both_complete_glyph_control_and_font_specific_family_index_custom_name_paragraphs(self):
        plain=self.units[0][2]
        for v in ('a variety of alternate glyphs in addition to the default glyph','How many alternates are available and what they represent is font-specific','marked font specific','a specific font family or set of families','associate a font-specific numeric <<font-feature-index>> with a custom <<font-feature-value-name>>','select specific alternates:'):
            self.assertIn(v,plain)
        self.assertIn('<dfn>font specific</dfn>',self.units[0][1])

    def test_full_undefined_family_or_feature_type_name_computed_same_but_ignored_for_glyph_choice(self):
        self.assertEqual(self.units[1][2],'When a particular <<font-feature-value-name>> has not been defined for a given family or for a particular feature type, the computed value must be the same as if it had been defined. However, property values that contain these undefined <<font-feature-value-name>> identifiers must be ignored when choosing glyphs.')

    def test_full_family_fallback_out_of_range_and_never_generic_family_scope(self):
        for v in ('ignored if fallback occurs, since the font family name would be different.','If a given value is outside the range supported by a given font, the value is ignored.','These values never apply to generic font families.'):
            self.assertIn(v,self.units[2][2])

    def test_all_feature_tags_exact_ss01_ss20_cv01_cv99_ranges_and_font_specific_arguments(self):
        plain=self.units[2][2]
        for v in ('None of the features listed below are enabled.','hist','salt <<font-feature-index>>','ss<<font-feature-index>>','ss01 through ss20','cv<<font-feature-index>>','cv01 through cv99','swsh <<font-feature-index>>, cswh <<font-feature-index>>','ornm <<font-feature-index>>','nalt <<font-feature-index>>'):
            self.assertIn(v,plain)

    def test_whole_ornament_semantic_warning_Unicode_exception_bullet_U2022_recommendation_not_new_vote_or_empirical_rule(self):
        plain=self.units[2][2]
        for v in ('displaying arbitrary characters (e.g., alphanumerics) as ornaments is poor practice as it distorts the semantics of the data.','Font designers are encouraged to encode all ornaments (except those explicitly encoded in the Unicode Dingbats blocks, etc.)','alternates for the bullet character (U+2022)',"select the desired glyph using ''ornaments()''."):
            self.assertIn(v,plain)
        k=rows('original-knowledge.jsonl')[0];self.assertFalse(k['source_ornament_semantic_recommendation_is_new_vote_or_universal_empirical_rule']);self.assertFalse(k['universal_aesthetic_rule'])

    def test_six_source_only_image_member_associations_all_null_captions_string_dimensions_no_native_rights(self):
        images=unpack('reference-only-image-contexts.jsonl','image_columns','source_image_rows_in_original_order');self.assertEqual([v['source_definition_ordinal'] for v in images],[2,3,4,6,7,8]);self.assertTrue(all(v['source_caption_selector'] is None for v in images));self.assertEqual([(v['source_path_original'],v['source_width_attribute_original'],v['source_height_attribute_original']) for v in images],[('images/hist.png','380','65'),('images/salt.png','300','58'),('images/ssnn.png','700','76'),('images/swsh.png','380','64'),('images/ornm.png','350','45'),('images/nalt.png','350','62')])
        for v in images:
            self.assertEqual(self.text[v['unicode_start']:v['unicode_end']],v['source_image_tag_original']);self.assertNotIn(v['source_alt_original'],self.units[2][2]);self.assertTrue(v['source_image_is_reference_only_not_accepted_native_asset']);self.assertFalse(v['native_image_bytes_or_SHA_verified']);self.assertFalse(v['image_fetched_embedded_rendered_or_executed']);self.assertFalse(v['native_image_permissions_inferred_from_document_grant']);self.assertFalse(v['source_image_is_new_vote_or_current_visual_grounding'])

    def test_all84_original_events17_literal_type_tokens_global_offsets_not_HTML_tags_or_executed_functions(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];events=[]
        for oid,values in g['source_occurrence_event_groups_in_original_order']:events.extend(dict(zip(g['event_columns'],v)) for v in values)
        self.assertEqual(len(events),84);self.assertEqual(sum(v['tag_original']=='dt' and v['event_kind']=='end_tag' for v in events),0);self.assertEqual(sum(v['tag_original']=='dd' and v['event_kind']=='end_tag' for v in events),8);self.assertEqual(sum(raw.count(token) for _,raw,_,_ in self.units for token in producer.LITERALS),17);self.assertFalse(any(v['tag_original'].startswith('font-feature-') for v in events))
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_bounded57118_payload4721_raw6791_envelope_multiline_Value_seven_lines_six_continuations_grammar_CSS_WPT_gaps(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),57118);self.assertLessEqual(57118,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(4721,6791));props=rows('source-property-metadata.jsonl')[0]['field_blocks'];self.assertEqual(len(props),8);self.assertEqual((props[1]['source_field_original'],len(props[1]['source_raw_field_lines_original'])),('Value',7));self.assertEqual(m['counts']['source_Value_continuation_lines'],6);gr=rows('source-grammar-provenance.jsonl');self.assertEqual(len(gr),2);self.assertIn('<<integer>>',gr[0]['source_raw_grammar_original']);self.assertIn('<<ident>>',gr[1]['source_raw_grammar_original']);css=rows('source-CSS-example-provenance.jsonl');self.assertEqual(len(css),2);self.assertTrue(css[0]['source_raw_CSS_original'].startswith('\t<pre class=example  id="ex-noble-script">'));self.assertIn('swishy: 1; flowing: 2;',css[0]['source_raw_CSS_original']);self.assertIn('swash(unknown-value)',css[1]['source_raw_CSS_original']);self.assertEqual(len(rows('source-WPT-provenance.jsonl')[0]['source_raw_WPT_metadata_original'].splitlines()[1:-1]),24);self.assertEqual(len(unpack('excluded-source-gap-provenance.jsonl','gap_columns','source_gap_rows_in_original_order')),3);self.assertNotIn('<pre ',(OUTPUT/'original-knowledge.jsonl').read_text())

    def test_rejects_execution_unknown_literal_types_synthetic_endings_new_attributes_and_old_corpus_omission(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<dfn onclick="x">x</dfn>','<<unapproved-type>>','</dt>','</img>','<!-- execute -->'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        with self.assertRaises(ValueError):producer.prior.parse_rich(self.units[2][1],0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_read_only_repeat_preserves_source_outputs_scripts_NOTICE_hash_times_and_latest_exact_plan_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_numeric_context.py',ROOT/'scripts/validate_w3c_css_fonts_numeric_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact whole alternates context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted alternates handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_missing_inverted_scope_computed_behavior_index_ranges_semantics_literals_Value_images_or_rights_rejected(self):
        def change_segment(index,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][index].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][index]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change_segment(1,'computed value must be the same','computed value must differ')),('original-knowledge.jsonl',change_segment(1,'must be ignored when choosing glyphs','must be applied when choosing glyphs')),('original-knowledge.jsonl',change_segment(2,'never apply to generic font families','apply to generic font families')),('original-knowledge.jsonl',change_segment(2,'ss20','ss99')),('original-knowledge.jsonl',change_segment(2,'Unicode Dingbats blocks, etc.','')),('original-knowledge.jsonl',change_segment(2,'U+2022','U+0020')),('original-knowledge.jsonl',lambda r:r[0].update(source_ornament_semantic_recommendation_is_new_vote_or_universal_empirical_rule=True)),('source-alternates-definition-members.jsonl',lambda r:r[0]['source_definition_rows_in_original_order'].pop()),('reference-only-image-contexts.jsonl',lambda r:r[0]['source_image_rows_in_original_order'].pop()),('source-property-metadata.jsonl',lambda r:r[0]['field_blocks'][1]['source_raw_field_lines_original'].pop()),('source-CSS-example-provenance.jsonl',lambda r:r[0].update(source_CSS_is_inert_provenance_not_executed_or_training_prose=False)),('source-grammar-provenance.jsonl',lambda r:r.pop()),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][2][1].pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(source_explicit_dt_end_tags=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=131),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=6),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
