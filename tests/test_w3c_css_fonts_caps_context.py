"""Whole caps rules, original malformed p/source typo and explicit external quotation hold."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import distill_w3c_css_fonts_caps_context as producer
import validate_w3c_css_fonts_caps_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def unpack(name,columns,values):
    g=rows(name)[0];return [dict(zip(g[columns],r)) for r in g[values]]


class CapsContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/position-context-001',cls.verified)

    def test_all130_original_files2183_records55_ranges_actual_fixed_source_grant_NOTICE_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(130,2183,55));self.assertTrue(v['all_seven_values_availability_fallback_feature_settings_caseless_and_casing_rules_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_one_ten_span_association_all_seven_values_and_exact_feature_tags_implicit_dt_explicit_dd(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);self.assertEqual(len(k[0]['mandatory_complete_original_segments']),10);values=unpack('source-caps-definition-members.jsonl','source_definition_columns','source_definition_rows_in_original_order');self.assertEqual(values,self.p['source_caps_definition_members']);self.assertEqual([v['source_value_original'] for v in values],['normal','small-caps','all-small-caps','petite-caps','all-petite-caps','unicase','titling-caps']);self.assertTrue(all(v['source_explicit_dt_end_tag_present'] is False and v['source_explicit_dd_end_tag_present'] is True for v in values))
        for v in ('smcp','c2sc, smcp','pcap','c2pc, pcap','unic','titl','uppercase letters but are reduced to the size of lowercase letters','they can appear too strong.'):
            self.assertIn(v,self.units[1][2])
        self.assertFalse(k[0]['human_preference_vote'])

    def test_whole_optional_per_script_not_per_character_availability_and_CSS21_small_caps_fallback(self):
        plain=self.units[2][2]
        for v in ('whether a given feature is defined or not in the feature list of the font.','optionally decide this on a per-script basis','should explicitly not decide this on a per-character basis.','Some fonts may only support a subset or none','backwards compatibility with CSS 2.1',"if ''small-caps'' or ''all-small-caps'' is specified but small-caps glyphs are not available",'user agents should simulate a small-caps font','replacing the glyphs for both upper and lowercase letters'):
            self.assertIn(v,plain)
        self.assertEqual(self.units[2][1].count('</p>'),2)

    def test_actual_malformed_two_open_p_no_end_source_unchanged_no_synthetic_DOM_repair(self):
        raw,plain=self.units[4][1:3];self.assertEqual(raw.count('<p>'),2);self.assertEqual(raw.count('</p>'),0);self.assertTrue(raw.endswith('(unlike CSS Fonts 3).<p>'));self.assertEqual(plain,"The 'font-feature-settings' property also affects the decision of whether or not to use a simulated small-caps font (unlike CSS Fonts 3).");v=rows('literal-malformed-p-provenance.jsonl')[0];self.assertEqual(v['literal_original_boundary_tokens'],['<p>','<p>']);self.assertFalse(v['source_malformed_boundary_repaired']);self.assertFalse(v['synthetic_end_tag_inserted_or_DOM_scope_inferred'])

    def test_both_font_support_outcomes_feature_settings_zero_non_quote_CSS_and_caseless_no_synthesis_rule(self):
        self.assertEqual(self.units[5][2],"For fonts which don't support small caps, both #example1 and #example2 should be rendered with synthesized small caps. However, for fonts which do support small caps, #example1 should be rendered with native small caps, while #example2 should be rendered without any small-caps (native or synthesized).");self.assertIn('a font may provide alternate glyphs for caseless characters',self.units[6][2]);self.assertIn('must not attempt to simulate alternates for codepoints which are considered caseless.',self.units[6][2]);css=rows('source-CSS-example-provenance.jsonl');self.assertEqual(len(css),1);self.assertIn("font-feature-settings: 'smcp' 0;",css[0]['source_raw_CSS_original']);self.assertTrue(css[0]['source_CSS_is_inert_provenance_not_executed_or_training_prose']);self.assertNotIn('<pre>',(OUTPUT/'original-knowledge.jsonl').read_text())

    def test_all_petite_unicase_titling_case_script_casing_transform_and_last_resort_rules_with_original_typo(self):
        plain=self.units[8][2]
        for v in ("If either ''petite-caps'' or ''all-petite-caps''' is specified for a font that doesn't support these features", "''small-caps'' or ''all-small-caps'', respectively",'only to lowercased uppercase letters.',"If ''titling-caps'' is specified with a font that does not support this feature, this property has no visible effect.",'for scripts that lack uppercase and lowercase letters',"''all-petite-caps'' and ''unicase'' have no visible effect.",'casing transformations must match those used for',"'text-transform'",'As a last resort, unscaled uppercase letter glyphs in a normal font may replace glyphs in a small-caps font'):
            self.assertIn(v,plain)
        self.assertEqual(self.units[8][1].count('</p>'),3);self.assertIn("''all-petite-caps'''",self.units[8][1])

    def test_four_reference_only_images_null_class_string_dimensions_and_three_whole_original_captions_not_votes(self):
        images=unpack('reference-only-image-contexts.jsonl','image_columns','source_image_rows_in_original_order');self.assertEqual([v['source_class_attribute_original'] for v in images],[None,'hires','hires','hires']);self.assertEqual([v['source_segment_ordinal'] for v in images],[2,4,8,10]);self.assertEqual([(v['source_path_original'],v['source_width_attribute_original'],v['source_height_attribute_original']) for v in images],[('images/smcp.png','300','65'),('images/synthetic-vs-real-small-caps.png','512','116'),('images/small-capitals-variations.png','418','317'),('images/acronym-laden-text.png','596','325')])
        for v in images:
            self.assertEqual(self.text[v['unicode_start']:v['unicode_end']],v['source_image_tag_original']);self.assertNotIn(v['source_alt_original'],self.units[v['source_segment_ordinal']-1][2]);self.assertTrue(v['source_image_is_reference_only_not_accepted_native_asset']);self.assertFalse(v['native_image_bytes_or_SHA_verified']);self.assertFalse(v['image_fetched_embedded_rendered_or_executed']);self.assertFalse(v['native_image_permissions_inferred_from_document_grant']);self.assertFalse(v['source_caption_or_image_is_new_vote_or_current_visual_grounding'])
        caps=rows('source-caption-relations.jsonl');self.assertEqual(len(caps),3);self.assertIn('Using small capitals to improve readability in acronym-laden text',caps[-1]['source_caption_original']);self.assertTrue(all(v['source_caption_is_independent_sample_new_vote_or_current_visual_review'] is False for v in caps))

    def test_all87_original_events_keep_malformed_p_implicit_dt_explicit_dd_inert_styles_and_exact_global_positions(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];events=[]
        for oid,values in g['source_occurrence_event_groups_in_original_order']:events.extend(dict(zip(g['event_columns'],v)) for v in values)
        self.assertEqual(len(events),87);self.assertEqual(sum(v['tag_original']=='dt' and v['event_kind']=='end_tag' for v in events),0);self.assertEqual(sum(v['tag_original']=='dd' and v['event_kind']=='end_tag' for v in events),7);self.assertFalse(any(v['tag_original']=='img' and v['event_kind']=='end_tag' for v in events));styles=[dict(v['source_attributes_as_inert_data'])['style'] for v in events if 'style' in dict(v['source_attributes_as_inert_data'])];self.assertEqual(styles,['padding: 0; margin: auto;']*3)
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_external_message_example_only_source_range_hash_reference_held_no_copied_quote_or_permission(self):
        hold=rows('held-external-quote-context.jsonl')[0];self.assertTrue(hold['held_example_is_not_a_training_sample']);self.assertFalse(hold['held_external_example_text_or_code_copied_to_training_or_provenance_payload']);self.assertFalse(hold['external_message_quotation_permission_inferred_from_document_grant']);self.assertFalse(hold['upstream_message_or_image_downloaded']);raw=self.text[hold['unicode_start']:hold['unicode_end']];self.assertEqual(sha(raw.encode()),hold['source_raw_held_example_sha256']);quote=re.search(r'<a [^>]*>([^<]+)</a>',raw).group(1)
        for f in OUTPUT.iterdir():self.assertNotIn(quote,f.read_text())
        self.assertFalse(rows('document-contexts.jsonl')[0]['whole_section_with_held_external_example_or_continuous_task_completed'])

    def test_bounded64922_byte_payload5428_raw6426_envelope_tab_Value_blank_line_WPT_and_all10_gaps(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),64922);self.assertLessEqual(64922,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(5428,6426));prop=rows('source-property-metadata.jsonl')[0];self.assertEqual(len(prop['fields']),8);self.assertIn('\n\n\tValue:\t',prop['source_raw_property_metadata_original']);self.assertEqual(len(rows('source-WPT-provenance.jsonl')[0]['source_raw_WPT_metadata_original'].splitlines()[1:-1]),14);self.assertEqual(len(unpack('excluded-source-gap-provenance.jsonl','gap_columns','source_gap_rows_in_original_order')),10)

    def test_rejects_execution_changed_style_unapproved_links_synthetic_endings_and_old_corpus_omission(self):
        for raw in ('<script>x</script>','<style>p{display:none}</style>','<p style="color:red">x</p>','<div class="figure" style="padding: 0; margin: auto; background: url(x)"></div>','<a href="https://unapproved.example">x</a>','</dt>','</img>','<!-- execute -->'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        with self.assertRaises(ValueError):producer.prior.parse_rich(self.units[1][1],0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_read_only_repeat_source_outputs_scripts_NOTICE_times_and_latest_exact_plan_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_position_context.py',ROOT/'scripts/validate_w3c_css_fonts_position_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete caps rule plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted caps handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_missing_or_changed_conditions_repaired_markup_styles_null_class_external_hold_rights_and_counts_rejected(self):
        def change_segment(index,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][index].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][index]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change_segment(2,'not decide this on a per-character basis','decide this on a per-character basis')),('original-knowledge.jsonl',change_segment(5,'without any small-caps (native or synthesized)','with synthesized small-caps')),('original-knowledge.jsonl',change_segment(6,'must not attempt to simulate','may simulate')),('original-knowledge.jsonl',change_segment(8,"''all-petite-caps'''","''all-petite-caps''")),('original-knowledge.jsonl',lambda r:r[0].update(source_malformed_p_boundary_repaired_or_DOM_scope_inferred=True)),('source-caps-definition-members.jsonl',lambda r:r[0]['source_definition_rows_in_original_order'].pop()),('literal-malformed-p-provenance.jsonl',lambda r:r[0].update(source_explicit_p_end_tag_count=1)),('reference-only-image-contexts.jsonl',lambda r:r[0]['source_image_rows_in_original_order'].pop()),('held-external-quote-context.jsonl',lambda r:r[0].update(external_message_quotation_permission_inferred_from_document_grant=True)),('held-external-quote-context.jsonl',lambda r:r[0].update(held_external_example_text_or_code_copied_to_training_or_provenance_payload=True)),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][4][1].pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('source-caption-relations.jsonl',lambda r:r[0].update(source_caption_is_independent_sample_new_vote_or_current_visual_review=True)),('source-CSS-example-provenance.jsonl',lambda r:r[0].update(source_CSS_is_inert_provenance_not_executed_or_training_prose=False)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(source_explicit_dt_end_tags=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=129),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=4),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
