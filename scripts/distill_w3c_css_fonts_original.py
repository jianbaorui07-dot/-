#!/usr/bin/env python3
"""Bounded fixed Fonts4 original typography prose; all source markup stays inert."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_text_boundary_shaping as prior
import distill_w3c_css_text_original as source
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
FIRST_PLAN='intake/discovery/20261102-w3c-css-fonts4-typography-original-001-plan.json'
FIRST_SHA='d4a7b5889a97d77bc7f979fd69beda934b488848b0e31c997f3cdeb2f8a83379'
REPEAT='unchanged_after_fixed_Fonts_document_actual_ED_Revising_current_former_editor_At_Risk_metadata_complete_units_all_prior_corpus_grant_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_original.py',*prior.SCRIPTS]
FIXED_KEYS=('repo','revision','document_path','document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original','data_license','cache','source_document','shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice','frozen_Text_boundary_plan','frozen_original_knowledge_scope','maximum_source_document_bytes','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]
def output_name(n):return f'catalog/distilled/w3c-css-fonts4/original-{n:03}'


def inputs(plan_path):
    p=read(plan_path);first=read(ROOT/FIRST_PLAN);n=p['typography_original_version']
    if type(n)is not int or not 1<=n<=8 or sha((ROOT/FIRST_PLAN).read_bytes())!=FIRST_SHA or n==1 and sha(plan_path.read_bytes())!=FIRST_SHA:raise ValueError('Exact bounded first Fonts plan required')
    if any(type(p[k])is not type(first[k]) or p[k]!=first[k] for k in FIXED_KEYS):raise ValueError('Fixed Fonts document/grant/metadata/corpus/cloud boundaries differ')
    base=p['frozen_Text_boundary_plan'];snapshot=p['frozen_original_knowledge_scope'];scope=p['source_scope_qualification']
    for e in (base,snapshot,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen source qualification/corpus/closing Text plan differs')
    _,_,notices,mfs,files,records,*_=prior.inputs(ROOT/base['path']);anchor=first['execution_anchor_manifest'];am,_=original.preceding.context.earlier.original.frozen(ROOT/anchor['path']);amh=sha((ROOT/anchor['path']).read_bytes())
    if amh!=anchor['sha256'] or am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Closing Text manifest must be accepted unchanged')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source code differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':amh};mfs[anchor['path']]=amh
    corpus=read(ROOT/snapshot['path']);known,records=prior.corpus_reader.verify_complete_corpus(files)
    if corpus['files']!=files or corpus['accepted_original_manifests']!=mfs or (len(files),records,corpus['original_knowledge_files'],corpus['original_knowledge_records'])!=(118,2166,118,2166) or corpus['prior_sources_relicensed_under_Fonts_document_grant'] is not False:raise ValueError('All prior Text/other original files exactly once with own licences required')
    grant=read(ROOT/source.FIRST_PLAN)
    for key in ('shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice','data_license'):
        if p[key]!=grant[key]:raise ValueError('Actual all-documents grant/full NOTICE required')
    if 'All documents in this Repository are licensed by contributors' not in notices['LICENSE.md'].decode():raise ValueError('Explicit document grant missing')
    doc=(ROOT/p['cache']/p['source_document']['git_blob_sha']).read_bytes();e=p['source_document']
    if len(doc)!=e['bytes'] or len(doc)>p['maximum_source_document_bytes'] or sha(doc)!=e['sha256'] or hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()!=e['git_blob_sha']:raise ValueError('Complete fixed Fonts document bytes differ')
    text=doc.decode();meta=text[:text.index('</pre>')].splitlines()
    if (p['document_path'],p['document_title_original'],p['document_status_original'],p['work_status_original'])!=('css-fonts-4/Overview.bs','CSS Fonts Module Level 4','ED','Revising') or any(v not in meta for v in ('Title: CSS Fonts Module Level 4','Status: ED','Work Status: Revising')):raise ValueError('Actual Fonts ED/Revising metadata required')
    for prefix,key in [('Editor:','document_editor_lines_original'),('Former Editor:','document_former_editor_lines_original'),('At Risk:','document_at_risk_lines_original')]:
        if [v for v in meta if v.startswith(prefix)]!=p[key]:raise ValueError('Actual current/former editor/At Risk metadata differs')
    previous=[output_name(v)+'/manifest.json' for v in range(1,n)]
    if p.get('previous_typography_original_manifests',[])!=previous:raise ValueError('All preceding Fonts originals required once in order')
    covered=[]
    for name in previous:
        path=ROOT/name;m,g=original.preceding.context.earlier.original.frozen(path);mh=sha(path.read_bytes())
        if m['plan']!=FIRST_PLAN.replace('001-plan',f'{m["typography_original_version"]:03}-plan') or sha((ROOT/m['plan']).read_bytes())!=m['input_fingerprint']['plan_sha256']:raise ValueError('Accepted Fonts source plan differs')
        for script,h in m['input_fingerprint']['scripts'].items():
            if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted Fonts source adapter differs')
        e=next(e for e in m['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':mh};mfs[name]=mh
        for row in g['source-occurrences.jsonl']:
            if (row['source_repo'],row['source_revision'],row['source_path'])!=(p['repo'],p['revision'],p['document_path']):raise ValueError('Preceding Fonts occurrence identity differs')
            s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    known,records=prior.corpus_reader.verify_complete_corpus(files);expected=previous[-1] if previous else anchor['path']
    if p['execution_anchor_manifest']['path']!=expected or sha((ROOT/expected).read_bytes())!=p['execution_anchor_manifest']['sha256']:raise ValueError('Immediate accepted Fonts execution anchor required')
    ss=p['selected_complete_original_units'];q=read(ROOT/scope['path'])
    if q['selected_complete_original_units']!=ss or q['source_document']!=p['source_document'] or not 1<=len(ss)<=16:raise ValueError('Exact bounded qualified complete units required')
    blocks={(v.start(),v.end()):v.group() for v in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};starts={a for a,b in blocks};ends={b for a,b in blocks};forbidden=list(re.finditer(r'<!--.*?-->|<(style|script|pre|wpt|figure|xmp|table|ul|ol|dl)\b[^>]*>.*?</\1>',text,re.I|re.S));units=[];seen=set();last=-1
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
        if type(a)is not int or type(b)is not int or not last<a<b or a not in starts or b not in ends or any(x.start()<b and a<x.end() for x in forbidden) or any(lo<b and a<hi for lo,hi in covered):raise ValueError('Complete ordered active prose boundaries without prior overlap required')
        last=b
        if len(raw.encode())>32768 or sha(raw.encode())!=s['source_raw_unit_sha256'] or len(raw.split('\n\n'))!=s['source_blank_line_blocks'] or s['unit_kind'] not in ('complete_original_paragraph','complete_original_typography_passage') or s['unit_kind']=='complete_original_paragraph' and s['source_blank_line_blocks']!=1:raise ValueError('Entire original paragraph/passage blocks required')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original UTF8/line spans differ')
        chain=headings.literal_heading_chain(text,a);h=chain[-1]
        if chain!=s['section_heading_chain_original'] or (h['source_unicode_start'],h['source_unicode_end'],h['source_heading_original'])!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or not re.search(r'\bid=[\'\"]'+re.escape(s['section_id_original'])+r'[\'\"]',h['source_heading_original']):raise ValueError('Actual full heading chain required')
        marker=s['section_informative_marker_original']
        if marker is not None and (type(marker)is not str or marker!=raw.split('\n\n')[0] or marker.strip()!='This section is non-normative'):raise ValueError('Literal non-normative marker must stay with entire passage')
        plain,events=source.parse_unit(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Exact existing raw/derived unit requires explicit reuse qualification')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    return p,notices,mfs,files,records,n,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,notices,mfs,files,records,n,text,units=inputs(plan_path)
    if output!=ROOT/output_name(n):raise ValueError('Exact bounded versioned Fonts output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'fixed_Fonts_document_sha256':p['source_document']['sha256'],'frozen_original_knowledge_scope_sha256':p['frozen_original_knowledge_scope']['sha256'],'shared_document_grant_plan_sha256':p['shared_original_document_grant_plan_sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/qualification/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=fp['plan_sha256']:raise ValueError('New Fonts work must follow latest exact handoff plan')
    knowledge=[];occurrences=[];contexts=[];blocks=[];markup=[]
    for s,raw,plain,events in units:
        kid='w3c-fonts4-original-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-fonts4-occurrence-'+digest([kid,s]);cid='w3c-fonts4-context-'+digest([oid,s['section_id_original']])
        knowledge.append({'sample_id':kid,'source_raw_unit_original':raw,'source_raw_unit_sha256':sha(raw.encode()),'derived_plain_text':plain,'plaintext_transformation':'Inert literal inline tags removed, character references decoded, whitespace collapsed. Raw source primary; no DOM, font selection, shaping, rendering, source tests or linked-code execution.','knowledge_kind':s['unit_kind'],'original_prose_rewritten':False,'source_markup_or_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'source_blocks_or_examples_are_independent_training_samples':False})
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_unit_bytes_or_whitespace_rewritten':False})
        contexts.append({'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,**{k:p[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'section_id_original':s['section_id_original'],'section_heading_chain_original':s['section_heading_chain_original'],'section_informative_marker_original':s['section_informative_marker_original'],'literal_marker_retained_not_inferred_stable_or_formally_approved':True,'per_unit_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
        for i,match in enumerate(re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',raw),1):
            a,b=s['unicode_start']+match.start(),s['unicode_start']+match.end();body=match.group();blocks.append({'relation_id':'w3c-fonts4-source-block-'+digest([kid,i,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_source_unit':i,'source_raw_block_original':body,'source_raw_block_sha256':sha(body.encode()),'source_unicode_start':a,'source_unicode_end':b,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_block_is_independent_training_sample':False})
        for i,event in enumerate(events,1):
            a,b=event['source_unicode_start'],event['source_unicode_end'];markup.append({'relation_id':'w3c-fonts4-markup-'+digest([kid,i,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,**event,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_markup_interpreted_or_executed':False})
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/p['full_notice']['cache']).read_text()
    if sha(official.encode())!=p['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged complete original CSS Fonts typography units.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: complete original unit selection, inert tag/plain-text rendering and literal block/markup/context-source relations. Entire subsection markers, exceptions, original bytes, source order and omitted end tags retained; no source program, CSS, font/image download, shaping or rendering. Public editor metadata is inert source context, not individual authorship or approval evidence. Only standalone repository notice line-end whitespace normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':p['legal_grant_source'],'full_original_NOTICE_sha256':p['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Fonts_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'source-block-relations.jsonl':blocks,'literal-markup-relations.jsonl':markup,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_typography_units':len(units),'simple_original_paragraphs':sum(s['unit_kind']=='complete_original_paragraph' for s,_,_,_ in units),'complete_original_typography_passages':sum(s['unit_kind']=='complete_original_typography_passage' for s,_,_,_ in units),'new_original_source_occurrences':len(occurrences),'new_original_document_contexts':len(contexts),'literal_original_source_block_relations':len(blocks),'literal_original_markup_event_relations':len(markup),'source_raw_unit_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'new_independent_block_or_example_samples':0,'exact_prior_raw_or_rendered_unit_matches':0}
    m={'state':'qualified_complete_original_Fonts_typography_units_actual_ED_Revising_metadata_and_literal_context_prepared','typography_original_version':n,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'source_document_candidate_previously_qualified_not_new_again':True,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'whole_Fonts_document_or_continuous_task_completed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
    data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Bounded output or cloud reserve reached')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as folder:
        ready=Path(folder)/'verified';ready.mkdir()
        for name,raw in data.items():(ready/name).write_bytes(raw)
        ready.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'derived_payload_bytes':size}))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--plan',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--offline',action='store_true',required=True);a=ap.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.plan,a.output)
