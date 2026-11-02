"""Two mandatory original segments, a mapped excluded WPT gap and no false contiguous quotation."""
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
import distill_w3c_css_text_grapheme_context as producer
import validate_w3c_css_text_grapheme_context as audit
PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class GraphemeContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units,cls.gap=cls.inputs;cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_fixed_source_grant_105_prior_files_one_association_two_segments(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual(v['all_prior_original_knowledge_files_verified'],105);self.assertEqual(v['all_prior_original_knowledge_records_verified'],2139);self.assertEqual(v['counts_checked']['new_unique_original_knowledge_associations'],1);self.assertEqual(v['counts_checked']['new_original_source_segment_occurrences'],2);self.assertEqual(v['counts_checked']['included_original_segment_bytes'],704);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_extended_not_legacy_tailoring_operation_and_full_scope_caveat_together(self):
        k=rows('original-knowledge.jsonl')[0];text=k['derived_original_definition_plain_text'];self.assertIn('must use the extended grapheme cluster (not legacy grapheme cluster)',text);self.assertIn('default rules are not always appropriate or ideal--',text);self.assertTrue(text.endswith('depending on the operation as needed.'));self.assertEqual(k['mandatory_original_scope_caveat_plain_text'],'Note: The rules for such tailorings are out of scope for CSS.');self.assertTrue(k['both_original_segments_mandatory']);self.assertFalse(k['original_source_segments_are_contiguous']);self.assertFalse(k['human_preference_vote'])

    def test_WPT_gap_is_explicit_provenance_not_training_prose_or_executed_tests(self):
        k=rows('original-knowledge.jsonl')[0];gap=rows('excluded-source-metadata.jsonl')[0];m=read(OUTPUT/'manifest.json');self.assertEqual(m['training_prose_payload_files'],['original-knowledge.jsonl']);self.assertIn('excluded-source-metadata.jsonl',m['provenance_metadata_payload_not_independent_training_samples']);self.assertIn('<wpt>',gap['source_gap_original_as_inert_metadata']);self.assertIn('line-breaking-013.html',gap['source_gap_original_as_inert_metadata']);self.assertNotIn('<wpt>',k['derived_training_prose']);self.assertNotIn('line-breaking-013.html',k['derived_training_prose']);self.assertFalse(gap['included_in_training_prose']);self.assertFalse(gap['source_gap_is_knowledge_sample']);self.assertFalse(gap['WPT_files_downloaded_or_executed'])

    def test_exact_source_segments_gap_envelope_UTF8_and_association_links(self):
        raw=self.text.encode();k=rows('original-knowledge.jsonl')[0];occurrences=rows('source-occurrences.jsonl');relations=rows('mandatory-segment-relations.jsonl');context=rows('document-contexts.jsonl')[0]
        self.assertEqual(len(occurrences),2);self.assertEqual(len(relations),2);self.assertEqual(context['source_segment_occurrence_ids'],[o['occurrence_id'] for o in occurrences]);self.assertEqual(k['source_segment_ids_in_original_order'],[r['relation_id'] for r in relations])
        for o,r in zip(occurrences,relations):
            s=o['source_selector_original'];self.assertEqual(raw[s['utf8_byte_start']:s['utf8_byte_end']],r['source_raw_segment_original'].encode());self.assertEqual(self.text[s['unicode_start']:s['unicode_end']],r['source_raw_segment_original']);self.assertFalse(r['segment_is_independent_training_sample']);self.assertTrue(r['segment_is_mandatory_for_complete_knowledge_unit'])
        self.assertEqual(context['document_status_original'],'ED');self.assertFalse(context['original_source_segments_are_contiguous']);self.assertFalse(context['per_unit_human_authorship_or_formal_approval_verified'])

    def test_exact_qualified_association_rejects_missing_note_gap_flags_or_wrong_spans(self):
        mutations=[lambda p:p['selected_original_segments'].pop(),lambda p:p['selected_original_segments'].reverse(),lambda p:p['selected_original_segments'][1].update(unicode_start=p['selected_original_segments'][1]['unicode_start']+1),lambda p:p['excluded_original_metadata_gap'].update(included_in_training_prose=True),lambda p:p['excluded_original_metadata_gap'].update(WPT_files_downloaded_or_executed=True),lambda p:p['excluded_original_metadata_gap']['WPT_file_references_as_inert_metadata'].pop()]
        for fn in mutations:
            p=copy.deepcopy(self.p);fn(p)
            with self.assertRaises((ValueError,KeyError)):producer.select_association(p,self.text)

    def test_repeat_preserves_current_all_prior_source_and_accepted_code_bytes_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]
        for i in range(1,7):paths+=list((ROOT/f'catalog/distilled/w3c-css-grid1/original-{i:03}').iterdir())
        paths+=list((ROOT/self.p['execution_anchor_manifest']['path']).parent.iterdir())+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/'scripts/distill_w3c_css_text_original.py',ROOT/'scripts/validate_w3c_css_text_original.py',ROOT/'tests/test_w3c_css_text_original.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_exact_plan_latest_handoff_gate_and_full_document_notice(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact qualified'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.OUTPUT)
        notice=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes();self.assertTrue(notice.endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()));self.assertTrue(all(line==line.rstrip() for line in notice.splitlines()));self.assertFalse(rows('license-context.jsonl')[0]['Unicode_UAX29_or_native_asset_permissions_inferred'])

    def test_rehashed_payload_cannot_drop_caveat_claim_contiguity_or_include_WPT_in_training(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0].update(mandatory_original_scope_caveat_plain_text='')),('original-knowledge.jsonl',lambda r:r[0]['original_source_segments'].pop()),('original-knowledge.jsonl',lambda r:r[0].update(original_source_segments_are_contiguous=True)),('original-knowledge.jsonl',lambda r:r[0].update(both_original_segments_mandatory=False)),('original-knowledge.jsonl',lambda r:r[0].update(derived_training_prose=r[0]['derived_training_prose']+'\n<wpt>line-breaking-013.html</wpt>')),('mandatory-segment-relations.jsonl',lambda r:r[1].update(segment_is_independent_training_sample=True)),('source-occurrences.jsonl',lambda r:r.pop()),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='CRD')),('excluded-source-metadata.jsonl',lambda r:r[0].update(included_in_training_prose=True)),('excluded-source-metadata.jsonl',lambda r:r[0].update(WPT_files_downloaded_or_executed=True)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)

    def test_manifest_cannot_inflate_associations_segments_gap_or_training_file_scope(self):
        for fn in [lambda m:m['counts'].update(new_unique_original_knowledge_associations=2),lambda m:m['counts'].update(new_independent_segment_or_gap_samples=3),lambda m:m['counts'].update(exact_prior_raw_or_rendered_segment_matches=False),lambda m:m.update(training_prose_payload_files=['original-knowledge.jsonl','excluded-source-metadata.jsonl']),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_human_preference_votes=1)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
