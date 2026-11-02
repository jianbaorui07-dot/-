"""Mandatory original notes, exact inert gaps, h4 hierarchy and no source-subrange recount."""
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
import distill_w3c_css_text_source_association as producer
import validate_w3c_css_text_source_association as audit
PLAN=ROOT/producer.FIRST_PLAN
OUTPUT=ROOT/producer.output_name(1)
NEXT=ROOT/'intake/discovery/20261102-w3c-css-text3-source-association-002-plan.json'
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(s) for s in (OUTPUT/name).read_text().splitlines()]


class SourceAssociationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,_,cls.text,cls.units,cls.gaps,cls.derived=cls.inputs;cls.verified={};audit.grid.validate(ROOT/'catalog/distilled/w3c-css-grid1/original-006',cls.verified)

    def checked_units(self,p,known=None,covered=()):
        original=producer.read;q={key:p[key] for key in ('selected_original_segments','source_envelope','excluded_source_gaps')}
        with patch.object(producer,'read',side_effect=lambda path:q if path==ROOT/p['source_scope_qualification']['path'] else original(path)):return producer.association_units(self.text,p,set() if known is None else known,covered)

    def test_actual_fixed_source_111_file_corpus_26_ranges_grant_and_full_independent_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Text_source_occurrence_ranges_checked']),(111,2159,26));self.assertEqual(v['counts_checked']['new_unique_original_knowledge_associations'],1);self.assertEqual(v['counts_checked']['new_original_source_occurrences'],2);self.assertEqual(v['counts_checked']['included_original_segment_bytes'],770);self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_full_non_exhaustive_definition_and_punctuation_fixed_space_exclusions_mandatory(self):
        k=rows('original-knowledge.jsonl')[0];self.assertTrue(k['all_original_segments_mandatory']);self.assertEqual(len(k['source_segments_original']),2);self.assertIn('(but is not exhaustively defined as)',k['derived_plain_text'])
        for token in ('U+0020','U+00A0','U+1361','U+10100,U+10101','U+1039F','U+1091F','Neither punctuation in general','U+3000 and U+2000 through U+200A','their primary purpose is not to separate words.'):self.assertIn(token,k['derived_plain_text'])
        self.assertFalse(k['source_segment_or_note_is_independent_training_sample']);self.assertFalse(k['universal_aesthetic_rule']);self.assertTrue(all(r['original_segment_mandatory'] and not r['segment_is_independent_training_sample'] for r in rows('mandatory-source-segment-relations.jsonl')))

    def test_exact_noncontiguous_WPT_gap_only_provenance_never_training_or_executed(self):
        m=read(OUTPUT/'manifest.json');k=rows('original-knowledge.jsonl')[0];gap=rows('excluded-source-metadata.jsonl')[0];self.assertTrue(k['source_segments_noncontiguous_due_to_excluded_WPT_metadata']);self.assertTrue(k['derived_text_is_assembled_from_labelled_source_segments_not_a_continuous_literal_quote']);self.assertEqual(m['training_prose_payload_files'],['original-knowledge.jsonl']);self.assertFalse(gap['training_prose']);self.assertFalse(gap['WPT_files_downloaded_or_executed']);self.assertIn('word-spacing-characters-001.xht',gap['source_gap_raw_original_as_provenance_only']);self.assertNotIn('<wpt',json.dumps(k));self.assertNotIn('word-spacing-characters-001.xht',k['derived_plain_text'])

    def test_every_segment_gap_envelope_UTF8_actual_heading_ED_null_and_Boolean_attribute(self):
        data=self.text.encode();k=rows('original-knowledge.jsonl')[0];context=rows('document-contexts.jsonl')[0];self.assertEqual(context['document_status_original'],'ED');self.assertIsNone(context['section_informative_marker_original']);self.assertEqual([h['source_heading_level'] for h in context['literal_source_heading_chain_original']],[2,3]);self.assertIn('id="word-spacing-property"',context['literal_source_heading_chain_original'][-1]['source_heading_original'])
        for (s,raw,_,_),occ in zip(self.units,rows('source-occurrences.jsonl')):self.assertEqual(data[s['utf8_byte_start']:s['utf8_byte_end']],raw.encode());self.assertEqual(occ['source_selector_original'],s)
        gap=rows('excluded-source-metadata.jsonl')[0];self.assertEqual(data[gap['utf8_byte_start']:gap['utf8_byte_end']],gap['source_gap_raw_original_as_provenance_only'].encode());event=rows('mandatory-source-segment-relations.jsonl')[0]['literal_markup_events_as_inert_data'][0];self.assertIn(['export',None],event['source_attributes_as_inert_data']);self.assertIn('Word-separator characters',k['derived_plain_text'])

    def test_association_parser_rejects_missing_truncated_duplicate_role_or_training_gap(self):
        cases=[];p=copy.deepcopy(self.p);p['selected_original_segments'].pop();cases.append(p);p=copy.deepcopy(self.p);p['excluded_source_gaps']=[];cases.append(p);p=copy.deepcopy(self.p);p['selected_original_segments'][1]['unicode_end']-=2;cases.append(p);p=copy.deepcopy(self.p);p['selected_original_segments'][1]['role_in_association']=p['selected_original_segments'][0]['role_in_association'];cases.append(p);p=copy.deepcopy(self.p);p['excluded_source_gaps'][0]['training_prose']=True;cases.append(p);p=copy.deepcopy(self.p);p['excluded_source_gaps'][0]['gap_kind']='original_blank_line_separator';cases.append(p)
        for p in cases:
            with self.subTest(p=p['excluded_source_gaps']),self.assertRaises(ValueError):self.checked_units(p)

    def test_known_segment_plaintext_and_any_prior_source_subrange_reuse_rejected(self):
        for known in ({sha(self.units[0][1].encode())},{sha(self.units[1][2].encode())}):
            with self.assertRaisesRegex(ValueError,'Existing original segment'):self.checked_units(self.p,known)
        s=self.units[0][0]
        with self.assertRaisesRegex(ValueError,'Existing Text source subrange'):self.checked_units(self.p,covered=[(s['unicode_start']+1,s['unicode_start']+2)])

    def test_actual_cursive_native_image_example_gap_cannot_be_silently_omitted(self):
        p=copy.deepcopy(self.p);segments=[]
        for prefix,role in [('\tIf it is able,','entire_cursive_rule'),('\tNote: Proper cursive elongation or compression of a text','entire_cursive_scope_warning')]:
            b=next(b for b in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',self.text) if b.group().startswith(prefix));a,z=b.span();h=producer.literal_heading_chain(self.text,a)[-1];segments.append({'role_in_association':role,'unicode_start':a,'unicode_end':z,'utf8_byte_start':len(self.text[:a].encode()),'utf8_byte_end':len(self.text[:z].encode()),'source_start_line':self.text.count('\n',0,a)+1,'source_end_line':self.text.count('\n',0,z)+1,'source_raw_segment_sha256':sha(b.group().encode()),'source_blank_line_blocks':1,'section_id_original':'cursive-tracking','section_heading_original':h['source_heading_original'],'section_heading_unicode_start':h['source_unicode_start'],'section_heading_unicode_end':h['source_unicode_end'],'section_informative_marker_original':None})
        a,z=segments[0]['unicode_end'],segments[1]['unicode_start'];gap=self.text[a:z];self.assertIn('<img src="images/arabic-stretch',gap);p['selected_original_segments']=segments;p['excluded_source_gaps']=[{'gap_kind':'complete_original_WPT_metadata_excluded_from_training_prose','unicode_start':a,'unicode_end':z,'utf8_byte_start':len(self.text[:a].encode()),'utf8_byte_end':len(self.text[:z].encode()),'source_start_line':self.text.count('\n',0,a)+1,'source_end_line':self.text.count('\n',0,z)+1,'source_gap_raw_sha256':sha(gap.encode()),'training_prose':False,'WPT_files_downloaded_or_executed':False}]
        with self.assertRaisesRegex(ValueError,'Only one complete inert WPT'):self.checked_units(p)

    def test_actual_four_script_comparison_paragraphs_keep_whitespace_gaps_and_all_limits(self):
        p=copy.deepcopy(self.p);segments=[];bodies=[];prefixes=['\tIn most writing systems,','\tScripts such as Thai, Lao, and Khmer, however,','\tIn some other writing systems,','\tIn others such as Chinese']
        for index,prefix in enumerate(prefixes,1):
            b=next(b for b in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',self.text) if b.group().startswith(prefix));a,z=b.span();h=producer.literal_heading_chain(self.text,a)[-1];bodies.append(b.group());segments.append({'role_in_association':f'complete_original_comparative_script_case_{index}','unicode_start':a,'unicode_end':z,'utf8_byte_start':len(self.text[:a].encode()),'utf8_byte_end':len(self.text[:z].encode()),'source_start_line':self.text.count('\n',0,a)+1,'source_end_line':self.text.count('\n',0,z)+1,'source_raw_segment_sha256':sha(b.group().encode()),'source_blank_line_blocks':1,'section_id_original':'line-breaking','section_heading_original':h['source_heading_original'],'section_heading_unicode_start':h['source_unicode_start'],'section_heading_unicode_end':h['source_unicode_end'],'section_informative_marker_original':None})
        gaps=[]
        for left,right in zip(segments,segments[1:]):
            a,z=left['unicode_end'],right['unicode_start'];raw=self.text[a:z];self.assertEqual(raw,'\n\n');gaps.append({'gap_kind':'original_blank_line_separator','unicode_start':a,'unicode_end':z,'utf8_byte_start':len(self.text[:a].encode()),'utf8_byte_end':len(self.text[:z].encode()),'source_start_line':self.text.count('\n',0,a)+1,'source_end_line':self.text.count('\n',0,z)+1,'source_gap_raw_sha256':sha(raw.encode()),'training_prose':False,'WPT_files_downloaded_or_executed':False})
        a,z=segments[0]['unicode_start'],segments[-1]['unicode_end'];p.update(selected_original_segments=segments,excluded_source_gaps=gaps,source_envelope={'unicode_start':a,'unicode_end':z,'utf8_byte_start':len(self.text[:a].encode()),'utf8_byte_end':len(self.text[:z].encode()),'source_start_line':self.text.count('\n',0,a)+1,'source_end_line':self.text.count('\n',0,z)+1,'source_envelope_raw_sha256':sha(self.text[a:z].encode())});p['preflight_not_yet_materialized'].update(mandatory_original_segments=4,original_source_occurrences=4,excluded_WPT_metadata_gaps_not_training_samples=0,included_original_segment_bytes=sum(len(s.encode()) for s in bodies),source_envelope_bytes=len(self.text[a:z].encode()));units,checked,derived=self.checked_units(p);self.assertEqual(len(units),4);self.assertEqual(len(checked),3)
        for phrase in ('in the absence of hyphenation','a lexical resource is needed','not word boundaries','does not depend on the [=content language=]','anywhere except between certain character combinations','varies with the typesetting style'):self.assertIn(phrase,derived)

    def test_next_actual_h4_mapping_context_keeps_suggested_not_required_and_full_note(self):
        p,_,_,_,files,records,n,text,units,gaps,derived=producer.inputs(NEXT);self.assertEqual((len(files),records,n,len(units)),(112,2160,2,2));self.assertIn('suggested (but not required)',derived);self.assertIn('must be ignored when determining such word boundaries',derived);self.assertIn('language-specific titlecasing conventions',derived);self.assertIn('such as skipping articles in English',derived);chain=producer.literal_heading_chain(text,units[0][0]['unicode_start']);self.assertEqual(chain,audit.independent_heading_chain(text,units[0][0]['unicode_start']));self.assertEqual([h['source_heading_level'] for h in chain],[2,3,4]);self.assertIn('id="text-transform-mapping"',chain[-1]['source_heading_original'])

    def test_next_version_bound_and_full_prefix_once(self):
        p=read(NEXT)
        for version,previous in [(True,[]),(9,[]),(2,[]),(2,[p['previous_source_association_manifests'][0]]*2)]:
            with tempfile.TemporaryDirectory() as folder:
                bad=copy.deepcopy(p);bad.update(source_association_version=version,previous_source_association_manifests=previous);path=Path(folder)/'plan.json';path.write_text(json.dumps(bad)+'\n')
                with self.assertRaises(ValueError):producer.inputs(path)

    def test_read_only_repeat_preserves_old_source_all_originals_outputs_scripts_and_notice(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache']]
        for n in range(1,5):paths+=list((ROOT/f'catalog/distilled/w3c-css-text3/original-increment-{n:03}').iterdir())
        for script in ('distill_w3c_css_text_increment.py','validate_w3c_css_text_increment.py','distill_w3c_css_text_tailoring_list.py','validate_w3c_css_text_tailoring_list.py'):paths.append(ROOT/'scripts'/script)
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths});self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_exact_first_plan_and_latest_handoff_needed_for_new_work(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact first'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.FIRST_PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact plan'):producer.build(plan,root/producer.output_name(1))

    def test_rehashed_missing_note_generalization_gap_training_and_counter_mutations_rejected(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0]['source_segments_original'].pop()),('original-knowledge.jsonl',lambda r:r[0].update(all_original_segments_mandatory=False)),('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('(but is not exhaustively defined as)',''))),('original-knowledge.jsonl',lambda r:r[0].update(source_segments_noncontiguous_due_to_excluded_WPT_metadata=False)),('mandatory-source-segment-relations.jsonl',lambda r:r[1].update(original_segment_mandatory=False)),('mandatory-source-segment-relations.jsonl',lambda r:r[0]['literal_markup_events_as_inert_data'][0]['source_attributes_as_inert_data'].remove(['export',None])),('excluded-source-metadata.jsonl',lambda r:r[0].update(training_prose=True)),('document-contexts.jsonl',lambda r:r[0]['literal_source_heading_chain_original'].pop(0)),('document-contexts.jsonl',lambda r:r[0].update(document_status_original='CRD')),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(s) for s in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_unique_original_knowledge_associations=2),lambda m:m['counts'].update(exact_prior_raw_or_rendered_segment_or_association_matches=False),lambda m:m['training_prose_payload_files'].append('excluded-source-metadata.jsonl'),lambda m:m.update(frozen_prior_original_knowledge_files_checked=107),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_human_preference_votes=1)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
