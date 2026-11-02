#!/usr/bin/env python3
"""Whole named-feature syntax/cascade/multi-value source; unresolved scope differences preserved."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_feature_values_intro as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-feature-values-syntax-context-001-plan.json'
PLAN_SHA='432961135567eeda312e2b00304b1b60af91a7fb9c25bbff9ccd173d0fbe12a6'
OUTPUT='catalog/distilled/w3c-css-fonts4/feature-values-syntax-context-001'
REPEAT='unchanged_after_complete_Fonts_feature_value_syntax_name_scope_cascade_error_isolation_multi_value_all_constraints_unresolved_range_arity_primary_code_Unicode_TODO_image_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_feature_values_syntax.py',*prior.SCRIPTS]
ROLES=['mandatory_both_whole_rule_prelude_feature_value_blocks_and_corresponding_property_meaning_paragraphs','mandatory_entire_named_family_only_generic_system_error_exception_invalid_list_and_accepted_contents_list','mandatory_all_repeated_blocks_case_sensitive_names_full_value_grammars_name_scope_tuple_last_defined_rules','mandatory_entire_declaration_and_unknown_at_rule_error_isolation_not_parent_invalidation','mandatory_whole_multiple_rule_union_site_wide_and_per_page_addition_context','mandatory_entire_most_single_value_functional_feature_context','mandatory_entire_two_value_character_variant_first_feature_second_value_context','mandatory_complete_styleset_multiple_values_1to99_official_1to20_and_zero_or_over99_no_feature_no_syntax_error_scope','mandatory_complete_character_variant_single_two_over_two_zero_over99_and_invalid_definition_scope','mandatory_whole_original_Byzantine_character_variant_source_figure_caption_reference_only','mandatory_entire_source_Byzantine_red_text_font_without_variants_U_N_and_historical_claim_example_paragraph']
LITERALS=['<<@character-variant>>','<<@font-feature-values/font-feature-value-type>>','<<declaration-rule-list>>','<<font-family-name>>','<<font-feature-index [0,20]>>','<<font-feature-index [0,99]>>','<<font-feature-index [0,∞]>>','<<font-feature-index>>','<<font-feature-value-name>>','<<integer>>']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','excluded_original_suffix','source_primary_pre_block_selectors','source_WPT_metadata_selectors','source_inactive_comment_selectors','source_reference_only_image','source_unresolved_scope_differences','source_literal_type_tokens','existing_feature_values_intro_knowledge_reference')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertFeatureSyntaxMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'dfn':[[('export',None),('lt','font feature value block | feature value block')],[('lt','font feature value declaration')]],'css':[[]],'span':[[('class','tag')]],'p':[[],[('class','caption')]],'div':[[('class','figure')]],'img':[[('alt','Matching text on Byzantine seals using character variants'),('src','images/byzantineseal.png'),('width','543'),('height','522')]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert feature syntax tags/boolean attributes/source-only image allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('dfn','css','span','p','div'):raise ValueError('Only actual source syntax endings; void image endings never synthesized')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Inactive TODO must stay outside active syntax prose')
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_rich(raw,start):
    masked=raw;replacements={}
    for i,literal in enumerate(LITERALS):
        prefix='T'+str(i)+'_';token=prefix+'X'*(len(literal)-len(prefix))
        if token in raw:raise ValueError('Literal syntax mask collision')
        replacements[token]=literal;masked=masked.replace(literal,token)
    assert len(masked)==len(raw);parser=InertFeatureSyntaxMarkup(raw,start);parser.feed(masked);parser.close();plain=''.join(parser.parts)
    for token,literal in replacements.items():plain=plain.replace(token,literal)
    return ' '.join(plain.split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete feature syntax context plan required')
    p=read(plan_path);base=p['frozen_feature_values_intro_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen feature syntax scope/rationale anchor differs')
    _,bp,notices,mfs,files,records,text,_,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole feature rationale closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(134,2187) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All134 original files2187 records/actual fixed Fonts source required')
    if type(p['feature_values_syntax_context_version'])is not int or p['feature_values_syntax_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded syntax version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False or p['source_literal_type_tokens']!=LITERALS:raise ValueError('Complete qualified syntax scope/exact literal types/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=79:raise ValueError('All79 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global feature syntax offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=11 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All eleven complete syntax/cascade/multi-value spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active syntax spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain syntax text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    env=span(p['source_envelope'],'source_raw_envelope_sha256');gaps=p['excluded_between_segment_source_gaps'];suffix=p['excluded_original_suffix']
    if len(gaps)!=10 or (suffix['unicode_start'],suffix['unicode_end'])!=(ss[-1]['unicode_end'],p['source_envelope']['unicode_end']):raise ValueError('All ten primary gaps and suffix required')
    for v,left,right in zip(gaps,ss,ss[1:]):
        span(v,'source_raw_gap_sha256')
        if (v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']):raise ValueError('Exact primary between-span source partition required')
    span(suffix,'source_raw_gap_sha256');excluded=[*gaps,suffix]
    if any(v['training_prose'] is not False or v['source_grammar_WPT_TODO_CSS_HTML_Unicode_example_or_instructions_executed'] is not False for v in excluded) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(ss[0]['unicode_start'],suffix['unicode_end']) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(v['utf8_byte_end']-v['utf8_byte_start'] for v in excluded) or len(env.encode())!=p['preflight_not_yet_materialized']['source_envelope_bytes']:raise ValueError('Full syntax UTF8 source envelope must exactly partition without loss')
    pre=p['source_primary_pre_block_selectors'];wpts=p['source_WPT_metadata_selectors'];comments=p['source_inactive_comment_selectors']
    if len(pre)!=11 or len(wpts)!=1 or len(comments)!=1:raise ValueError('Whole11 pre blocks/WPT/inactive TODO required')
    for group,key in ((pre,'source_raw_pre_block_sha256'),(wpts,'source_raw_WPT_sha256'),(comments,'source_raw_comment_sha256')):
        for v in group:
            raw=span(v,key);ordinal=v['primary_source_gap_ordinal']
            if type(ordinal)is not int or not 1<=ordinal<=len(excluded) or not excluded[ordinal-1]['unicode_start']<=v['unicode_start']<v['unicode_end']<=excluded[ordinal-1]['unicode_end']:raise ValueError('Every complete code/WPT/TODO selector must point into exactly one primary gap')
            if key=='source_raw_pre_block_sha256' and (not raw.lstrip('\t').startswith(v['source_original_opening_tag']) or not raw.endswith('</pre>') or v['source_code_or_grammar_is_inert_primary_gap_data_not_executed_or_training_prose'] is not True):raise ValueError('Exact whole inert code/grammar primary block required')
    if sum(v['source_original_opening_tag'].startswith('<pre class=prod') for v in pre)!=1 or len(span(wpts[0],'source_raw_WPT_sha256').splitlines()[1:-1])!=2 or not span(comments[0],'source_raw_comment_sha256').startswith('<!-- TODO:'):raise ValueError('One grammar/ten examples/two WPT paths/inactive TODO required')
    im=p['source_reference_only_image'];ri=span(im,'source_raw_image_tag_sha256');cap=span(im['source_caption_selector'],'source_raw_caption_sha256')
    if ri!='<img alt="Matching text on Byzantine seals using character variants" src="images/byzantineseal.png" width="543" height="522">' or [im[k] for k in ('source_alt_original','source_path_original','source_width_attribute_original','source_height_attribute_original')]!=['Matching text on Byzantine seals using character variants','images/byzantineseal.png','543','522'] or ri not in units[9][1] or cap not in units[9][1] or any(im[k] is not False for k in ('native_image_bytes_or_SHA_verified','image_fetched_embedded_rendered_or_executed','native_image_permissions_inferred_from_document_grant','source_figure_historical_color_or_glyph_claims_newly_visually_or_empirically_verified')):raise ValueError('Original source-only image/caption without native/historical/color/glyph verification inference required')
    diffs=p['source_unresolved_scope_differences']
    if len(diffs)!=2 or [v['topic'] for v in diffs]!=['styleset_grammar_vs_later_activation_range_and_error_scope','character_variant_two_value_grammar_vs_later_single_or_two_value_prose']:raise ValueError('Both original unresolved scope differences required together')
    for v,later in zip(diffs,(7,8)):
        early=span(v['source_earlier_scope_paragraph'],'source_raw_scope_paragraph_sha256');late=span(v['source_later_scope_paragraph'],'source_raw_scope_paragraph_sha256')
        if early not in units[2][1] or late!=units[later][1] or v['source_scope_difference_resolved_or_formal_CSS_behavior_verified'] is not False:raise ValueError('Both complete earlier grammar and later activation/arity scopes must stay unresolved')
    if '<<font-feature-index [0,20]>>+' not in units[2][2] or 'Values between 1 and 99' not in units[7][2] or 'do not generate a syntax error when parsed' not in units[7][2] or '<<font-feature-index [0,99]>> <<font-feature-index [0,∞]>>' not in units[2][2] or 'a single value between 1 and 99' not in units[8][2] or 'If more than two values are assigned' not in units[8][2]:raise ValueError('Whole apparent source range/error and arity differences must not be silently reconciled')
    ref=p['existing_feature_values_intro_knowledge_reference'];pm=ROOT/ref['manifest'];old,pg=original.preceding.context.earlier.original.frozen(pm)
    if sha(pm.read_bytes())!=ref['manifest_sha256'] or pg['original-knowledge.jsonl'][0]['sample_id']!=ref['knowledge_sample_id'] or ref['manifest'] not in mfs:raise ValueError('Exact already accepted rationale sample reference required without copying')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole feature syntax output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_feature_values_intro_plan_sha256':p['frozen_feature_values_intro_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted feature syntax handoff required')
    kid='w3c-fonts4-feature-syntax-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-feature-syntax-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible11-span syntax/cascade/multi-value association, not a continuous quotation. Preserve every family restriction/exception/list, name case/scope/tuple/cascade/error-isolation/union and single/two/styleset/character-variant condition, plus source figure/caption/description. Earlier grammar-versus-later range/error and arity scopes retained together as unresolved source data, not reconciled or verified formal CSS behavior. Protect literal type syntax at unchanged Unicode offsets, strip actual markup inertly, decode references and collapse whitespace; preserve source punctuation/typos. All11 pre blocks/WPT/inactive TODO/exact primary gaps retain original code and combining Unicode once outside training, with source selectors rather than duplicate raw blocks. No code/TODO/instruction execution, image fetch/render/native rights/historical/color/glyph proof or new votes. Prior rationale sample referenced not copied; external quotation holds remain.','knowledge_kind':'complete_original_Fonts_named_feature_syntax_cascade_multi_value_conditions_and_unresolved_source_scope_differences_context','source_prose_rewritten':False,'source_markup_types_grammar_CSS_HTML_TODO_Unicode_examples_or_instructions_executed':False,'source_range_error_or_arity_scope_differences_reconciled_or_formal_CSS_behavior_verified':False,'source_segments_grammars_examples_figure_or_scope_differences_are_independent_samples':False,'native_image_historical_color_or_glyph_claims_newly_verified':False,'prior_rationale_sample_copied_or_recounted':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    excluded=[*p['excluded_between_segment_source_gaps'],p['excluded_original_suffix']];gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in excluded];gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_code_grammar_WPT_TODO_raw_content_stored_only_here':True}]
    source_refs=[]
    for group,kind in ((p['source_primary_pre_block_selectors'],'whole_original_pre_block'),(p['source_WPT_metadata_selectors'],'whole_original_WPT_block'),(p['source_inactive_comment_selectors'],'inactive_original_TODO_comment')):
        for v in group:source_refs.append({'source_reference_kind':kind,**v,'primary_raw_file':'primary-excluded-source-gaps.jsonl','raw_content_duplicated_in_this_reference':False})
    rc=list(dict.fromkeys(k for v in source_refs for k in v));primary_refs=[{'knowledge_sample_id':kid,'reference_columns':rc,'source_reference_rows':[[v.get(k) for k in rc] for v in source_refs],'original_absent_metadata_fields_are_null_not_invented':True}]
    differences=[{'knowledge_sample_id':kid,'source_scope_differences_preserved_together':p['source_unresolved_scope_differences'],'source_scope_differences_are_not_new_formal_rules_or_independent_samples':True}];im=p['source_reference_only_image'];images=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[9]['occurrence_id'],**im,'source_image_tag_original':text[im['unicode_start']:im['unicode_end']],'source_image_is_reference_only_not_accepted_native_asset':True}];cap=im['source_caption_selector'];captions=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[9]['occurrence_id'],'source_caption_selector':cap,'source_caption_original':text[cap['unicode_start']:cap['unicode_end']],'source_caption_is_independent_sample_new_vote_or_current_visual_review':False}];refs=[{'knowledge_sample_id':kid,**p['existing_feature_values_intro_knowledge_reference'],'reference_not_new_independent_sample_or_design':True}]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];compact_markup=[{'knowledge_sample_id':kid,'event_columns':columns,'source_occurrence_event_groups_in_original_order':markup,'literal_type_syntax_boolean_export_and_exact_source_attributes_retained':True,'source_markup_not_executed':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts named-feature syntax/cascade/multi-value context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:11 spans associated as one inseparable unit with all original conditions and both observed range/error and arity scope differences retained without reconciliation/formal CSS validation. Literal types/boolean attributes/punctuation/source typos/Unicode combining data preserved; tags removed inertly, references decoded and whitespace collapsed. Full11 pre blocks/WPT/inactive TODO/code/HTML/Unicode examples retained once in primary raw gaps with exact selector references, never executed. One original image/caption/Byzantine description source-only, no native rights/historical/color/glyph or visual verification inference. Prior rationale sample referenced, not copied; prior external quotation holds remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_source_code_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-primary-block-reference-index.jsonl':primary_refs,'source-unresolved-scope-differences.jsonl':differences,'reference-only-image-context.jsonl':images,'source-caption-relation.jsonl':captions,'existing-rationale-knowledge-reference.jsonl':refs,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':11,'new_original_source_occurrences':11,'new_original_document_contexts':1,'whole_primary_pre_blocks_outside_training':11,'whole_grammar_pre_blocks_not_training':1,'whole_CSS_HTML_pre_blocks_not_training':10,'inactive_TODO_comments_not_instructions':1,'excluded_complete_WPT_metadata_blocks_not_training':1,'primary_code_WPT_TODO_selector_references_not_samples':len(source_refs),'source_scope_differences_preserved_not_resolved':2,'reference_only_image_links_not_native_assets':1,'complete_original_source_figure_captions_not_votes':1,'existing_rationale_knowledge_references_not_new_samples':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'literal_type_syntax_tokens_in_original_spans':sum(raw.count(v) for _,raw,_,_ in units for v in LITERALS),'compact_markup_occurrence_groups_not_new_samples':len(markup),'primary_excluded_source_gap_and_suffix_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_scope_difference_grammar_code_figure_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_named_feature_syntax_cascade_multi_value_conditions_and_unresolved_source_scope_differences_prepared','feature_values_syntax_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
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
