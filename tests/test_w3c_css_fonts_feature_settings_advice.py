"""Whole advice table, conditional use case and exact lossless source-event references."""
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
import distill_w3c_css_fonts_feature_settings_advice as producer
import validate_w3c_css_fonts_feature_settings_advice as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def table_rows():
    g=rows('complete-source-table-replacement-relations.jsonl')[0];return [dict(zip(g['source_row_columns'],v)) for v in g['source_replacement_rows_in_original_order']]
def gaps():
    g=rows('primary-excluded-source-gaps.jsonl')[0];return [dict(zip(g['gap_columns'],v)) for v in g['source_gap_rows_in_original_order']]


class FeatureAdviceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/variant-shorthand-context-001',cls.verified)

    def test_complete137_files2190_records94_ranges_source_grant_full_NOTICE_and_independent_whole_advice(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(137,2190,94));self.assertTrue(v['all_three_full_spans_rationale_both_advice_reasons_complete36row_table_and_use_case_exception_verified']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_all36_rows108_cells_three_headers30_explicit_empty_strings_not_null_and_original_row_offsets(self):
        values=table_rows();self.assertEqual(len(values),36);self.assertEqual(sum(v['source_cell_count'] for v in values),108);self.assertEqual(sum(v['source_explicit_empty_note_cell'] for v in values),30);self.assertEqual(len(rows('complete-source-table-replacement-relations.jsonl')[0]['source_headers_in_original_order']),3)
        for v in values:
            raw=self.text[v['unicode_start']:v['unicode_end']];self.assertIn(raw,self.units[0][1]);self.assertEqual(sha(raw.encode()),v['source_raw_table_row_sha256']);self.assertIs(type(v['source_notes_cell_original']),str)
            if v['source_explicit_empty_note_cell']:self.assertEqual(v['source_notes_cell_original'],'')
        self.assertEqual(values[0]['source_feature_tag_tokens_in_original_order'],['kern','vkrn']);self.assertEqual(values[-1]['source_feature_tag_tokens_in_original_order'],['ruby']);self.assertEqual(values[23]['source_feature_tag_tokens_in_original_order'],['cv01','cv99'])

    def test_whole_low_level_rationale_both_higher_level_reasons_writing_mode_and_all_named_feature_rule_notes(self):
        plain=self.units[0][2]
        for v in ('not widely used but are needed for a particular use case.','Authors should not use','the higher-level replacement properties, because:','The higher-level properties cascade individually.','Some higher-level properties can be synthesized for fonts that do not support the font feature.'):self.assertIn(v,plain)
        values=table_rows();self.assertIn("depending on the 'writing-mode'.",values[0]['source_notes_cell_original'])
        for i in (22,23,24,25,26):self.assertIn("''@font-feature-values'' rule",values[i]['source_notes_cell_original'])
        self.assertEqual(len(rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']),3)

    def test_entire_scientific_inferiors_no_font_variant_value_exception_and_source_readability_claims_kept_with_advice(self):
        self.assertEqual(self.units[1][2],'For example, there is no font-variant value to control Scientific Inferiors (small numerals used in chemical formulae). Readability is enhanced by using them, so they must be enabled using font-feature-settings:');self.assertIn('Scientific inferiors improve readability of chemical formulae',self.units[2][2]);k=rows('original-knowledge.jsonl')[0];self.assertFalse(k['source_readability_chemical_glyph_or_visual_claims_newly_verified']);self.assertFalse(k['human_preference_vote']);self.assertFalse(k['universal_aesthetic_rule'])

    def test_dictionary25_tokens_losslessly_reconstructs_all256_original_events_attributes_and_exact_global_offsets(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];tokens=g['source_token_dictionary_in_first_occurrence_order'];self.assertEqual(len(tokens),25);all_events=[]
        for index,(oid,refs) in enumerate(g['source_occurrence_event_reference_groups_in_original_order']):
            events=[]
            for ordinal,start,end in refs:
                self.assertIs(type(ordinal),int);self.assertTrue(1<=ordinal<=25);v=dict(zip(g['token_dictionary_columns'],tokens[ordinal-1]));v.update(source_unicode_start=start,source_unicode_end=end);self.assertEqual(self.text[start:end],v['source_token_original']);events.append(v)
            self.assertEqual(events,audit.independent_rich(self.units[index][1],self.units[index][0]['unicode_start'])[1]);all_events.extend(events)
        self.assertEqual(len(all_events),256)
        for tag in ('tr','th','td','li','thead','tbody'):self.assertEqual(sum(v['event_kind']=='end_tag' and v['tag_original']==tag for v in all_events),0)
        self.assertEqual(self.units[0][1].count('<p>'),1);self.assertEqual(self.units[0][1].count('</p>'),0)
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_seven_exact_prior_property_manifests_sample_ids_referenced_once_not_copied_or_recounted(self):
        refs=rows('existing-property-knowledge-references.jsonl');self.assertEqual(len(refs),7);self.assertEqual(len({v['source_replacement_property_token_original'] for v in refs}),7);current=rows('original-knowledge.jsonl')[0]['sample_id']
        for ref in refs:self.assertEqual(sha((ROOT/ref['manifest']).read_bytes()),ref['manifest_sha256']);self.assertEqual(read((ROOT/ref['manifest']).parent/'original-knowledge.jsonl')['sample_id'],ref['knowledge_sample_id']);self.assertNotEqual(current,ref['knowledge_sample_id']);self.assertTrue(ref['existing_context_referenced_not_copied_or_recounted']);self.assertTrue(ref['reference_not_new_independent_sample_or_design'])
        self.assertFalse(rows('original-knowledge.jsonl')[0]['prior_property_samples_copied_or_recounted'])

    def test_whole_CSS_once_primary_gap_property_eight_fields_WPT_seven_paths_outside_training_and_source_only_image_caption(self):
        css=rows('source-primary-CSS-reference.jsonl')[0];primary=gaps();raw=self.text[css['unicode_start']:css['unicode_end']];self.assertEqual(css['primary_source_gap_ordinal'],2);self.assertIn(raw,primary[1]['source_raw_gap_original']);self.assertIn("font-feature-settings: 'sinf'",raw);self.assertFalse(css['raw_content_duplicated_in_this_reference']);self.assertEqual(len(primary),3);self.assertEqual(len(rows('source-property-metadata.jsonl')[0]['source_property_fields_in_original_order']),8);self.assertEqual(len(rows('source-WPT-provenance.jsonl')[0]['source_WPT_paths_in_original_order']),7);self.assertNotIn('<pre',self.units[0][1]);im=rows('reference-only-image-context.jsonl')[0];self.assertEqual((im['source_path_original'],im['source_width_attribute_original'],im['source_height_attribute_original']),('images/scientific-inferiors.png','775','210'));self.assertFalse(im['native_image_bytes_or_SHA_verified']);self.assertFalse(im['native_image_permissions_inferred_from_document_grant']);self.assertFalse(im['source_readability_or_chemical_glyph_claims_newly_visually_or_empirically_verified']);self.assertFalse(im['image_fetched_embedded_rendered_or_executed']);self.assertIn('<figcaption>Scientific inferiors improve readability of chemical formulae</figcaption>',rows('source-caption-relation.jsonl')[0]['source_caption_original'])

    def test_bounded65399_bytes6726_raw6855_envelope_one_association_three_occurrences_no_native_votes_or_whole_task_completion(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),65399);self.assertLessEqual(65399,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(6726,6855));self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),3)
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertFalse(rows('document-contexts.jsonl')[0]['whole_property_Fonts_document_or_continuous_task_completed'])

    def test_unapproved_execution_attributes_synthetic_table_endings_comments_and_corpus_omission_rejected(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<p onclick="x">x</p>','<img src="x">','<table id="other">x</table>','<!-- execute -->','</td>','</tr>','</li>'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_actual_read_only_repeat_prior_corpus_source_NOTICE_scripts_output_SHA_mtime_and_latest_exact_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_variant_shorthand.py',ROOT/'scripts/validate_w3c_css_fonts_variant_shorthand.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete feature advice context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted feature advice handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_dropped_table_rows_30empty_notes_as_null_use_case_reason_dictionary_native_rights_or_vote_claims_rejected(self):
        def change(i,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][i].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][i]['derived_plain_text'].replace(old,new))
        def table_change(field,index,value):
            return lambda r:r[0]['source_replacement_rows_in_original_order'][index].__setitem__(r[0]['source_row_columns'].index(field),value)
        cases=[('original-knowledge.jsonl',change(0,'Some higher-level properties','All higher-level properties')),('original-knowledge.jsonl',change(1,'there is no font-variant value','there is a font-variant value')),('original-knowledge.jsonl',lambda r:r[0].update(source_readability_chemical_glyph_or_visual_claims_newly_verified=True)),('complete-source-table-replacement-relations.jsonl',lambda r:r[0]['source_replacement_rows_in_original_order'].pop()),('complete-source-table-replacement-relations.jsonl',table_change('source_notes_cell_original',1,None)),('complete-source-table-replacement-relations.jsonl',table_change('source_notes_cell_original',0,'')),('complete-source-table-replacement-relations.jsonl',table_change('source_replacement_property_token_original',0,'font-feature-settings')),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_reference_groups_in_original_order'][0][1].pop()),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_token_dictionary_in_first_occurrence_order'][0].__setitem__(2,'<p onclick="x">')),('existing-property-knowledge-references.jsonl',lambda r:r.pop()),('existing-property-knowledge-references.jsonl',lambda r:r[0].update(existing_context_referenced_not_copied_or_recounted=False)),('primary-excluded-source-gaps.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('reference-only-image-context.jsonl',lambda r:r[0].update(native_image_permissions_inferred_from_document_grant=True)),('source-primary-CSS-reference.jsonl',lambda r:r[0].update(raw_content_duplicated_in_this_reference=True)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_table_row_feature_image_caption_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=136),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
