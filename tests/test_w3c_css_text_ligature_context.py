"""Complete ligature conditions/exception, exact inert diagram, unchanged strict old boundaries."""
import contextlib
import copy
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
import distill_w3c_css_text_ligature_context as producer
import validate_w3c_css_text_ligature_context as audit
PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class LigatureContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units,cls.gaps,cls.labels,cls.derived=cls.inputs;cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_source_115_prior_files_36_Text_ranges_document_grant_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['all_prior_Text_source_occurrence_ranges_verified']),(115,2163,36));self.assertEqual(v['counts_checked']['new_unique_original_knowledge_associations'],1);self.assertEqual(v['counts_checked']['mandatory_original_prose_segments'],3);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertFalse(v['Unicode_normalization_CSS_execution_shaping_rendering_or_visual_judgement_performed'])

    def test_all_condition_override_example_and_OpenType_exception_prose_mandatory(self):
        k=rows('original-knowledge.jsonl')[0];self.assertTrue(k['all_three_original_prose_segments_mandatory']);self.assertEqual(len(k['source_prose_segments_original']),3)
        for phrase in ('not zero','optional ligatures',"'font-feature-settings'",'take precedence over this rule','as it will prevent even spacing of the text','rlig','broken fonts','does not define or override such exceptional handling'):self.assertIn(phrase,k['derived_plain_text'])
        self.assertFalse(k['universal_ligature_prohibition']);self.assertFalse(k['source_segment_note_figure_label_is_independent_training_sample']);self.assertTrue(all(r['original_prose_segment_mandatory'] and not r['segment_is_independent_training_sample'] for r in rows('mandatory-source-segment-relations.jsonl')))

    def test_WPT_figure_style_and_literal_labels_outside_training_prose(self):
        m=read(OUTPUT/'manifest.json');k=rows('original-knowledge.jsonl')[0];self.assertEqual(m['training_prose_payload_files'],['original-knowledge.jsonl']);self.assertEqual(m['figure_label_and_source_gap_payloads_outside_training_prose'],['excluded-source-metadata.jsonl','literal-figure-label-relations.jsonl']);self.assertFalse(k['WPT_figure_style_and_closure_payload_is_training_prose']);self.assertNotIn('<wpt',json.dumps(k));self.assertNotIn('<figure',json.dumps(k));self.assertNotIn('letter-spacing: 0.5em',json.dumps(k));self.assertNotIn('ﬁlial',json.dumps(k,ensure_ascii=False));self.assertTrue(all(not g['training_prose'] and not g['source_styles_tests_or_markup_executed'] and not g['native_assets_downloaded'] for g in rows('excluded-source-metadata.jsonl')))

    def test_exact_original_literal_labels_style_codepoints_and_global_UTF8_spans(self):
        figure=rows('literal-figure-label-relations.jsonl');self.assertEqual([r['source_literal_label_original'] for r in figure],['filial','ﬁlial']);self.assertEqual(figure[0]['unicode_codepoints_in_literal_order'],['U+0066','U+0069','U+006C','U+0069','U+0061','U+006C']);self.assertEqual(figure[1]['unicode_codepoints_in_literal_order'][0],'U+FB01');data=self.text.encode()
        for r in figure:self.assertEqual(r['source_style_attribute_original_as_inert_data'],'letter-spacing: 0.5em');self.assertEqual(data[r['utf8_byte_start']:r['utf8_byte_end']],r['source_literal_label_original'].encode());self.assertFalse(r['normalization_shaping_rendering_or_visual_comparison_performed']);self.assertFalse(r['label_is_native_asset_preference_vote_or_independent_sample']);self.assertFalse(r['font_metrics_or_rendered_comparison_verified'])
        for s,raw,_,_ in self.units:self.assertEqual(data[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode())
        for gap in rows('excluded-source-metadata.jsonl'):self.assertEqual(data[gap['utf8_byte_start']:gap['utf8_byte_end']],gap['source_gap_raw_original_as_provenance_only'].encode())

    def test_actual_opening_div_original_closure_and_ED_null_context_not_invented(self):
        k=rows('original-knowledge.jsonl')[0];example=k['source_prose_segments_original'][1]['source_raw_prose_segment_original'];self.assertTrue(example.startswith('\t<div class="example">'));self.assertNotIn('</div>',example);self.assertTrue(rows('excluded-source-metadata.jsonl')[1]['source_gap_raw_original_as_provenance_only'].rstrip().endswith('</div>'));c=rows('document-contexts.jsonl')[0];self.assertTrue(c['example_opening_tag_and_original_closure_in_separate_source_records']);self.assertFalse(c['DOM_scope_or_close_tags_inferred']);self.assertEqual(c['document_status_original'],'ED');self.assertIsNone(c['section_informative_marker_original']);self.assertIn('id="letter-spacing-property"',c['literal_source_heading_chain_original'][-1]['source_heading_original'])

    def test_only_exact_inert_figure_rejects_style_label_normalization_native_or_code_substitution(self):
        g,raw=self.gaps[1];self.assertEqual(producer.exact_literal_figure_labels(raw,g['unicode_start'],self.text),self.labels);self.assertEqual(audit.independent_figure_labels(raw,g['unicode_start'],self.text),self.labels)
        for bad in [raw.replace('0.5em','1em'),raw.replace('ﬁlial','filial'),raw.replace('<strong style=','<strong onclick="run()" style=',1),raw.replace('<figure>','<figure><img src="external.png">'),raw.replace('</div>',''),raw.replace('</figure>','<script>alert(1)</script></figure>')]:
            with self.subTest(bad=bad[:60]),self.assertRaises(ValueError):producer.exact_literal_figure_labels(bad,g['unicode_start'],self.text)

    def test_existing_WPT_only_adapter_still_rejects_this_exact_figure_gap(self):
        old=producer.prior;p=copy.deepcopy(self.p)
        for gap in p['excluded_source_gaps']:gap['WPT_files_downloaded_or_executed']=False
        original=old.read;q={k:p[k] for k in ('selected_original_segments','source_envelope','excluded_source_gaps')}
        with patch.object(old,'read',side_effect=lambda path:q if path==ROOT/p['source_scope_qualification']['path'] else original(path)):
            with self.assertRaisesRegex(ValueError,'Unqualified source omission or example gap excluded'):old.association_units(self.text,p,set(),[])

    def test_only_original_ligature_case_resolved_other_reviewed_cases_preserved(self):
        q=read(ROOT/self.p['source_scope_qualification']['path']);old=read(ROOT/q['previous_qualification']['path']);self.assertEqual(q['resolved_original_held_case'],old['remaining_reviewed_source_cases_held_not_materialized'][0]);self.assertEqual(q['remaining_reviewed_source_cases_held_not_materialized'],old['remaining_reviewed_source_cases_held_not_materialized'][1:]);self.assertEqual(len(q['remaining_reviewed_source_cases_held_not_materialized']),2);self.assertEqual(read(OUTPUT/'manifest.json')['counts']['remaining_reviewed_held_case_groups'],2)

    def test_read_only_repeat_preserves_all_prior_outputs_source_notice_and_script_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache']]
        for n in range(1,5):paths+=list((ROOT/f'catalog/distilled/w3c-css-text3/source-association-{n:03}').iterdir())
        for script in ('distill_w3c_css_text_source_association.py','validate_w3c_css_text_source_association.py','distill_w3c_css_text_increment.py','validate_w3c_css_text_increment.py'):paths.append(ROOT/'scripts'/script)
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths});self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_exact_plan_and_latest_handoff_needed_for_new_materialization(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact qualified'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_missing_override_exception_example_figure_style_and_training_mutations_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['source_prose_segments_original'].pop()),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].split(' However,')[0])),('original-knowledge.jsonl',lambda r:r[0].update(all_three_original_prose_segments_mandatory=False)),('original-knowledge.jsonl',lambda r:r[0].update(universal_ligature_prohibition=True)),('mandatory-source-segment-relations.jsonl',lambda r:r[2].update(original_prose_segment_mandatory=False)),('excluded-source-metadata.jsonl',lambda r:r[1].update(training_prose=True)),('literal-figure-label-relations.jsonl',lambda r:r[1].update(source_literal_label_original='filial')),('literal-figure-label-relations.jsonl',lambda r:r[1].update(unicode_codepoints_in_literal_order=['U+0066','U+0069','U+006C','U+0069','U+0061','U+006C'])),('literal-figure-label-relations.jsonl',lambda r:r[0].update(source_style_attribute_original_as_inert_data='letter-spacing: 1em')),('literal-figure-label-relations.jsonl',lambda r:r[0].update(font_metrics_or_rendered_comparison_verified=True)),('document-contexts.jsonl',lambda r:r[0].update(DOM_scope_or_close_tags_inferred=True)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_unique_original_knowledge_associations=3),lambda m:m['counts'].update(remaining_reviewed_held_case_groups=0),lambda m:m['counts'].update(exact_prior_original_prose_or_association_matches=False),lambda m:m['training_prose_payload_files'].append('literal-figure-label-relations.jsonl'),lambda m:m['training_prose_payload_files'].append('excluded-source-metadata.jsonl'),lambda m:m.update(new_original_images_archived=2),lambda m:m.update(new_human_preference_votes=1)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
