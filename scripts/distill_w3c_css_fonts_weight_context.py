#!/usr/bin/env python3
"""Whole numeric-relative weight context; literal type grammar and implicit tags retained."""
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

import distill_w3c_css_fonts_increment as prior
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-weight-definition-context-001-plan.json'
PLAN_SHA='8c2d04aeaeace377c2ac1c4bff0f1d708a43d4da8ce6bfc77e4558cfe4d04cf1'
OUTPUT='catalog/distilled/w3c-css-fonts4/weight-definition-context-001'
REPEAT='unchanged_after_complete_Fonts_numeric_relative_weight_definitions_names_literal_grammar_scale_locale_warning_full_table_note_prior_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_weight_context.py',*prior.SCRIPTS]
TYPE_TOKEN='<<number [1,1000]>>'
ROLES=['mandatory_whole_numeric_normal_bold_bolder_lighter_definition_list_with_nested_names_and_internal_mapping_note','mandatory_complete_relative_scale_mapping_and_locale_warning','mandatory_relative_weight_inherited_value_and_chart_requirement_intro','mandatory_whole_original_relative_weight_condition_table','mandatory_complete_relative_table_font_family_assumption_and_finer_control_note']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertWeightMarkup(HTMLParser):
    def __init__(self,raw,start):
        self.raw=raw;self.start=start;self.type_start=raw.find(TYPE_TOKEN);self.escaped_type=html.escape(TYPE_TOKEN,quote=False);self.safe=raw.replace(TYPE_TOKEN,self.escaped_type)
        if raw.count(TYPE_TOKEN)>1:raise ValueError('Only one observed literal type grammar token permitted')
        super().__init__(convert_charrefs=True);self.lines=[0]+[m.end() for m in re.finditer('\n',self.safe)];self.parts=[];self.events=[]
    def source_pos(self):
        line,col=self.getpos();pos=self.lines[line-1]+col
        if self.type_start<0 or pos<self.type_start:return pos
        if pos<self.type_start+len(self.escaped_type):raise ValueError('Literal Bikeshed grammar is data, never an HTML tag')
        return pos-len(self.escaped_type)+len(TYPE_TOKEN)
    def handle_starttag(self,tag,attrs):
        allowed={'dl':[[('dfn-for','font-weight'),('dfn-type','value')]],'dt':[[],[('id','font-weight-numeric-values')]],'dd':[[]],'dfn':[[]],'ul':[[]],'li':[[]],'a':[[]],'table':[[('id','bolderlighter'),('class','data')]],'thead':[[]],'tbody':[[]],'tr':[[]],'th':[[]],'td':[[]],'var':[[]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only literal original inert weight markup/attributes allowed')
        a=self.source_pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(x) for x in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('dfn','a','ul','dl','var','table'):raise ValueError('Only actual source endings; implicit li/dt/dd/tr/th/td ends must not be invented')
        a=self.source_pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments excluded from active weight context')
    def handle_decl(self,data):raise ValueError('Declarations excluded from active weight context')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded from active weight context')


def parse_rich(raw,start):
    parser=InertWeightMarkup(raw,start);parser.feed(parser.safe);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def table_rows(raw,start,events):
    rows=[];row_events=[e for e in events if e['tag_original']=='tr' and e['event_kind']=='start_tag'];boundaries=[e for e in events if e['tag_original'] in ('tr','th','td','thead','tbody','table')]
    for i,row in enumerate(row_events,1):
        a=row['source_unicode_start'];b=row_events[i]['source_unicode_start'] if i<len(row_events) else next(e['source_unicode_start'] for e in events if e['tag_original']=='table' and e['event_kind']=='end_tag');cells=[]
        cell_events=[e for e in events if a<e['source_unicode_start']<b and e['tag_original'] in ('th','td')]
        for j,cell in enumerate(cell_events,1):
            ca=cell['source_unicode_end'];cb=min(e['source_unicode_start'] for e in boundaries if e['source_unicode_start']>=ca);body=raw[ca-start:cb-start];plain,_=parse_rich(body,ca);cells.append({'ordinal_in_source_row':j,'source_tag_original':cell['tag_original'],'source_opening_token_original':cell['source_token_original'],'source_unicode_start':cell['source_unicode_start'],'source_content_unicode_start':ca,'source_content_unicode_end':cb,'source_literal_content_original':body,'derived_plain_value':plain,'explicit_cell_end_tag_originally_omitted':True})
        rows.append({'ordinal_in_source_table':i,'source_unicode_start':a,'source_unicode_end':b,'source_cells':cells,'explicit_row_end_tag_originally_omitted':True})
    return rows


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact accepted weight context plan required')
    p=read(plan_path);base=p['frozen_original_increment_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen complete source qualification/preceding plan/anchor differs')
    bp,notices,mfs,files,records,n,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if n!=1 or am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted full post-context Fonts increment required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=prior.corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(123,2176) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All123 prior original files2176 records/actual fixed source required')
    if type(p['weight_definition_context_version'])is not int or p['weight_definition_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed narrow weight version and cloud limits required')
    q=read(ROOT/scope['path']);keys=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','source_definition_members','source_nested_weight_name_members','source_literal_grammar_token','source_relative_weight_table','related_existing_weight_definition_reference')
    if any(q[k]!=p[k] for k in keys) or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Full source scope and open task required')
    ss=p['mandatory_original_segments']
    if len(ss)!=5 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All five complete weight source segments required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=13:raise ValueError('All thirteen preceding Fonts source ranges required')
    allblocks={(v.start(),v.end()):v.group() for v in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};starts={a for a,b in allblocks};ends={b for a,b in allblocks};units=[];seen=set();last=-1
    for i,s in enumerate(ss):
        a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
        if type(a)is not int or type(b)is not int or not last<a<b or a not in starts or b not in ends or any(lo<b and a<hi for lo,hi in covered) or sha(raw.encode())!=s['source_raw_segment_sha256']:raise ValueError('Exact complete ordered unique weight source ranges required')
        last=b
        if (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']) or prior.headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Exact UTF8/line/full headings/null metadata required')
        if i in (0,3):plain,events=parse_rich(raw,a)
        else:
            if '\n\n' in raw:raise ValueError('Whole single mapping/intro/scope-note paragraphs required')
            plain,events=prior.source.parse_unit(raw,a)
        rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Existing weight source requires reference without new count')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    dl=units[0][1];ds=ss[0]['unicode_start'];dts=list(re.finditer(r'<dt(?: id="[^"]+")?><dfn>([\s\S]*?)</dfn>\n\t\t<dd>\n',dl));members=p['source_definition_members']
    if not dl.startswith('\t<dl dfn-for=font-weight dfn-type=value>') or not dl.endswith('</dl>') or len(dts)!=len(members) or [v.group(1) for v in dts]!=[TYPE_TOKEN,'normal','bold','bolder','lighter'] or any(t in dl for t in ('</dt>','</dd>','</li>')):raise ValueError('All five original definitions and implicit endings required')
    for i,(d,member) in enumerate(zip(dts,members)):
        a=ds+d.start();b=ds+(dts[i+1].start() if i<4 else dl.index('</dl>'));body=text[a:b]
        if member['source_raw_definition_original']!=body or sha(body.encode())!=member['source_raw_definition_sha256'] or (member['unicode_start'],member['unicode_end'],member['source_value_original'],member['ordinal_in_original_definition_list'])!=(a,b,d.group(1),i+1) or member['explicit_dt_dd_end_tags_originally_omitted'] is not True or member['source_definition_is_independent_training_sample'] is not False:raise ValueError('Exact full definition members required')
    names=p['source_nested_weight_name_members'];lis=list(re.finditer(r'<li>([^\n]+)',dl))
    if len(names)!=len(lis) or len(lis)!=9:raise ValueError('All nine original weight name mappings required')
    for i,(li,member) in enumerate(zip(lis,names),1):
        if member['source_mapping_original']!=li.group(1) or member['source_raw_member_original']!=li.group() or (member['unicode_start'],member['unicode_end'],member['ordinal_in_original_weight_name_list'])!=(ds+li.start(),ds+li.end(),i) or sha(li.group().encode())!=member['source_raw_member_sha256'] or member['explicit_li_end_tag_originally_omitted'] is not True or member['source_mapping_is_independent_training_sample_or_human_vote'] is not False:raise ValueError('Exact nested name/alias source mappings required')
    grammar=p['source_literal_grammar_token'];ga=grammar['unicode_start'];gb=grammar['unicode_end']
    if text[ga:gb]!=TYPE_TOKEN or grammar['source_grammar_token_original']!=TYPE_TOKEN or sha(TYPE_TOKEN.encode())!=grammar['source_raw_grammar_token_sha256'] or grammar['token_is_literal_Bikeshed_type_not_HTML_or_executed_code'] is not True:raise ValueError('Literal source grammar token must not become HTML')
    table=units[3][1];rows=table_rows(table,ss[3]['unicode_start'],units[3][3]);tablemeta=p['source_relative_weight_table'];sel=tablemeta['selector']
    if sha(table.encode())!=sel['source_raw_table_sha256'] or len(rows)!=7 or any(len(row['source_cells'])!=3 for row in rows) or len([e for e in units[3][3] if e['tag_original'] in ('tr','th','td') and e['event_kind']=='end_tag'])!=0 or tablemeta['original_rows_including_header']!=7 or tablemeta['original_cells_including_header']!=21 or tablemeta['cells_rows_or_source_values_are_independent_samples_or_votes'] is not False:raise ValueError('Whole seven-row/21-cell original implicit table required')
    env=p['source_envelope'];ea,eb=env['unicode_start'],env['unicode_end'];gaps=p['excluded_between_segment_source_gaps']
    if (ea,eb)!=(ss[0]['unicode_start'],ss[-1]['unicode_end']) or sha(text[ea:eb].encode())!=env['source_raw_envelope_sha256'] or len(gaps)!=4:raise ValueError('Full original source envelope required')
    for i,(left,right,gap) in enumerate(zip(ss,ss[1:],gaps)):
        a,b=left['unicode_end'],right['unicode_start'];body=text[a:b]
        if (gap['unicode_start'],gap['unicode_end'])!=(a,b) or sha(body.encode())!=gap['source_raw_gap_sha256'] or gap['training_prose'] is not False or gap['source_instructions_or_styles_executed'] is not False or (body.strip()!='<h4 id="relative-weights">\nRelative Weights</h4>' if i==1 else body!='\n\n'):raise ValueError('Exact original h4/whitespace source gaps required')
    if len(text[ea:eb].encode())!=sum(len(r.encode()) for _,r,_,_ in units)+sum(len(text[g['unicode_start']:g['unicode_end']].encode()) for g in gaps) or p['preflight_not_yet_materialized']['source_envelope_bytes']!=len(text[ea:eb].encode()):raise ValueError('Whole source envelope must exactly partition')
    ref=p['related_existing_weight_definition_reference'];rm,rg=original.preceding.context.earlier.original.frozen(ROOT/ref['manifest']);matches=[r for r in rg['original-knowledge.jsonl'] if r['sample_id']==ref['original_knowledge_sample_id']]
    if ref['manifest']!=anchor['path'] or ref['manifest_sha256']!=anchor['sha256'] or len(matches)!=1 or "The 'font-weight!!property' property specifies the weight of glyphs" not in matches[0]['derived_plain_text'] or ref['copied_or_recounted_as_new_knowledge'] is not False:raise ValueError('Existing primitive definition reference required unchanged')
    return p,bp,notices,mfs,files,records,text,units,rows


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units,rows=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded weight context output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_original_increment_plan_sha256':p['frozen_original_increment_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted weight handoff required')
    kid='w3c-fonts4-weight-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-weight-occurrence-'+digest([kid,i,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_bytes_or_whitespace_rewritten':False});segments.append({'relation_id':'w3c-fonts4-weight-segment-'+digest([kid,i,s]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'segment_is_independent_training_sample':False})
        if events:markup.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'event_columns':columns,'source_literal_event_rows':[[event[key] for key in columns] for event in events],'compact_grouping_changes_no_original_tokens_attributes_types_or_source_positions':True,'implicit_source_end_tags_or_DOM_scope_inferred':False,'source_instructions_or_styles_executed':False})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'derived_plain_text':' '.join('['+s['role_in_association']+'] '+plain for s,_,plain,_ in units),'plaintext_transformation':'One complete source association with five labelled mandatory original spans, not a continuous literal quotation. Literal Bikeshed type token protected as source text before inert HTML parsing; original raw source unchanged. Character references decoded and whitespace collapsed; all definitions/nested names/internal-mapping and locale caveats/inherited-value chart/whole explanatory note retained. No original implicit ending, glyph/weight rendering, universal preference or new human vote inferred.','knowledge_kind':'complete_original_numeric_and_relative_weight_definition_scale_table_and_note_context','source_prose_rewritten':False,'literal_type_token_interpreted_as_HTML_or_executed_code':False,'implicit_source_endings_inserted':False,'source_definitions_names_rows_cells_or_tokens_are_independent_training_samples':False,'source_instructions_or_styles_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'segment_heading_chains_original':[s['section_heading_chain_original'] for s,_,_,_ in units],'source_envelope_original':p['source_envelope'],'actual_header_cells_and_source_order_retained_without_DOM_inference':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    definitions=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],'source_definition_members':p['source_definition_members'],'definitions_are_independent_training_samples_or_human_votes':False}]
    names=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],'source_nested_weight_name_members':p['source_nested_weight_name_members'],'names_aliases_or_source_numbers_are_independent_preferences':False}]
    table=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[3]['occurrence_id'],'source_table_metadata':p['source_relative_weight_table'],'original_rows_including_header':rows,'source_table_semantics':'Literal header/data tag tokens, source cell content, inequalities and No change strings. No inferred missing end tags, DOM scope, user preference or individual visual comparison.','rows_cells_or_values_are_independent_samples_or_human_votes':False}]
    grammar=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],**p['source_literal_grammar_token'],'type_token_is_independent_training_sample':False}]
    gaps=[{'knowledge_sample_id':kid,**gap,'source_raw_gap_original':text[gap['unicode_start']:gap['unicode_end']]} for gap in p['excluded_between_segment_source_gaps']]
    ref=p['related_existing_weight_definition_reference'];refs=[{'knowledge_sample_id':kid,**ref,'reference_is_independent_new_sample_or_human_vote':False}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts numeric and relative weight source context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: whole original definitions, nested name mappings, scale/locale warning, inherited-value chart and full explanatory note associated with exact source spans. Literal Bikeshed type grammar remains text; original implicit endings, inequalities, aliases and No change strings retained without DOM or rendering inference. Provenance grouped compactly without dropping source events/cells/conditions. Existing primitive weight definition linked without copy/recount; source numbers are not new human votes. No source program/style/test/font/image execution, download, shaping or current visual review. Only standalone repository notice line-end whitespace normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_document_text':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':segments,'source-definition-members.jsonl':definitions,'nested-weight-name-members.jsonl':names,'relative-weight-table-context.jsonl':table,'literal-type-grammar-context.jsonl':grammar,'compact-literal-markup-provenance.jsonl':markup,'excluded-source-gap-provenance.jsonl':gaps,'related-existing-source-reference.jsonl':refs,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':5,'new_original_source_occurrences':5,'new_original_document_contexts':1,'source_definition_member_relations_not_samples':5,'nested_weight_name_mapping_relations_not_samples':9,'original_relative_table_rows_including_header_not_samples':7,'original_relative_table_cells_including_header_not_votes':21,'source_literal_type_grammar_tokens_not_executed_code':1,'related_existing_weight_definition_references_not_new_samples':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_groups_not_new_samples':len(markup),'excluded_between_segment_source_gaps':4,'source_raw_included_segment_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_definition_name_row_cell_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_numeric_relative_weight_definitions_names_literal_grammar_full_table_and_notes_prepared','weight_definition_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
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
