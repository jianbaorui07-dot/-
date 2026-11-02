"""Whole missing-weight rules, image-dependent caption context and native-rights boundaries."""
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
import distill_w3c_css_fonts_missing_weight as producer
import validate_w3c_css_fonts_missing_weight as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class MissingWeightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/weight-definition-context-001',cls.verified)

    def test_whole_actual_source_full_prior_corpus_grant_NOTICE_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(124,2177,18));self.assertTrue(v['both_complete_captions_and_image_dependent_intro_kept_together']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_six_whole_source_spans_all_nearby_variable_fractional_synthetic_and_opt_out_rules(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);s=k[0]['mandatory_complete_original_segments'];self.assertEqual(len(s),6);self.assertIn('In general',s[0]['derived_plain_text']);self.assertIn('for a precise definition.',s[0]['derived_plain_text']);self.assertIn('Grey indicates that a face for the desired weight does not exist',s[1]['derived_plain_text'])
        for value in ('some fonts might be configurable so as to support a range of weights','as close as possible','each individual weight in the range','TrueType / OpenType fonts that use variations','wght','Fractional weights are valid.'):
            self.assertIn(value,s[4]['derived_plain_text'])
        for value in ('not well-loved by typographers','families that lack actual bold faces','For the purposes of font matching','must be treated as if they exist within the family',"'font-synthesis' property."):
            self.assertIn(value,s[5]['derived_plain_text'])
        self.assertFalse(k[0]['source_typographer_statement_is_new_human_preference_vote']);self.assertFalse(k[0]['source_typographer_statement_independently_verified']);self.assertFalse(k[0]['full_font_matching_algorithm_claimed_delivered'])

    def test_both_complete_captions_image_alt_paths_string_dimensions_reference_only_not_rights_or_votes(self):
        c=rows('source-caption-relations.jsonl');self.assertEqual([x['derived_caption_plain_text'] for x in c],['Weight mappings for a font family with 400, 700 and 900 weight faces','Weight mappings for a font family with 300 and 600 weight faces']);f=rows('reference-only-image-contexts.jsonl');self.assertEqual([(x['source_image_path_original'],x['source_width_original'],x['source_height_original']) for x in f],[('images/optimaweights.png','697','127'),('images/hiraginoweights.png','692','123')]);self.assertEqual(f[0]['source_image_alt_original'],'weight mappings for a family with 400, 700 and 900 weights');self.assertTrue(all(not x['native_image_bytes_or_SHA_verified'] and not x['native_image_data_licence_inferred_from_document_grant'] and not x['source_image_downloaded_or_rendered'] for x in f));self.assertTrue(all(not x['caption_is_independent_training_sample_or_new_human_vote'] for x in c))

    def test_full_UTF8_envelope_partition_has_exact_div_figure_images_only_outside_training(self):
        gaps=rows('excluded-source-gap-provenance.jsonl');pieces=[]
        for i,(s,raw,_,_) in enumerate(self.units):
            pieces.append(raw);self.assertEqual(self.text.encode()[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode())
            if i<5:pieces.append(gaps[i]['source_raw_gap_original'])
        env=self.p['source_envelope'];self.assertEqual(''.join(pieces),self.text[env['unicode_start']:env['unicode_end']]);self.assertEqual(len(''.join(pieces).encode()),2197);self.assertTrue(all(not g['training_prose'] for g in gaps));self.assertIn('<img ',gaps[1]['source_raw_gap_original']);self.assertIn('</div>',gaps[3]['source_raw_gap_original']);self.assertNotIn('<img ',(OUTPUT/'original-knowledge.jsonl').read_text());self.assertFalse(rows('original-knowledge.jsonl')[0]['native_image_visual_grounding_verified'])

    def test_compact_eight_original_tag_events_source_offsets_axis_code_is_inert_data(self):
        groups=rows('compact-literal-markup-provenance.jsonl');events=[dict(zip(g['event_columns'],r)) for g in groups for r in g['source_literal_event_rows']];self.assertEqual(len(events),8);self.assertEqual(len(groups),3)
        for e in events:self.assertEqual(self.text[e['source_unicode_start']:e['source_unicode_end']],e['source_token_original'])
        self.assertTrue(any(e['source_token_original']=='<code>' for e in events));self.assertTrue(any(e['source_attributes_as_inert_data']==[['href','#font-weight-numeric-values']] for e in events));self.assertTrue(all(not g['source_tags_or_references_interpreted_or_executed'] for g in groups))

    def test_existing_numeric_context_and_recent_original_corpus_required_not_copied(self):
        ref=rows('related-existing-source-reference.jsonl')[0];self.assertFalse(ref['copied_or_recounted_as_new_knowledge']);self.assertEqual(ref['manifest_sha256'],sha((ROOT/ref['manifest']).read_bytes()));self.assertIn('catalog/distilled/w3c-css-fonts4/weight-definition-context-001/original-knowledge.jsonl',self.files);old=list(producer.prior.inputs(ROOT/self.p['frozen_weight_definition_plan']['path']));old[4]=dict(old[4]);old[4].pop('catalog/distilled/w3c-css-fonts4/original-increment-001/original-knowledge.jsonl')
        with patch.object(producer.prior,'inputs',return_value=tuple(old)):
            with self.assertRaisesRegex(ValueError,'All124 prior'):producer.inputs(PLAN)

    def test_original_parser_stays_narrow_for_example_id_native_image_style_or_script(self):
        raw='\t<div class="example" id="ex-nearby-weights">\n'+self.units[1][1]
        with self.assertRaises(ValueError):producer.prior.prior.source.parse_unit(raw,0)
        for body in ('<img src="images/optimaweights.png">','<script>run()</script>','<span style="font-weight:700">quote</span>'):
            with self.assertRaises(ValueError):producer.prior.prior.source.parse_unit(body,0)

    def test_read_only_repeat_keeps_all_prior_outputs_source_NOTICES_and_accepted_code_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_weight_context.py',ROOT/'scripts/validate_w3c_css_fonts_weight_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_first_plan_and_latest_exact_handoff_required_for_new_work(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted missing-weight'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted missing-weight'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_omitted_scope_caption_variable_fractional_opt_out_image_rights_and_vote_mutations_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['mandatory_complete_original_segments'].pop(2)),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('Fractional weights are valid.',''))),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].split('Authors can explicitly avoid')[0])),('original-knowledge.jsonl',lambda r:r[0].update(source_typographer_statement_is_new_human_preference_vote=True)),('source-caption-relations.jsonl',lambda r:r.pop()),('reference-only-image-contexts.jsonl',lambda r:r[0].update(native_image_data_licence_inferred_from_document_grant=True)),('reference-only-image-contexts.jsonl',lambda r:r[1].update(source_image_path_original='downloaded-native.png')),('compact-literal-markup-provenance.jsonl',lambda r:r[-1]['source_literal_event_rows'].pop()),('excluded-source-gap-provenance.jsonl',lambda r:r[1].update(training_prose=True)),('related-existing-source-reference.jsonl',lambda r:r[0].update(copied_or_recounted_as_new_knowledge=True)),('document-contexts.jsonl',lambda r:r[0].update(work_status_original='Testing')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_example_caption_image_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=123),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=2),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
