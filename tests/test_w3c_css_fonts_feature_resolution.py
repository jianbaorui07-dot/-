"""All thirteen precedence steps and complete surrounding default/exception scopes."""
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
import distill_w3c_css_fonts_feature_resolution as producer
import validate_w3c_css_fonts_feature_resolution as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def unpack(name,col,values):
    g=rows(name)[0];return [dict(zip(g[col],v)) for v in g[values]]


class FeatureResolutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/feature-settings-rules-context-001',cls.verified)

    def test_complete139_files2192_records110_ranges_source_grant_full_NOTICE_and_independent_all13step_context(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(139,2192,110));self.assertTrue(v['all13_whole_ordered_steps_at_most_one_ital_slnt_font_matching_descriptor_font_clamps_named_instance_conditions_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_whole_union_default_layer_all_feature_lists_normal_explicit_override_complex_script_and_vertical_scope(self):
        self.assertIn('applied on top of layout engine default features.',self.units[0][2])
        for v in ('for a given script and writing mode.','rlig, liga, clig, calt','locl','ccmp, mark, mkmk','These features must always be enabled, even when','Individual features are only disabled when explicitly overridden by the author'):self.assertIn(v,self.units[1][2])
        for v in ('Arabic','Mongolian','Devanagari','For upright text within vertical text runs, vertical alternates','vert','must be enabled.'):self.assertIn(v,self.units[2][2])
        self.assertEqual(len(rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']),5)

    def test_all13_whole_steps_original_order_offsets_hashes_are_mandatory_parts_of_one_sample(self):
        g=rows('ordered-precedence-step-relations.jsonl')[0];steps=unpack('ordered-precedence-step-relations.jsonl','step_columns','source_step_rows_in_original_order');self.assertEqual(len(steps),13);self.assertEqual([v['source_step_ordinal'] for v in steps],list(range(1,14)));self.assertTrue(g['all_steps_are_mandatory_parts_of_one_association'])
        for i,v in enumerate(steps,1):raw=self.text[v['unicode_start']:v['unicode_end']];self.assertTrue(raw.startswith('\t'+str(i)+'. '));self.assertIn(raw,self.units[3][1]);self.assertEqual(sha(raw.encode()),v['source_raw_step_sha256']);self.assertFalse(v['source_step_is_independent_training_sample']);self.assertTrue(v['source_raw_content_retained_in_whole_algorithm_knowledge_segment_not_duplicated_here'])
        self.assertIn('ascending order of precedence.',self.units[3][2]);self.assertIn("'font-feature-settings!!property'",self.text[steps[-1]['unicode_start']:steps[-1]['unicode_end']])

    def test_full_step2_matching_at_most_one_ital_slnt_descriptor_and_font_clamps_and_all_step5_named_instance_conditions(self):
        s=self.p['source_ordered_precedence_steps'];a=self.text[s[1]['unicode_start']:s[1]['unicode_end']];b=self.text[s[4]['unicode_start']:s[4]['unicode_end']]
        for v in ('closest matching value','at most one value','both "ital" and "slnt"',"If the selected font is defined in an ''@font-face'' rule",'should be clamped (possibly again)',"'font-weight!!descriptor'","'font-width!!descriptor'","'font-style!!descriptor'"):self.assertIn(v,a)
        for v in ('at least one valid',"'@font-face/font-named-instance'",'with a value other than',"'font-named-instance/none'",'loaded font resource includes a named instance','[[#localized-name-matching]]','all the variation values represented by that named instance','These values are clamped'):self.assertIn(v,b)
        self.assertIn("non-default value for the 'letter-spacing' property disables optional ligatures.",self.units[3][2]);self.assertIn('These values should be clamped to the values that are supported by the font.',self.units[3][2])

    def test_both_final_override_last_value_no_support_no_font_fallback_no_synthesis_except_defined_properties_paragraphs(self):
        plain=self.units[4][2]
        for v in ('General property settings override the settings in',"low-level font feature settings override 'font-variant!!property' property settings.",'the last value is used.','When a font lacks support for a given underlying font feature, text is simply rendered as if that font feature was not enabled;','font fallback does not occur','no attempt is made to synthesize the feature except where explicitly defined for specific properties.'):self.assertIn(v,plain)
        self.assertFalse(rows('original-knowledge.jsonl')[0]['source_resolution_rules_newly_empirically_visually_or_browser_verified'])

    def test_all22_original_events_and_two_inactive_algorithm_comments_raw_not_active_plaintext_or_external_actions(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];tokens=g['source_token_dictionary_in_first_occurrence_order'];all_events=[]
        for i,(oid,refs) in enumerate(g['source_occurrence_event_reference_groups_in_original_order']):
            events=[]
            for ordinal,start,end in refs:v=dict(zip(g['token_dictionary_columns'],tokens[ordinal-1]));v.update(source_unicode_start=start,source_unicode_end=end);self.assertEqual(self.text[start:end],v['source_token_original']);events.append(v)
            self.assertEqual(events,audit.independent_rich(self.units[i][1],self.units[i][0]['unicode_start'])[1]);all_events.extend(events)
        self.assertEqual(len(all_events),22);self.assertEqual(sum(v['event_kind']=='inactive_comment' for v in all_events),2);comments=rows('inactive-algorithm-comment-references.jsonl');self.assertEqual(len(comments),2)
        for v in comments:self.assertIn(self.text[v['unicode_start']:v['unicode_end']],self.units[3][1]);self.assertTrue(v['inactive_source_comment_not_training_prose_or_instructions'])
        self.assertNotIn('other CSS props override',self.units[3][2]);self.assertNotIn('2013Aug/0110.html',self.units[3][2]);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_WPT_external_links_or_instructions_executed_or_fetched'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_two_WPT_blocks_eight_paths_two_unicode_banners_stored_once_in_four_primary_gaps_outside_training(self):
        gaps=unpack('primary-excluded-source-gaps.jsonl','gap_columns','source_gap_rows_in_original_order');refs=unpack('source-primary-block-reference-index.jsonl','reference_columns','source_reference_rows');self.assertEqual(len(gaps),4);self.assertEqual(len(refs),4);self.assertEqual([v['primary_source_gap_ordinal'] for v in refs],[2,4,1,3]);self.assertEqual(sum(len(v['source_WPT_paths_in_original_order']) for v in refs if v['source_reference_kind']=='whole_original_WPT_block'),8)
        for v in refs:raw=self.text[v['unicode_start']:v['unicode_end']];self.assertIn(raw,gaps[v['primary_source_gap_ordinal']-1]['source_raw_gap_original']);self.assertFalse(v['raw_content_duplicated_in_this_reference']);self.assertEqual(v['primary_raw_file'],'primary-excluded-source-gaps.jsonl')
        for v in gaps:self.assertFalse(v['training_prose']);self.assertFalse(v['source_WPT_links_or_instructions_executed_or_fetched'])
        self.assertNotIn('<wpt>',(OUTPUT/'original-knowledge.jsonl').read_text());self.assertNotIn('<!-- Big Text:',(OUTPUT/'original-knowledge.jsonl').read_text())

    def test_bounded52173_bytes6229_raw8396_envelope_one_association_five_occurrences_not13samples_no_native_votes(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),52173);self.assertLessEqual(52173,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(6229,8396));self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),5)
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertFalse(rows('document-contexts.jsonl')[0]['whole_Fonts_document_or_continuous_task_completed'])

    def test_unapproved_markup_fetch_attributes_wrong_anchor_comments_and_corpus_omission_rejected(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<p onclick="x">x</p>','<a href="https://example.com">x</a>','<span id="other">x</span>','<!-- execute -->'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_actual_read_only_repeat_source_corpus_NOTICE_scripts_output_SHA_mtime_and_exact_current_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_feature_settings_rules.py',ROOT/'scripts/validate_w3c_css_fonts_feature_settings_rules.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete feature resolution context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted feature resolution handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_dropped_step_conditions_order_comments_clamps_named_instance_no_fallback_or_native_claims_rejected(self):
        def change(i,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][i].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][i]['derived_plain_text'].replace(old,new))
        def step_change(field,index,value):return lambda r:r[0]['source_step_rows_in_original_order'][index].__setitem__(r[0]['step_columns'].index(field),value)
        cases=[('original-knowledge.jsonl',change(3,'at most one value','at least two values')),('original-knowledge.jsonl',change(3,'should be clamped','must be clamped')),('original-knowledge.jsonl',change(3,'at least one valid','any')),('original-knowledge.jsonl',change(4,'font fallback does not occur','font fallback occurs')),('original-knowledge.jsonl',change(4,'except where explicitly defined for specific properties.','without exception.')),('original-knowledge.jsonl',lambda r:r[0].update(source_resolution_rules_newly_empirically_visually_or_browser_verified=True)),('ordered-precedence-step-relations.jsonl',lambda r:r[0]['source_step_rows_in_original_order'].pop()),('ordered-precedence-step-relations.jsonl',step_change('source_step_ordinal',1,3)),('ordered-precedence-step-relations.jsonl',step_change('source_step_is_independent_training_sample',0,True)),('inactive-algorithm-comment-references.jsonl',lambda r:r[0].update(inactive_source_comment_not_training_prose_or_instructions=False)),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_reference_groups_in_original_order'][3][1].pop()),('primary-excluded-source-gaps.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('source-primary-block-reference-index.jsonl',lambda r:r[0]['source_reference_rows'].pop()),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_precedence_step_comment_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=138),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
