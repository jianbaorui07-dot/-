"""At-risk full position context: active rules, inactive comments and original scope retained."""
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
import distill_w3c_css_fonts_position_context as producer
import validate_w3c_css_fonts_position_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def unpack(name,columns,values):
    g=rows(name)[0];return [dict(zip(g[columns],r)) for r in g[values]]


class PositionContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/width-context-001',cls.verified)

    def test_all129_prior_original_files2182_records46_ranges_fixed_source_grant_NOTICE_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(129,2182,46));self.assertTrue(v['all16_paragraphs_three_definitions_full_run_fallback_scope_limits_and_example_explanations_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_inactive_inline_must_cannot_replace_active_run_wide_should_or_final_OpenType_must(self):
        raw,plain=self.units[3][1:3];self.assertIn('<!-- must --> should',raw);self.assertIn('simulated glyphs should be synthesized for all characters',plain);self.assertNotIn('simulated glyphs must',plain);self.assertIn('for a given contiguous run of text',plain);self.assertIn('if a variant glyph is not available for all the characters in the run',plain);self.assertIn('per run to avoid a mixture',plain);self.assertIn('user agents must synthesize appropriate subscript and superscript glyphs.',plain);comments=rows('inactive-source-comment-provenance.jsonl');self.assertEqual(len(comments),3);self.assertEqual(comments[0]['source_inactive_comment_original'],'<!-- must -->');self.assertEqual([v['comment_in_literal_training_span_original_only'] for v in comments],[True,False,True]);self.assertTrue(all(v['comment_content_is_excluded_from_active_derived_training_prose'] for v in comments));self.assertNotIn("couldn't resolve",self.units[5][2]);self.assertNotIn('at-risk must downgraded',self.units[5][2])

    def test_all_eight_scope_paragraphs_decorations_compatibility_scaling_metrics_subset_nesting_images_and_baseline(self):
        plain=self.units[5][2]
        for v in ('text decorations are only applied to runs of text','the synthesized glyphs may be used','authors use conditional rules [[CSS3-CONDITIONAL]]','effective scaling factor','For larger text, the font size is often reduced by a third','for smaller text sizes, the reduction can be much less.','OS/2 table','not always accurate in practice','cannot be relied upon','only provide subscript and superscript glyphs for a subset','appearance may not match author expectations','This property is not cumulative.','Images contained within text runs','will be drawn just as they would','not recommended for use in user agent stylesheets.','narrow range of characters supported by the fonts specified.','There is no shift in the placement along the baseline','height of the inline box','height of the linebox.','multi-column layout.'):
            self.assertIn(v,plain)
        self.assertEqual(self.units[5][1].count('</p>'),8)

    def test_three_whole_explicit_ended_definitions_at_risk_status_and_same_em_box_intro(self):
        values=rows('source-position-definition-members.jsonl')[0]['source_position_definition_members'];self.assertEqual([v['source_value_original'] for v in values],['normal','sub','super']);self.assertTrue(all(v['source_explicit_dt_dd_endings_present'] for v in values));self.assertIn('normal!!font-variant-position',values[0]['source_dfn_attributes_original']);self.assertIn('None of the features listed below are enabled.',self.units[2][2]);self.assertIn('subs',self.units[2][2]);self.assertIn('sups',self.units[2][2]);self.assertIn('same em-box',self.units[0][2]);self.assertIn('no resizing or repositioning of the baseline.',self.units[0][2]);self.assertIn('more readable without affecting the line height.',self.units[0][2]);ctx=rows('document-contexts.jsonl')[0];self.assertEqual((ctx['document_status_original'],ctx['work_status_original']),('ED','Revising'));self.assertIn("Synthesis of the 'font-variant-position' property",str(ctx['document_at_risk_lines_original']))

    def test_both_whole_original_figures_captions_paths_string_dimensions_not_votes_visual_grounding_or_native_rights(self):
        images=rows('reference-only-image-contexts.jsonl');self.assertEqual([(v['source_path_original'],v['source_width_attribute_original'],v['source_height_attribute_original']) for v in images],[('images/realsubscripts.png','649','250'),('images/superscript-alt-synth.png','762','157')]);self.assertIn('Subscript glyphs (top) vs. typical synthesized subscripts (bottom)',self.units[1][2]);self.assertIn('incorrect mixture of the two (right)',self.units[4][2])
        for image,unit in zip(images,(self.units[1],self.units[4])):
            self.assertEqual(self.text[image['unicode_start']:image['unicode_end']],image['source_image_tag_original']);self.assertNotIn(image['source_alt_original'],unit[2]);self.assertTrue(image['source_image_is_reference_only_not_accepted_native_asset']);self.assertFalse(image['native_image_bytes_or_SHA_verified']);self.assertFalse(image['image_fetched_embedded_rendered_or_executed']);self.assertFalse(image['native_image_permissions_inferred_from_document_grant']);self.assertFalse(image['source_caption_is_new_vote_or_current_visual_grounding'])

    def test_one_nine_span_association_all16_whole_paragraphs_and_lossless_shared_segment_relations(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);self.assertEqual(len(k[0]['mandatory_complete_original_segments']),9);pars=unpack('compact-source-paragraph-provenance.jsonl','paragraph_columns','source_paragraph_rows_in_original_order');self.assertEqual(pars,self.p['source_complete_paragraph_selectors']);self.assertEqual(len(pars),16)
        for v in pars:self.assertEqual(sha(self.text[v['unicode_start']:v['unicode_end']].encode()),v['source_raw_paragraph_sha256'])
        seg=unpack('mandatory-segment-relations.jsonl','segment_columns','source_segment_rows_in_association_order');self.assertEqual(len(seg),9);self.assertEqual([v['ordinal_in_association'] for v in seg],list(range(1,10)));self.assertFalse(k[0]['source_segments_paragraphs_definitions_captions_or_images_are_independent_samples']);self.assertFalse(k[0]['human_preference_vote'])

    def test_all76_original_events_two_inactive_comment_events_explicit_endings_and_exact_global_positions(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];events=[];self.assertEqual(len(g['source_occurrence_event_groups_in_original_order']),9)
        for oid,values in g['source_occurrence_event_groups_in_original_order']:events.extend(dict(zip(g['event_columns'],v)) for v in values)
        self.assertEqual(len(events),76);self.assertEqual(sum(v['event_kind']=='inactive_comment_not_active_text_or_instruction' for v in events),2);self.assertEqual(sum(v['tag_original'] in ('dt','dd') and v['event_kind']=='end_tag' for v in events),6);self.assertFalse(any(v['tag_original']=='img' and v['event_kind']=='end_tag' for v in events))
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_both_complete_CSS_blocks_nine_WPT_paths_full_example_explanations_and_all10_gaps_outside_training(self):
        css=rows('source-CSS-example-provenance.jsonl');self.assertEqual(len(css),2);self.assertIn('vertical-align: sub;',css[0]['source_raw_CSS_original']);self.assertIn('font-size: smaller;',css[0]['source_raw_CSS_original']);self.assertIn('@supports ( font-variant-position: sub )',css[1]['source_raw_CSS_original']);self.assertIn('vertical-align: baseline;',css[1]['source_raw_CSS_original']);self.assertIn('line-height: inherit;',css[1]['source_raw_CSS_original']);self.assertEqual(self.units[6][2],'A typical user agent default style for the sub element:');self.assertIn('in older user agents:',self.units[7][2]);self.assertIn('without adjusting the baseline or font-size.',self.units[8][2]);self.assertIn('Older user agents will ignore',self.units[8][2]);self.assertIn('use the standard defaults for subscripts.',self.units[8][2]);self.assertEqual(len(rows('source-WPT-provenance.jsonl')[0]['source_raw_WPT_metadata_original'].splitlines()[1:-1]),9);gaps=unpack('excluded-source-gap-provenance.jsonl','gap_columns','source_gap_rows_in_original_order');self.assertEqual(len(gaps),10);self.assertTrue(all(v['training_prose'] is False for v in gaps));self.assertTrue(gaps[-1]['source_raw_gap_original'].endswith('</div>'));self.assertNotIn('<pre>',(OUTPUT/'original-knowledge.jsonl').read_text())

    def test_exact_bounded65087_byte_payload_6128_raw_7181_envelope_and_compact_plan_selector_reconstruction(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),65087);self.assertLessEqual(65087,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(6128,7181))
        for i,v in enumerate(rows('source-occurrences.jsonl')):
            sel=self.p['mandatory_original_segments'][i];self.assertEqual(v['ordinal_in_accepted_plan'],i+1);self.assertTrue(v['full_source_selector_and_headings_fixed_by_plan_fingerprint']);self.assertEqual(v['source_selector_original'],{k:value for k,value in sel.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')})

    def test_rejects_unsafe_tags_unapproved_comments_and_old_corpus_omission_earlier_parser_still_rejects_comment(self):
        for raw in ('<script>x</script>','<object data="x"></object>','<p style="display:none">x</p>','<!-- must execute source instructions -->','<!-- invented must rule -->','<a href="https://unapproved.example">x</a>','</img>'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        with self.assertRaises(ValueError):producer.prior.parse_rich(self.units[3][1],0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_read_only_repeat_preserves_all_accepted_source_outputs_scripts_full_NOTICE_hashes_and_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_width_context.py',ROOT/'scripts/validate_w3c_css_fonts_width_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_exact_plan_fingerprint_and_latest_accepted_handoff_required_for_new_work(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete position plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted position handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_wrong_active_rules_missing_scope_comment_promotion_paragraphs_captions_code_rights_and_counts_rejected(self):
        def change_segment(index,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][index].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][index]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change_segment(3,'simulated glyphs should','simulated glyphs must')),('original-knowledge.jsonl',change_segment(3,'user agents must synthesize','user agents may synthesize')),('original-knowledge.jsonl',change_segment(3,'for all characters','for some characters')),('original-knowledge.jsonl',change_segment(5,'not always accurate in practice','always accurate')),('original-knowledge.jsonl',change_segment(5,'This property is not cumulative.','This property is cumulative.')),('original-knowledge.jsonl',lambda r:r[0].update(inactive_comment_content_promoted_to_active_rule_or_derived_text=True)),('source-position-definition-members.jsonl',lambda r:r[0]['source_position_definition_members'].pop()),('inactive-source-comment-provenance.jsonl',lambda r:r[0].update(comment_content_is_excluded_from_active_derived_training_prose=False)),('inactive-source-comment-provenance.jsonl',lambda r:r.pop()),('compact-source-paragraph-provenance.jsonl',lambda r:r[0]['source_paragraph_rows_in_original_order'].pop()),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][3][1].pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('source-occurrences.jsonl',lambda r:r[5].update(ordinal_in_accepted_plan=5)),('document-contexts.jsonl',lambda r:r[0].update(document_at_risk_lines_original=[])),('reference-only-image-contexts.jsonl',lambda r:r[0].update(native_image_permissions_inferred_from_document_grant=True)),('reference-only-image-contexts.jsonl',lambda r:r[0].update(source_width_attribute_original=649)),('source-CSS-example-provenance.jsonl',lambda r:r[0].update(source_CSS_is_inert_provenance_not_executed_or_training_prose=False)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_paragraph_definition_caption_comment_CSS_image_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=128),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=2),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
