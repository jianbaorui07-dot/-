"""Numeric forms, ordinal markup scope and complete fraction restrictions with inert examples."""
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
import distill_w3c_css_fonts_numeric_context as producer
import validate_w3c_css_fonts_numeric_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def unpack(name,columns,values):
    g=rows(name)[0];return [dict(zip(g[columns],r)) for r in g[values]]


class NumericContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/caps-context-001',cls.verified)

    def test_all131_prior_original_files2184_records65_ranges_fixed_source_grant_full_NOTICE_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(131,2184,65));self.assertTrue(v['all_nine_values_full_support_ordinal_whole_number_vs_suffix_and_paragraph_language_and_fraction_warning_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_one_eight_span_association_nine_complete_values_exact_feature_tags_implicit_dt_explicit_dd(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);self.assertEqual(len(k[0]['mandatory_complete_original_segments']),8);values=unpack('source-numeric-definition-members.jsonl','source_definition_columns','source_definition_rows_in_original_order');self.assertEqual(values,self.p['source_numeric_definition_members']);self.assertEqual([v['source_value_original'] for v in values],['normal','lining-nums','oldstyle-nums','proportional-nums','tabular-nums','diagonal-fractions','stacked-fractions','ordinal','slashed-zero']);self.assertTrue(all(v['source_explicit_dt_end_tag_present'] is False and v['source_explicit_dd_end_tag_present'] is True for v in values))
        for v in ('None of the features listed below are enabled.','lnum','onum','pnum','tnum','frac','afrc','ordn','zero'):
            self.assertIn(v,self.units[2][2])
        self.assertFalse(k[0]['human_preference_vote'])

    def test_entire_font_support_condition_proportional_paragraphs_and_tabular_column_alignment(self):
        plain=self.units[0][2];self.assertIn('with fonts that support these features.',plain);self.assertIn('Within normal paragraph text, proportional numbers are used',plain);self.assertIn('tabular numbers are used so that columns of numbers line up properly:',plain);self.assertIn('Using number styles',self.units[1][2])

    def test_full_ordinal_vs_superscript_sub_element_entire_number_not_suffix_or_paragraph_scope(self):
        self.assertEqual(self.units[3][1].count('</p>'),2);self.assertIn("although ordinal forms are often the same as superscript forms, they are marked up differently.",self.units[3][2]);self.assertIn('only applied to the sub-element containing the superscript:',self.units[3][2]);self.assertEqual(self.units[4][2],'For ordinals, the variant property is applied to the entire ordinal number rather than just to the suffix (or to the containing paragraph):')

    def test_complete_digits_unchanged_language_specific_Italian_underline_qualification(self):
        self.assertEqual(self.units[5][2],'In this case only the "th" will appear in ordinal form, the digits will remain unchanged. Depending upon the typographic traditions used in a given language, ordinal forms may differ from superscript forms. In Italian, for example, ordinal forms sometimes include an underline in the ordinal design.')

    def test_entire_fraction_values_not_paragraph_contextual_slash_warning_and_whole_source_recipe_intro(self):
        self.assertEqual(self.units[6][2],'A simple flank steak marinade recipe, rendered with automatic fractions and old-style numerals:');self.assertEqual(self.units[7][2],"Note that the fraction feature is only applied to values not the entire paragraph. Fonts often implement this feature using contextual rules based on the use of the slash ('/') character. As such, it's not suitable for use as a paragraph-level style.")

    def test_five_reference_images_four_null_captions_member_associations_exact_strings_no_native_rights_or_votes(self):
        images=unpack('reference-only-image-contexts.jsonl','image_columns','source_image_rows_in_original_order');self.assertEqual([v['source_definition_ordinal_or_null'] for v in images],[None,6,7,8,9]);self.assertEqual([v['source_caption_selector'] is None for v in images],[False,True,True,True,True]);self.assertEqual([(v['source_path_original'],v['source_width_attribute_original'],v['source_height_attribute_original']) for v in images],[('images/numberstyles.png','453','374'),('images/frac.png','350','60'),('images/afrc.png','350','63'),('images/ordinals.png','635','71'),('images/zero.png','300','58')])
        for v in images:
            self.assertEqual(self.text[v['unicode_start']:v['unicode_end']],v['source_image_tag_original']);self.assertNotIn(v['source_alt_original'],self.units[v['source_segment_ordinal']-1][2]);self.assertTrue(v['source_image_is_reference_only_not_accepted_native_asset']);self.assertFalse(v['native_image_bytes_or_SHA_verified']);self.assertFalse(v['image_fetched_embedded_rendered_or_executed']);self.assertFalse(v['native_image_permissions_inferred_from_document_grant']);self.assertFalse(v['source_caption_or_image_is_new_vote_or_current_visual_grounding'])
        self.assertEqual(len(rows('source-caption-relation.jsonl')),1)

    def test_existing_position_knowledge_reference_exact_manifest_sample_never_copied_or_recounted(self):
        ref=rows('existing-position-knowledge-reference.jsonl')[0];self.assertEqual(ref['manifest'],'catalog/distilled/w3c-css-fonts4/position-context-001/manifest.json');self.assertEqual(sha((ROOT/ref['manifest']).read_bytes()),ref['manifest_sha256']);k=read((ROOT/ref['manifest']).parent/'original-knowledge.jsonl');self.assertEqual(k['sample_id'],ref['knowledge_sample_id']);self.assertTrue(ref['reference_not_new_independent_sample_or_design']);self.assertNotEqual(k['sample_id'],rows('original-knowledge.jsonl')[0]['sample_id']);self.assertFalse(rows('original-knowledge.jsonl')[0]['prior_position_knowledge_copied_as_new_sample'])

    def test_all96_literal_events_exact_positions_implicit_dt_nine_dd_inert_style_and_all_source_projections(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];events=[]
        for oid,values in g['source_occurrence_event_groups_in_original_order']:events.extend(dict(zip(g['event_columns'],v)) for v in values)
        self.assertEqual(len(events),96);self.assertEqual(sum(v['tag_original']=='dt' and v['event_kind']=='end_tag' for v in events),0);self.assertEqual(sum(v['tag_original']=='dd' and v['event_kind']=='end_tag' for v in events),9);self.assertFalse(any(v['tag_original']=='img' and v['event_kind']=='end_tag' for v in events));self.assertIn([['class','figure'],['style','padding: 0; margin: auto;']],[v['source_attributes_as_inert_data'] for v in events])
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_bounded63534_payload3506_raw5729_envelope_three_grammar_CSS_HTML_raw_entities_WPT_and_nine_gaps(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),63534);self.assertLessEqual(63534,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(3506,5729));self.assertEqual(len(rows('source-grammar-provenance.jsonl')),3);self.assertEqual(rows('source-grammar-intro-provenance.jsonl')[0]['source_raw_grammar_intro_original'],'\t<p>Possible combinations:</p>');css=rows('source-CSS-HTML-example-provenance.jsonl');self.assertEqual(len(css),3);self.assertIn('x&lt;sup&gt;2&lt;/sup&gt;',css[0]['source_raw_CSS_HTML_original']);self.assertIn('&lt;span class="ordinal"&gt;17th&lt;/span&gt;',css[1]['source_raw_CSS_HTML_original']);self.assertIn('Salt &amp;amp; pepper',css[2]['source_raw_CSS_HTML_original']);self.assertTrue(all(v['source_CSS_HTML_recipe_or_example_instructions_are_inert_data_not_executed_or_training_prose'] for v in css));self.assertEqual(len(rows('source-property-metadata.jsonl')[0]['fields']),8);self.assertEqual(len(rows('source-WPT-provenance.jsonl')[0]['source_raw_WPT_metadata_original'].splitlines()[1:-1]),13);self.assertEqual(len(unpack('excluded-source-gap-provenance.jsonl','gap_columns','source_gap_rows_in_original_order')),9);self.assertNotIn('<pre>',(OUTPUT/'original-knowledge.jsonl').read_text())

    def test_rejects_execution_changed_style_links_synthetic_endings_and_old_corpus_omission(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<p style="color:red">x</p>','<div class="figure" style="padding: 0; margin: auto; background: url(x)"></div>','<a href="https://unapproved.example">x</a>','</dt>','</img>','<!-- execute -->'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        with self.assertRaises(ValueError):producer.prior.parse_rich(self.units[2][1],0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_read_only_repeat_source_outputs_scripts_NOTICE_hash_times_and_latest_exact_plan_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_caps_context.py',ROOT/'scripts/validate_w3c_css_fonts_caps_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete numeric context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted numeric handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_omitted_inverted_support_ordinal_language_fraction_conditions_nulls_entities_reuse_rights_counts_rejected(self):
        def change_segment(index,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][index].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][index]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change_segment(0,'with fonts that support these features.','')),('original-knowledge.jsonl',change_segment(4,'entire ordinal number','suffix')),('original-knowledge.jsonl',change_segment(5,'the digits will remain unchanged','the digits will change')),('original-knowledge.jsonl',change_segment(5,'sometimes include','always include')),('original-knowledge.jsonl',change_segment(7,'not the entire paragraph','the entire paragraph')),('original-knowledge.jsonl',lambda r:r[0].update(prior_position_knowledge_copied_as_new_sample=True)),('source-numeric-definition-members.jsonl',lambda r:r[0]['source_definition_rows_in_original_order'].pop()),('reference-only-image-contexts.jsonl',lambda r:r[0]['source_image_rows_in_original_order'].pop()),('existing-position-knowledge-reference.jsonl',lambda r:r[0].update(knowledge_sample_id=r[0]['knowledge_sample_id']+'changed')),('existing-position-knowledge-reference.jsonl',lambda r:r[0].update(reference_not_new_independent_sample_or_design=False)),('source-CSS-HTML-example-provenance.jsonl',lambda r:r[2].update(source_raw_CSS_HTML_original=r[2]['source_raw_CSS_HTML_original'].replace('&amp;amp;','&amp;'))),('source-CSS-HTML-example-provenance.jsonl',lambda r:r[2].update(source_CSS_HTML_recipe_or_example_instructions_are_inert_data_not_executed_or_training_prose=False)),('source-grammar-provenance.jsonl',lambda r:r.pop()),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][2][1].pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(source_explicit_dt_end_tags=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=130),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=5),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
