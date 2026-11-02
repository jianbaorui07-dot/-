#!/usr/bin/env python3
"""Complete low-level feature conditions with quote-aware literal tags and inactive source comments."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_feature_settings_advice as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-feature-settings-rules-context-001-plan.json'
PLAN_SHA='83b90af75d668c4bf381f664605e0c3986de0273af90830c23399f1346759b85'
OUTPUT='catalog/distilled/w3c-css-fonts4/feature-settings-rules-context-001'
REPEAT='unchanged_after_complete_feature_settings13spans_all_tag_value_default_map_sort_undefined_range_synthesis_exception_required_feature_conditions_quote_aware_types_boolean_attrs_inactive_comments_primary_code_Unicode_header_references_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_feature_settings_rules.py',*prior.SCRIPTS]
ROLES=['mandatory_entire_whole_property_value_and_no_individual_inherited_feature_add_remove_note', 'mandatory_full_normal_no_glyph_selection_or_positioning_change_definition', 'mandatory_whole_feature_tag_value_syntax_introduction', 'mandatory_entire_case_sensitive_four_ASCII_U20to7E_tag_validity_font_match_custom_tag_rules_paragraph_with_inactive_comment_not_active_text', 'mandatory_whole_unsupported_tag_ignore_no_synthesis_rule_and_complete_legacy_kern_exception', 'mandatory_entire_font_kerning_recommendation_both_kerning_data_types_note', 'mandatory_all_index_integer_nonnegative_zero_boolean_nonboolean_one_plus_on_off_and_omitted_default_conditions', 'mandatory_entire_map_duplicates_removed_last_appearance_wins_with_original_axis_wording', 'mandatory_entire_deduplicated_tags_ascending_code_unit_order_rule', 'mandatory_entire_out_of_range_explicitly_undefined_boolean_nonboolean_general_behavior_font_lookup_dependency', 'mandatory_whole_implementations_may_ignore_turning_off_OpenType_required_features_rlig_scope', 'mandatory_entire_possible_future_nonOpenType_formats_follow_registered_pattern_scope', 'mandatory_whole_original_half_width_Japanese_kana_source_example_intro_not_new_visual_proof']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','excluded_original_suffix','source_primary_pre_block_selectors','source_WPT_metadata_selectors','source_inactive_comment_selectors','source_quote_aware_value_dfns','source_literal_type_tokens','existing_property_header_and_WPT_references')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]




LITERALS=['<<integer>>','<<opentype-tag>>']

class InertFeatureRulesMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'p':[[],[('class','note')],[('id','must-not-synthesize-features')],[('id','ffs-map')],[('id','ffs-sorted')]],'dfn':[[('id','font-feature-settings-normal-value'),('dfn-for','font-feature-settings'),('dfn-type','value'),('title','normal!!font-feature-settings')],[('value',None),('for','<feature-tag-value>')]],'a':[[('href','https://www.microsoft.com/typography/otspec/featuretags.htm')]],'span':[[('class','tag')]],'code':[[]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert normative feature source markup/boolean attributes/links allowed')
        a=self.pos();b=a+len(self.get_starttag_text());self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('p','dfn','a','span','code'):raise ValueError('Only actual original normative feature endings allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):
        a=self.pos();b=self.raw.index('-->',a)+3
        if self.raw[a:b]!='<!-- and what happens? ignored?\n\t\tthey won\'t be found in the font anyway, so the next section applies -->':raise ValueError('Only exact inactive original feature tag comment allowed')
        self.events.append({'event_kind':'inactive_comment','tag_original':None,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_rich(raw,start):
    masked=raw;replacements={}
    for i,literal in enumerate(LITERALS):
        prefix='T'+str(i)+'_';token=prefix+'X'*(len(literal)-len(prefix))
        if token in raw:raise ValueError('Literal type mask collision')
        replacements[token]=literal;masked=masked.replace(literal,token)
    assert len(masked)==len(raw);parser=InertFeatureRulesMarkup(raw,start);parser.feed(masked);parser.close();plain=''.join(parser.parts)
    for token,literal in replacements.items():plain=plain.replace(token,literal)
    return ' '.join(plain.split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete feature rules context plan required')
    p=read(plan_path);base=p['frozen_feature_settings_advice_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen feature syntax scope/rationale anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole feature syntax closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(138,2191) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All138 original files2191 records/actual fixed Fonts source required')
    if type(p['feature_settings_rules_context_version'])is not int or p['feature_settings_rules_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded syntax version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified syntax scope/exact literal types/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=97:raise ValueError('All97 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global feature syntax offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=13 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All thirteen complete feature rule spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active syntax spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain syntax text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))




    expected=[['The entire property value is set at once.','there is no way to modify the inherited value by adding or removing individual features.'],['normal means that no change in glyph selection or positioning occurs due to this property.'],['Feature tag values have the following syntax:'],['case-sensitive OpenType feature tag.','four ASCII characters.','Tag strings longer or shorter than four characters, or containing characters outside the U+20–7E codepoint range are invalid.','not limited to explicitly registered OpenType features.','tag name rules'],['not present in the font are ignored;','must not attempt to synthesize fallback behavior','The one exception','may synthetically support','kerning data in the form of a kern table','lack kern feature support in the GPOS table.'],['both' if False else 'either type of kerning data.'],['An <<integer>> value must be 0 or greater.','A value of 0 indicates that the feature is disabled.','For boolean features, a value of 1 enables the feature.','For non-boolean features, a value of 1 or greater enables the feature and indicates the feature selection index.','on is synonymous with 1','off is synonymous with 0.','If the value is omitted, a value of 1 is assumed.'],['is a map,','duplicates in the specified value must not be preserved.','the last appearance supersedes any previous value for that axis.'],['de-duplicated feature tags, sorted in ascending order by [=code unit=].'],['the behavior is explicitly undefined.','For boolean features, in general these will enable the feature.','For non-boolean features, out of range values will in general be equivalent to a 0 value.','in both cases the exact behavior will depend upon the way the font is designed','which type of lookup is used'],['Implementations may choose to ignore turning off features','always required, such as required ligatures "rlig".'],['may be added in the future.','should attempt to follow the pattern of registered OpenType tags.'],['The Japanese text below will be rendered with half-width kana characters:']]
    if any(any(v not in unit[2] for v in conditions) for unit,conditions in zip(units,expected)):raise ValueError('Every complete normative tag/value/default/map/sort/undefined-range/required feature/future/example condition required together')
    if p['source_literal_type_tokens']!=LITERALS:raise ValueError('Exact original literal tag/integer types required')
    comments=p['source_inactive_comment_selectors']
    if len(comments)!=1 or comments[0]['source_association_segment_ordinal']!=4 or comments[0]['inactive_source_comment_not_training_prose_or_instructions'] is not True or span(comments[0],'source_raw_comment_sha256') not in units[3][1] or 'and what happens?' in units[3][2] or "they won't be found" in units[3][2]:raise ValueError('Original inactive comment raw retained but not active text or instructions required')
    values=p['source_quote_aware_value_dfns']
    if len(values)!=2 or [v['source_value_name_original'] for v in values]!=['on','off']:raise ValueError('Both quote-aware on/off value dfns required')
    for v,name in zip(values,('on','off')):
        raw=span(v,'source_raw_value_dfn_sha256')
        if raw!='<dfn value for="<feature-tag-value>">'+name+'</dfn>' or raw not in units[6][1] or v['source_value_attribute_original'] is not None or v['source_for_attribute_original']!='<feature-tag-value>' or v['quote_aware_tag_boundaries_required'] is not True:raise ValueError('Original boolean attribute and quoted angle bracket value must not be truncated at internal greater-than')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');gaps=p['excluded_between_segment_source_gaps'];suffix=p['excluded_original_suffix'];excluded=[*gaps,suffix]
    if len(gaps)!=12 or any((v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']) for v,left,right in zip(gaps,ss,ss[1:])) or (suffix['unicode_start'],suffix['unicode_end'])!=(ss[-1]['unicode_end'],p['source_envelope']['unicode_end']):raise ValueError('All12 exact primary gaps and Japanese example suffix required')
    raw_gaps=[span(v,'source_raw_gap_sha256') for v in excluded]
    if (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(ss[0]['unicode_start'],suffix['unicode_end']) or any(v['training_prose'] is not False or v['source_grammar_CSS_HTML_WPT_or_instructions_executed'] is not False for v in excluded) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(len(v.encode()) for v in raw_gaps) or len(env.encode())!=5336 or sum(len(u[1].encode()) for u in units)!=3856:raise ValueError('Exact3856 raw5336 envelope/full source partition required')
    pre=p['source_primary_pre_block_selectors'];wpts=p['source_WPT_metadata_selectors']
    if len(pre)!=3 or len(wpts)!=1:raise ValueError('Full grammar/two CSS-HTML examples/secondary WPT required')
    for group,key in ((pre,'source_raw_pre_block_sha256'),(wpts,'source_raw_WPT_sha256')):
        for v in group:
            raw=span(v,key);ordinal=v['primary_source_gap_ordinal']
            if type(ordinal)is not int or not 1<=ordinal<=13 or not excluded[ordinal-1]['unicode_start']<=v['unicode_start']<v['unicode_end']<=excluded[ordinal-1]['unicode_end']:raise ValueError('Each entire code/WPT selector must point into exactly one primary gap')
            if key=='source_raw_pre_block_sha256' and (not raw.lstrip('\t').startswith(v['source_original_opening_tag']) or not raw.endswith('</pre>') or v['source_grammar_CSS_HTML_is_inert_provenance_not_executed_or_training_prose'] is not True):raise ValueError('Whole exact inert grammar/CSS-HTML block required')
    japanese=span(pre[-1],'source_raw_pre_block_sha256')
    if [v['primary_source_gap_ordinal'] for v in pre]!=[3,9,13] or len(span(wpts[0],'source_raw_WPT_sha256').splitlines()[1:-1])!=1 or '毎日' not in japanese or 'https://example.com/?q=%E3%82%AB%E3%83%AC%E3%83%BC' not in japanese or 'style="text-decoration: none;"' not in japanese:raise ValueError('Original Japanese Unicode/encoded URL/style/code remain inert whole source provenance')
    refs=p['existing_property_header_and_WPT_references']
    if len(refs)!=2:raise ValueError('Both existing accepted property-header/WPT metadata file references required')
    for v in refs:
        path=ROOT/v['path'];pm=ROOT/v['manifest'];am,ag=original.preceding.context.earlier.original.frozen(pm);e=next(e for e in am['outputs'] if e['path']==path.name)
        if v['manifest'] not in mfs or path.parent!=pm.parent or sha(pm.read_bytes())!=v['manifest_sha256'] or sha(path.read_bytes())!=v['sha256'] or path.stat().st_size!=v['bytes'] or any(e[k]!=v[k] for k in ('bytes','sha256')) or v['already_accepted_header_or_WPT_referenced_not_regenerated'] is not True:raise ValueError('Exact accepted header/WPT provenance must be reused without regeneration')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole feature rules output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_feature_settings_advice_plan_sha256':p['frozen_feature_settings_advice_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted feature rules handoff required')
    kid='w3c-fonts4-feature-rules-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-feature-rules-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible13-span low-level normative association with all whole-value/normal/tag validity/custom tags/no-synthesis-and-complete-kern-exception/value/default/map-last-wins/original-axis-wording/code-unit sorting/explicitly-undefined out-of-range-all-qualifications/required-rlig may/future-format/Japanese-example conditions. Protect literal types at unchanged Unicode offsets, parse quoted angle brackets and boolean attributes correctly, strip actual tags inertly, decode references and collapse whitespace. Original inactive comment raw retained but excluded from active plaintext, no DOM/source repair or instruction execution. Full grammar/two CSS-HTML examples/WPT/Japanese Unicode and external example link/style stored once in primary raw gaps/suffix with selectors, never fetched/rendered/executed. Exact existing header/WPT files referenced not regenerated. Source rules and example glyph claims not newly verified browser/native/visual/preference/model evidence; prior quotation holds/unresolved source syntax scopes remain.','knowledge_kind':'complete_original_Fonts_low_level_feature_normative_conditions_defaults_map_sort_undefined_ranges_synthesis_exception_and_example_context','source_prose_rewritten':False,'source_axis_wording_boolean_attributes_quoted_types_or_conditions_repaired':False,'source_inactive_comment_treated_as_active_training_prose_or_instructions':False,'source_grammar_CSS_HTML_WPT_example_links_styles_or_instructions_executed_fetched_or_rendered':False,'source_rules_or_example_glyph_claims_newly_empirically_visually_or_browser_verified':False,'source_segments_types_examples_or_refs_are_independent_samples_or_native_assets':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    excluded=[*p['excluded_between_segment_source_gaps'],p['excluded_original_suffix']];gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in excluded];gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_grammar_CSS_HTML_WPT_raw_content_stored_only_here':True}]
    source_refs=[]
    for group,kind in ((p['source_primary_pre_block_selectors'],'whole_original_pre_block'),(p['source_WPT_metadata_selectors'],'whole_original_WPT_block')):
        for v in group:source_refs.append({'source_reference_kind':kind,**v,'primary_raw_file':'primary-excluded-source-gaps.jsonl','raw_content_duplicated_in_this_reference':False})
    rc=list(dict.fromkeys(k for v in source_refs for k in v));primary_refs=[{'knowledge_sample_id':kid,'reference_columns':rc,'source_reference_rows':[[v.get(k) for k in rc] for v in source_refs],'original_absent_metadata_fields_are_null_not_invented':True}];comments=[{'knowledge_sample_id':kid,**v,'source_raw_content_retained_in_knowledge_segment_only_not_duplicated_here':True} for v in p['source_inactive_comment_selectors']];values=[{'knowledge_sample_id':kid,**v,'source_raw_content_retained_in_knowledge_segment_only_not_duplicated_here':True} for v in p['source_quote_aware_value_dfns']];refs=[{'knowledge_sample_id':kid,**v,'reference_not_new_original_sample_or_native_asset':True} for v in p['existing_property_header_and_WPT_references']]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];token_columns=columns[:3]+columns[5:];token_dictionary=[];token_ordinals={};event_groups=[]
    for oid,event_rows in markup:
        references=[]
        for row in event_rows:
            token=row[:3]+row[5:];key=code(token)
            if key not in token_ordinals:token_ordinals[key]=len(token_dictionary)+1;token_dictionary.append(token)
            references.append([token_ordinals[key],row[3],row[4]])
        event_groups.append([oid,references])
    compact_markup=[{'knowledge_sample_id':kid,'token_dictionary_columns':token_columns,'source_token_dictionary_in_first_occurrence_order':token_dictionary,'event_reference_columns':['source_token_ordinal','source_unicode_start','source_unicode_end'],'source_occurrence_event_reference_groups_in_original_order':event_groups,'lossless_reconstruction_event_columns':columns,'quote_aware_original_boolean_attributes_comments_and_implicit_p_ends_not_repaired':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts normative low-level feature context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:13 complete spans associated as one inseparable unit, all original conditions/defaults/map and sort rules/undefined ranges and qualifications/synthesis exception/required-feature may/future formats/Japanese example retained; original axis wording/literal types/boolean and quoted-angle-bracket attributes/offsets preserved. Tags removed inertly with quote-aware boundaries, references decoded and whitespace collapsed; inactive comment raw kept but not active plaintext. Full grammar/two CSS-HTML examples/WPT/Japanese Unicode/external example link/style stored once outside training in primary raw gaps/suffix with selectors, never executed/fetched/rendered. Existing header/WPT files referenced not regenerated; no new native rights/glyph/visual/browser/preference/model proof inferred. Prior quotation holds/unresolved syntax source differences remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-primary-block-reference-index.jsonl':primary_refs,'inactive-comment-source-references.jsonl':comments,'quote-aware-value-definition-references.jsonl':values,'existing-header-WPT-references.jsonl':refs,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':13,'new_original_source_occurrences':13,'new_original_document_contexts':1,'whole_pre_blocks_outside_training':3,'whole_grammar_pre_blocks_not_training':1,'whole_CSS_HTML_pre_blocks_not_training':2,'source_secondary_WPT_paths_not_tests_executed':1,'inactive_source_comments_not_training_or_instructions':1,'quote_aware_boolean_value_dfns':2,'already_accepted_property_header_WPT_references_not_regenerated':2,'literal_original_markup_events':sum(len(u[3]) for u in units),'literal_type_syntax_tokens_in_original_spans':sum(raw.count(v) for _,raw,_,_ in units for v in LITERALS),'compact_markup_occurrence_groups_not_new_samples':len(markup),'primary_excluded_source_gap_and_suffix_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_rule_grammar_example_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_feature_settings_all_normative_conditions_and_example_prepared','feature_settings_rules_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Bounded output or cloud reserve reached: '+str(size))
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as folder:
        ready=Path(folder)/'verified';ready.mkdir()
        for name,b in data.items():(ready/name).write_bytes(b)
        ready.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'derived_payload_bytes':size}))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--plan',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--offline',action='store_true',required=True);a=ap.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.plan,a.output)
