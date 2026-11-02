"""Complete normative conditions, quote-aware source tokens and inactive provenance."""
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
import distill_w3c_css_fonts_feature_settings_rules as producer
import validate_w3c_css_fonts_feature_settings_rules as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def unpack(name,col,values):
    g=rows(name)[0];return [dict(zip(g[col],v)) for v in g[values]]


class FeatureRulesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/feature-settings-advice-context-001',cls.verified)

    def test_complete138_files2191_records97_ranges_source_grant_full_NOTICE_independent_whole13span_context(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(138,2191,97));self.assertTrue(v['all13_complete_normative_condition_paragraphs_and_source_example_context_verified']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()))

    def test_full_unsupported_feature_no_synthesis_complete_kern_exception_and_recommendation_both_data_types(self):
        plain=self.units[4][2]
        for v in ('not present in the font are ignored;','must not attempt to synthesize fallback behavior','The one exception is that user agents may synthetically support the kern feature','kerning data in the form of a kern table but lack kern feature support in the GPOS table.'):self.assertIn(v,plain)
        self.assertIn("use the 'font-kerning' property to explicitly enable or disable kerning",self.units[5][2]);self.assertIn('either type of kerning data.',self.units[5][2]);self.assertIn('the inherited value by adding or removing individual features.',self.units[0][2])

    def test_all_nonnegative_zero_one_boolean_nonboolean_index_on_off_omitted_default_and_exact_boolean_attributes(self):
        plain=self.units[6][2]
        for v in ('An <<integer>> value must be 0 or greater.','A value of 0 indicates that the feature is disabled.','For boolean features, a value of 1 enables the feature.','For non-boolean features, a value of 1 or greater enables the feature and indicates the feature selection index.','on is synonymous with 1 and off is synonymous with 0.','If the value is omitted, a value of 1 is assumed.'):self.assertIn(v,plain)
        dfns=rows('quote-aware-value-definition-references.jsonl');self.assertEqual([v['source_value_name_original'] for v in dfns],['on','off'])
        for v in dfns:self.assertIsNone(v['source_value_attribute_original']);self.assertEqual(v['source_for_attribute_original'],'<feature-tag-value>');self.assertTrue(v['quote_aware_tag_boundaries_required']);self.assertEqual(self.text[v['unicode_start']:v['unicode_end']],'<dfn value for="<feature-tag-value>">'+v['source_value_name_original']+'</dfn>')

    def test_all_case_four_ASCII_range_custom_font_tags_normal_map_last_wins_axis_wording_sorted_and_undefined_range_qualifications(self):
        for v in ('case-sensitive OpenType feature tag.','four ASCII characters.','U+20–7E codepoint range are invalid.','Feature tags need only match a feature tag defined in the font,','not limited to explicitly registered OpenType features.'):self.assertIn(v,self.units[3][2])
        self.assertIn('normal means that no change in glyph selection or positioning occurs due to this property.',self.units[1][2]);self.assertIn('duplicates in the specified value must not be preserved.',self.units[7][2]);self.assertIn('the last appearance supersedes any previous value for that axis.',self.units[7][2]);self.assertIn('ascending order by [=code unit=].',self.units[8][2])
        for v in ('the behavior is explicitly undefined.','For boolean features, in general these will enable the feature.','For non-boolean features, out of range values will in general be equivalent to a 0 value.','in both cases the exact behavior will depend upon the way the font is designed','which type of lookup is used'):self.assertIn(v,self.units[9][2])

    def test_inactive_comment_raw_not_active_plaintext_and_all42_events_quote_aware_angle_boundaries_lossless_dictionary(self):
        comment=rows('inactive-comment-source-references.jsonl')[0];self.assertEqual(comment['source_association_segment_ordinal'],4);raw=self.text[comment['unicode_start']:comment['unicode_end']];self.assertIn(raw,self.units[3][1]);self.assertIn('and what happens? ignored?',raw);self.assertNotIn('and what happens?',self.units[3][2]);self.assertNotIn("they won't be found",self.units[3][2]);g=rows('compact-literal-markup-provenance.jsonl')[0];tokens=g['source_token_dictionary_in_first_occurrence_order'];all_events=[]
        for i,(oid,refs) in enumerate(g['source_occurrence_event_reference_groups_in_original_order']):
            events=[]
            for ordinal,start,end in refs:
                v=dict(zip(g['token_dictionary_columns'],tokens[ordinal-1]));v.update(source_unicode_start=start,source_unicode_end=end);self.assertEqual(self.text[start:end],v['source_token_original']);events.append(v)
            self.assertEqual(events,audit.independent_rich(self.units[i][1],self.units[i][0]['unicode_start'])[1]);all_events.extend(events)
        self.assertEqual(len(all_events),42);self.assertEqual(sum(v['event_kind']=='inactive_comment' for v in all_events),1);starts=[v for v in all_events if v['event_kind']=='start_tag' and v['source_attributes_as_inert_data']==[['value',None],['for','<feature-tag-value>']]];self.assertEqual(len(starts),2)
        for v in starts:self.assertEqual(v['source_token_original'],'<dfn value for="<feature-tag-value>">');self.assertTrue(v['source_token_original'].endswith('>\">'))
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))

    def test_three_whole_pre_blocks_one_WPT_path_primary_gaps_Japanese_Unicode_external_URL_style_not_executed(self):
        gaps=unpack('primary-excluded-source-gaps.jsonl','gap_columns','source_gap_rows_in_original_order');refs=unpack('source-primary-block-reference-index.jsonl','reference_columns','source_reference_rows');self.assertEqual(len(gaps),13);self.assertEqual(len(refs),4);self.assertEqual([v['primary_source_gap_ordinal'] for v in refs[:3]],[3,9,13])
        for ref in refs:
            raw=self.text[ref['unicode_start']:ref['unicode_end']];self.assertIn(raw,gaps[ref['primary_source_gap_ordinal']-1]['source_raw_gap_original']);self.assertFalse(ref['raw_content_duplicated_in_this_reference']);self.assertEqual(ref['primary_raw_file'],'primary-excluded-source-gaps.jsonl')
        japanese=gaps[-1]['source_raw_gap_original'];self.assertIn('毎日',japanese);self.assertIn('https://example.com/?q=%E3%82%AB%E3%83%AC%E3%83%BC',japanese);self.assertIn('style="text-decoration: none;"',japanese);self.assertIn('&lt;p>',japanese);self.assertIn('&lt;/p>',japanese);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_grammar_CSS_HTML_WPT_example_links_styles_or_instructions_executed_fetched_or_rendered'])

    def test_required_rlig_may_ignore_future_possible_formats_and_halfwidth_source_claim_not_empirical_evidence(self):
        self.assertIn('Implementations may choose to ignore turning off features',self.units[10][2]);self.assertIn('always required, such as required ligatures "rlig".',self.units[10][2]);self.assertIn('may be added in the future.',self.units[11][2]);self.assertIn('Where possible,',self.units[11][2]);self.assertIn('should attempt to follow the pattern of registered OpenType tags.',self.units[11][2]);self.assertEqual(self.units[12][2],'The Japanese text below will be rendered with half-width kana characters:');self.assertFalse(rows('original-knowledge.jsonl')[0]['source_rules_or_example_glyph_claims_newly_empirically_visually_or_browser_verified']);refs=rows('existing-header-WPT-references.jsonl');self.assertEqual(len(refs),2)
        for v in refs:self.assertEqual(sha((ROOT/v['path']).read_bytes()),v['sha256']);self.assertEqual((ROOT/v['path']).stat().st_size,v['bytes']);self.assertTrue(v['already_accepted_header_or_WPT_referenced_not_regenerated'])

    def test_bounded55147_bytes3856_raw5336_envelope_one_association13_occurrences_no_new_native_votes_or_whole_completion(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),55147);self.assertLessEqual(55147,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(3856,5336));self.assertEqual(len(rows('original-knowledge.jsonl')),1);self.assertEqual(len(rows('source-occurrences.jsonl')),13)
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertFalse(rows('document-contexts.jsonl')[0]['whole_Fonts_document_or_continuous_task_completed'])

    def test_unapproved_tags_external_fetch_attributes_wrong_quoted_scope_comments_literals_and_corpus_omission_rejected(self):
        for raw in ('<script>x</script>','<pre>execute</pre>','<p onclick="x">x</p>','<a href="https://example.com">x</a>','<dfn value="x" for="<feature-tag-value>">on</dfn>','<dfn value for="<wrong>">on</dfn>','<!-- execute -->','<<unapproved>>'):
            with self.subTest(raw=raw):
                with self.assertRaises((ValueError,AssertionError)):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)
        verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)

    def test_actual_read_only_repeat_prior_corpus_source_NOTICE_header_refs_scripts_output_SHA_mtime_and_exact_handoff(self):
        paths=list(OUTPUT.iterdir())+[ROOT/name for name in self.files]+[ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache'],ROOT/'scripts/distill_w3c_css_fonts_feature_settings_advice.py',ROOT/'scripts/validate_w3c_css_fonts_feature_settings_advice.py']+[ROOT/v['path'] for v in self.p['existing_property_header_and_WPT_references']];before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete feature rules context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted feature rules handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_lost_exception_default_undefined_range_rlig_may_comment_quote_boundaries_or_native_claims_rejected(self):
        def change(i,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][i].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][i]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change(4,'The one exception is that','There are no exceptions and')),('original-knowledge.jsonl',change(6,'a value of 1 is assumed.','a value of 0 is assumed.')),('original-knowledge.jsonl',change(9,'the behavior is explicitly undefined.','the behavior is always zero.')),('original-knowledge.jsonl',change(10,'may choose to ignore','must ignore')),('original-knowledge.jsonl',lambda r:r[0]['mandatory_complete_original_segments'][3].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][3]['derived_plain_text']+' and what happens? ignored?')),('original-knowledge.jsonl',change(7,'for that axis.','for that feature.')),('original-knowledge.jsonl',lambda r:r[0].update(source_rules_or_example_glyph_claims_newly_empirically_visually_or_browser_verified=True)),('quote-aware-value-definition-references.jsonl',lambda r:r[0].update(source_value_attribute_original=0)),('quote-aware-value-definition-references.jsonl',lambda r:r[0].update(source_for_attribute_original='<feature-tag-value')),('inactive-comment-source-references.jsonl',lambda r:r[0].update(inactive_source_comment_not_training_prose_or_instructions=False)),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_reference_groups_in_original_order'][6][1].pop()),('existing-header-WPT-references.jsonl',lambda r:r.pop()),('existing-header-WPT-references.jsonl',lambda r:r[0].update(already_accepted_header_or_WPT_referenced_not_regenerated=False)),('primary-excluded-source-gaps.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('source-primary-block-reference-index.jsonl',lambda r:r[0]['source_reference_rows'].pop()),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_rule_grammar_example_or_reference_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=137),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
