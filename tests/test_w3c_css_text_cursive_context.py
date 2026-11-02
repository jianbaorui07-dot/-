"""Whole cursive context, original table captions/types and reference-only native assets."""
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
import distill_w3c_css_text_cursive_context as producer
import validate_w3c_css_text_cursive_context as audit
PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class CursiveContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units,cls.table,cls.rawtable,cls.table_rows,cls.events,cls.gaps,cls.derived=cls.inputs;cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_source_116_prior_files_39_ranges_explicit_document_grant_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['all_prior_Text_source_occurrence_ranges_verified']),(116,2164,39));self.assertEqual(v['counts_checked']['new_unique_original_knowledge_associations'],1);self.assertEqual(v['counts_checked']['new_original_source_occurrences'],4);self.assertEqual(v['counts_checked']['source_only_image_reference_relations_not_verified_assets'],5);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_both_alternatives_all_caption_rows_and_full_scope_warning_one_mandatory_sample(self):
        k=rows('original-knowledge.jsonl')[0];self.assertTrue(k['all_three_original_prose_segments_and_whole_table_context_mandatory']);self.assertEqual(len(k['source_prose_segments_original']),3);self.assertEqual(len(k['source_caption_and_label_rows_original']),5);text=k['derived_plain_text_in_original_component_order']
        for phrase in ('If it is able','Otherwise','must not','Both cases will result in an effective spacing of zero','typeface','calligraphic preferences','U+0640 ـ ARABIC TATWEEL','outside the scope of CSS','non-interoperable results'):self.assertIn(phrase,text)
        self.assertLess(text.index('Below are some appropriate'),text.index('BAD Even distribution'));self.assertLess(text.index('BAD Even distribution'),text.index('Note: Proper cursive elongation'));self.assertFalse(k['synthetic_preference_pairs_created']);self.assertFalse(k['source_component_caption_or_label_is_independent_training_sample'])

    def test_original_reference_dash_BAD_OK_null_class_empty_alt_sum_and_full_caption_conditions(self):
        r=rows('original-caption-label-relations.jsonl');self.assertEqual([x['derived_label_text'] for x in r],['—','BAD','OK','OK','BAD']);self.assertIsNone(r[0]['source_label_class_original']);self.assertIn('&mdash;',r[0]['source_label_original']);self.assertTrue(all(x['source_alt_original']=='' for x in r));self.assertIn('&sum;<var>letter-spacing</var>',r[2]['source_caption_original']);self.assertIn('∑letter-spacing',r[2]['derived_caption_plain_text']);self.assertNotIn('Σ',r[2]['derived_caption_plain_text']);self.assertIn('non-Arabic characters',r[3]['derived_caption_plain_text']);self.assertIn('typographic color and obfuscates word boundaries',r[4]['derived_caption_plain_text']);self.assertTrue(all(not x['original_source_label_is_new_human_preference_vote'] and not x['current_visual_grounding_or_comparison_performed'] for x in r))

    def test_five_assets_reference_only_without_inferred_image_licence_download_SHA_or_visual_grounding(self):
        k=rows('original-knowledge.jsonl')[0];self.assertFalse(k['original_image_rights_inferred_from_document_grant']);self.assertFalse(k['assets_downloaded_or_byte_SHA_verified']);self.assertTrue(k['table_captions_are_original_text_with_unresolved_visual_grounding']);self.assertFalse(k['source_table_labels_are_new_human_preference_votes']);self.assertNotIn('<img',json.dumps(k));self.assertNotIn('images/arabic-stretch',json.dumps(k))
        assets=rows('source-only-image-reference-relations.jsonl');self.assertEqual([x['source_relative_asset_path_original'] for x in assets],producer.ASSETS)
        for a in assets:self.assertEqual(a['native_asset_state'],'source_reference_only_not_downloaded_or_byte_SHA_verified');self.assertEqual(a['native_data_licence_evidence_status'],'not_inferred_from_document_grant');self.assertFalse(a['new_native_image_archived']);self.assertFalse(a['new_human_preference_vote']);self.assertFalse(a['pixels_normalized_or_visual_comparison_performed'])

    def test_actual_independent_lexical_table_parser_matches_inert_HTMLParser_without_invented_ends(self):
        self.assertEqual(producer.parse_table(self.rawtable,self.table['unicode_start'],self.text),(self.table_rows,self.events));self.assertEqual(audit.independent_table(self.rawtable,self.table['unicode_start'],self.text),(self.table_rows,self.events));self.assertEqual(len(self.events),39);self.assertNotIn('</tr>',self.rawtable);self.assertNotIn('</td>',self.rawtable);self.assertNotIn('</th>',self.rawtable);self.assertEqual(len([e for e in self.events if e['tag_original']=='img']),5)

    def test_table_rejects_extra_native_or_remote_refs_style_code_changed_rows_captions_or_inserted_endings(self):
        bads=[self.rawtable.replace('images/arabic-stretch-spaced.png','https://example.invalid/remote.png'),self.rawtable.replace(' alt=""',' onerror="run()" alt=""',1),self.rawtable.replace('<table class="data">','<table style="color:red">'),self.rawtable.replace('non-Arabic characters','Arabic characters'),self.rawtable.replace('&sum;','Σ'),self.rawtable.replace('<tr>','<tr></tr>',1),self.rawtable.replace('</table>','<script>alert(1)</script></table>'),self.rawtable[:self.rawtable.rfind('<tr>')]+'</table>']
        for raw in bads:
            with self.subTest(raw=raw[:70]),self.assertRaises((ValueError,AssertionError)):producer.parse_table(raw,self.table['unicode_start'],self.text)

    def test_actual_h4_ED_null_literal_opening_closure_and_first_row_header_semantics_not_inferred(self):
        c=rows('document-contexts.jsonl')[0];self.assertEqual(c['document_status_original'],'ED');self.assertIsNone(c['section_informative_marker_original']);self.assertEqual([h['source_heading_level'] for h in c['literal_source_heading_chain_original']],[2,3,4]);self.assertIn('id="cursive-tracking"',c['literal_source_heading_chain_original'][-1]['source_heading_original']);self.assertTrue(self.units[1][1].startswith('\t<div class="example">'));self.assertNotIn('</div>',self.units[1][1]);self.assertIn('</div>',rows('source-structural-gap-provenance.jsonl')[-1]['source_gap_raw_original_as_provenance_only']);self.assertFalse(rows('table-source-provenance.jsonl')[0]['implicit_end_tags_or_first_row_header_semantics_inferred'])

    def test_every_prose_caption_table_asset_and_gap_global_UTF8_source_span(self):
        data=self.text.encode()
        for s,raw,_,_ in self.units:self.assertEqual(data[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode())
        self.assertEqual(data[self.table['utf8_byte_start']:self.table['utf8_byte_end']],self.rawtable.encode())
        for c in self.table_rows:self.assertEqual(data[c['caption_utf8_byte_start']:c['caption_utf8_byte_end']],c['source_caption_original'].encode())
        for a in rows('source-only-image-reference-relations.jsonl'):self.assertEqual(data[a['source_utf8_byte_start']:a['source_utf8_byte_end']],a['source_image_tag_original'].encode())
        for gap,raw in self.gaps:self.assertEqual(data[gap['utf8_byte_start']:gap['utf8_byte_end']],raw.encode())

    def test_only_cursive_held_case_resolved_boundary_shaping_preserved(self):
        q=read(ROOT/self.p['source_scope_qualification']['path']);old=read(ROOT/q['previous_qualification']['path']);self.assertEqual(q['resolved_original_held_case'],old['remaining_reviewed_source_cases_held_not_materialized'][0]);self.assertEqual(q['remaining_reviewed_source_cases_held_not_materialized'],old['remaining_reviewed_source_cases_held_not_materialized'][1:]);self.assertEqual(len(q['remaining_reviewed_source_cases_held_not_materialized']),1);self.assertIn('boundary_shaping',q['remaining_reviewed_source_cases_held_not_materialized'][0]['case'])

    def test_read_only_repeat_all_prior_originals_outputs_source_notice_and_script_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache']]+list((ROOT/'catalog/distilled/w3c-css-text3/ligature-context-001').iterdir())
        for script in ('distill_w3c_css_text_ligature_context.py','validate_w3c_css_text_ligature_context.py','distill_w3c_css_text_source_association.py','validate_w3c_css_text_source_association.py'):paths.append(ROOT/'scripts'/script)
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

    def test_rehashed_alternative_warning_label_null_alt_caption_asset_rights_training_or_vote_mutations_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['source_prose_segments_original'].pop()),('original-knowledge.jsonl',lambda r:r[0]['source_caption_and_label_rows_original'].pop()),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text_in_original_component_order=r[0]['derived_plain_text_in_original_component_order'].split(' Note: Proper cursive')[0])),('original-knowledge.jsonl',lambda r:r[0].update(source_table_labels_are_new_human_preference_votes=True)),('original-caption-label-relations.jsonl',lambda r:r[0].update(source_label_class_original='')),('original-caption-label-relations.jsonl',lambda r:r[3].update(derived_caption_plain_text=r[3]['derived_caption_plain_text'].replace('non-Arabic','Arabic'))),('original-caption-label-relations.jsonl',lambda r:r[2].update(derived_label_text='BAD')),('source-only-image-reference-relations.jsonl',lambda r:r[0].update(source_alt_original=None)),('source-only-image-reference-relations.jsonl',lambda r:r[0].update(native_asset_state='downloaded_and_verified')),('source-only-image-reference-relations.jsonl',lambda r:r[0].update(native_data_licence_evidence_status='W3C-image-grant-inferred')),('table-source-provenance.jsonl',lambda r:r[0].update(implicit_end_tags_or_first_row_header_semantics_inferred=True)),('license-context.jsonl',lambda r:r[0].update(document_and_caption_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_unique_original_knowledge_associations=5),lambda m:m['counts'].update(remaining_reviewed_held_case_groups=0),lambda m:m['counts'].update(new_independent_component_caption_label_or_asset_samples=False),lambda m:m['training_prose_payload_files'].append('table-source-provenance.jsonl'),lambda m:m['training_prose_payload_files'].append('source-only-image-reference-relations.jsonl'),lambda m:m.update(new_original_images_archived=5),lambda m:m.update(new_human_preference_votes=4)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
