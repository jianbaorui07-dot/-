"""Full conditional sizing prose, local informative table, literal relationships and rejections."""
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
import distill_w3c_css_grid_sizing as producer
import validate_w3c_css_grid_sizing as audit
PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class GridSizingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.s,cls.raw,cls.lead,cls.defs,cls.statement,cls.caption,cls.table,cls.derived=cls.inputs;cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def test_actual_source_grant_all_100_prior_files_and_whole_eight_block_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual(v['all_prior_original_knowledge_files_verified'],100);self.assertEqual(v['all_prior_original_knowledge_records_verified'],2131);self.assertEqual(v['counts_checked']['source_blank_line_blocks'],8);self.assertEqual(v['counts_checked']['source_raw_passage_bytes'],1605);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_all_three_definition_terms_normal_branches_and_full_aspect_ratio_warning(self):
        r=rows('definition-relations.jsonl');self.assertEqual([d['source_term_original'] for d in r],["''align-self/normal''","''align-self/stretch''",'all other values'])
        self.assertIn('no [=preferred aspect ratio=]',r[0]['derived_definition_plain_text']);self.assertIn('Otherwise,',r[0]['derived_definition_plain_text']);self.assertIn('for the corresponding axis.',r[0]['derived_definition_plain_text']);self.assertIn('This can distort the aspect ratio',r[1]['derived_definition_plain_text']);self.assertTrue(r[1]['derived_definition_plain_text'].endswith('if its size is also constrained in the other axis.'));self.assertEqual(r[2]['derived_definition_plain_text'],"Size the item as ''width/fit-content''.")

    def test_local_informative_table_has_all_headers_row_labels_six_values_and_omitted_end_tags(self):
        k=rows('original-knowledge.jsonl')[0];cells=rows('summary-cell-relations.jsonl');self.assertEqual(len(cells),12);self.assertEqual(sum(c['literal_cell_role']=='data' for c in cells),6);self.assertEqual(sum(c['literal_cell_role']=='row_header' for c in cells),3)
        self.assertEqual(k['literal_table_rows_in_source_order'][0],['Alignment','Non-replaced Element Size','Replaced Element Size']);self.assertEqual(k['literal_table_rows_in_source_order'][1],["''align-self/normal''",'Fill grid area','Use [=natural size=]']);self.assertEqual(k['literal_table_rows_in_source_order'][2],["''align-self/stretch''",'Fill grid area','Fill grid area']);self.assertEqual(k['literal_table_rows_in_source_order'][3][2],'Use [=natural size=]')
        self.assertFalse(k['summary_informative_label_applied_to_whole_section']);self.assertTrue(k['original_table_cell_end_tags_omitted']);self.assertNotIn('</td>',k['source_raw_passage_original']);self.assertIsNone(rows('document-contexts.jsonl')[0]['section_informative_marker_original'])

    def test_one_complete_sample_and_literal_typo_no_independent_definition_or_cell_samples(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);self.assertIn('in a given dimensions',k[0]['source_raw_passage_original']);self.assertIn('in a given dimensions',k[0]['derived_original_lead_plain_text']);self.assertFalse(k[0]['definitions_or_cells_are_independent_training_samples']);self.assertFalse(k[0]['human_preference_vote'])
        self.assertTrue(all(not d['definition_is_independent_training_sample'] for d in rows('definition-relations.jsonl')));self.assertTrue(all(not c['cell_is_independent_training_sample'] for c in rows('summary-cell-relations.jsonl')))

    def test_global_definition_cell_raw_UTF8_spans_and_original_context(self):
        raw=(ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha']).read_bytes();text=raw.decode();s=self.s;self.assertEqual(raw[s['utf8_byte_start']:s['utf8_byte_end']],self.raw.encode())
        for d in rows('definition-relations.jsonl'):
            self.assertEqual(text[d['source_term_unicode_start']:d['source_term_unicode_end']],d['source_term_original']);self.assertEqual(raw[d['source_definition_utf8_byte_start']:d['source_definition_utf8_byte_end']],d['source_definition_content_original'].encode())
        for c in rows('summary-cell-relations.jsonl'):self.assertEqual(raw[c['source_utf8_byte_start']:c['source_utf8_byte_end']],c['source_content_fragment_original'].encode())
        c=rows('document-contexts.jsonl')[0];self.assertEqual(c['section_id_original'],'grid-item-sizing');self.assertEqual(c['document_status_original'],'CRD');self.assertEqual(c['work_status_original'],'Testing');self.assertEqual(c['local_summary_informative_statement_original'],self.statement)

    def test_independent_structures_match_and_incomplete_or_executable_structures_fail(self):
        lead,defs,statement,caption,table,_=audit.independent_structure(self.raw,44301);self.assertEqual((lead,defs,statement,caption,table),(self.lead,self.defs,self.statement,self.caption,self.table))
        cases=[self.raw.replace('Otherwise,',''),self.raw.replace('This can distort the aspect ratio',''),self.raw.replace('<table class=data>',"<table class=data style='display:none'>"),self.raw.replace('<td>Fill grid area','<td><script>alert(1)</script>Fill grid area',1),self.raw.replace('</table>',''),self.raw.replace('<td>Use [=natural size=]','',1),self.raw.replace('informative table','normative table')]
        for raw in cases:
            with self.subTest(raw=raw[-40:]),self.assertRaises(ValueError):producer.parse_passage(raw,44301)

    def test_repeat_preserves_current_all_prior_source_and_accepted_code_bytes_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]
        for i in range(1,7):paths+=list((ROOT/f'catalog/distilled/w3c-css-grid1/original-{i:03}').iterdir())
        paths+=list((ROOT/self.p['execution_anchor_manifest']['path']).parent.iterdir())+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/'scripts/distill_w3c_css_grid_painting_note.py',ROOT/'scripts/validate_w3c_css_grid_painting_note.py',ROOT/'tests/test_w3c_css_grid_painting_note.py']
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_exact_plan_latest_handoff_full_notice_and_three_inactive_proposals(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact qualified'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.OUTPUT)
        notice=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes();self.assertTrue(notice.endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()));self.assertTrue(all(line==line.rstrip() for line in notice.splitlines()));held=read(ROOT/self.p['source_scope_qualification']['path'])['remaining_held_source_blocks_not_materialized'];self.assertEqual(len(held),3);self.assertTrue(all(h['in_original_source_HTML_comment'] for h in held))

    def test_rehashed_payload_cannot_drop_otherwise_warning_change_scope_table_values_or_inflate_samples(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['derived_definitions_in_source_order'].__setitem__(0,r[0]['derived_definitions_in_source_order'][0].split(' Otherwise,')[0])),('original-knowledge.jsonl',lambda r:r[0]['derived_definitions_in_source_order'].__setitem__(1,r[0]['derived_definitions_in_source_order'][1].split(' Note:')[0])),('original-knowledge.jsonl',lambda r:r[0].update(summary_informative_label_applied_to_whole_section=True)),('original-knowledge.jsonl',lambda r:r[0]['literal_table_rows_in_source_order'][1].__setitem__(2,'Fill grid area')),('definition-relations.jsonl',lambda r:r[0].update(definition_is_independent_training_sample=True)),('definition-relations.jsonl',lambda r:r[0].update(source_definition_utf8_byte_start=0)),('summary-cell-relations.jsonl',lambda r:r[5].update(derived_plain_text='Fill grid area')),('summary-cell-relations.jsonl',lambda r:r[0].update(cell_is_independent_training_sample=True)),('summary-cell-relations.jsonl',lambda r:r.reverse()),('document-contexts.jsonl',lambda r:r[0].update(section_informative_marker_original='This section is not normative.')),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='ED')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for key,value in [('new_unique_complete_original_Grid_source_passages',8),('new_independent_definition_or_cell_samples',15),('remaining_inactive_commented_source_blocks',0),('exact_prior_raw_or_rendered_passage_matches',False)]:
            with self.subTest(key=key),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');m['counts'][key]=value;(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
