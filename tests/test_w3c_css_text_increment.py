"""Complete original conditions, post-association corpus, version prefix and immutable reuse."""
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import distill_w3c_css_text_increment as producer
import validate_w3c_css_text_increment as audit
PLAN=ROOT/producer.FIRST_PLAN
OUTPUT=ROOT/producer.output_name(1)
NEXT=ROOT/'intake/discovery/20261102-w3c-css-text3-original-increment-002-plan.json'
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class TextIncrementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,_,cls.text,cls.units=cls.inputs;cls.known,_=producer.verify_complete_corpus(cls.files);cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_source_full_post_association_corpus_grant_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified']),(107,2141));self.assertEqual(v['counts_checked']['new_unique_original_typography_units'],2);self.assertEqual(v['forbidden_style_script_pre_WPT_figure_ranges_checked'],352);self.assertTrue(v['frozen_corpus_includes_grapheme_association_and_tailoring_list_without_recount_or_relicensing']);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_complete_override_nonUnicode_mapping_and_adjacency_shaping_exception(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),2);self.assertIn('except where explicitly overridden by CSS.',k[0]['derived_plain_text']);self.assertIn('non-Unicode text encoding model',k[0]['derived_plain_text']);self.assertIn('assuming an appropriate mapping and analogous behavior.',k[0]['derived_plain_text']);self.assertIn('intervening [=inline box=] boundaries and [=out-of-flow=] elements must be ignored.',k[1]['derived_plain_text']);self.assertTrue(k[1]['derived_plain_text'].endswith('With respect to text shaping, however, see [[#boundary-shaping]].'));self.assertTrue(all(not r['original_prose_rewritten'] and not r['source_markup_or_instructions_executed'] for r in k))

    def test_literal_unresolved_reference_global_UTF8_and_actual_ED_null_context(self):
        source=self.text.encode();occ=rows('source-occurrences.jsonl');context=rows('document-contexts.jsonl');markup=rows('literal-markup-relations.jsonl');self.assertEqual(markup[0]['source_attributes_as_inert_data'],[['href','https://www.unicode.org/versions/latest/']]);self.assertFalse(markup[0]['source_markup_interpreted_or_executed'])
        for row,k,c in zip(occ,rows('original-knowledge.jsonl'),context):
            s=row['source_selector_original'];self.assertEqual(source[s['utf8_byte_start']:s['utf8_byte_end']],k['source_raw_unit_original'].encode());self.assertEqual(self.text[s['unicode_start']:s['unicode_end']],k['source_raw_unit_original']);self.assertEqual(c['document_status_original'],'ED');self.assertIsNone(c['section_informative_marker_original']);self.assertEqual(c['section_id_original'],'text-encoding');self.assertFalse(c['per_unit_human_authorship_or_formal_approval_verified']);self.assertFalse(c['synthetic_question_answer_or_preference_target_created'])

    def test_recent_grapheme_and_list_originals_in_exact_corpus_without_new_samples(self):
        for dirname,field in [('grapheme-context-001','mandatory_original_scope_caveat_plain_text'),('tailoring-list-001','derived_plain_text')]:
            path=f'catalog/distilled/w3c-css-text3/{dirname}/original-knowledge.jsonl';self.assertIn(path,self.files);k=json.loads((ROOT/path).read_text().splitlines()[0]);self.assertIn(sha(k[field].encode()),self.known)
        old=list(producer.prior.inputs(ROOT/self.p['frozen_tailoring_list_plan']['path']));old[4]=dict(old[4]);old[4].pop('catalog/distilled/w3c-css-text3/grapheme-context-001/original-knowledge.jsonl')
        with patch.object(producer.prior,'inputs',return_value=tuple(old)):
            with self.assertRaisesRegex(ValueError,'107-file post-association'):producer.inputs(PLAN)

    def test_qualification_rejects_existing_raw_or_rendered_paragraph_and_truncated_conditions(self):
        for known in ({sha(self.units[0][1].encode())},{sha(self.units[0][2].encode())}):
            with self.assertRaisesRegex(ValueError,'Existing complete raw or rendered'):producer.qualified_units(self.text,self.p,known)
        p=copy.deepcopy(self.p);s=p['selected_complete_original_units'][0];s['unicode_end']=self.text.index('\n\texcept where explicitly overridden',s['unicode_start']);s['source_raw_unit_sha256']=sha(self.text[s['unicode_start']:s['unicode_end']].encode());original=producer.read
        with patch.object(producer,'read',side_effect=lambda path:{'selected_complete_original_units':p['selected_complete_original_units'],'source_document':p['source_document']} if path==ROOT/p['source_scope_qualification']['path'] else original(path)):
            with self.assertRaisesRegex(ValueError,'complete single original paragraphs'):producer.qualified_units(self.text,p,set())

    def test_complete_paragraph_inside_accepted_language_passage_cannot_be_recounted(self):
        old=read(ROOT/'intake/discovery/20261102-w3c-css-text3-typography-original-001-plan.json')['selected_complete_original_units'][1];a=old['unicode_start'];end=self.text.index('\n\n',a);raw=self.text[a:end];s={**old,'unit_kind':'complete_original_paragraph','unicode_end':end,'utf8_byte_end':len(self.text[:end].encode()),'source_end_line':self.text.count('\n',0,end)+1,'source_raw_unit_sha256':sha(raw.encode()),'source_blank_line_blocks':1};p={**self.p,'selected_complete_original_units':[s]};original=producer.read
        self.assertLess(end,old['unicode_end']);self.assertNotEqual(sha(raw.encode()),old['source_raw_unit_sha256'])
        with patch.object(producer,'read',side_effect=lambda path:{'selected_complete_original_units':[s],'source_document':p['source_document']} if path==ROOT/p['source_scope_qualification']['path'] else original(path)):
            with self.assertRaisesRegex(ValueError,'Prior accepted Text source occurrence overlaps'):producer.qualified_units(self.text,p,set(),[(old['unicode_start'],old['unicode_end'])])

    def test_original_WPT_style_code_and_comment_blocks_stay_out_of_training_units(self):
        blocks=list(re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',self.text));matches=[m for m in blocks if m.group().lstrip().startswith('<wpt') and m.group().rstrip().endswith('</wpt>')];self.assertTrue(matches);m=matches[0];p=copy.deepcopy(self.p);s=dict(p['selected_complete_original_units'][0]);s.update(unicode_start=m.start(),unicode_end=m.end(),source_raw_unit_sha256=sha(m.group().encode()));p['selected_complete_original_units']=[s];original=producer.read
        with patch.object(producer,'read',side_effect=lambda path:{'selected_complete_original_units':[s],'source_document':p['source_document']} if path==ROOT/p['source_scope_qualification']['path'] else original(path)):
            with self.assertRaisesRegex(ValueError,'executable source excluded'):producer.qualified_units(self.text,p,set())
        for raw in ('<script>alert(1)</script>','<span style="color:red">quoted</span>','<!-- hidden original -->'):
            with self.assertRaises(ValueError):producer.text_source.parse_unit(raw,0)

    def test_next_version_includes_all_108_files_and_first_increment_exactly_once(self):
        p,_,_,mfs,files,records,n,_,units=producer.inputs(NEXT);self.assertEqual((len(files),records,n,len(units)),(108,2143,2,2));self.assertIn(str((OUTPUT/'manifest.json').relative_to(ROOT)),mfs);self.assertIn('plain text copy &amp; paste operation.',units[0][1]);self.assertTrue(units[1][1].startswith('\tAdvisement: Authors must not rely'))
        for version,previous in [(True,[]),(9,[]),(2,[]),(2,[p['previous_original_increment_manifests'][0]]*2)]:
            with tempfile.TemporaryDirectory() as folder:
                bad=copy.deepcopy(p);bad.update(original_increment_version=version,previous_original_increment_manifests=previous);path=Path(folder)/'plan.json';path.write_text(json.dumps(bad)+'\n')
                with self.assertRaises(ValueError):producer.inputs(path)

    def test_read_only_repeat_preserves_all_old_outputs_source_notice_and_script_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache']]
        for dirname in ('grapheme-context-001','tailoring-list-001'):paths+=list((ROOT/f'catalog/distilled/w3c-css-text3/{dirname}').iterdir())
        for script in ('distill_w3c_css_text_original.py','validate_w3c_css_text_original.py','distill_w3c_css_text_tailoring_list.py','validate_w3c_css_text_tailoring_list.py'):paths.append(ROOT/'scripts'/script)
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths});self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_exact_first_plan_and_latest_handoff_needed_for_new_materialization(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted first'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.FIRST_PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.output_name(1))

    def test_rehashed_semantic_scope_provenance_licence_and_native_count_mutations_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].split(' except where')[0])),('original-knowledge.jsonl',lambda r:r[1].update(derived_plain_text=r[1]['derived_plain_text'].split(' With respect')[0])),('original-knowledge.jsonl',lambda r:r[0].update(human_preference_vote=True)),('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(utf8_byte_end=20832)),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='CRD')),('document-contexts.jsonl',lambda r:r[0].update(section_informative_marker_original='This section is not normative.')),('literal-markup-relations.jsonl',lambda r:r[0].update(source_attributes_as_inert_data=[['href','downloaded-Unicode-data']])),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_unique_original_typography_units=3),lambda m:m['counts'].update(exact_prior_raw_or_rendered_unit_matches=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=105),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(new_original_images_archived=1)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
