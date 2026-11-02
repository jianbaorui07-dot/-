"""Whole source syntax conditions, unresolved differences and lossless primary-source references."""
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
import distill_w3c_css_fonts_feature_values_syntax as producer
import validate_w3c_css_fonts_feature_values_syntax as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def unpack(name,columns,values):
    g=rows(name)[0];return [dict(zip(g[columns],r)) for r in g[values]]


class FeatureSyntaxTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/feature-values-intro-context-001',cls.verified)

    def test_full134_files2187_records79_ranges_fixed_source_grant_NOTICE_and_independent_all_conditions_audit(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(134,2187,79));self.assertTrue(v['all11_complete_syntax_cascade_error_union_single_two_multi_value_spans_verified_independently']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_family_named_only_generic_system_error_named_font_exception_invalid_list_and_both_accepted_contents(self):
        v=self.units[1][2]
        for x in ('only named font families are allowed;','generic or system fonts','syntax errors.','However, if a user agent defines a generic font to be a specific named font','settings associated with that family name will be used.','invalid and must be ignored.','<<declaration-rule-list>>','[=at-rules=]','or - the','font-display!!descriptor'):self.assertIn(x,v)
        self.assertEqual(len(rows('original-knowledge.jsonl')[0]['mandatory_complete_original_segments']),11)

    def test_repeated_blocks_case_sensitive_names_complete_integer_grammars_name_scope_tuple_last_wins_and_source_typo(self):
        v=self.units[2][2]
        for x in ('contents are cascaded together.','one or more non-negative <<integer>>s.','[=case-sensitive=]','foo: 1;','FOO: 2','<<font-feature-index>>','<<font-feature-index [0,99]>> <<font-feature-index [0,∞]>>','<<font-feature-index [0,20]>>+','unique only within a single','names can be reused without colliding.','(family name, feature block name, declaration name) [=tuple=]','(such as if a single block),','the last-defined one is used.'):self.assertIn(x,v)

    def test_both_range_error_and_arity_scope_differences_whole_earlier_later_paragraphs_together_unresolved(self):
        g=rows('source-unresolved-scope-differences.jsonl')[0];self.assertEqual(g['source_scope_differences_preserved_together'],self.p['source_unresolved_scope_differences']);self.assertEqual(len(g['source_scope_differences_preserved_together']),2)
        for entry,index in zip(g['source_scope_differences_preserved_together'],(7,8)):
            a,b=entry['source_earlier_scope_paragraph'],entry['source_later_scope_paragraph'];self.assertIn(self.text[a['unicode_start']:a['unicode_end']],self.units[2][1]);self.assertEqual(self.text[b['unicode_start']:b['unicode_end']],self.units[index][1]);self.assertFalse(entry['source_scope_difference_resolved_or_formal_CSS_behavior_verified'])
        self.assertIn('Values between 1 and 99',self.units[7][2]);self.assertIn('only officially defines ss01 through ss20',self.units[7][2]);self.assertIn('values greater than 99 or equal to 0 do not generate a syntax error when parsed but enable no OpenType features.',self.units[7][2]);self.assertIn('a single value between 1 and 99',self.units[8][2]);self.assertIn('If more than two values are assigned',self.units[8][2])

    def test_invalid_declaration_and_unknown_rule_do_not_invalidate_parent_union_and_all_single_two_multi_feature_conditions(self):
        v=self.units[3][2];self.assertIn('makes the declaration invalid and ignored, but does not invalidate',v);self.assertIn('makes that at-rule invalid and ignored, but does not invalidate',v);self.assertIn('the union of the definitions',self.units[4][2]);self.assertIn('specific additions made per-page.',self.units[4][2]);self.assertIn('take a single value',self.units[5][2]);self.assertIn('first value',self.units[6][2]);self.assertIn('second',self.units[6][2]);self.assertIn('first value indicates the feature used and the second the value passed',self.units[8][2]);self.assertIn('the entire feature value definition is ignored.',self.units[8][2])

    def test_eleven_full_pre_blocks_one_grammar_ten_CSS_HTML_two_WPT_paths_and_TODO_stored_once_in_primary_gaps(self):
        gaps=unpack('primary-excluded-source-gaps.jsonl','gap_columns','source_gap_rows_in_original_order');refs=unpack('source-primary-block-reference-index.jsonl','reference_columns','source_reference_rows');self.assertEqual(len(gaps),11);self.assertEqual(len(refs),13);self.assertEqual([v['primary_source_gap_ordinal'] for v in refs[:11]],[1,3,4,4,5,5,6,7,8,9,11]);self.assertEqual([v['source_reference_kind'] for v in refs[-2:]],['whole_original_WPT_block','inactive_original_TODO_comment'])
        for ref in refs:
            self.assertFalse(ref['raw_content_duplicated_in_this_reference']);self.assertEqual(ref['primary_raw_file'],'primary-excluded-source-gaps.jsonl');self.assertNotIn('source_raw_pre_original',ref);gap=gaps[ref['primary_source_gap_ordinal']-1];raw=self.text[ref['unicode_start']:ref['unicode_end']];self.assertIn(raw,gap['source_raw_gap_original']);key=next(k for k in ref if k.startswith('source_raw_') and k.endswith('_sha256') and ref[k] is not None);self.assertEqual(sha(raw.encode()),ref[key]);self.assertFalse(gap['training_prose']);self.assertFalse(gap['source_grammar_WPT_TODO_CSS_HTML_Unicode_example_or_instructions_executed'])
        self.assertIsNone(refs[-1]['source_original_opening_tag']);self.assertIsNone(refs[-1]['source_raw_pre_block_sha256']);self.assertEqual(refs[0]['source_original_opening_tag'],'<pre class=prod export>');self.assertIn('<pre class="example" id="ex-single-valued-feature" >',[v['source_original_opening_tag'] for v in refs]);self.assertNotIn('<pre',(OUTPUT/'original-knowledge.jsonl').read_text());self.assertNotIn('<!-- TODO:',(OUTPUT/'original-knowledge.jsonl').read_text())

    def test_combining_Unicode_HTML_entities_original_code_spacing_and_comments_not_normalized_or_executed(self):
        gaps=unpack('primary-excluded-source-gaps.jsonl','gap_columns','source_gap_rows_in_original_order');suffix=gaps[-1]['source_raw_gap_original'];self.assertIn('ENO....UP͞RSTU&lt;span',suffix);self.assertIn('U&lt;/span>͞',suffix);self.assertIn('ΚΑΙTỤẠG̣IUPNS',suffix);self.assertIn('&lt;p>',suffix);self.assertIn('&lt;/p>',suffix);self.assertEqual(suffix,self.text[gaps[-1]['unicode_start']:gaps[-1]['unicode_end']]);self.assertTrue(rows('primary-excluded-source-gaps.jsonl')[0]['complete_code_grammar_WPT_TODO_raw_content_stored_only_here']);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_markup_types_grammar_CSS_HTML_TODO_Unicode_examples_or_instructions_executed'])

    def test_all27_original_markup_events13_literal_type_occurrences_boolean_export_exact_offsets_independent_lexer(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];events=[]
        for oid,values in g['source_occurrence_event_groups_in_original_order']:events.extend(dict(zip(g['event_columns'],v)) for v in values)
        self.assertEqual(len(events),27);self.assertEqual(sum(raw.count(v) for _,raw,_,_ in self.units for v in producer.LITERALS),13);self.assertEqual({v['tag_original'] for v in events},{'dfn','css','span','p','div','img'});self.assertIn(['export',None],events[0]['source_attributes_as_inert_data'])
        for v in events:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original'])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))
        self.assertIn('<<font-feature-index [0,∞]>>',self.units[2][2])

    def test_whole_image_caption_and_Byzantine_claims_are_source_only_no_native_rights_color_historical_glyph_proof(self):
        im=rows('reference-only-image-context.jsonl')[0];self.assertEqual([im[k] for k in ('source_path_original','source_width_attribute_original','source_height_attribute_original')],['images/byzantineseal.png','543','522']);self.assertFalse(im['native_image_bytes_or_SHA_verified']);self.assertFalse(im['native_image_permissions_inferred_from_document_grant']);self.assertFalse(im['source_figure_historical_color_or_glyph_claims_newly_visually_or_empirically_verified']);self.assertFalse(im['image_fetched_embedded_rendered_or_executed']);self.assertTrue(im['source_image_is_reference_only_not_accepted_native_asset']);self.assertIn('Byzantine seal text displayed with character variants',rows('source-caption-relation.jsonl')[0]['source_caption_original']);self.assertIn('8th century A.D.',self.units[10][2]);self.assertIn('font without variants.',self.units[10][2]);self.assertIn('two variants for U and N',self.units[10][2])

    def test_previous_rationale_manifest_and_sample_reference_once_not_copied_or_recounted(self):
        ref=rows('existing-rationale-knowledge-reference.jsonl')[0];self.assertEqual(ref['manifest'],'catalog/distilled/w3c-css-fonts4/feature-values-intro-context-001/manifest.json');self.assertEqual(sha((ROOT/ref['manifest']).read_bytes()),ref['manifest_sha256']);old=read((ROOT/ref['manifest']).parent/'original-knowledge.jsonl');self.assertEqual(ref['knowledge_sample_id'],old['sample_id']);self.assertNotEqual(old['sample_id'],rows('original-knowledge.jsonl')[0]['sample_id']);self.assertTrue(ref['reference_not_new_independent_sample_or_design']);self.assertFalse(rows('original-knowledge.jsonl')[0]['prior_rationale_sample_copied_or_recounted'])

    def test_bounded64956_bytes6025_raw11945_envelope_one_association_eleven_occurrences_no_new_native_votes_or_whole_task_completion(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),64956);self.assertLessEqual(64956,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(6025,11945));self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),11)
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertFalse(rows('document-contexts.jsonl')[0]['whole_Fonts_document_or_continuous_task_completed']);self.assertTrue(rows('mandatory-segment-relations.jsonl')[0]['role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan'])

    def test_unapproved_tags_execution_attributes_unknown_literal_comments_and_corpus_omission_are_rejected(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<p onclick="x">x</p>','<css style="x">x</css>','<img src="x">','<dfn>x</dfn>','<!-- execute -->','<<unapproved>>'):
            with self.subTest(raw=raw):
                with self.assertRaises((ValueError,AssertionError)):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_actual_read_only_repeat_outputs_prior_corpus_source_NOTICE_scripts_hash_and_mtime_and_exact_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_feature_values_intro.py',ROOT/'scripts/validate_w3c_css_fonts_feature_values_intro.py'];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete feature syntax context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted feature syntax handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_dropped_conditions_scope_reconciliation_missing_primary_code_wrong_reference_rights_or_vote_claims_rejected(self):
        def change(index,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][index].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][index]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change(1,'However, if a user agent defines a generic font to be a specific named font','Any generic font')),('original-knowledge.jsonl',change(2,'[=case-sensitive=]','case-insensitive')),('original-knowledge.jsonl',change(7,'1 and 99','1 and 20')),('original-knowledge.jsonl',change(8,'more than two','more than one')),('original-knowledge.jsonl',lambda r:r[0].update(source_range_error_or_arity_scope_differences_reconciled_or_formal_CSS_behavior_verified=True)),('source-unresolved-scope-differences.jsonl',lambda r:r[0]['source_scope_differences_preserved_together'].pop()),('source-unresolved-scope-differences.jsonl',lambda r:r[0]['source_scope_differences_preserved_together'][0].update(source_scope_difference_resolved_or_formal_CSS_behavior_verified=True)),('source-primary-block-reference-index.jsonl',lambda r:r[0]['source_reference_rows'][0].__setitem__(r[0]['reference_columns'].index('primary_source_gap_ordinal'),2)),('primary-excluded-source-gaps.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('reference-only-image-context.jsonl',lambda r:r[0].update(native_image_permissions_inferred_from_document_grant=True)),('existing-rationale-knowledge-reference.jsonl',lambda r:r[0].update(reference_not_new_independent_sample_or_design=False)),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][0][1].pop()),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(source_scope_differences_preserved_not_resolved=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=133),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
