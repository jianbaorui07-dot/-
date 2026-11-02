"""Whole family type conditions, generic classes, system values/nulls and inert source code."""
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
import distill_w3c_css_fonts_family_context as producer
import validate_w3c_css_fonts_family_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class FamilyContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/missing-weight-context-001',cls.verified)

    def test_whole_actual_source_full_corpus_grant_NOTICE_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(125,2178,24));self.assertTrue(v['three_name_types_only_two_usable_with_font_family_condition_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_five_whole_source_spans_fallback_conditions_three_types_two_usable_and_original_typo(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);s=k[0]['mandatory_complete_original_segments'];self.assertEqual(len(s),5);self.assertIn('If neither Helvetica nor Verdana is present',s[0]['derived_plain_text']);self.assertIn("generic font-family ''sans-serif''",s[0]['derived_plain_text']);self.assertEqual(s[1]['derived_plain_text'],'There are three types of font family names, two of which may be used with this property:');self.assertIn('locally-instaled font',s[2]['derived_plain_text']);self.assertIn('might be a web font.',s[2]['derived_plain_text']);self.assertFalse(k[0]['original_typo_or_null_definition_ids_normalized'])

    def test_all_three_generic_classes_coverage_match_absence_and_full_fallback_specificity_quoting_limits(self):
        body=rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments'][3]['derived_plain_text'];classes=rows('generic-family-classifications.jsonl')[0]['source_generic_family_classification_members'];self.assertEqual([x['ordinal_in_original_numbered_classification'] for x in classes],[1,2,3]);self.assertTrue(all(x['classification_order_is_not_a_procedure_or_independent_sample'] for x in classes))
        for value in ('all Unicode characters and will always match','all Unicode characters but may not match','writing-system specific','only apply to a subset of Unicode characters','generic(fangsong)','append a generic font family as a last alternative','more specific generic font family, if applicable','cannot be quoted','otherwise they are interpreted as a <<font-family-name>>'):
            self.assertIn(value,body)

    def test_all_six_system_font_shorthand_values_null_IDs_and_font_family_prohibition_not_native_fonts(self):
        ui=rows('system-font-definition-members.jsonl')[0];members=ui['source_nested_system_font_definition_members'];self.assertEqual([x['source_value_original'] for x in members],['caption','icon','menu','message-box','small-caption','status-bar']);self.assertTrue(all(x['source_dfn_id_original'] is None and x['implicit_dt_dd_endings_not_inserted'] for x in members));self.assertTrue(ui['source_font_shorthand_values_are_not_new_native_font_families']);body=rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments'][4]['derived_plain_text'];self.assertIn("may not be used with the ''font-family'' property",body);self.assertIn("can be used with the ''font'' shorthand",body);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_types_UI_values_or_generic_classes_are_new_native_fonts'])

    def test_all_seven_literal_types_preserved_as_text_not_HTML_and_all_38_event_positions_after_multiple_masks(self):
        grammar=rows('literal-type-grammar-context.jsonl')[0]['source_literal_type_grammar_tokens'];self.assertEqual(len(grammar),7);events=[]
        for g in rows('compact-literal-markup-provenance.jsonl'):events.extend(dict(zip(g['event_columns'],r)) for r in g['source_literal_event_rows'])
        self.assertEqual(len(events),38)
        for e in events:self.assertEqual(self.text[e['source_unicode_start']:e['source_unicode_end']],e['source_token_original'])
        for entry in grammar:self.assertEqual(self.text[entry['unicode_start']:entry['unicode_end']],entry['source_literal_type_token_original'])
        self.assertFalse(any('<<' in e['source_token_original'] for e in events));self.assertFalse(any(e['source_token_original'] in ('</dt>','</dd>') for e in events));self.assertIn('<<generic-font-family>>',rows('original-knowledge.jsonl')[0]['derived_plain_text'])

    def test_whole_CSS_example_and_WPT_quarantined_not_executed_or_synthetic_training_targets(self):
        css=rows('inert-CSS-example-context.jsonl')[0];self.assertIn('font-family: Helvetica, Verdana, sans-serif;',css['source_raw_pre_example_original']);self.assertFalse(css['source_CSS_or_system_font_selection_executed']);self.assertFalse(css['source_example_is_independent_training_sample_or_new_model_target']);body=(OUTPUT/'original-knowledge.jsonl').read_text();self.assertNotIn('<pre>',body);self.assertNotIn('<wpt>',body);self.assertNotIn('system-fonts-serialization.tentative.html',body);g=rows('excluded-source-gap-provenance.jsonl');self.assertIn('<pre>',g[0]['source_raw_gap_original']);self.assertIn('<wpt>',g[-1]['source_raw_gap_original']);self.assertIn('</dd>',g[-1]['source_raw_gap_original']);self.assertTrue(rows('document-contexts.jsonl')[0]['explicit_outer_system_dd_end_tag_is_in_trailing_provenance'])

    def test_full_envelope_exact_partition_global_UTF8_gaps_and_original_endings(self):
        gaps=rows('excluded-source-gap-provenance.jsonl');pieces=[gaps[0]['source_raw_gap_original']]
        for i,(s,raw,_,_) in enumerate(self.units):
            pieces.append(raw);self.assertEqual(self.text.encode()[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode())
            if i<4:pieces.append(gaps[i+1]['source_raw_gap_original'])
        pieces.append(gaps[-1]['source_raw_gap_original']);env=self.p['source_envelope'];self.assertEqual(''.join(pieces),self.text[env['unicode_start']:env['unicode_end']]);self.assertEqual(len(''.join(pieces).encode()),3053);self.assertTrue(all(not x['training_prose'] for x in gaps));self.assertFalse(rows('original-knowledge.jsonl')[0]['source_CSS_or_WPT_executed_or_rendered'])

    def test_existing_full_family_selection_reference_and_all_recent_original_files_required(self):
        ref=rows('related-existing-source-reference.jsonl')[0];self.assertFalse(ref['copied_or_recounted_as_new_knowledge']);self.assertEqual(ref['manifest_sha256'],sha((ROOT/ref['manifest']).read_bytes()));self.assertIn('catalog/distilled/w3c-css-fonts4/missing-weight-context-001/original-knowledge.jsonl',self.files);old=list(producer.prior.inputs(ROOT/self.p['frozen_missing_weight_plan']['path']));old[4]=dict(old[4]);old[4].pop('catalog/distilled/w3c-css-fonts4/weight-definition-context-001/original-knowledge.jsonl')
        with patch.object(producer.prior,'inputs',return_value=tuple(old)):
            with self.assertRaisesRegex(ValueError,'All125 original'):producer.inputs(PLAN)

    def test_rich_parser_rejects_invented_DT_DD_endings_source_CSS_WPT_script_and_style(self):
        for raw in (self.units[2][1]+'</dd>',self.units[3][1]+'</dt>',self.units[4][1].replace('<dd>','<dd style="font-family:caption">',1),'<pre>font-family: Helvetica</pre>','<wpt>system-fonts.html</wpt>','<script>run()</script>'):
            with self.assertRaises(ValueError):producer.parse_rich(raw,0)

    def test_read_only_repeat_preserves_source_NOTICE_all_old_outputs_and_accepted_code_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_missing_weight.py',ROOT/'scripts/validate_w3c_css_fonts_missing_weight.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_first_plan_and_latest_exact_handoff_required_for_new_materialization(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted complete family'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted family handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_missing_classes_usage_restrictions_UI_values_null_ids_types_code_quarantine_or_votes_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('two of which may be used with this property:','all of which may be used with this property:'))),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('cannot be quoted','can be quoted'))),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('locally-instaled','locally-installed'))),('generic-family-classifications.jsonl',lambda r:r[0]['source_generic_family_classification_members'].pop()),('system-font-definition-members.jsonl',lambda r:r[0]['source_nested_system_font_definition_members'].pop(1)),('system-font-definition-members.jsonl',lambda r:r[0]['source_nested_system_font_definition_members'][0].update(source_dfn_id_original='')),('literal-type-grammar-context.jsonl',lambda r:r[0]['source_literal_type_grammar_tokens'].pop()),('inert-CSS-example-context.jsonl',lambda r:r[0].update(source_CSS_or_system_font_selection_executed=True)),('excluded-source-gap-provenance.jsonl',lambda r:r[-1].update(training_prose=True)),('compact-literal-markup-provenance.jsonl',lambda r:r[1]['source_literal_event_rows'].pop()),('related-existing-source-reference.jsonl',lambda r:r[0].update(copied_or_recounted_as_new_knowledge=True)),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='CRD')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_type_class_UI_value_code_WPT_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=124),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
