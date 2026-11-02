"""Complete weight context, literal grammar offsets, implicit table/source tags and no vote inference."""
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
import distill_w3c_css_fonts_weight_context as producer
import validate_w3c_css_fonts_weight_context as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]


class WeightContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units,cls.table=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/original-increment-001',cls.verified)

    def test_actual_complete_source_all_original_corpus_grant_NOTICE_and_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(123,2176,13));self.assertTrue(v['literal_Bikeshed_type_preserved_as_text_not_HTML']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_all_definitions_nested_names_and_font_internal_mapping_caveat_are_one_association(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);segments=k[0]['mandatory_complete_original_segments'];self.assertEqual(len(segments),5);self.assertIn('those mappings within the font are disregarded in CSS.',segments[0]['derived_plain_text']);self.assertIn("Same as ''400''.",segments[0]['derived_plain_text']);self.assertIn("Same as ''700''.",segments[0]['derived_plain_text']);self.assertFalse(k[0]['source_definitions_names_rows_cells_or_tokens_are_independent_training_samples']);d=rows('source-definition-members.jsonl')[0]['source_definition_members'];self.assertEqual([r['source_value_original'] for r in d],[producer.TYPE_TOKEN,'normal','bold','bolder','lighter']);names=rows('nested-weight-name-members.jsonl')[0]['source_nested_weight_name_members'];self.assertEqual(len(names),9);self.assertEqual(names[1]['source_mapping_original'],'200 - Extra Light (Ultra Light)');self.assertEqual(names[5]['source_mapping_original'],'600 - Semi Bold (Demi Bold)')

    def test_entire_scale_locale_warning_parent_inheritance_and_table_assumptions_retained(self):
        s=rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']
        for value in ('Regular, Book, Roman','700 roughly matches','The scale is relative','larger weight value must never appear lighter','variations in style names across locales.'):
            self.assertIn(value,s[1]['derived_plain_text'])
        self.assertIn('relative to the weight of the parent element.',s[2]['derived_plain_text']);self.assertIn('normal and bold faces along with a thin and a heavy face.',s[4]['derived_plain_text']);self.assertIn('numerical values instead of relative weights.',s[4]['derived_plain_text'])

    def test_literal_type_grammar_preserved_in_plain_text_and_never_misparsed_as_HTML(self):
        k=rows('original-knowledge.jsonl')[0];self.assertIn(producer.TYPE_TOKEN,k['derived_plain_text']);g=rows('literal-type-grammar-context.jsonl')[0];self.assertEqual(g['source_grammar_token_original'],producer.TYPE_TOKEN);self.assertEqual(self.text[g['unicode_start']:g['unicode_end']],producer.TYPE_TOKEN);self.assertTrue(g['token_is_literal_Bikeshed_type_not_HTML_or_executed_code']);self.assertFalse(k['literal_type_token_interpreted_as_HTML_or_executed_code']);self.assertFalse(any(producer.TYPE_TOKEN in e['source_token_original'] for u in self.units for e in u[3]))

    def test_compact_81_events_restore_exact_raw_tokens_positions_attributes_after_masked_type(self):
        groups=rows('compact-literal-markup-provenance.jsonl');events=[dict(zip(g['event_columns'],r)) for g in groups for r in g['source_literal_event_rows']];self.assertEqual(len(groups),2);self.assertEqual(len(events),81)
        for e in events:
            self.assertEqual(self.text[e['source_unicode_start']:e['source_unicode_end']],e['source_token_original'])
        self.assertEqual(events[0]['source_attributes_as_inert_data'],[['dfn-for','font-weight'],['dfn-type','value']]);self.assertTrue(all(g['compact_grouping_changes_no_original_tokens_attributes_types_or_source_positions'] for g in groups));self.assertFalse(any(g['implicit_source_end_tags_or_DOM_scope_inferred'] for g in groups));self.assertFalse(any(e['source_token_original'] in ('</li>','</dt>','</dd>','</tr>','</th>','</td>') for e in events));self.assertLessEqual(sum(p.stat().st_size for p in OUTPUT.iterdir()),65536)

    def test_whole_relative_weight_table_inequalities_No_change_and_source_values_not_votes(self):
        t=rows('relative-weight-table-context.jsonl')[0];values=[[c['derived_plain_value'] for c in r['source_cells']] for r in t['original_rows_including_header']];self.assertEqual(values,[['Inherited value (w)','bolder','lighter'],['w < 100','400','No change'],['100 ≤ w < 350','400','100'],['350 ≤ w < 550','700','100'],['550 ≤ w < 750','900','400'],['750 ≤ w < 900','900','700'],['900 ≤ w','No change','700']]);self.assertTrue(all(type(v)is str for r in values for v in r));self.assertFalse(t['rows_cells_or_values_are_independent_samples_or_human_votes']);self.assertTrue(all(c['explicit_cell_end_tag_originally_omitted'] for r in t['original_rows_including_header'] for c in r['source_cells']));self.assertIn('&le;',self.units[3][1]);self.assertIn('&lt;',self.units[3][1])

    def test_whole_original_envelope_and_global_UTF8_spans_exact_gap_partition(self):
        gaps=rows('excluded-source-gap-provenance.jsonl');pieces=[]
        for i,(s,raw,_,_) in enumerate(self.units):
            pieces.append(raw);self.assertEqual(self.text.encode()[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode())
            if i<4:pieces.append(gaps[i]['source_raw_gap_original'])
        env=self.p['source_envelope'];self.assertEqual(''.join(pieces),self.text[env['unicode_start']:env['unicode_end']]);self.assertEqual(len(''.join(pieces).encode()),2792);self.assertIn('<h4 id="relative-weights">',gaps[1]['source_raw_gap_original']);self.assertTrue(all(not g['training_prose'] for g in gaps))

    def test_primitive_weight_definition_reference_and_old_post_context_corpus_not_copied(self):
        ref=rows('related-existing-source-reference.jsonl')[0];self.assertFalse(ref['copied_or_recounted_as_new_knowledge']);self.assertEqual(ref['manifest_sha256'],sha((ROOT/ref['manifest']).read_bytes()));old=[r for r in map(json.loads,(ROOT/ref['manifest']).with_name('original-knowledge.jsonl').read_text().splitlines()) if r['sample_id']==ref['original_knowledge_sample_id']][0];self.assertNotIn(old['source_raw_unit_original'],[s['source_raw_segment_original'] for s in rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']]);self.assertIn('catalog/distilled/w3c-css-fonts4/optical-sizing-context-001/original-knowledge.jsonl',self.files)

    def test_invented_ends_source_scripts_styles_or_omitted_post_context_corpus_rejected(self):
        for raw in (self.units[0][1].replace('</dl>','</dt></dl>'),self.units[3][1].replace('</table>','</td></table>'),self.units[0][1].replace('<dd>','<dd style="font-weight:900">',1),'<script>run()</script>'):
            with self.assertRaises(ValueError):producer.parse_rich(raw,0)
        old=list(producer.prior.inputs(ROOT/self.p['frozen_original_increment_plan']['path']));old[3]=dict(old[3]);old[3].pop('catalog/distilled/w3c-css-fonts4/optical-sizing-context-001/original-knowledge.jsonl')
        with patch.object(producer.prior,'inputs',return_value=tuple(old)):
            with self.assertRaisesRegex(ValueError,'All123 prior'):producer.inputs(PLAN)

    def test_read_only_repeat_keeps_source_NOTICE_all_accepted_outputs_and_code_times(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_increment.py',ROOT/'scripts/validate_w3c_css_fonts_increment.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_first_plan_and_latest_exact_handoff_required_for_new_materialization(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted weight context'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted weight handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_missing_definitions_names_notes_table_bounds_No_change_grammar_or_vote_mutations_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['mandatory_complete_original_segments'].pop(4)),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('variations in style names across locales.',''))),('source-definition-members.jsonl',lambda r:r[0]['source_definition_members'].pop()),('nested-weight-name-members.jsonl',lambda r:r[0]['source_nested_weight_name_members'].pop(1)),('relative-weight-table-context.jsonl',lambda r:r[0]['original_rows_including_header'].pop()),('relative-weight-table-context.jsonl',lambda r:r[0]['original_rows_including_header'][1]['source_cells'][2].update(derived_plain_value=0)),('relative-weight-table-context.jsonl',lambda r:r[0]['original_rows_including_header'][2]['source_cells'][0].update(derived_plain_value='100 < w ≤ 350')),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_literal_event_rows'].pop(7)),('literal-type-grammar-context.jsonl',lambda r:r[0].update(source_grammar_token_original='<number [1,1000]>')),('related-existing-source-reference.jsonl',lambda r:r[0].update(copied_or_recounted_as_new_knowledge=True)),('excluded-source-gap-provenance.jsonl',lambda r:r[1].update(training_prose=True)),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='CRD')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_definition_name_row_cell_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=122),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
