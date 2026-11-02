"""Whole kerning definitions, CJK/mode/order restrictions and source-only SVG execution boundary."""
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
import distill_w3c_css_fonts_kerning_context as producer
import validate_w3c_css_fonts_kerning_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class KerningContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/family-definition-context-001',cls.verified)

    def test_complete_actual_source_all_original_corpus_grant_NOTICE_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(126,2179,29));self.assertTrue(v['all_fixed_width_no_data_CJK_palt_apkn_modes_legacy_table_order_auto_qualifications_preserved']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_both_complete_definition_scope_paragraphs_all_three_values_and_explicit_endings(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);s=k[0]['mandatory_complete_original_segments'];self.assertEqual(len(s),4);self.assertIn('not intended to apply to fixed-width glyphs',s[0]['derived_plain_text']);self.assertIn('to do so is an error.',s[0]['derived_plain_text']);self.assertIn('controls metric kerning',s[0]['derived_plain_text']);members=rows('source-kerning-definition-members.jsonl')[0]['source_kerning_definition_members'];self.assertEqual([r['source_value_original'] for r in members],['auto','normal','none']);self.assertTrue(all(r['explicit_dt_dd_end_tags_originally_present'] for r in members));self.assertEqual(members[0]['source_dfn_title_original'],'auto!!font-kerning');self.assertIn('at the discretion of the user agent',members[0]['source_raw_definition_original']);self.assertIn('proportionally-spaced glyphs',members[1]['source_raw_definition_original']);self.assertIn('kerning is not applied',members[2]['source_raw_definition_original'])

    def test_entire_CJK_proportional_alternate_requested_palt_without_kerning_apkn_not_kern_if_available_conditions(self):
        body=rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments'][3]['derived_plain_text']
        for text in ('do not include kerning data','no visible effect.','Proportional Alternate Widths','full-em widths','re-spaced to be proportional','In that case, if requested','valid to apply palt. if requested, and not apply kerning','if kerned, the kern feature should not be used','instead, if available','apkn'):
            self.assertIn(text,body)
        self.assertIn('</span>. if requested',self.units[3][1])

    def test_horizontal_sideways_kern_upright_vertical_vkrn_legacy_table_and_letter_spacing_after_order(self):
        body=self.units[3][2]
        for text in ('horizontal [=typographic modes=]','[=sideways typesetting=]','[=upright typesetting=]','vkrn','must also support fonts that only support kerning','kern font table','letter spacing adjustments are made after kerning has been applied.'):
            self.assertIn(text,body)
        self.assertIn('<em>after</em>',self.units[3][1]);self.assertEqual(len(rows('explicit-source-paragraph-relations.jsonl')),6)

    def test_full_auto_normal_and_performance_scope_source_claims_not_new_votes_or_benchmarks(self):
        k=rows('original-knowledge.jsonl')[0];body=k['mandatory_complete_original_segments'][3]['derived_plain_text']
        for text in ('whether to apply kerning or not','text size, script','explicitly enable kerning of proportionally-spaced glyphs','performance is more important than precise appearance','generally does not have a large impact on text rendering speed.'):
            self.assertIn(text,body)
        self.assertFalse(k['source_performance_claim_independently_benchmarked']);self.assertFalse(k['source_author_preference_statements_are_new_human_votes']);self.assertFalse(k['human_preference_vote'])

    def test_original_SVG_object_tag_path_MIME_reference_only_not_fetched_embedded_executed_or_native_rights(self):
        svg=rows('reference-only-SVG-object-context.jsonl')[0];self.assertEqual((svg['source_object_path_original'],svg['source_object_MIME_original']),('images/kerning.svg','image/svg+xml'));self.assertEqual(svg['source_object_tag_original'],'<object data="images/kerning.svg" type="image/svg+xml"></object>');self.assertTrue(svg['source_object_is_reference_only_not_accepted_native_asset']);self.assertFalse(svg['SVG_fetched_embedded_rendered_or_executed']);self.assertFalse(svg['native_SVG_bytes_or_SHA_verified']);self.assertFalse(svg['native_SVG_or_embedded_program_permissions_inferred_from_document_grant']);self.assertNotIn('<object ',(OUTPUT/'original-knowledge.jsonl').read_text());self.assertEqual(rows('source-caption-relation.jsonl')[0]['derived_caption_plain_text'],'Kerning proportionally-spaced Latin characters')

    def test_compact_58_original_events_preserve_all_six_p_and_three_dt_dd_explicit_endings_title_href_and_source_positions(self):
        events=[]
        for g in rows('compact-literal-markup-provenance.jsonl'):events.extend(dict(zip(g['event_columns'],r)) for r in g['source_literal_event_rows'])
        self.assertEqual(len(events),58)
        for e in events:self.assertEqual(self.text[e['source_unicode_start']:e['source_unicode_end']],e['source_token_original'])
        self.assertEqual(sum(e['source_token_original']=='</p>' for e in events),6);self.assertEqual(sum(e['source_token_original']=='</dt>' for e in events),3);self.assertEqual(sum(e['source_token_original']=='</dd>' for e in events),3);hrefs=[e['source_attributes_as_inert_data'] for e in events if e['tag_original']=='a' and e['event_kind']=='start_tag'];self.assertEqual(hrefs,[[['href',u]] for u in producer.FEATURE_URLS]);self.assertTrue(any(e['source_attributes_as_inert_data']==[['id','font-kerning-normal-value'],['title','normal!!font-kerning']] for e in events))

    def test_whole_UTF8_envelope_property_fields_WPT_and_object_gaps_only_outside_training(self):
        g=rows('excluded-source-gap-provenance.jsonl');pieces=[g[0]['source_raw_gap_original']]
        for i,(s,raw,_,_) in enumerate(self.units):
            pieces.append(raw);self.assertEqual(self.text.encode()[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode())
            if i<3:pieces.append(g[i+1]['source_raw_gap_original'])
        env=self.p['source_envelope'];self.assertEqual(''.join(pieces),self.text[env['unicode_start']:env['unicode_end']]);self.assertEqual(len(''.join(pieces).encode()),3853);self.assertTrue(all(not e['training_prose'] for e in g));self.assertEqual(len(rows('source-property-metadata.jsonl')[0]['fields']),8);self.assertIn('<wpt>',rows('source-WPT-provenance.jsonl')[0]['source_raw_WPT_metadata_original']);self.assertNotIn('<wpt>',(OUTPUT/'original-knowledge.jsonl').read_text())

    def test_old_implicit_parser_still_rejects_explicit_p_and_SVG_style_script_or_missing_prior_corpus_rejected(self):
        with self.assertRaises(ValueError):producer.prior.parse_rich(self.units[0][1],self.units[0][0]['unicode_start'])
        for raw in ('<object data="images/kerning.svg"></object>','<p style="font-kerning:none">quote</p>','<script>run()</script>','<a href="https://unreviewed.invalid/">quote</a>'):
            with self.assertRaises(ValueError):producer.parse_rich(raw,0)
        old=list(producer.prior.inputs(ROOT/self.p['frozen_family_definition_plan']['path']));old[4]=dict(old[4]);old[4].pop('catalog/distilled/w3c-css-fonts4/missing-weight-context-001/original-knowledge.jsonl')
        with patch.object(producer.prior,'inputs',return_value=tuple(old)):
            with self.assertRaisesRegex(ValueError,'All126 prior'):producer.inputs(PLAN)

    def test_read_only_repeat_preserves_source_NOTICE_all_old_outputs_and_accepted_code_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_family_context.py',ROOT/'scripts/validate_w3c_css_fonts_family_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_first_plan_and_latest_exact_handoff_required_for_new_work(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted whole kerning'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted kerning handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_missing_fixed_width_CJK_modes_order_scope_values_endings_SVG_rights_WPT_or_votes_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('and to do so is an error.',''))),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('instead, if available','instead'))),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('letter spacing adjustments are made after','letter spacing adjustments are made before'))),('original-knowledge.jsonl',lambda r:r[0].update(source_performance_claim_independently_benchmarked=True)),('source-kerning-definition-members.jsonl',lambda r:r[0]['source_kerning_definition_members'].pop()),('source-kerning-definition-members.jsonl',lambda r:r[0]['source_kerning_definition_members'][0].update(explicit_dt_dd_end_tags_originally_present=False)),('explicit-source-paragraph-relations.jsonl',lambda r:r.pop(3)),('reference-only-SVG-object-context.jsonl',lambda r:r[0].update(native_SVG_or_embedded_program_permissions_inferred_from_document_grant=True)),('reference-only-SVG-object-context.jsonl',lambda r:r[0].update(SVG_fetched_embedded_rendered_or_executed=True)),('source-WPT-provenance.jsonl',lambda r:r[0].update(source_WPT_executed_or_promoted_to_training=True)),('compact-literal-markup-provenance.jsonl',lambda r:r[1]['source_literal_event_rows'].pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[1].update(training_prose=True)),('document-contexts.jsonl',lambda r:r[0].update(work_status_original='Testing')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_paragraph_definition_caption_SVG_WPT_or_source_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=125),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
