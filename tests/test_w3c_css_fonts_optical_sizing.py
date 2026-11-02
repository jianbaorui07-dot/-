"""Complete optical rules/implicit definitions, caption provenance and no native promotion."""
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
import distill_w3c_css_fonts_optical_sizing as producer
import validate_w3c_css_fonts_optical_sizing as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class OpticalSizingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/language-override-context-001',cls.verified)

    def test_actual_complete_source_corpus_grant_NOTICE_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(121,2172,6));self.assertTrue(v['whole_original_UTF8_envelope_partition_verified']);self.assertTrue(v['original_implicit_dt_dd_endings_not_invented']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_one_association_all_four_segments_full_seven_rule_notes_and_original_grammar(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);s=k[0]['mandatory_complete_original_segments'];self.assertEqual(len(s),4);self.assertIn('An instance of one such font as a "variable font."',s[0]['derived_plain_text']);self.assertEqual(len(s[3]['source_raw_segment_original'].split('\n\n')),7)
        for term in ('other signals may also be considered','Experiments have shown','might be the best way','unless the change is layout-causing','free to determine','pinch-zoom','accessibility','transform','free to decide','must not synthesize','not performed by the font directly','not supported by the font','clamping','adjusted font size, subject to the above restrictions.'):
            self.assertIn(term,s[3]['derived_plain_text'])
        self.assertFalse(k[0]['source_claim_about_experiments_is_newly_verified_research']);self.assertFalse(k[0]['source_segments_definitions_caption_or_following_blocks_are_independent_samples'])

    def test_whole_auto_none_definitions_and_literal_implicit_endings_not_invented(self):
        d=rows('source-definition-relations.jsonl');self.assertEqual([r['source_value_original'] for r in d],['auto','none']);self.assertTrue(all(r['explicit_dt_dd_end_tags_originally_omitted'] for r in d));self.assertTrue(all(not r['source_member_is_independent_training_sample'] for r in d));self.assertIn('may modify the shape of glyphs',d[0]['source_definition_raw_original']);self.assertIn('must not modify the shape of glyphs for optical size.',d[1]['source_definition_raw_original']);events=rows('literal-markup-relations.jsonl');self.assertFalse(any(r['source_token_original'] in ('</dt>','</dd>') for r in events));self.assertEqual(len(events),14)

    def test_full_caption_and_image_alt_path_dimensions_are_reference_only_no_native_rights_or_review(self):
        c=rows('source-caption-relation.jsonl')[0];self.assertIn('analog metal form',c['derived_caption_plain_text']);self.assertIn('normalized here to the same physical size',c['derived_caption_plain_text']);self.assertFalse(c['current_human_visual_review_verified']);f=rows('reference-only-image-context.jsonl')[0];self.assertEqual((f['source_image_path_original'],f['source_width_original'],f['source_height_original']),('images/Century_Expanded-a-normalized.jpg','800','114'));self.assertEqual(f['source_image_alt_original'],'text with different optical sizes, normalized to similar physical sizes');self.assertFalse(f['native_image_bytes_or_SHA_verified']);self.assertFalse(f['native_image_data_licence_inferred_from_document_grant']);self.assertFalse(f['source_image_downloaded_or_rendered']);self.assertNotIn('<img ',(OUTPUT/'original-knowledge.jsonl').read_text())

    def test_whole_UTF8_envelope_exact_partition_source_property_metadata_WPT_and_comment_not_training(self):
        env=self.p['source_envelope'];gaps=rows('excluded-source-gap-provenance.jsonl');pieces=[]
        for i,(s,raw,_,_) in enumerate(self.units):
            pieces.append(raw)
            if i<3:pieces.append(gaps[i]['source_raw_gap_original'])
            self.assertEqual(self.text.encode()[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode())
        whole=''.join(pieces);self.assertEqual(whole,self.text[env['unicode_start']:env['unicode_end']]);self.assertEqual(len(whole.encode()),4624);self.assertNotEqual(len(whole),len(whole.encode()));self.assertTrue(all(not r['training_prose'] for r in gaps));self.assertIn('<wpt>',gaps[0]['source_raw_gap_original']);self.assertIn('<!-- Big Text: optical',gaps[0]['source_raw_gap_original']);p=rows('source-property-metadata.jsonl')[0];self.assertEqual(len(p['fields']),8);self.assertEqual(p['fields'][0]['source_value_original'],'font-optical-sizing');self.assertFalse(p['source_property_instructions_executed']);self.assertNotIn('<pre ',(OUTPUT/'original-knowledge.jsonl').read_text())

    def test_existing_rationale_reference_not_copy_or_new_source_occurrence(self):
        r=rows('related-existing-source-reference.jsonl')[0];self.assertFalse(r['copied_or_recounted_as_new_knowledge']);self.assertEqual(r['manifest_sha256'],sha((ROOT/r['manifest']).read_bytes()));old=[v for v in map(json.loads,(ROOT/r['manifest']).with_name('original-knowledge.jsonl').read_text().splitlines()) if v['sample_id']==r['original_knowledge_sample_id']][0];self.assertIn(old['source_raw_unit_original'],rows('excluded-source-gap-provenance.jsonl')[0]['source_raw_gap_original']);self.assertNotIn(old['source_raw_unit_original'],[s['source_raw_segment_original'] for s in rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']]);self.assertEqual(len(rows('source-occurrences.jsonl')),4)

    def test_scoped_definition_caption_parsers_reject_source_code_styles_images_and_inserted_ends(self):
        raw=self.units[1][1]
        for bad in (raw.replace('<dd>','<dd style="color:red">',1),raw.replace('</dl>','</dd></dl>'),raw.replace('auto</dfn>','auto<script>run()</script></dfn>',1)):
            with self.assertRaises(ValueError):producer.parse_definitions(bad,self.units[1][0]['unicode_start'])
        with self.assertRaises(ValueError):producer.parse_caption(self.units[2][1].replace('Each size','<img src="other.jpg">Each size'),self.units[2][0]['unicode_start'])
        with self.assertRaises(ValueError):producer.prior.prior.source.parse_unit(raw,self.units[1][0]['unicode_start'])

    def test_all_recent_Fonts_original_corpus_required_and_first_plan_immutable(self):
        old=list(producer.prior.inputs(ROOT/self.p['frozen_language_override_plan']['path']));old[4]=dict(old[4]);old[4].pop('catalog/distilled/w3c-css-fonts4/original-002/original-knowledge.jsonl')
        with patch.object(producer.prior,'inputs',return_value=tuple(old)):
            with self.assertRaisesRegex(ValueError,'All prior original corpus'):producer.inputs(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted complete optical'):producer.inputs(path)

    def test_read_only_repeat_keeps_source_NOTICES_old_code_all_outputs_byte_and_time(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_language_override.py',ROOT/'scripts/validate_w3c_css_fonts_language_override.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_latest_exact_handoff_required_for_new_materialization(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact optical handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_omitted_definitions_limits_notes_caption_gap_and_native_rights_mutations_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['mandatory_complete_original_segments'].pop(1)),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('unless the change is layout-causing.',''))),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('subject to the above restrictions.',''))),('original-knowledge.jsonl',lambda r:r[0].update(human_preference_vote=True)),('source-definition-relations.jsonl',lambda r:r.pop()),('source-definition-relations.jsonl',lambda r:r[0].update(explicit_dt_dd_end_tags_originally_omitted=False)),('following-rule-note-block-relations.jsonl',lambda r:r.pop(3)),('source-caption-relation.jsonl',lambda r:r[0].update(current_human_visual_review_verified=True)),('reference-only-image-context.jsonl',lambda r:r[0].update(native_image_data_licence_inferred_from_document_grant=True)),('excluded-source-gap-provenance.jsonl',lambda r:r[0].update(training_prose=True)),('source-property-metadata.jsonl',lambda r:r[0]['fields'].pop()),('related-existing-source-reference.jsonl',lambda r:r[0].update(copied_or_recounted_as_new_knowledge=True)),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='CRD')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_definition_caption_gap_or_reference_samples=False),lambda m:m['counts'].update(source_envelope_bytes=4310),lambda m:m.update(frozen_prior_original_knowledge_files_checked=120),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
