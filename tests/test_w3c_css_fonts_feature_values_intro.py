"""Complete named-index rationale/example with literal source spelling, terminology and reuse."""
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
import distill_w3c_css_fonts_feature_values_intro as producer
import validate_w3c_css_fonts_feature_values_intro as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def unpack(name,columns,values):
    g=rows(name)[0];return [dict(zip(g[columns],r)) for r in g[values]]


class FeatureValuesRationaleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units,cls.parsed=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/alternates-context-001',cls.verified)

    def test_all133_prior_original_files2186_records76_ranges_actual_fixed_source_grant_NOTICE_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(133,2186,76));self.assertTrue(v['all_three_full_rationale_paragraphs_conditions_and_entire_counterexample_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_all_three_full_rationale_paragraphs_idiosyncratic_index_fallback_risk_conditional_name_coverage(self):
        raw,plain=self.units[0][1:3];self.assertEqual(raw.count('\n\n'),2)
        for v in ('multiple possible glyph variants','These numeric indexes are idiosyncratic to each face;','swsh 1','the swash version of capital Q','the swash version of the &.','requires that the author know exactly which font will be used','due to font fallback selecting a different font','entirely different, and undesirable, feature','individually set different','for each font face, a human-friendly name',"(if they've defined that name for all the fonts)","fonts without those names defined for them simply won't do anything)."):
            self.assertIn(v,plain)
        self.assertIn('&amp;',raw)

    def test_entire_common_named_value_example_is_conditional_on_either_font_being_found(self):
        self.assertEqual(self.units[1][2],'Using a commonly named value allows authors to use a single style rule to cover a set of fonts for which the underlying selector is different for each font. If either font in the example below is found, a circled number glyph will be used:');self.assertEqual(len(rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']),3)

    def test_entire_for_certain_wrong_font_counterexample_both_circled_boxed_outcomes_and_literal_terminology(self):
        self.assertEqual(self.units[2][2],'Trying to turn on the "circled" forms for either font explicitly, using \'\'@font-feature-values\'\', would require the author know for certain which font will be used; if they expected "Otaru Kisa" and wrote font-feature-settings: "nalt" 1;, it would turn on "circled" characters in Otara Kisa, but would instead turn on boxed characters if the system fell back to Taisho Gothic, as that\'s what Taisho Gothic associates with nalt 1!');self.assertIn('<css>font-feature-settings: "nalt" 1;</css>',self.units[2][1]);self.assertIn('<strong>boxed</strong>',self.units[2][1])

    def test_four_exact_lexical_family_annotation_name_integer_token_relations_not_native_fonts_or_samples(self):
        m=rows('source-inert-family-name-index-mappings.jsonl');self.assertEqual([(v['source_font_family_name_original'],v['source_feature_block_name_original'],v['source_declaration_name_original'],v['source_index_integer_token_original']) for v in m],[('Otaru Kisa','annotation','circled','1'),('Otaru Kisa','annotation','black-boxed','3'),('Taisho Gothic','annotation','boxed','1'),('Taisho Gothic','annotation','circled','4')]);self.assertTrue(all(v['source_mapping_is_inert_example_metadata_not_independent_sample_or_native_font'] for v in m));self.assertFalse(rows('original-knowledge.jsonl')[0]['source_segments_paragraphs_mappings_or_font_names_are_independent_samples_or_assets'])

    def test_Otaru_Otara_and_apparent_rule_property_mismatch_preserved_no_fuzzy_join_repair_or_visual_proof(self):
        v=rows('source-original-spelling-terminology-context.jsonl')[0];self.assertEqual(v['font_name_spellings_as_distinct_original_strings'],['Otaru Kisa','Otara Kisa','Taisho Gothic']);self.assertEqual(v['source_example_after_code_names_rule_as'],"''@font-feature-values''");self.assertEqual(v['source_inline_low_level_property_literal'],'font-feature-settings: "nalt" 1;');self.assertFalse(v['source_spelling_or_apparent_terminology_mismatch_silently_repaired_or_identity_joined']);self.assertFalse(v['example_empirically_shaped_or_visual_result_verified']);self.assertTrue(v['font_name_variation_is_not_new_canonical_font_identity_evidence']);self.assertFalse(rows('original-knowledge.jsonl')[0]['example_empirically_shaped_rendered_or_visual_outcomes_verified'])

    def test_previous_alternates_sample_exact_manifest_sample_reference_once_not_copied_or_recounted(self):
        ref=rows('existing-alternates-knowledge-reference.jsonl')[0];self.assertEqual(ref['manifest'],'catalog/distilled/w3c-css-fonts4/alternates-context-001/manifest.json');self.assertEqual(sha((ROOT/ref['manifest']).read_bytes()),ref['manifest_sha256']);old=read((ROOT/ref['manifest']).parent/'original-knowledge.jsonl');self.assertEqual(ref['knowledge_sample_id'],old['sample_id']);self.assertNotEqual(old['sample_id'],rows('original-knowledge.jsonl')[0]['sample_id']);self.assertTrue(ref['reference_not_new_independent_sample_or_design']);self.assertFalse(rows('original-knowledge.jsonl')[0]['prior_alternates_sample_copied_or_recounted'])

    def test_all16_literal_inline_css_code_em_strong_events_exact_global_offsets_and_independent_plaintext(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];events=[]
        for oid,values in g['source_occurrence_event_groups_in_original_order']:events.extend(dict(zip(g['event_columns'],v)) for v in values)
        self.assertEqual(len(events),16);self.assertEqual({v['tag_original'] for v in events},{'p','em','code','css','strong'})
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original']);self.assertEqual(v['source_attributes_as_inert_data'],[])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_complete_CSS_example_and_all_three_exact_gaps_outside_training_and_whole_rule_open(self):
        css=rows('source-CSS-example-provenance.jsonl');self.assertEqual(len(css),1);raw=css[0]['source_raw_CSS_original'];self.assertIn('@font-feature-values Otaru Kisa {',raw);self.assertIn('@annotation { circled: 1; black-boxed: 3; }',raw);self.assertIn('@annotation { boxed: 1; circled: 4; }',raw);self.assertIn('font-family: Otaru Kisa, Taisho Gothic;',raw);self.assertIn('font-variant: annotation(circled);',raw);self.assertTrue(css[0]['source_CSS_is_inert_provenance_not_executed_or_training_prose']);self.assertEqual(len(unpack('excluded-source-gap-provenance.jsonl','gap_columns','source_gap_rows_in_original_order')),3);self.assertNotIn('<pre>',(OUTPUT/'original-knowledge.jsonl').read_text());self.assertFalse(rows('document-contexts.jsonl')[0]['whole_named_feature_rule_Fonts_document_or_continuous_task_completed'])

    def test_bounded39274_payload2289_raw2685_envelope_one_association_three_occurrences_four_relations_not_votes(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),39274);self.assertLessEqual(39274,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(2289,2685));self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),3);self.assertEqual(m['counts']['inert_source_family_name_index_mapping_relations_not_samples_or_fonts'],4);self.assertEqual(m['new_original_images_archived'],0);self.assertEqual(m['new_human_preference_votes'],0)

    def test_rejects_execution_attributes_unapproved_tags_comments_and_old_corpus_omission(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<p onclick="x">x</p>','<css style="x">font-size:1px</css>','<img src="x">','<dfn>x</dfn>','<!-- execute -->'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        with self.assertRaises(ValueError):producer.prior.parse_rich(self.units[0][1],0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_read_only_repeat_source_outputs_scripts_NOTICE_hash_times_and_latest_exact_plan_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_alternates_context.py',ROOT/'scripts/validate_w3c_css_fonts_alternates_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact whole feature-values rationale plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted feature rationale handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_omitted_conditions_repaired_spelling_terminology_wrong_mapping_reuse_or_native_counts_rejected(self):
        def change_segment(index,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][index].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][index]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change_segment(0,"(if they've defined that name for all the fonts)",'')),('original-knowledge.jsonl',change_segment(1,'If either font in the example below is found','Regardless of font availability')),('original-knowledge.jsonl',change_segment(2,'Otara Kisa','Otaru Kisa')),('original-knowledge.jsonl',change_segment(2,"using ''@font-feature-values''",'using font-feature-settings')),('original-knowledge.jsonl',lambda r:r[0].update(example_empirically_shaped_rendered_or_visual_outcomes_verified=True)),('source-original-spelling-terminology-context.jsonl',lambda r:r[0].update(source_spelling_or_apparent_terminology_mismatch_silently_repaired_or_identity_joined=True)),('source-inert-family-name-index-mappings.jsonl',lambda r:r[3].update(source_index_integer_token_original='1')),('source-inert-family-name-index-mappings.jsonl',lambda r:r[0].update(source_index_integer_token_original=1)),('source-inert-family-name-index-mappings.jsonl',lambda r:r.pop()),('existing-alternates-knowledge-reference.jsonl',lambda r:r[0].update(reference_not_new_independent_sample_or_design=False)),('source-CSS-example-provenance.jsonl',lambda r:r[0].update(source_CSS_is_inert_provenance_not_executed_or_training_prose=False)),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][2][1].pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_paragraph_mapping_font_name_example_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=132),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
