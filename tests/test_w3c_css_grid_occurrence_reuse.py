"""Real-source baseline duplicate handling, literal contexts and semantic rejection cases."""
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
import distill_w3c_css_grid_occurrence_reuse as producer
import validate_w3c_css_grid_occurrence_reuse as audit

PLAN=ROOT/producer.PLAN
OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(x) for x in (OUTPUT/name).read_text().splitlines()]


class BaselineOccurrenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p,cls.bp,_,_,cls.files,_,cls.units=producer.inputs(PLAN)
        cls.text=(ROOT/cls.bp['cache']/cls.bp['source_document']['git_blob_sha']).read_text()
        cls.intros={x['occurrence_id']:x for x in [json.loads(s) for s in (ROOT/cls.p['execution_anchor_manifest']['path']).parent.joinpath('source-occurrences.jsonl').read_text().splitlines()]}
        cls.verified={}
        # The auditor independently verifies all six predecessors once per test run.
        audit.prior.validate((ROOT/cls.p['execution_anchor_manifest']['path']).parent,cls.verified)

    def test_actual_source_corpus_two_canonical_texts_and_three_occurrences(self):
        v=audit.validate(OUTPUT,self.verified)
        self.assertEqual(v['all_prior_original_knowledge_files_verified'],96)
        self.assertEqual(v['all_prior_original_knowledge_records_verified'],2126)
        self.assertEqual(v['counts_checked']['new_unique_original_Grid_knowledge_samples'],2)
        self.assertEqual(v['counts_checked']['new_original_source_occurrences'],3)
        self.assertEqual(v['counts_checked']['duplicate_source_occurrences_reusing_canonical_text'],1)
        self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_baseline_identity_shared_and_cycle_note_only_at_actual_inline_axis(self):
        k=rows('original-knowledge.jsonl');o=rows('source-occurrences.jsonl');c=rows('document-contexts.jsonl')
        self.assertEqual(len({x['sample_id'] for x in k}),2)
        self.assertEqual(o[0]['knowledge_sample_id'],o[2]['knowledge_sample_id'])
        self.assertNotEqual(o[0]['occurrence_id'],o[2]['occurrence_id'])
        self.assertEqual([x['section_id_original'] for x in c],['row-align','row-align','column-align'])
        self.assertEqual([x['section_id_original'] for x in c if x['original_kind']=='complete_cycle_note'],['row-align'])
        self.assertIn("'justify-self'",c[0]['section_heading_original'])
        self.assertIn("'align-self'",c[2]['section_heading_original'])
        self.assertTrue(all(x['document_status_original']=='CRD' and x['section_informative_marker_original'] is None for x in c))

    def test_full_original_cyclic_dependency_flex_and_indefinite_size_exceptions(self):
        baseline,note=rows('original-knowledge.jsonl')
        self.assertIn('<<flex>>',baseline['source_raw_block_original'])
        self.assertIn('<<flex>>',baseline['derived_plain_text'])
        self.assertIn('creating a cyclic dependency',baseline['derived_plain_text'])
        self.assertIn('when the [=grid container=] has an [=indefinite=] size in the relevant axis.',baseline['derived_plain_text'])
        self.assertEqual(note['derived_plain_text'],'Note: Whether the fallback alignment is used or not does not change over the course of layout: if a cycle exists, it exists.')
        self.assertFalse(baseline['human_preference_vote'])

    def test_raw_global_UTF8_line_headings_and_seventeen_other_holds_unchanged(self):
        raw=self.text.encode();knowledge={x['sample_id']:x for x in rows('original-knowledge.jsonl')}
        for o in rows('source-occurrences.jsonl'):
            s=o['source_selector_original'];k=knowledge[o['knowledge_sample_id']]
            self.assertEqual(raw[s['utf8_byte_start']:s['utf8_byte_end']],k['source_raw_block_original'].encode())
            self.assertEqual(self.text[s['unicode_start']:s['unicode_end']],k['source_raw_block_original'])
            self.assertEqual(self.text[s['section_heading_unicode_start']:s['section_heading_unicode_end']],s['section_heading_original'])
            self.assertEqual(self.text.count('\n',0,s['unicode_start'])+1,s['source_start_line'])
        q=read(ROOT/self.p['source_scope_qualification']['path']);old=read(ROOT/q['previous_scope']['path']);selected={(s['unicode_start'],s['unicode_end']) for s in self.p['selected_source_occurrences']}
        self.assertEqual(q['remaining_held_source_blocks_not_materialized'],[s for s in old['held_source_blocks_not_materialized'] if (s['unicode_start'],s['unicode_end']) not in selected])
        self.assertEqual(len(q['remaining_held_source_blocks_not_materialized']),17)

    def test_exact_scope_rejects_missing_axis_fake_note_shifted_span_or_changed_source(self):
        cases=[]
        p=copy.deepcopy(self.p);p['selected_source_occurrences'].pop();cases.append((p,self.text))
        p=copy.deepcopy(self.p);p['selected_source_occurrences'][1]['section_id_original']='column-align';cases.append((p,self.text))
        p=copy.deepcopy(self.p);p['selected_source_occurrences'][2]['unicode_start']+=1;cases.append((p,self.text))
        p=copy.deepcopy(self.p);p['selected_source_occurrences'][2]['accepted_axis_introduction_occurrence_id']=p['selected_source_occurrences'][0]['accepted_axis_introduction_occurrence_id'];cases.append((p,self.text))
        cases.append((self.p,self.text.replace('if a cycle exists, it exists.','if a cycle exists, ignore it.')))
        for p,t in cases:
            with self.subTest(p=p['selected_source_occurrences'][-1]['unicode_start']),self.assertRaises(ValueError):producer.select_units(p,t,self.intros)

    def test_repeat_preserves_current_all_prior_source_anchor_and_accepted_code_bytes_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]
        for i in range(1,7):paths+=list((ROOT/f'catalog/distilled/w3c-css-grid1/original-{i:03}').iterdir())
        paths += [ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/'scripts/distill_w3c_css_grid_original.py',ROOT/'scripts/validate_w3c_css_grid_original.py',ROOT/'tests/test_w3c_css_grid_original.py',ROOT/'intake/discovery/20261102-w3c-css-grid1-source-scope-006.json']
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue())
        self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_exact_plan_and_latest_handoff_gates(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact qualified'):producer.inputs(path)
        verified=producer.inputs(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes())
            (root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];stale=read(ROOT/latest);stale['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(stale)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=verified):
                with self.assertRaisesRegex(ValueError,'exact latest accepted'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_semantic_mutations_cannot_inflate_drop_rewrite_or_invent_relations(self):
        def duplicate(k):k.append(copy.deepcopy(k[0]));k[-1]['sample_id']+='-second-axis'
        def mutate(member,fn):
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        cases=[('original-knowledge.jsonl',duplicate),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].split(' For this purpose,')[0])),('original-knowledge.jsonl',lambda r:r[0].update(source_raw_block_original=r[0]['source_raw_block_original'].replace('<<flex>>','flex'))),('original-knowledge.jsonl',lambda r:r[0].update(human_preference_vote=True)),('source-occurrences.jsonl',lambda r:r.pop()),('source-occurrences.jsonl',lambda r:r[2].update(knowledge_sample_id=r[1]['knowledge_sample_id'])),('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(utf8_byte_start=0)),('document-contexts.jsonl',lambda r:r.append(dict(r[1],section_id_original='column-align'))),('document-contexts.jsonl',lambda r:r[2].update(accepted_axis_introduction_occurrence_id=r[0]['accepted_axis_introduction_occurrence_id'])),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='ED')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member):mutate(member,fn)
        for key,value in [('new_unique_original_Grid_knowledge_samples',3),('duplicate_source_occurrences_reusing_canonical_text',True),('remaining_held_source_blocks',0)]:
            with self.subTest(key=key),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');m['counts'][key]=value;(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)

    def test_full_notice_original_data_grant_and_no_native_or_weight_promotion(self):
        notice=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes();full=(ROOT/self.bp['full_notice']['cache']).read_bytes()
        self.assertTrue(notice.endswith(full));self.assertTrue(all(line==line.rstrip() for line in notice.splitlines()))
        licence=rows('license-context.jsonl')[0];self.assertIn('All documents in this Repository',licence['repository_original_notice_text']);self.assertFalse(licence['source_images_fonts_external_quotes_or_program_permissions_inferred'])
        m=read(OUTPUT/'manifest.json');self.assertEqual(m['new_original_images_archived'],0);self.assertEqual(m['new_human_preference_votes'],0);self.assertFalse(m['raw_material_counters_advanced']);self.assertEqual(m['model_training'],'not_performed')
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/'LICENSE-NOTICE.txt';path.write_bytes(notice[:-20]);m=read(out/'manifest.json')
            for e in m['outputs']:
                if e['path']==path.name:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
            (out/'manifest.json').write_text(json.dumps(m)+'\n')
            with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
