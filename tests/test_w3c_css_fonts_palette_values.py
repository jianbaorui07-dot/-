"""Original palette values retain all fallback/foreground/interpolation and background conditions."""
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
import distill_w3c_css_fonts_palette_values as producer
import validate_w3c_css_fonts_palette_values as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def gaps():
    v=rows('primary-excluded-source-gaps.jsonl')[0];return [dict(zip(v['gap_columns'],r)) for r in v['source_gap_rows_in_original_order']]


class PaletteValuesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/color-font-intro-context-001',cls.verified);cls.plain=cls.units[1][2]

    def test_complete143_original_files2196_records130_ranges_source_grant_NOTICE_and_independent_whole_palette_context(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(143,2196,130));self.assertTrue(v['whole_five_value_DL_all_normal_color_scheme_foreground_first_background_metadata_fallback_identifier_and_recursive_one_or_more_matching_index_mix_conditions_verified']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_complete_five_value_DL_members_order_full_inline_examples_no_independent_samples_or_implicit_end_repairs(self):
        d=rows('complete-source-DL-reference.jsonl')[0];self.assertEqual([v['source_value_label_original'] for v in d['source_members_in_original_order']],['normal','light','dark','<<palette-identifier>>','<<palette-mix()>>']);self.assertEqual(d['source_explicit_dt_dd_end_tag_count'],0);self.assertFalse(d['source_implicit_end_tags_repaired']);self.assertEqual(self.text[d['unicode_start']:d['unicode_end']],self.units[1][1]);self.assertEqual([v['source_inline_example_id_original'] for v in rows('complete-source-inline-example-references.jsonl')],['ex-FFFF-means-color','ex-normal-is-index-0'])
        for v in d['source_members_in_original_order']:self.assertTrue(v['member_not_independent_training_sample']);self.assertEqual(sha(self.text[v['unicode_start']:v['unicode_end']].encode()),v['source_raw_member_sha256'])

    def test_normal_full_color_scheme_otherwise_default_foreground_COLR_FFFF_usually_CPAL_zero_and_original_odd_quote(self):
        for s in ("If the 'color-scheme' property is set to a value other than ''color-scheme/normal''',",'user-agents should select the first light or dark palette as appropriate.','Otherwise, user-agents display the color font with the default palette or default glyph colorisation.',"when a color font format requires use of the foreground color",'color index 0xFFFF should be rendered according the',"usually means rendering the font with the palette in the font at index 0."):self.assertIn(s,self.plain)
        self.assertFalse(rows('source-odd-quote-scope.jsonl')[0]['source_odd_quotes_repaired_or_formal_CSS_browser_behavior_verified']);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_color_interpolation_or_palette_behavior_newly_empirically_visually_or_browser_verified'])

    def test_both_light_dark_first_marked_background_palettes_and_missing_format_or_mark_fallback_background_not_palette_colors(self):
        for s in ('on a light (close to white) background.','on a dark (close to black) background.'):self.assertIn(s,self.plain)
        self.assertEqual(self.plain.count('the first available palette in the font file marked this way.'),2);self.assertEqual(self.plain.count('If the font file format does not account for this metadata, or no palette in the font is marked this way,'),2);self.assertEqual(self.units[2][2],"Note: The names ''font-palette/light''' and ''font-palette/dark'' describe the background the color palette is usable on, not the colors in the color palette themselves.")

    def test_identifier_absent_rule_fallback_dashed_name_reference_modify_new_and_one_or_more_recursive_mix_matching_indices(self):
        for s in ("If no applicable ''@font-palette-values'' rule is present, this value behaves as ''font-palette/normal''.",'<<palette-identifier>> is parsed as a <<dashed-ident>>.','be a reference to an existing palette already present in the font,','be a modification of an existing palette already present in the font,','or be an entirely new palette.','one or more palette values,','or by another <<palette-mix()>> value.','for each palette color index, between the matching color indices','recursively resolving <<palette-mix()>> functions if needed.','For each palette color, the interpolation follows the rules of the <<color-mix()>> function.','Percentages are normalized according to [[css-color-5#color-mix-percent-norm]].'):self.assertIn(s,self.plain)

    def test_four_primary_gaps_reconstruct5523_envelope_property8fields_equivalence_continuation_case_and_grammar_outside_training(self):
        gs=gaps();self.assertEqual(len(gs),4);parts=[]
        for i,u in enumerate(self.units):parts.extend([gs[i]['source_raw_gap_original'],u[1]])
        parts.append(gs[-1]['source_raw_gap_original']);e=self.p['source_envelope'];self.assertEqual(''.join(parts),self.text[e['unicode_start']:e['unicode_end']]);self.assertEqual(len(''.join(parts).encode()),5523);p=rows('source-property-reference.jsonl')[0];self.assertEqual(len(p['source_property_fields_in_original_order']),8);self.assertEqual(p['source_property_fields_in_original_order'][5]['source_value_after_colon_original'],' N/a');self.assertEqual(p['source_unkeyed_continuation_lines_original'],[{'ordinal_line_in_original_block':9,'source_line_original':'\t\t<<palette-mix()>> must be simplified to a single keyword or identifier if resulting palette is equivalent.'}]);self.assertTrue(p['source_raw_definition_and_continuation_only_in_primary_gap']);self.assertTrue(p['source_property_fields_not_training_prose']);self.assertIn(p['source_unkeyed_continuation_lines_original'][0]['source_line_original'],gs[p['primary_source_gap_ordinal']-1]['source_raw_gap_original']);self.assertTrue(rows('source-grammar-reference.jsonl')[0]['source_raw_grammar_only_in_primary_gap_not_training_or_executed']);self.assertNotIn('<pre',self.units[1][1])

    def test_all55_WPT_paths_and_grammar_only_in_primary_gap_provenance_not_browser_checks_or_executed_instructions(self):
        ws=rows('source-WPT-references.jsonl');self.assertEqual([len(w['source_WPT_paths_in_original_order']) for w in ws],[52,3]);gs=gaps()
        for w in ws:self.assertIn(self.text[w['unicode_start']:w['unicode_end']],gs[w['primary_source_gap_ordinal']-1]['source_raw_gap_original']);self.assertTrue(w['source_WPT_paths_are_provenance_not_tests_executed']);self.assertFalse(w['raw_content_duplicated_in_this_reference'])
        raw=(OUTPUT/'original-knowledge.jsonl').read_text();self.assertNotIn('<wpt>',raw);self.assertNotIn('parsing/palette-mix-invalid.html',raw);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_WPT_grammar_comments_or_instructions_executed_fetched_or_rendered'])

    def test_all38_markup_events_eight_literal_type_occurrences_boolean_attribute_null_and_implicit_dt_dd_ends(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];dictionary=[dict(zip(g['token_dictionary_columns'],r)) for r in g['source_token_dictionary_in_first_occurrence_order']];events=[]
        for _,rs in g['source_occurrence_event_reference_groups_in_original_order']:
            for ordinal,a,b in rs:events.append({**dictionary[ordinal-1],'source_unicode_start':a,'source_unicode_end':b})
        self.assertEqual(len(events),38);self.assertEqual(sum(u[1].count(v) for u in self.units for v in producer.LITERALS),8);self.assertEqual(sum(v['source_attributes_as_inert_data']==[['type',None]] for v in events),2);self.assertFalse(any(v['event_kind']=='end_tag' and v['tag_original'] in ('dt','dd') for v in events))
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))
        for raw in ('<script>x</script>','<dfn onclick="x">x</dfn>','<dl dfn-for="other" dfn-type="value">x</dl>','<dfn type="true">x</dfn>','</dd>','<<unapproved-type>>','<!-- execute -->'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)

    def test_51946_payload3418raw_one_unit_three_occurrences_six_Color4_and_old_rationale_not_new_palette_RGB_font_vote_or_model(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),51946);self.assertLessEqual(51946,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual(m['counts']['source_raw_included_segment_bytes'],3418);self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),3);self.assertEqual(len(rows('existing-Color4-manifest-references.jsonl')),6);v=rows('existing-palette-rationale-reference.jsonl')[0];self.assertEqual(sha((ROOT/v['manifest']).read_bytes()),v['manifest_sha256']);self.assertEqual(read((ROOT/v['manifest']).parent/'original-knowledge.jsonl')['sample_id'],v['knowledge_sample_id']);self.assertTrue(v['reference_not_new_original_sample_or_native_asset']);self.assertNotEqual(v['knowledge_sample_id'],rows('original-knowledge.jsonl')[0]['sample_id'])
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertEqual(m['model_training'],'not_performed')

    def test_actual_readonly_repeat_source_NOTICE_current_prior_corpus_colour_rationale_scripts_outputs_SHA_mtime_exact_handoff(self):
        paths=set(OUTPUT.iterdir())|{ROOT/n for n in self.files}|{ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache']}
        for v in [*self.p['existing_color_original_manifest_references'],self.p['existing_palette_rationale_reference']]:
            mf=ROOT/v['manifest'];m=read(mf);paths.add(mf);paths.update(mf.parent/e['path'] for e in m['outputs']);paths.update(ROOT/'scripts'/n for n in m['input_fingerprint']['scripts'])
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths});verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete palette-values context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted palette-values handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_lost_first_fallback_foreground_usually_one_or_more_recursion_background_quotes_continuation_or_reuse_rejected(self):
        def change(i,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][i].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][i]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change(1,'the first available palette','any available palette')),('original-knowledge.jsonl',change(1,'no palette in the font is marked this way,','the font has a palette,')),('original-knowledge.jsonl',change(1,'when a color font format requires use of the foreground color','for every font')),('original-knowledge.jsonl',change(1,'usually means','always means')),('original-knowledge.jsonl',change(1,'one or more palette values','two palette values')),('original-knowledge.jsonl',change(1,'recursively resolving <<palette-mix()>> functions if needed.','without recursion.')),('original-knowledge.jsonl',change(2,'background the color palette is usable on','colors in the palette')),('source-odd-quote-scope.jsonl',lambda r:r[0].update(source_odd_quotes_repaired_or_formal_CSS_browser_behavior_verified=True)),('source-property-reference.jsonl',lambda r:r[0]['source_unkeyed_continuation_lines_original'].pop()),('existing-palette-rationale-reference.jsonl',lambda r:r[0].update(reference_not_new_original_sample_or_native_asset=False)),('complete-source-DL-reference.jsonl',lambda r:r[0]['source_members_in_original_order'].pop()),('source-WPT-references.jsonl',lambda r:r[0].update(source_WPT_paths_are_provenance_not_tests_executed=False)),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_reference_groups_in_original_order'][1][1].pop()),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_DL_member_example_palette_RGB_font_or_reuse_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=142),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
