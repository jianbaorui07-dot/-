"""Whole unordered tailoring list, all Thai paragraphs and literal sequences, existing scope reuse."""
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
import distill_w3c_css_text_tailoring_list as producer
import validate_w3c_css_text_tailoring_list as audit
PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class TailoringListTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.s,cls.raw,cls.lead,cls.members,cls.derived=cls.inputs;cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_fixed_source_grant_106_prior_files_one_complete_six_block_passage(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual(v['all_prior_original_knowledge_files_verified'],106);self.assertEqual(v['all_prior_original_knowledge_records_verified'],2140);self.assertEqual(v['counts_checked']['new_unique_complete_original_source_passages'],1);self.assertEqual(v['counts_checked']['source_raw_passage_bytes'],1675);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_three_unordered_members_not_independent_samples_or_a_procedural_sequence(self):
        k=rows('original-knowledge.jsonl');r=rows('unordered-member-relations.jsonl');self.assertEqual(len(k),1);self.assertEqual(len(r),3);self.assertEqual([m['ordinal_in_original_source'] for m in r],[1,2,3]);self.assertEqual(k[0]['source_list_tag_original'],'ul');self.assertFalse(k[0]['source_list_is_numbered']);self.assertTrue(k[0]['explicit_li_end_tags_originally_omitted']);self.assertNotIn('</li>',k[0]['source_raw_passage_original']);self.assertTrue(all(not m['member_is_independent_training_sample'] and not m['member_order_is_procedural_sequence'] for m in r))

    def test_all_three_Thai_Lao_paragraphs_and_other_language_conditions_complete(self):
        r=rows('unordered-member-relations.jsonl');self.assertEqual([m['source_blank_line_fragment_count'] for m in r],[1,3,1]);self.assertIn('more than one Unicode [=grapheme cluster=]',r[0]['derived_original_member_plain_text']);self.assertIn('less than a Unicode [=grapheme cluster=]',r[1]['derived_original_member_plain_text']);self.assertIn('U+0E33 needs to be decomposed into U+0E4D + U+0E32',r[1]['derived_original_member_plain_text']);self.assertIn('giving U+0E19 + U+0E4D + U+0E49 + U+0E32',r[1]['derived_original_member_plain_text']);self.assertIn('Tibetan tsek and shad marks are kept with the preceding grapheme cluster',r[2]['derived_original_member_plain_text'])

    def test_all_four_original_Thai_combining_and_space_sequences_without_normalization(self):
        r=rows('literal-Thai-sequence-relations.jsonl');self.assertEqual([g['source_literal_sequence'] for g in r],['คำ','คํ า','น้ำ','นํ้ า']);self.assertEqual(r[0]['unicode_codepoints_in_literal_order'],['U+0E04','U+0E33']);self.assertEqual(r[1]['unicode_codepoints_in_literal_order'],['U+0E04','U+0E4D','U+0020','U+0E32']);self.assertEqual(r[3]['unicode_codepoints_in_literal_order'],['U+0E19','U+0E4D','U+0E49','U+0020','U+0E32']);self.assertTrue(all(not g['normalization_or_shaping_performed'] and not g['literal_sequence_is_independent_training_sample_or_native_asset'] for g in r));self.assertFalse(rows('original-knowledge.jsonl')[0]['Unicode_normalization_shaping_or_font_rendering_performed'])

    def test_existing_full_scope_association_is_referenced_once_without_copy_or_recount(self):
        k=rows('original-knowledge.jsonl')[0];r=rows('related-scope-relations.jsonl');self.assertEqual(len(r),1);self.assertTrue(r[0]['existing_scope_must_remain_available_for_context']);self.assertFalse(r[0]['related_scope_is_new_knowledge_or_vote']);self.assertFalse(k['related_scope_copied_or_recounted_as_new_knowledge']);related=r[0]['related_original_scope_association'];self.assertEqual(related['original_scope_association_sample_id'],k['related_original_scope_association_sample_id']);self.assertEqual(sha((ROOT/related['manifest']).read_bytes()),related['manifest_sha256']);self.assertTrue(related['both_definition_and_scope_caveat_mandatory']);self.assertTrue(related['excluded_WPT_metadata_not_training_prose'])

    def test_global_passage_member_and_every_Thai_occurrence_UTF8_spans(self):
        raw=self.text.encode();s=self.s;self.assertEqual(raw[s['utf8_byte_start']:s['utf8_byte_end']],self.raw.encode())
        for m in rows('unordered-member-relations.jsonl'):self.assertEqual(raw[m['source_utf8_byte_start']:m['source_utf8_byte_end']],m['source_content_fragment_original'].encode())
        for g in rows('literal-Thai-sequence-relations.jsonl'):
            for occurrence in g['all_literal_occurrences_in_source_passage']:self.assertEqual(self.text[occurrence['source_unicode_start']:occurrence['source_unicode_end']],g['source_literal_sequence']);self.assertEqual(raw[occurrence['source_utf8_byte_start']:occurrence['source_utf8_byte_end']],g['source_literal_sequence'].encode())
        self.assertEqual(rows('document-contexts.jsonl')[0]['document_status_original'],'ED')

    def test_complete_parser_rejects_numbered_missing_truncated_or_executable_members(self):
        self.assertEqual(producer.parse_passage(self.raw,17275),(self.lead,self.members,self.derived))
        cases=[self.raw.replace('<ul>','<ol>').replace('</ul>','</ol>'),self.raw.replace('</ul>',''),self.raw.replace('<li>','<li></li>',1),self.raw.replace('giving U+0E19 + U+0E4D + U+0E49 + U+0E32','giving U+0E19'),self.raw.replace('<li>','<li><script>alert(1)</script>',1),self.raw[:self.raw.rfind('<li>')]+'</ul></div>']
        for raw in cases:
            with self.subTest(raw=raw[-50:]),self.assertRaises(ValueError):producer.parse_passage(raw,17275)

    def test_repeat_exact_handoff_full_notice_and_all_old_bytes_times_preserved(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]
        for i in range(1,7):paths+=list((ROOT/f'catalog/distilled/w3c-css-grid1/original-{i:03}').iterdir())
        paths+=list((ROOT/self.p['execution_anchor_manifest']['path']).parent.iterdir())+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/'scripts/distill_w3c_css_text_grapheme_context.py',ROOT/'scripts/validate_w3c_css_text_grapheme_context.py',ROOT/'tests/test_w3c_css_text_grapheme_context.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact qualified'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.OUTPUT)
        notice=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes();self.assertTrue(notice.endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()));self.assertTrue(all(line==line.rstrip() for line in notice.splitlines()))

    def test_rehashed_payload_cannot_drop_Thai_paragraphs_reorder_sequences_or_lose_scope(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['literal_members_in_original_source_order'].pop()),('original-knowledge.jsonl',lambda r:r[0].update(source_list_is_numbered=True)),('original-knowledge.jsonl',lambda r:r[0].update(Unicode_normalization_shaping_or_font_rendering_performed=True)),('unordered-member-relations.jsonl',lambda r:r[1].update(derived_original_member_plain_text=r[1]['derived_original_member_plain_text'].split(' For instance,')[0])),('unordered-member-relations.jsonl',lambda r:r[1].update(member_is_independent_training_sample=True)),('unordered-member-relations.jsonl',lambda r:r.reverse()),('literal-Thai-sequence-relations.jsonl',lambda r:r[3]['unicode_codepoints_in_literal_order'].reverse()),('literal-Thai-sequence-relations.jsonl',lambda r:r[1].update(source_literal_sequence='คำ')),('related-scope-relations.jsonl',lambda r:r[0].update(existing_scope_must_remain_available_for_context=False)),('related-scope-relations.jsonl',lambda r:r[0]['related_original_scope_association'].update(original_scope_association_sample_id='invented-scope')),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='CRD')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_unique_complete_original_source_passages=3),lambda m:m['counts'].update(new_independent_member_sequence_or_scope_samples=8),lambda m:m['counts'].update(exact_prior_raw_or_rendered_passage_matches=False),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_human_preference_votes=1)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
