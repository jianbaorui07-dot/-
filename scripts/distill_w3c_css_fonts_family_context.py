#!/usr/bin/env python3
"""Complete family-name source context; multiple literal types, inert CSS and WPT provenance."""
import argparse
import fcntl
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_missing_weight as prior
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-family-definition-context-001-plan.json'
PLAN_SHA='6b9c44fd002d5bb6cfd236387a5fd3ce3480acd7b243fb5bad23001ba619132d'
OUTPUT='catalog/distilled/w3c-css-fonts4/family-definition-context-001'
REPEAT='unchanged_after_complete_Fonts_family_name_types_generic_classes_system_UI_definitions_all_literal_types_inert_CSS_WPT_gaps_full_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_family_context.py',*prior.SCRIPTS]
TYPE_PATTERN=r'<<(?:font-family-name|generic-font-family|system-font-family-name)>>'
ROLES=['mandatory_complete_original_conditional_fallback_example_prose','mandatory_original_three_name_types_only_two_usable_font_family_intro','mandatory_whole_original_family_name_member_and_local_or_web_font_note','mandatory_whole_original_generic_family_member_three_classes_robustness_specificity_and_unquoted_keyword_conditions','mandatory_whole_original_system_family_constraints_and_all_six_nested_UI_font_definitions']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertFamilyMarkup(HTMLParser):
    def __init__(self,raw,start):
        self.raw=raw;self.start=start;self.masked=[];chunks=[];last=0;delta=0
        for token in re.finditer(TYPE_PATTERN,raw):
            escaped=html.escape(token.group(),quote=False);chunks.extend([raw[last:token.start()],escaped]);self.masked.append((token.start()+delta,token.start()+delta+len(escaped),delta));delta+=len(escaped)-len(token.group());last=token.end()
        chunks.append(raw[last:]);self.safe=''.join(chunks);self.total_delta=delta;super().__init__(convert_charrefs=True);self.lines=[0]+[m.end() for m in re.finditer('\n',self.safe)];self.parts=[];self.events=[]
    def source_pos(self):
        line,col=self.getpos();pos=self.lines[line-1]+col
        for a,b,delta in self.masked:
            if pos<a:return pos-delta
            if pos<b:raise ValueError('Literal family-name grammar is text, not an HTML element')
        return pos-self.total_delta
    def handle_starttag(self,tag,attrs):
        allowed={'dt':[[]],'dd':[[]],'dfn':[[],[('id','font-family-name-value')],[('id','system-font-family-name-value')]],'em':[[]],'dl':[[('dfn-type','value'),('dfn-for','font')]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only literal original inert family definition markup/attributes allowed')
        a=self.source_pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(x) for x in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('dfn','em','dl'):raise ValueError('Only actual source endings; do not insert implicit dt/dd ends')
        a=self.source_pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments outside active family source')
    def handle_decl(self,data):raise ValueError('Declarations outside active family source')
    def handle_pi(self,data):raise ValueError('Processing instructions outside active family source')


def parse_rich(raw,start):
    parser=InertFamilyMarkup(raw,start);parser.feed(parser.safe);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact accepted complete family context plan required')
    p=read(plan_path);base=p['frozen_missing_weight_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen whole-source qualification/preceding plan/anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Closing complete missing-weight source required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted original source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=prior.prior.prior.corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(125,2178) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All125 original files2178 records/actual fixed Fonts source required')
    if type(p['family_definition_context_version'])is not int or p['family_definition_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed narrow family context/cloud boundaries required')
    q=read(ROOT/scope['path']);keys=('mandatory_original_segments','source_envelope','excluded_leading_original_example_code_prefix','excluded_between_segment_source_gaps','excluded_trailing_original_WPT_and_actual_closures','source_literal_type_grammar_tokens','source_generic_family_classification_members','source_nested_system_font_definition_members','source_inert_CSS_example_metadata','related_existing_family_selection_reference')
    if any(q[k]!=p[k] for k in keys) or q['remaining_reviewed_local_cases_held_not_materialized']!=[] or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Full family source scope without whole-document completion claim required')
    ss=p['mandatory_original_segments']
    if len(ss)!=5 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All five mandatory original family source spans required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=24:raise ValueError('All twenty-four previous Fonts source ranges required')
    units=[];seen=set();last=-1
    for i,s in enumerate(ss):
        a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
        if type(a)is not int or type(b)is not int or not last<a<b or any(lo<b and a<hi for lo,hi in covered) or sha(raw.encode())!=s['source_raw_segment_sha256']:raise ValueError('Exact ordered unique family source spans required')
        last=b
        if (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']) or prior.prior.prior.headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Exact global source UTF8/line/full headings/null metadata required')
        if '<!--' in raw or re.search(r'<(?:script|style|pre|wpt|img|figure|div)\b',raw,re.I):raise ValueError('Source code/WPT/structure excluded from sole training prose')
        if i<2:plain,events=prior.prior.prior.source.parse_unit(raw,a)
        else:plain,events=parse_rich(raw,a)
        rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Existing family source requires reference, not new copy/count')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    grammar=p['source_literal_type_grammar_tokens'];observed=[]
    for i,(s,raw,_,_) in enumerate(units,1):
        for token in re.finditer(TYPE_PATTERN,raw):observed.append((i,s['unicode_start']+token.start(),s['unicode_start']+token.end(),token.group()))
    if len(grammar)!=len(observed) or len(observed)!=7:raise ValueError('All seven original literal family type occurrences required')
    for ordinal,(entry,(i,a,b,token)) in enumerate(zip(grammar,observed),1):
        if (entry['ordinal_in_original_source'],entry['mandatory_segment_ordinal'],entry['unicode_start'],entry['unicode_end'],entry['source_literal_type_token_original'])!=(ordinal,i,a,b,token) or sha(token.encode())!=entry['source_raw_type_token_sha256'] or entry['literal_Bikeshed_type_is_not_HTML_or_executed_code'] is not True:raise ValueError('Exact literal source type tokens required')
    classes=p['source_generic_family_classification_members'];raw=units[3][1];a=ss[3]['unicode_start'];observed=list(re.finditer(r'^\t{3}([123])\.[\t ]+[^\n]+(?:\n(?!\n)[^\n]+)*',raw,re.M))
    if len(classes)!=len(observed) or len(classes)!=3:raise ValueError('All three original numbered generic classes required')
    for entry,match in zip(classes,observed):
        if entry['source_raw_classification_member_original']!=match.group() or sha(match.group().encode())!=entry['source_raw_classification_member_sha256'] or (entry['unicode_start'],entry['unicode_end'],entry['ordinal_in_original_numbered_classification'])!=(a+match.start(),a+match.end(),int(match.group(1))) or entry['classification_order_is_not_a_procedure_or_independent_sample'] is not True:raise ValueError('Whole original classification members required')
    ui=p['source_nested_system_font_definition_members'];raw=units[4][1];a=ss[4]['unicode_start'];nested=raw.index('<dl dfn-type=value dfn-for=font>');dts=list(re.finditer(r'<dt><dfn>([^<]+)</dfn>\n\t{4}<dd>',raw[nested:]));values=['caption','icon','menu','message-box','small-caption','status-bar']
    if len(ui)!=len(dts) or [d.group(1) for d in dts]!=values or not raw.endswith('</dl>'):raise ValueError('All six original system-font definitions required')
    for i,(entry,match) in enumerate(zip(ui,dts),1):
        lo=a+nested+match.start();hi=a+nested+(dts[i].start() if i<len(dts) else raw[nested:].index('</dl>'));body=text[lo:hi]
        if entry['source_raw_definition_original']!=body or sha(body.encode())!=entry['source_raw_definition_sha256'] or (entry['unicode_start'],entry['unicode_end'],entry['ordinal_in_original_system_font_definition_list'],entry['source_value_original'])!=(lo,hi,i,match.group(1)) or entry['source_dfn_id_original'] is not None or entry['implicit_dt_dd_endings_not_inserted'] is not True or entry['source_value_is_not_a_new_native_font_or_human_vote'] is not True:raise ValueError('Exact full UI definitions/null IDs/implicit source endings required')
    env=p['source_envelope'];ea,eb=env['unicode_start'],env['unicode_end'];prefix=p['excluded_leading_original_example_code_prefix'];tail=p['excluded_trailing_original_WPT_and_actual_closures'];gaps=p['excluded_between_segment_source_gaps'];css=p['source_inert_CSS_example_metadata'];cs=css['selector'];rawcss=text[cs['unicode_start']:cs['unicode_end']]
    if rawcss!=css['source_raw_pre_example_original'] or sha(rawcss.encode())!=cs['source_raw_CSS_example_sha256'] or not re.fullmatch(r'<pre>\s*body \{\s*font-family: Helvetica, Verdana, sans-serif;\s*\}\s*</pre>',rawcss) or css['source_CSS_is_original_inert_document_data_not_executed_or_new_model_target'] is not True:raise ValueError('Whole inert original CSS example context required')
    if (prefix['unicode_start'],prefix['unicode_end'])!=(ea,ss[0]['unicode_start']) or sha(text[ea:ss[0]['unicode_start']].encode())!=prefix['source_raw_gap_sha256'] or not re.fullmatch(r'\s*<div class="example" id="ex-font-list">\s*'+re.escape(rawcss)+r'\s*',text[ea:ss[0]['unicode_start']]) or prefix['training_prose'] is not False or prefix['source_CSS_executed_or_rendered'] is not False:raise ValueError('Exact inactive source CSS/div prefix outside training required')
    if (tail['unicode_start'],tail['unicode_end'])!=(ss[-1]['unicode_end'],eb) or sha(text[ss[-1]['unicode_end']:eb].encode())!=tail['source_raw_gap_sha256'] or not re.fullmatch(r'\s*<wpt>\s*system-fonts-serialization\.tentative\.html\s*</wpt>\s*</dd>\s*</dl>',text[ss[-1]['unicode_end']:eb]) or tail['training_prose'] is not False or tail['source_WPT_executed_or_promoted_to_active_knowledge'] is not False:raise ValueError('Whole WPT/actual outer dd-dl endings outside training required')
    if len(gaps)!=4:raise ValueError('All original between-member source gaps required')
    for i,(left,right,gap) in enumerate(zip(ss,ss[1:],gaps)):
        lo,hi=left['unicode_end'],right['unicode_start'];rawgap=text[lo:hi]
        if (gap['unicode_start'],gap['unicode_end'])!=(lo,hi) or sha(rawgap.encode())!=gap['source_raw_gap_sha256'] or gap['training_prose'] is not False or gap['source_code_style_tests_or_instructions_executed'] is not False or (rawgap.strip()!='</div>' if i==0 else rawgap.strip()!='<dl>' if i==1 else bool(rawgap.strip())):raise ValueError('Exact whole member/div/dl/whitespace gaps required')
    if sha(text[ea:eb].encode())!=env['source_raw_envelope_sha256'] or len(text[ea:eb].encode())!=sum(len(raw.encode()) for _,raw,_,_ in units)+sum(len(text[e['unicode_start']:e['unicode_end']].encode()) for e in [prefix,*gaps,tail]) or p['preflight_not_yet_materialized']['source_envelope_bytes']!=len(text[ea:eb].encode()):raise ValueError('Complete original family source envelope must exactly partition')
    ref=p['related_existing_family_selection_reference'];rm,rg=original.preceding.context.earlier.original.frozen(ROOT/ref['manifest']);matches=[r for r in rg['original-knowledge.jsonl'] if r['sample_id']==ref['original_knowledge_sample_id']]
    if sha((ROOT/ref['manifest']).read_bytes())!=ref['manifest_sha256'] or len(matches)!=1 or 'This property specifies a prioritized list of font family names' not in matches[0]['derived_plain_text'] or ref['copied_or_recounted_as_new_knowledge'] is not False:raise ValueError('Existing complete family-selection reference required unchanged')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact complete family context output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_missing_weight_plan_sha256':p['frozen_missing_weight_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted family handoff required')
    kid='w3c-fonts4-family-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-family-occurrence-'+digest([kid,i,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_bytes_or_whitespace_rewritten':False});segments.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False})
        if events:markup.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'event_columns':columns,'source_literal_event_rows':[[event[key] for key in columns] for event in events],'literal_types_have_not_become_HTML_events':True,'implicit_or_explicit_original_endings_or_DOM_scope_inferred':False,'source_code_style_tests_or_instructions_executed':False})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'derived_plain_text':' '.join('['+s['role_in_association']+'] '+plain for s,_,plain,_ in units),'plaintext_transformation':'One complete source association with five labelled original active spans, not a continuous literal quotation. Seven literal Bikeshed type occurrences protected as text before inert markup parsing with global source positions restored. Character references decoded and whitespace collapsed; original typo, full type/usage restrictions, three generic classifications, fallback/specificity/quoting conditions, six system-font definitions/null IDs and all original endings retained. Whole CSS example and WPT/structural gaps are separately traced inert provenance, not executed, rendered or generated as model targets.','knowledge_kind':'complete_original_family_name_three_types_generic_classes_system_font_definitions_and_inert_fallback_example_context','source_prose_rewritten':False,'literal_Bikeshed_types_interpreted_as_HTML_or_executed_code':False,'source_CSS_or_WPT_executed_or_rendered':False,'source_CSS_example_is_new_synthetic_model_target':False,'source_classification_order_is_a_procedure':False,'source_types_UI_values_or_generic_classes_are_new_native_fonts':False,'original_typo_or_null_definition_ids_normalized':False,'source_segments_types_classes_UI_definitions_or_tokens_are_independent_samples':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'current_system_fonts_or_rendering_verified':False}]
    contexts=[{'knowledge_sample_id':kid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'segment_heading_chains_original':[s['section_heading_chain_original'] for s,_,_,_ in units],'source_envelope_original':p['source_envelope'],'explicit_outer_system_dd_end_tag_is_in_trailing_provenance':True,'original_implicit_and_explicit_endings_preserved_without_DOM_inference':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    grammar=[{'knowledge_sample_id':kid,'source_literal_type_grammar_tokens':p['source_literal_type_grammar_tokens'],'tokens_are_independent_training_samples_or_HTML_elements':False}]
    classifications=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[3]['occurrence_id'],'source_generic_family_classification_members':p['source_generic_family_classification_members'],'classification_is_source_taxonomy_not_a_procedure_or_new_preferences':True}]
    ui=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[4]['occurrence_id'],'source_nested_system_font_definition_members':p['source_nested_system_font_definition_members'],'source_font_shorthand_values_are_not_new_native_font_families':True}]
    css=[{'knowledge_sample_id':kid,**p['source_inert_CSS_example_metadata'],'source_example_is_independent_training_sample_or_new_model_target':False,'source_CSS_or_system_font_selection_executed':False}]
    exclusions=[p['excluded_leading_original_example_code_prefix'],*p['excluded_between_segment_source_gaps'],p['excluded_trailing_original_WPT_and_actual_closures']];gaps=[{'knowledge_sample_id':kid,**gap,'source_raw_gap_original':text[gap['unicode_start']:gap['unicode_end']]} for gap in exclusions]
    ref=p['related_existing_family_selection_reference'];refs=[{'knowledge_sample_id':kid,**ref,'reference_is_independent_new_sample_or_human_vote':False}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts family-name source context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: whole conditional fallback prose, three-name-type/two-usable condition and all three complete outer definitions associated with three generic classes and six system-font definitions. Literal type grammar, original typo/null IDs/order/implicit and explicit endings retained without DOM inference. Complete CSS example, WPT and structural delimiters are inert provenance only, not source execution/rendering or newly generated model targets. Source type/classification/UI values are not newly collected fonts or human preferences. Existing family-selection passage linked without copy/recount. Only standalone repository notice line-end whitespace normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_document_and_embedded_example_text':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':segments,'literal-type-grammar-context.jsonl':grammar,'generic-family-classifications.jsonl':classifications,'system-font-definition-members.jsonl':ui,'inert-CSS-example-context.jsonl':css,'compact-literal-markup-provenance.jsonl':markup,'excluded-source-gap-provenance.jsonl':gaps,'related-existing-source-reference.jsonl':refs,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':5,'new_original_source_occurrences':5,'new_original_document_contexts':1,'source_outer_family_name_types_not_native_fonts':3,'source_generic_classification_members_not_procedural_samples':3,'source_nested_system_font_value_definitions_not_native_fonts':6,'source_literal_type_grammar_occurrences_not_HTML':7,'inert_original_CSS_example_metadata_blocks_not_executed_or_training_targets':1,'excluded_complete_original_WPT_blocks_not_training':1,'existing_family_selection_references_not_new_samples':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_groups_not_new_samples':len(markup),'excluded_prefix_between_and_trailing_source_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_type_class_UI_value_code_WPT_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_family_name_types_generic_classes_system_definitions_literal_grammar_inert_example_and_WPT_quarantine_prepared','family_definition_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Bounded output or cloud reserve reached')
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
