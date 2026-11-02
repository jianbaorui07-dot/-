"""Complete axis rules and literal animation wording; old optical evidence stays immutable."""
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
import distill_w3c_css_fonts_variation_settings as producer
import validate_w3c_css_fonts_variation_settings as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class VariationSettingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/precedence-examples-context-001',cls.verified)
        cls.plain=cls.units[0][2]

    def test_complete141_files2194_records121_ranges_fixed_source_grant_NOTICE_independent_body(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(141,2194,121));self.assertTrue(v['entire_whole_body_all_axis_rules_four_rows_twelve_cells_and_all_animation_conditions_verified']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_complete_four_rows_twelve_cells_with_present_axis_and_slnt_or_ital_value_notes_and_implicit_ends(self):
        t=rows('complete-source-axis-replacement-relations.jsonl')[0];rs=[dict(zip(t['source_row_columns'],r)) for r in t['source_replacement_rows_in_original_order']];self.assertEqual([r['source_axis_tag_tokens_in_original_order'] for r in rs],[['wght'],['wdth'],['slnt','ital'],['opsz']]);self.assertEqual(sum(r['source_cell_count'] for r in rs),12);self.assertFalse(any(r['source_explicit_empty_note_cell'] for r in rs));self.assertIn('depending on its value.',rs[2]['source_notes_cell_original']);self.assertTrue(all('if one is present.' in rs[i]['source_notes_cell_original'] for i in (0,1,3)));self.assertEqual(t['source_explicit_tr_th_td_end_tag_count'],0);self.assertFalse(t['source_implicit_end_tags_repaired'])
        raw=self.text[t['unicode_start']:t['unicode_end']];self.assertIn(raw,self.units[0][1]);self.assertEqual(sha(raw.encode()),t['source_raw_table_sha256']);self.assertEqual(len(t['source_headers_in_original_order']),3)

    def test_higher_level_rationale_both_reasons_and_selection_fallback_unsupported_only_one_axis_others_remain(self):
        for s in ('Authors should not use','The higher-level properties cascade individually.','Some higher-level properties can be synthesized for fonts that do not support the font variation.','does not affect font selection where a fallback font is to be used, where using font properties for the same axis would have an effect on font selection.','a user agent must not attempt to synthesize fallback behavior based on these axis tags.',"Other axis values within the same CSS 'font-variation-settings' statement are not ignored."):
            self.assertIn(s,self.plain)

    def test_supported_axis_clamp_fractional_negative_and_slnt_opposite_direction_not_feature_index_policy(self):
        for s in ('it will be clamped to the closest value supported by the font.','Values are allowed to be fractional or negative.','positive angle meaning a counter-clockwise slant, the opposite direction to CSS.'):
            self.assertIn(s,self.plain)
        self.assertNotIn('Only non-negative integers',self.plain);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_conditions_fractional_negative_numbers_slnt_direction_or_implicit_tags_repaired'])

    def test_original_normal_tag_case_ascii_map_last_wins_computed_observable_sorted_future_and_all_animation_conditions(self):
        for s in ('case-sensitive','four ASCII','U+20–7E','This deduplication is observable by accessing the computed value of this property.','sorted in ascending order by [=code unit=].','might be added in the future.','the same set of properties appear (in any order).','Because successive duplicate properties are applied instead of prior duplicate properties,','differing number of properties.','animation occurs pairwise between corresponding values','Otherwise, animation is not possible.','at an unspecified time during the animation.'):
            self.assertIn(s,self.plain)
        self.assertIn('<<opentype-tag>>',self.plain)

    def test_apparent_animation_property_mismatch_kept_raw_not_repaired_or_formal_browser_proof(self):
        v=rows('source-animation-property-wording-context.jsonl')[0];self.assertEqual([v[k] for k in ('section_property_original','animation_sentence_property_original')],['font-variation-settings','font-feature-settings']);s=v['source_animation_selector'];raw=self.text[s['unicode_start']:s['unicode_end']];self.assertTrue(raw.startswith('\tAnimating font-variation-settings is possible'));self.assertIn('Two declarations of font-feature-settings can be animated',raw);self.assertTrue(raw.endswith('at an unspecified time during the animation.'));self.assertEqual(sha(raw.encode()),s['source_raw_animation_sha256']);self.assertFalse(v['source_apparent_animation_property_name_mismatch_repaired_or_formal_animation_behavior_verified']);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_rules_or_animation_newly_empirically_visually_or_browser_verified'])

    def test_62_original_markup_events_dictionary_lossless_global_offsets_and_literal_type(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];dictionary=[dict(zip(g['token_dictionary_columns'],r)) for r in g['source_token_dictionary_in_first_occurrence_order']];events=[]
        for _,rs in g['source_occurrence_event_reference_groups_in_original_order']:
            for ordinal,a,b in rs:events.append({**dictionary[ordinal-1],'source_unicode_start':a,'source_unicode_end':b})
        self.assertEqual(len(events),62);self.assertFalse(any(v['event_kind']=='end_tag' and v['tag_original'] in ('li','tr','th','td','thead','tbody') for v in events))
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_property8_WPT7_outside_training_three_high_level_references_and_five_old_ranges_verified_only(self):
        p=rows('source-property-metadata.jsonl')[0];w=rows('source-WPT-provenance.jsonl')[0];self.assertEqual(len(p['source_property_fields_in_original_order']),8);self.assertEqual(len(w['source_WPT_paths_in_original_order']),7);self.assertTrue(p['property_syntax_metadata_not_original_training_prose']);self.assertTrue(w['source_WPT_paths_are_provenance_not_tests_executed']);self.assertLess(w['unicode_end'],self.units[0][0]['unicode_start']);self.assertNotIn('<pre',self.units[0][1]);self.assertNotIn('<wpt',self.units[0][1])
        refs=rows('existing-high-level-knowledge-references.jsonl');self.assertEqual(len(refs),3)
        for v in refs:self.assertEqual(sha((ROOT/v['manifest']).read_bytes()),v['manifest_sha256']);self.assertTrue(v['reference_not_new_original_sample_or_native_asset']);self.assertNotEqual(v['knowledge_sample_id'],rows('original-knowledge.jsonl')[0]['sample_id'])
        reuse=rows('accepted-optical-reuse-evidence.jsonl');self.assertEqual(sum(len(v['source_ranges_already_accepted_original']) for v in reuse),5)
        for v in reuse:self.assertTrue(v['scripts_and_outputs_verified_unchanged_no_build_or_new_sample_count']);self.assertTrue(v['reference_not_new_original_sample_or_native_asset'])

    def test_bounded52740_bytes5254_raw_one_body_one_association_one_occurrence_no_native_votes_or_model(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),52740);self.assertLessEqual(52740,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(5254,5254));self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),1)
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertEqual(m['model_training'],'not_performed')

    def test_unapproved_markup_corpus_omission_rejected_and_actual_readonly_repeat_all_prior_scripts_outputs_mtimes_latest_plan(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<code onclick="x">x</code>','<a href="https://example.com">x</a>','<!-- execute -->','</td>','<<unapproved-type>>'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)
        paths=set(OUTPUT.iterdir())|{ROOT/n for n in self.files}|{ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache']}
        for v in self.p['already_accepted_variation_intro_optical_reuse_evidence']:
            mf=ROOT/v['manifest'];m=read(mf);paths.add(mf);paths.update(mf.parent/e['path'] for e in m['outputs']);paths.update(ROOT/'scripts'/n for n in m['input_fingerprint']['scripts'])
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete variation settings context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted variation settings handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_lost_clamp_others_preserved_fractional_negative_animation_wording_reuse_or_native_claim_rejected(self):
        def change(old,new):return lambda r:r[0]['mandatory_complete_original_segments'][0].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][0]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change('Other axis values within the same CSS','No other axis values within the same CSS')),('original-knowledge.jsonl',change('fractional or negative','non-negative integers')),('original-knowledge.jsonl',change('it will be clamped to the closest value supported by the font.','it will be ignored.')),('original-knowledge.jsonl',change('Two declarations of font-feature-settings','Two declarations of font-variation-settings')),('original-knowledge.jsonl',change('at an unspecified time during the animation.','at the midpoint.')),('original-knowledge.jsonl',lambda r:r[0].update(source_rules_or_animation_newly_empirically_visually_or_browser_verified=True)),('complete-source-axis-replacement-relations.jsonl',lambda r:r[0]['source_replacement_rows_in_original_order'].pop()),('source-animation-property-wording-context.jsonl',lambda r:r[0].update(source_apparent_animation_property_name_mismatch_repaired_or_formal_animation_behavior_verified=True)),('existing-high-level-knowledge-references.jsonl',lambda r:r.pop()),('accepted-optical-reuse-evidence.jsonl',lambda r:r[0].update(scripts_and_outputs_verified_unchanged_no_build_or_new_sample_count=False)),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_reference_groups_in_original_order'][0][1].pop()),('source-WPT-provenance.jsonl',lambda r:r[0].update(source_WPT_paths_are_provenance_not_tests_executed=False)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_axis_table_row_animation_or_reuse_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=140),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
