#!/usr/bin/env python3
"""Whole variation-settings body with all axis rules and literal original animation property wording."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_precedence_examples as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-variation-settings-context-001-plan.json'
PLAN_SHA='c9989e045babe3666874a9a13ca2fa2db49ef55724c1d103aa3294e53042bcde'
OUTPUT='catalog/distilled/w3c-css-fonts4/variation-settings-context-001'
REPEAT='unchanged_after_whole_variation_settings_body_all_axis_advice_selection_unsupported_only_clamp_fractional_negative_slnt_map_sort_future_animation_original_wording_old_optical_reuse_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_variation_settings.py',*prior.SCRIPTS]
ROLES=['mandatory_whole_variation_settings_body_all_advice_four_axis_rows_selection_scope_normal_tag_syntax_unsupported_others_preserved_supported_clamp_fractional_negative_slnt_direction_map_sort_future_and_entire_animation_with_original_property_wording']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','source_complete_axis_replacement_table','source_property_definition','source_WPT_metadata','source_literal_type_tokens','source_animation_property_wording_context','existing_high_level_context_references','already_accepted_variation_intro_optical_reuse_evidence')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]





LITERALS=['<<opentype-tag>>']

class InertVariationSettingsMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={**{name:[[]] for name in ('em','ol','li','thead','tr','th','tbody','td','code')},'div':[[('class','advisement')]],'span':[[('title','font-variation-settings!!property')]],'table':[[('id','fvs-replacements'),('class','data')]],'a':[[('href','https://www.microsoft.com/typography/otspec/fvar.htm')]],'p':[[('id','fvs-sorted')]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert variation source tags/attributes/table/link allowed')
        a=self.pos();b=a+len(self.get_starttag_text());self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('em','ol','div','span','table','a','p','code'):raise ValueError('Only actual original variation endings; implicit table/li endings never repaired')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('No active variation-body source comments')
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_rich(raw,start):
    literal=LITERALS[0];token='T0_'+'X'*(len(literal)-3)
    if token in raw:raise ValueError('Literal type mask collision')
    masked=raw.replace(literal,token);assert len(masked)==len(raw);parser=InertVariationSettingsMarkup(raw,start);parser.feed(masked);parser.close();return ' '.join(''.join(parser.parts).replace(token,literal).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete variation settings context plan required')
    p=read(plan_path);base=p['frozen_precedence_examples_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen feature syntax scope/rationale anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole feature syntax closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(141,2194) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All141 original files2194 records/actual fixed Fonts source required')
    if type(p['variation_settings_context_version'])is not int or p['variation_settings_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded syntax version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified syntax scope/exact literal types/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=121:raise ValueError('All121 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global feature syntax offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=1 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('One complete entire variation-settings body required required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object|img)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active syntax spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain syntax text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))







    raw,plain=units[0][1:3];env=span(p['source_envelope'],'source_raw_envelope_sha256')
    if env!=raw or len(raw.encode())!=5254 or p['source_literal_type_tokens']!=LITERALS:raise ValueError('Exact entire5254byte original variation body/literal type required without cherrypicking')
    required=['not widely used but are needed for a particular use case.','Authors should not use','The higher-level properties cascade individually.','Some higher-level properties can be synthesized for fonts that do not support the font variation.','does not affect font selection where a fallback font is to be used, where using font properties for the same axis would have an effect on font selection.','Values are allowed to be fractional or negative.','a user agent must not attempt to synthesize fallback behavior based on these axis tags.',"Other axis values within the same CSS 'font-variation-settings' statement are not ignored.",'it will be clamped to the closest value supported by the font.','positive angle meaning a counter-clockwise slant, the opposite direction to CSS.','This deduplication is observable by accessing the computed value of this property.','sorted in ascending order by [=code unit=].','Two declarations of font-feature-settings can be animated between if they are "like".','the same set of properties appear (in any order).','differing number of properties.','animation occurs pairwise between corresponding values','Otherwise, animation is not possible.','at an unspecified time during the animation.']
    if any(v not in plain for v in required):raise ValueError('All axis/default/selection/clamp/fractional-negative/direction/map/sort/animation conditions required together')
    table=p['source_complete_axis_replacement_table'];rt=span(table,'source_raw_table_sha256');rows=table['source_replacement_rows_in_original_order'];headers=table['source_headers_in_original_order']
    if rt not in raw or table['source_table_id_original']!='fvs-replacements' or len(headers)!=3 or len(rows)!=4 or type(table['source_explicit_tr_th_td_end_tag_count'])is not int or table['source_explicit_tr_th_td_end_tag_count']!=0 or table['source_implicit_end_tags_repaired'] is not False:raise ValueError('Complete original4-row axis table/3headers/actual implicit ends required')
    for v in headers:
        token=span(v,'source_raw_header_cell_sha256')
        if not token.startswith('<th>') or token[4:]!=v['source_header_token_original']:raise ValueError('Full original source table headers required')
    for i,v in enumerate(rows,1):
        row=span(v,'source_raw_table_row_sha256');cells=row.split('<td>')[1:]
        if len(cells)!=3 or type(v['source_row_ordinal'])is not int or v['source_row_ordinal']!=i or v['source_cell_count']!=3 or type(v['source_cell_count'])is not int or re.findall(r'<code>([^<]+)</code>',cells[0])!=v['source_axis_tag_tokens_in_original_order'] or not re.fullmatch(r"'[^']+'",cells[1]) or cells[1][1:-1]!=v['source_replacement_property_token_original'] or cells[2]!=v['source_notes_cell_original'] or type(v['source_explicit_empty_note_cell'])is not bool or v['source_explicit_empty_note_cell']!=(cells[2]==''):raise ValueError('All12 original cells/axis names/replacement/notes/type required')
    if [v['source_axis_tag_tokens_in_original_order'] for v in rows]!=[['wght'],['wdth'],['slnt','ital'],['opsz']] or any(v['source_explicit_empty_note_cell'] for v in rows) or 'depending on its value.' not in rows[2]['source_notes_cell_original'] or any('if one is present.' not in rows[i]['source_notes_cell_original'] for i in (0,1,3)):raise ValueError('All original axis-present and slnt-or-ital note conditions required')
    mismatch=p['source_animation_property_wording_context'];animation=span(mismatch['source_animation_selector'],'source_raw_animation_sha256')
    if animation not in raw or not animation.startswith('\tAnimating font-variation-settings is possible') or 'Two declarations of font-feature-settings can be animated' not in animation or [mismatch[k] for k in ('section_property_original','animation_sentence_property_original')]!=['font-variation-settings','font-feature-settings'] or mismatch['source_apparent_animation_property_name_mismatch_repaired_or_formal_animation_behavior_verified'] is not False:raise ValueError('Entire original animation/property-name wording mismatch must stay without repair or inferred validation')
    prop=p['source_property_definition'];rp=span(prop,'source_raw_property_definition_sha256');fields=[]
    for i,line in enumerate(rp.splitlines()):
        match=re.fullmatch(r'\t([^:\t]+):([\s\S]*)',line)
        if match:fields.append({'source_field_name_original':match.group(1),'source_value_after_colon_original':match.group(2),'ordinal_line_in_original_block':i+1})
    if fields!=prop['source_property_fields_in_original_order'] or len(fields)!=8 or fields[0]['source_value_after_colon_original']!=' font-variation-settings':raise ValueError('Whole original variation property8fields outside training required')
    w=p['source_WPT_metadata'];rw=span(w,'source_raw_WPT_sha256')
    if [s.strip() for s in rw.splitlines()[1:-1]]!=w['source_WPT_paths_in_original_order'] or len(w['source_WPT_paths_in_original_order'])!=7 or not prop['unicode_end']<w['unicode_start']<w['unicode_end']<ss[0]['unicode_start']:raise ValueError('Whole source7path WPT block outside training not executed required')
    refs=p['existing_high_level_context_references'];reuse=p['already_accepted_variation_intro_optical_reuse_evidence']
    if len(refs)!=3 or len(reuse)!=2 or sum(len(v['source_ranges_already_accepted_original']) for v in reuse)!=5:raise ValueError('Three exact high-level references and all five old optical/terminology ranges verified only required')
    for v in refs:
        pm=ROOT/v['manifest'];old,og=original.preceding.context.earlier.original.frozen(pm)
        if v['manifest'] not in mfs or sha(pm.read_bytes())!=v['manifest_sha256'] or og['original-knowledge.jsonl'][0]['sample_id']!=v['knowledge_sample_id'] or v['existing_context_referenced_not_copied_or_recounted'] is not True:raise ValueError('Accepted high-level property samples must be referenced not copied/recounted')
    for v in reuse:
        pm=ROOT/v['manifest'];old,og=original.preceding.context.earlier.original.frozen(pm);old_ranges=[e['source_selector_original'] for e in og['source-occurrences.jsonl'] if 7295<=e['source_selector_original']['source_start_line']<=7415]
        if v['manifest'] not in mfs or sha(pm.read_bytes())!=v['manifest_sha256'] or v['source_ranges_already_accepted_original']!=old_ranges or v['scripts_and_outputs_verified_unchanged_no_build_or_new_sample_count'] is not True:raise ValueError('Existing whole optical context source ranges must be verified only')
        for name,h in old['input_fingerprint']['scripts'].items():
            if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Existing optical source adapter fingerprint changed')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact entire variation settings output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_precedence_examples_plan_sha256':p['frozen_precedence_examples_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted variation settings handoff required')
    kid='w3c-fonts4-variation-settings-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-variation-settings-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible whole original variation-settings body with all rationale/advice/table/selection/normal/tag syntax/unsupported-axis-ignore-only-it-and-preserve-others/no-synthesis/supported-range-clamp/fractional-negative/slnt-direction/map-last-wins-computed-observable/sort/future/like-unlike-animation conditions. Preserve source font-feature-settings wording in the variation animation paragraph as apparent original property-name mismatch, without correction or formal/browser inference. Protect literal type at unchanged offsets, strip actual tags inertly, decode references and collapse whitespace; implicit table/li endings/order/raw source unchanged. Entire property8fields/WPT7paths outside training/not executed. Three higher-level samples referenced not copied; five old terminology/optical ranges and script/output fingerprints verified only, not regenerated/recounted. No native fonts/images/visual/preference/model evidence inferred; prior quote holds/unresolved source scopes remain.','knowledge_kind':'complete_original_Fonts_entire_variation_settings_axis_rules_and_literal_animation_property_wording_context','source_prose_rewritten':False,'source_conditions_fractional_negative_numbers_slnt_direction_or_implicit_tags_repaired':False,'source_animation_property_wording_mismatch_repaired_or_formal_behavior_verified':False,'source_markup_WPT_external_links_or_instructions_executed_fetched_or_rendered':False,'source_rules_or_animation_newly_empirically_visually_or_browser_verified':False,'source_table_rows_axes_or_references_are_independent_samples_or_native_assets':False,'old_optical_content_regenerated_copied_or_recounted':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    table=p['source_complete_axis_replacement_table'];tc=list(table['source_replacement_rows_in_original_order'][0]);table_context=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],**{k:v for k,v in table.items() if k!='source_replacement_rows_in_original_order'},'source_row_columns':tc,'source_replacement_rows_in_original_order':[[v[k] for k in tc] for v in table['source_replacement_rows_in_original_order']],'complete_table_raw_content_is_in_whole_knowledge_context_not_duplicated_here':True,'rows_cells_axes_or_features_not_new_independent_samples':True}];mismatch=[{'knowledge_sample_id':kid,**p['source_animation_property_wording_context'],'source_animation_raw_retained_in_whole_knowledge_body_not_duplicated_here':True}];refs=[{'knowledge_sample_id':kid,**v,'reference_not_new_original_sample_or_native_asset':True} for v in p['existing_high_level_context_references']];reuse=[{'knowledge_sample_id':kid,**v,'reference_not_new_original_sample_or_native_asset':True} for v in p['already_accepted_variation_intro_optical_reuse_evidence']]
    prop=p['source_property_definition'];property_metadata=[{'knowledge_sample_id':kid,**prop,'source_raw_property_definition_original':text[prop['unicode_start']:prop['unicode_end']],'property_syntax_metadata_not_original_training_prose':True}];w=p['source_WPT_metadata'];wpt=[{'knowledge_sample_id':kid,**w,'source_raw_WPT_original':text[w['unicode_start']:w['unicode_end']],'source_WPT_paths_are_provenance_not_tests_executed':True}]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];token_columns=columns[:3]+columns[5:];token_dictionary=[];token_ordinals={};event_groups=[]
    for oid,event_rows in markup:
        references=[]
        for row in event_rows:
            token=row[:3]+row[5:];key=code(token)
            if key not in token_ordinals:token_ordinals[key]=len(token_dictionary)+1;token_dictionary.append(token)
            references.append([token_ordinals[key],row[3],row[4]])
        event_groups.append([oid,references])
    compact_markup=[{'knowledge_sample_id':kid,'token_dictionary_columns':token_columns,'source_token_dictionary_in_first_occurrence_order':token_dictionary,'event_reference_columns':['source_token_ordinal','source_unicode_start','source_unicode_end'],'source_occurrence_event_reference_groups_in_original_order':event_groups,'lossless_reconstruction_event_columns':columns,'literal_type_and_implicit_table_li_endings_not_repaired':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged entire original CSS Fonts variation-settings body.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:whole original body retained as one inseparable unit, entire rationale/both advice reasons/all3headers4rows12cells/font-selection distinction/normal/tag/unsupported-axis-only-ignore-others-preserved/no-synthesis/supported-clamp/fractional-negative/slnt-opposite-CSS/map-sort/future/like-unlike-animation clauses preserved. Literal original font-feature-settings animation wording under variation-settings section remains unresolved source data without correction or formal/browser verification. Literal type/implicit tags/source order/raw bytes preserved; tags stripped inertly, references decoded and whitespace collapsed. Whole property8fields/WPT7paths outside training, not executed/fetched. Three old high-level samples referenced and five old terminology/optical ranges/script/output fingerprints verified only, not regenerated/copied/recounted; no new native assets/votes/model/visual proof. Prior quotation holds/unresolved scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'complete-source-axis-replacement-relations.jsonl':table_context,'source-animation-property-wording-context.jsonl':mismatch,'existing-high-level-knowledge-references.jsonl':refs,'accepted-optical-reuse-evidence.jsonl':reuse,'source-property-metadata.jsonl':property_metadata,'source-WPT-provenance.jsonl':wpt,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'complete_original_axis_replacement_table_headers':3,'complete_original_axis_replacement_table_rows':4,'complete_original_axis_replacement_table_cells':12,'existing_high_level_knowledge_references_not_new_samples':3,'already_accepted_optical_source_ranges_verified_not_regenerated':5,'source_apparent_animation_property_wording_contexts_not_repaired':1,'source_property_definition_fields_not_training':8,'source_WPT_paths_not_tests_executed':7,'literal_original_markup_events':sum(len(u[3]) for u in units),'literal_type_syntax_tokens_in_original_body':sum(raw.count(v) for _,raw,_,_ in units for v in LITERALS),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_axis_table_row_animation_or_reuse_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_entire_variation_settings_body_axis_rules_and_animation_wording_prepared','variation_settings_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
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
