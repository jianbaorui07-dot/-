"""Full width mapping/fallback/alias/no-synthesis conditions and exact inert syntax provenance."""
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
import distill_w3c_css_fonts_width_context as producer
import validate_w3c_css_fonts_width_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class WidthContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/ligatures-context-001',cls.verified)

    def test_all128_prior_original_files2181_records36_ranges_actual_source_grant_full_NOTICE_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(128,2181,36));self.assertTrue(v['all_ten_complete_spans_table_fallback_alias_examples_and_entire_no_synthesis_rule_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_one_inseparable_ten_span_association_all_nine_exact_string_percentages_not_votes(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);self.assertEqual(len(k[0]['mandatory_complete_original_segments']),10);table=rows('source-width-mapping-table.jsonl')[0];self.assertEqual([(v['source_keyword_original'],v['source_percentage_original']) for v in table['rows']],[('ultra-condensed','50%'),('extra-condensed','62.5%'),('condensed','75%'),('semi-condensed','87.5%'),('normal','100%'),('semi-expanded','112.5%'),('expanded','125%'),('extra-expanded','150%'),('ultra-expanded','200%')]);self.assertTrue(table['source_rows_are_not_independent_training_samples_or_human_votes']);self.assertFalse(k[0]['human_preference_vote']);self.assertEqual(len(rows('source-occurrences.jsonl')),10)

    def test_designer_defined_normal_invalid_negative_less100_vs_at_least100_variable_range_wdth_conditions(self):
        plain=self.units[1][2]
        for v in ('<<percentage [0,∞]>>','100% representing “normal” glyph widths (as defined by the font designer).','Values less than 0% are invalid.','values less than 100% map to a narrower face if one exists, otherwise a wider face.','values greater than or equal to 100% map to a wider face if one exists, otherwise a narrower face.','Some fonts might support a range of width values;','the closest supported value is used, using the same mapping rules','the precise algorithm','the wdth variation is used to implement varying widths.'):
            self.assertIn(v,plain)

    def test_entire_no_synthesis_rule_requires_missing_faces_and_missing_axis_and_prohibits_geometric_stretch(self):
        self.assertEqual(self.units[9][2],'User agents must not synthesize condensed or expanded faces for font families which lack such faces and which do not have a width variation axis. In particular, user agents must not geometrically stretch such faces.');self.assertIn('no_synthesis',self.units[9][0]['role_in_association'])

    def test_serialization_literal_function_percentage_and_full_bidirectional_alias_examples_original_typo(self):
        self.assertEqual(self.units[3][2],'{{getComputedStyle()}} always serializes its value as a <<percentage>>, regardless of how the value was specified by the author, or whether or not a keyword happens to map to the value.');self.assertIn('[=legacy name alias=]',self.units[4][2]);self.assertIn("'font-stretch!!property'",self.units[5][2]);self.assertEqual(self.units[6][2],"The specified value of the 'font-width!!property' on those headings becomes set to ''condensed'''.");self.assertIn("'font-width!!property'",self.units[7][2]);self.assertEqual(self.units[8][2],"The specified value of the 'font-stretch!!property' on those headings becomes set to ''condensed''.")

    def test_actual_indented_h4_alias_heading_and_lossless_compact_source_selectors_map_to_exact_accepted_plan(self):
        context=rows('document-contexts.jsonl')[0];h=context['actual_additional_indented_alias_heading'];self.assertEqual(h['source_heading_level'],4);self.assertTrue(h['source_heading_original'].startswith('\t<h4 id="font-stretch-prop">'));self.assertEqual(h['applies_to_source_occurrence_ordinals'],[5,6,7,8,9,10]);self.assertEqual(self.text[h['selector']['unicode_start']:h['selector']['unicode_end']],h['source_heading_original']);self.assertTrue(context['full_qualified_selectors_and_original_heading_chains_retained_in_accepted_plan'])
        for i,v in enumerate(rows('source-occurrences.jsonl')):
            self.assertEqual(v['ordinal_in_accepted_plan'],i+1);self.assertTrue(v['full_source_selector_and_headings_fixed_by_plan_fingerprint']);sel=self.p['mandatory_original_segments'][i];self.assertEqual(v['source_selector_original'],{k:value for k,value in sel.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')});self.assertEqual(sha(self.text[sel['unicode_start']:sel['unicode_end']].encode()),v['source_selector_original']['source_raw_segment_sha256'])

    def test_all67_events_literal_percentage_masks_keep_offsets_unquoted_and_null_boolean_attrs_no_synthetic_closures(self):
        events=[]
        for group in rows('compact-literal-markup-provenance.jsonl'):events.extend(dict(zip(group['event_columns'],v)) for v in group['source_literal_event_rows'])
        self.assertEqual(len(events),67)
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        self.assertFalse(any(v['tag_original'] in ('tr','th','td','thead','tbody','img') and v['event_kind']=='end_tag' for v in events));self.assertIn([['value',None],['for','font-width']],[v['source_attributes_as_inert_data'] for v in events]);self.assertIn([['dfn-for','font-width'],['dfn-type','value']],[v['source_attributes_as_inert_data'] for v in events]);self.assertNotIn('percentage',[v['tag_original'] for v in events])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_complete_figure_caption_and_image_alt_string_dimensions_reference_only_no_native_or_visual_rights(self):
        image=rows('reference-only-image-context.jsonl')[0];self.assertEqual((image['source_path_original'],image['source_width_attribute_original'],image['source_height_attribute_original']),('images/universwidths.png','722','128'));self.assertEqual(self.text[image['unicode_start']:image['unicode_end']],image['source_image_tag_original']);self.assertNotIn(image['source_alt_original'],self.units[2][2]);self.assertIn('Grey indicates a width for which no face exists and a different width is substituted:',self.units[2][2]);self.assertIn('Width mappings for a font family with condensed, normal and expanded width faces',self.units[2][2]);self.assertTrue(image['source_image_is_reference_only_not_accepted_native_asset']);self.assertFalse(image['native_image_bytes_or_SHA_verified']);self.assertFalse(image['image_fetched_embedded_rendered_or_executed']);self.assertFalse(image['native_image_permissions_inferred_from_document_grant']);self.assertFalse(image['source_image_is_new_vote_or_current_visual_grounding'])

    def test_64385_byte_payload_whole5273_envelope3178_raw_two_CSS_two_WPT_and_all10_gaps_outside_training(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),64385);self.assertLessEqual(64385,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(3178,5273));self.assertEqual([len(v['source_raw_WPT_metadata_original'].splitlines()[1:-1]) for v in rows('source-WPT-provenance.jsonl')],[24,25]);css=rows('source-CSS-example-provenance.jsonl');self.assertEqual(len(css),2);self.assertIn('h1 {font-stretch: condensed; }',css[0]['source_raw_CSS_original']);self.assertIn('h1 {font-width: condensed; }',css[1]['source_raw_CSS_original']);self.assertEqual(len(rows('source-property-metadata.jsonl')[0]['fields']),8);self.assertEqual(len(rows('excluded-source-gap-provenance.jsonl')),10);raw=(OUTPUT/'original-knowledge.jsonl').read_text();self.assertNotIn('<pre>',raw);self.assertNotIn('<wpt>',raw)

    def test_parser_rejects_execution_synthetic_table_closures_new_attrs_while_old_adapter_stays_narrow(self):
        for raw in ('<script>x</script>','<object data="x"></object>','<table style="display:none">x</table>','<a href="https://unapproved.example">x</a>','</tr>','</td>','</th>','</img>','<!-- inactive -->'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        with self.assertRaises(ValueError):producer.prior.parse_rich(self.units[1][1],0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_read_only_repeat_preserves_all_accepted_source_output_scripts_full_NOTICE_hashes_and_mtimes(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_ligatures_context.py',ROOT/'scripts/validate_w3c_css_fonts_ligatures_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_exact_plan_fingerprint_and_latest_handoff_required_for_new_work(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete width plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted width handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_wrong_percentage_fallback_alias_no_synthesis_literal_heading_source_mapping_code_rights_or_counts_rejected(self):
        def change_segment(index,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][index].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][index]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change_segment(1,'less than 100% map to a narrower','less than 100% map to a wider')),('original-knowledge.jsonl',change_segment(1,'as defined by the font designer','')),('original-knowledge.jsonl',change_segment(3,'always serializes','sometimes serializes')),('original-knowledge.jsonl',change_segment(9,'and which do not have a width variation axis.','')),('original-knowledge.jsonl',change_segment(9,'must not geometrically stretch','may geometrically stretch')),('original-knowledge.jsonl',change_segment(6,"''condensed'''.","''condensed''.")),('source-width-mapping-table.jsonl',lambda r:r[0]['rows'][1].update(source_percentage_original='62%')),('source-width-mapping-table.jsonl',lambda r:r[0]['rows'].pop()),('source-occurrences.jsonl',lambda r:r[5].update(ordinal_in_accepted_plan=5)),('document-contexts.jsonl',lambda r:r[0].pop('actual_additional_indented_alias_heading')),('reference-only-image-context.jsonl',lambda r:r[0].update(native_image_permissions_inferred_from_document_grant=True)),('reference-only-image-context.jsonl',lambda r:r[0].update(source_width_attribute_original=722)),('source-CSS-example-provenance.jsonl',lambda r:r[0].update(source_example_CSS_is_inert_provenance_not_executed_or_training_prose=False)),('source-WPT-provenance.jsonl',lambda r:r.pop()),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_literal_event_rows'].pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[1].update(training_prose=True)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(original_explicit_tr_th_td_end_tags=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=127),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
