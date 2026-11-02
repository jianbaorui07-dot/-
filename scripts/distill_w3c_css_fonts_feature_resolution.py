#!/usr/bin/env python3
"""Complete default feature scopes, thirteen-step precedence and all final resolution conditions."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_feature_settings_rules as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-feature-resolution-context-001-plan.json'
PLAN_SHA='c9669290f39e4de89081861a9bf5933d8daa1a70dad4c38a284a1a2e7d998317'
OUTPUT='catalog/distilled/w3c-css-fonts4/feature-resolution-context-001'
REPEAT='unchanged_after_whole_feature_variation_union_defaults_script_vertical_all13_precedence_steps_clamps_named_instance_no_fallback_synthesis_exception_comments_primary_WPT_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_feature_resolution.py',*prior.SCRIPTS]
ROLES=['mandatory_whole_union_resolution_intro_all_property_descriptor_inputs_and_applied_on_top_of_layout_engine_defaults', 'mandatory_complete_default_features_for_script_writing_mode_all_required_lists_normal_and_explicit_author_override_scope', 'mandatory_entire_Arabic_Mongolian_Devanagari_and_upright_vertical_vert_additional_feature_scope', 'mandatory_whole_ascending_precedence_intro_and_all13_ordered_steps_all_font_matching_clamps_named_instance_conditions_and_source_comments', 'mandatory_both_entire_summary_override_and_duplicate_last_value_no_support_no_fallback_no_synthesis_except_specific_properties_paragraphs']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','source_ordered_precedence_steps','source_inactive_algorithm_comment_selectors','source_primary_banner_comment_selectors','source_WPT_metadata_selectors')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]





class InertFeatureResolutionMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'span':[[('class','tag')],[('id','apply-font-matching-variations')]],'css':[[]],'a':[[('href',v)] for v in ('https://www.microsoft.com/typography/otfntdev/arabicot/features.aspx','https://www.microsoft.com/typography/otfntdev/mongolot/features.htm','https://www.microsoft.com/typography/otfntdev/devanot/features.aspx','#font-style-matching')]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert resolution markup/script links/source matching anchor allowed')
        a=self.pos();b=a+len(self.get_starttag_text());self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('span','css','a'):raise ValueError('Only actual original resolution endings allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):
        a=self.pos();b=self.raw.index('-->',a)+3
        if self.raw[a:b] not in ("<!-- other CSS props override 'font-variant' but not 'font-feature-settings' -->",'<!-- http://lists.w3.org/Archives/Public/www-style/2013Aug/0110.html -->'):raise ValueError('Only exact two inactive original algorithm comments allowed')
        self.events.append({'event_kind':'inactive_comment','tag_original':None,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_rich(raw,start):
    parser=InertFeatureResolutionMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete feature resolution context plan required')
    p=read(plan_path);base=p['frozen_feature_settings_rules_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen feature syntax scope/rationale anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole feature syntax closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(139,2192) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All139 original files2192 records/actual fixed Fonts source required')
    if type(p['feature_resolution_context_version'])is not int or p['feature_resolution_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded syntax version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified syntax scope/exact literal types/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=110:raise ValueError('All110 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global feature syntax offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=5 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All five complete feature resolution spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active syntax spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain syntax text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))





    required=[['font features and variations can be enabled in a variety of ways','applied on top of layout engine default features.'],['for a given script and writing mode.','rlig, liga, clig, calt','locl','ccmp, mark, mkmk','must always be enabled, even when','Individual features are only disabled when explicitly overridden by the author'],['Arabic','Mongolian','Devanagari','For upright text within vertical text runs, vertical alternates','vert','must be enabled.'],['ascending order of precedence.','at most one value due to','both "ital" and "slnt" values must not be set together.','should be clamped','at least one valid','with a value other than','according to the [[#localized-name-matching]] rules','letter-spacing','disables optional ligatures.'],['General property settings override the settings in','the last value is used.','font fallback does not occur','no attempt is made to synthesize the feature except where explicitly defined for specific properties.']]
    if any(any(v not in unit[2] for v in values) for unit,values in zip(units,required)):raise ValueError('All default/script/vertical/clamp/named-instance/order/no-fallback/synthesis-exception conditions required')
    steps=p['source_ordered_precedence_steps'];starts=list(re.finditer(r'(?m)^\t(1[0-3]|[1-9])\. ',units[3][1]));base=ss[3]['unicode_start']
    if len(steps)!=13 or len(starts)!=13:raise ValueError('All13 ordered source steps required together')
    for i,(v,match) in enumerate(zip(steps,starts),1):
        a=base+match.start();end=base+starts[i].start() if i<13 else ss[3]['unicode_end'];b=end-(len(text[a:end])-len(text[a:end].rstrip('\n')));raw=span(v,'source_raw_step_sha256')
        if type(v['source_step_ordinal'])is not int or v['source_step_ordinal']!=i or int(match.group(1))!=i or (v['unicode_start'],v['unicode_end'])!=(a,b) or v['source_step_is_independent_training_sample'] is not False:raise ValueError('Every complete original step/order/continuation paragraphs required without independent sample counting')
    if any(v not in text[steps[1]['unicode_start']:steps[1]['unicode_end']] for v in ('closest matching value','at most one value','both "ital" and "slnt"','should be clamped (possibly again)')) or any(v not in text[steps[4]['unicode_start']:steps[4]['unicode_end']] for v in ('at least one valid','with a value other than','loaded font resource includes a named instance','[[#localized-name-matching]]','These values are clamped')):raise ValueError('Full font selection/double-clamp/named-instance qualifications cannot be trimmed')
    comments=p['source_inactive_algorithm_comment_selectors']
    if len(comments)!=2:raise ValueError('Both inactive algorithm comments required')
    for v in comments:
        raw=span(v,'source_raw_comment_sha256')
        if v['source_association_segment_ordinal']!=4 or raw not in units[3][1] or v['inactive_source_comment_not_training_prose_or_instructions'] is not True:raise ValueError('Original comments raw retained only as inert source data')
    if 'other CSS props override' in units[3][2] or '2013Aug/0110.html' in units[3][2]:raise ValueError('Inactive source comment/citation not active training text or user instructions')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');gaps=p['excluded_between_segment_source_gaps']
    if len(gaps)!=4 or any((v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']) for v,left,right in zip(gaps,ss,ss[1:])) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(ss[0]['unicode_start'],ss[-1]['unicode_end']):raise ValueError('All four exact primary gaps/full resolution envelope required')
    raw_gaps=[span(v,'source_raw_gap_sha256') for v in gaps]
    if any(v['training_prose'] is not False or v['source_WPT_links_or_instructions_executed_or_fetched'] is not False for v in gaps) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(len(v.encode()) for v in raw_gaps) or len(env.encode())!=8396 or sum(len(u[1].encode()) for u in units)!=6229:raise ValueError('Exact6229raw8396UTF8 envelope/primary WPT-banner partition required')
    wpts=p['source_WPT_metadata_selectors'];banners=p['source_primary_banner_comment_selectors']
    if len(wpts)!=2 or len(banners)!=2 or [v['primary_source_gap_ordinal'] for v in wpts]!=[2,4]:raise ValueError('Whole two WPT blocks/two inactive banners required')
    for group,key in ((wpts,'source_raw_WPT_sha256'),(banners,'source_raw_comment_sha256')):
        for v in group:
            raw=span(v,key);ordinal=v['primary_source_gap_ordinal']
            if type(ordinal)is not int or not 1<=ordinal<=4 or not gaps[ordinal-1]['unicode_start']<=v['unicode_start']<v['unicode_end']<=gaps[ordinal-1]['unicode_end']:raise ValueError('Each WPT/banner must map into exact primary gap')
            if key=='source_raw_WPT_sha256' and ([s.strip() for s in raw.splitlines()[1:-1]]!=v['source_WPT_paths_in_original_order'] or len(v['source_WPT_paths_in_original_order'])!=4):raise ValueError('Whole exact4path WPT blocks required not executed tests')
            if key=='source_raw_comment_sha256' and (not raw.startswith('<!-- Big Text:') or v['inactive_banner_not_training_prose_or_instructions'] is not True):raise ValueError('Only original inactive banner metadata required')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole feature resolution output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_feature_settings_rules_plan_sha256':p['frozen_feature_settings_rules_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted feature resolution handoff required')
    kid='w3c-fonts4-feature-resolution-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-feature-resolution-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible five-span resolution association: whole union/default-layer intro, complete default and complex-script/upright-vertical scope, all13 ascending precedence steps with all font-selection/at-most-one ital-slnt/clamps/named-instance qualifications and both whole final override/last-value/no-support-no-fallback/no-synthesis-except-defined-properties paragraphs. Preserve source order/modals/raw bytes/links and exact source glyph claims, not simulated browser behavior or formal reconciliation. Strip tags inertly, decode references and collapse whitespace; two algorithm comments raw retained but not active plaintext. Two banners and WPT2blocks8paths stored once in exact primary raw gaps with selector references, never executed/fetched; no external mail/MS link following. Steps/roles/context not independent training samples/native fonts/designs/votes; prior quotation holds and unresolved feature syntax source differences remain.','knowledge_kind':'complete_original_Fonts_feature_variation_union_default_script_vertical_all13_precedence_steps_and_final_resolution_conditions_context','source_prose_rewritten':False,'source_modals_order_clamp_or_named_instance_conditions_repaired_or_omitted':False,'source_inactive_comments_treated_as_active_training_prose_or_instructions':False,'source_WPT_external_links_or_instructions_executed_or_fetched':False,'source_resolution_rules_newly_empirically_visually_or_browser_verified':False,'source_steps_paragraphs_roles_or_refs_are_independent_samples_or_native_assets':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    steps=[{'source_occurrence_id':occurrences[3]['occurrence_id'],**v,'source_raw_content_retained_in_whole_algorithm_knowledge_segment_not_duplicated_here':True} for v in p['source_ordered_precedence_steps']];sc=list(steps[0]);ordered_steps=[{'knowledge_sample_id':kid,'step_columns':sc,'source_step_rows_in_original_order':[[v[k] for k in sc] for v in steps],'all_steps_are_mandatory_parts_of_one_association':True}]
    comments=[{'knowledge_sample_id':kid,**v,'source_raw_content_retained_in_whole_algorithm_knowledge_segment_not_duplicated_here':True} for v in p['source_inactive_algorithm_comment_selectors']]
    gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in p['excluded_between_segment_source_gaps']];gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_banner_and_WPT_raw_content_stored_only_here':True}];source_refs=[]
    for group,kind in ((p['source_WPT_metadata_selectors'],'whole_original_WPT_block'),(p['source_primary_banner_comment_selectors'],'inactive_original_banner_comment')):
        for v in group:source_refs.append({'source_reference_kind':kind,**v,'primary_raw_file':'primary-excluded-source-gaps.jsonl','raw_content_duplicated_in_this_reference':False})
    rc=list(dict.fromkeys(k for v in source_refs for k in v));primary_refs=[{'knowledge_sample_id':kid,'reference_columns':rc,'source_reference_rows':[[v.get(k) for k in rc] for v in source_refs],'original_absent_metadata_fields_are_null_not_invented':True}]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];token_columns=columns[:3]+columns[5:];token_dictionary=[];token_ordinals={};event_groups=[]
    for oid,event_rows in markup:
        references=[]
        for row in event_rows:
            token=row[:3]+row[5:];key=code(token)
            if key not in token_ordinals:token_ordinals[key]=len(token_dictionary)+1;token_dictionary.append(token)
            references.append([token_ordinals[key],row[3],row[4]])
        event_groups.append([oid,references])
    compact_markup=[{'knowledge_sample_id':kid,'token_dictionary_columns':token_columns,'source_token_dictionary_in_first_occurrence_order':token_dictionary,'event_reference_columns':['source_token_ordinal','source_unicode_start','source_unicode_end'],'source_occurrence_event_reference_groups_in_original_order':event_groups,'lossless_reconstruction_event_columns':columns,'original_inactive_algorithm_comments_not_active_plaintext_or_instructions':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts feature/variation resolution context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:five complete spans associated as one inseparable unit, all union/default/script/vertical scopes/full13step ascending precedence/font-matching/at-most-one ital-slnt/descriptor and font clamps/all named-instance qualifications/final override-last-value-no-support-no-fallback-no-synthesis-except-properties retained. Exact source modals/order/raw bytes preserved; tags removed inertly, references decoded and whitespace collapsed. Two algorithm comments raw retained but not active plaintext; two banners and WPT2blocks8paths once in primary raw gaps with exact references, never executed/fetched and no source mail/MS link following. Steps are parts of one association, no new native fonts/designs/votes or browser/empirical/formal correctness proof inferred. Prior quote holds/unresolved source scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'ordered-precedence-step-relations.jsonl':ordered_steps,'inactive-algorithm-comment-references.jsonl':comments,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-primary-block-reference-index.jsonl':primary_refs,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':5,'new_original_source_occurrences':5,'new_original_document_contexts':1,'complete_original_precedence_steps_not_independent_samples':13,'inactive_algorithm_comments_not_training_or_instructions':2,'inactive_banner_comments_not_training_or_instructions':2,'source_WPT_blocks_not_tests_executed':2,'source_WPT_paths_not_tests_executed':8,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_occurrence_groups_not_new_samples':len(markup),'primary_excluded_source_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_precedence_step_comment_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_feature_variation_defaults_all13_precedence_steps_and_resolution_conditions_prepared','feature_resolution_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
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
