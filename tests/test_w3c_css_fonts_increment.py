"""Post-context original corpus coverage, source overlap, full fallback and immutable reuse."""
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
import distill_w3c_css_fonts_increment as producer
import validate_w3c_css_fonts_increment as audit
PLAN=ROOT/producer.FIRST_PLAN;OUTPUT=ROOT/producer.output_name(1)
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class FontsIncrementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,_,_,cls.files,_,_,cls.text,cls.units=cls.inputs;cls.known,_=producer.corpus_reader.verify_complete_corpus(cls.files);cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/optical-sizing-context-001',cls.verified)

    def test_actual_source_all_post_context_corpus_grant_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(122,2173,10));self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertEqual(v['counts_checked']['new_unique_original_typography_units'],3)

    def test_complete_fallback_face_selection_and_platform_character_coverage_not_independent_blocks(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),3);self.assertIn('varied independently of each other.',k[0]['derived_plain_text']);body=k[1]['derived_plain_text']
        for text in ('prioritized list','weight, width or slope','rather than selecting a face via the style name','regularity in textual display when fallback occurs','comma-separated list indicating alternatives','until it matches an available font','contains a glyph for the character','differences in available fonts across platforms','range of characters supported by individual fonts.'):
            self.assertIn(text,body)
        self.assertEqual(len(k[1]['source_raw_unit_original'].split('\n\n')),2);self.assertFalse(k[1]['source_blocks_or_examples_are_independent_training_samples']);self.assertTrue(k[2]['derived_plain_text'].endswith('their degree of blackness, or stroke thickness.'))

    def test_current_language_and_optical_originals_required_without_recount_or_relicensing(self):
        for dirname in ('original-001','original-002','language-override-context-001','optical-sizing-context-001'):
            self.assertIn(f'catalog/distilled/w3c-css-fonts4/{dirname}/original-knowledge.jsonl',self.files)
        corpus=read(ROOT/self.p['frozen_original_knowledge_scope']['path']);self.assertFalse(corpus['prior_sources_relicensed_under_current_Fonts_grant']);old=list(producer.prior.inputs(ROOT/self.p['frozen_optical_context_plan']['path']));old[4]=dict(old[4]);old[4].pop('catalog/distilled/w3c-css-fonts4/language-override-context-001/original-knowledge.jsonl')
        with patch.object(producer.prior,'inputs',return_value=tuple(old)):
            with self.assertRaisesRegex(ValueError,'All122 post-context'):producer.inputs(PLAN)

    def test_complete_paragraph_inside_old_optical_passage_cannot_be_recounted(self):
        old=read(ROOT/'intake/discovery/20261102-w3c-css-fonts4-optical-sizing-context-001-plan.json')['mandatory_original_segments'][3];a=old['unicode_start'];b=self.text.index('\n\n',a);raw=self.text[a:b];chain=producer.headings.literal_heading_chain(self.text,a);h=chain[-1];s={**self.p['selected_complete_original_units'][0],'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(self.text[:a].encode()),'utf8_byte_end':len(self.text[:b].encode()),'source_start_line':self.text.count('\n',0,a)+1,'source_end_line':self.text.count('\n',0,b)+1,'source_raw_unit_sha256':sha(raw.encode()),'section_id_original':'font-optical-sizing-def','section_heading_original':h['source_heading_original'],'section_heading_unicode_start':h['source_unicode_start'],'section_heading_unicode_end':h['source_unicode_end'],'section_heading_chain_original':chain};p={**self.p,'selected_complete_original_units':[s]};original=producer.read
        with patch.object(producer,'read',side_effect=lambda path:{'selected_complete_original_units':[s],'source_document':p['source_document']} if path==ROOT/p['source_scope_qualification']['path'] else original(path)):
            with self.assertRaisesRegex(ValueError,'Prior accepted Fonts source occurrence overlaps'):producer.qualified_units(self.text,p,set(),[(old['unicode_start'],old['unicode_end'])])
        self.assertNotEqual(sha(raw.encode()),old['source_raw_segment_sha256'])

    def test_exact_raw_plain_duplicates_and_truncated_fallback_conditions_rejected(self):
        for value in (self.units[0][1],self.units[0][2]):
            with self.assertRaisesRegex(ValueError,'Existing complete raw/plain'):producer.qualified_units(self.text,self.p,{sha(value.encode())},[])
        p=copy.deepcopy(self.p);s=p['selected_complete_original_units'][1];s['unicode_end']=self.text.index('\n\tallows some degree of regularity',s['unicode_start']);s['source_raw_unit_sha256']=sha(self.text[s['unicode_start']:s['unicode_end']].encode());original=producer.read
        with patch.object(producer,'read',side_effect=lambda path:{'selected_complete_original_units':p['selected_complete_original_units'],'source_document':p['source_document']} if path==ROOT/p['source_scope_qualification']['path'] else original(path)):
            with self.assertRaisesRegex(ValueError,'Complete ordered active source'):producer.qualified_units(self.text,p,set(),[])

    def test_actual_ED_Revising_editor_risk_nulls_global_UTF8_source_and_no_executed_markup(self):
        for o,k,c in zip(rows('source-occurrences.jsonl'),rows('original-knowledge.jsonl'),rows('document-contexts.jsonl')):
            s=o['source_selector_original'];self.assertEqual(self.text.encode()[s['utf8_byte_start']:s['utf8_byte_end']],k['source_raw_unit_original'].encode());self.assertEqual((c['document_status_original'],c['work_status_original']),('ED','Revising'));self.assertEqual(len(c['document_former_editor_lines_original']),2);self.assertEqual(len(c['document_at_risk_lines_original']),3);self.assertIsNone(c['section_informative_marker_original']);self.assertFalse(c['per_unit_human_authorship_or_formal_approval_verified']);self.assertFalse(k['source_markup_or_instructions_executed'])
        self.assertEqual(rows('literal-markup-relations.jsonl'),[])

    def test_version_prefix_boolean_out_of_bound_missing_or_repeated_prefix_rejected(self):
        for version,previous in [(True,[]),(9,[]),(2,[]),(2,[str((OUTPUT/'manifest.json').relative_to(ROOT))]*2)]:
            with tempfile.TemporaryDirectory() as folder:
                p=copy.deepcopy(self.p);p.update(original_increment_version=version,previous_original_increment_manifests=previous);path=Path(folder)/'plan.json';path.write_text(json.dumps(p)+'\n')
                with self.assertRaises(ValueError):producer.inputs(path)

    def test_read_only_repeat_preserves_source_NOTICES_all_old_outputs_and_adapters(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.p['cache']/self.p['source_document']['git_blob_sha'],ROOT/self.p['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_optical_sizing.py',ROOT/'scripts/validate_w3c_css_fonts_optical_sizing.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths});self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.p['full_notice']['cache']).read_bytes()))

    def test_latest_exact_handoff_required_for_new_materialization(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.FIRST_PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest exact handoff'):producer.build(plan,root/producer.output_name(1))

    def test_rehashed_missing_fallback_conditions_corpus_metadata_grant_types_and_native_counters_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[1].update(derived_plain_text=r[1]['derived_plain_text'].split(' Component values')[0])),('original-knowledge.jsonl',lambda r:r[1].update(derived_plain_text=r[1]['derived_plain_text'].replace('that contains a glyph for the character to be rendered.',''))),('original-knowledge.jsonl',lambda r:r[0].update(human_preference_vote=True)),('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(utf8_byte_start=1)),('document-contexts.jsonl',lambda r:r[0].update(work_status_original='Testing')),('document-contexts.jsonl',lambda r:r[0].update(document_at_risk_lines_original=[])),('source-block-relations.jsonl',lambda r:r.pop(2)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(exact_prior_raw_or_rendered_unit_matches=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=121),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
