#!/usr/bin/env python3
"""Bounded CSS Text paragraph increments over the full post-association original corpus."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_text_tailoring_list as prior
import distill_w3c_css_text_original as text_source
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
FIRST_PLAN='intake/discovery/20261102-w3c-css-text3-original-increment-001-plan.json'
FIRST_SHA='1d0bdcaab623c2e96b1e52b9e9be4b636fe9847798e910c276dcca1dae5ac6a9'
REPEAT='unchanged_after_full_post_association_Text_corpus_all_increment_versions_complete_source_units_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_text_increment.py',*prior.SCRIPTS]
FIXED=('schema','repo','revision','document_path','source_document','data_license','frozen_tailoring_list_plan','frozen_original_knowledge_scope','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]
def output_name(n):return f'catalog/distilled/w3c-css-text3/original-increment-{n:03}'


def verify_complete_corpus(files):
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;mf=ROOT/e['source_manifest'];m,_=original.preceding.context.earlier.original.frozen(mf)
        if path.parent!=mf.parent or sha(mf.read_bytes())!=e['source_manifest_sha256']:raise ValueError('Frozen prior corpus manifest association differs')
        es=[x for x in m['outputs'] if x['path']==path.name]
        if len(es)!=1 or any(es[0][key]!=e[key] for key in ('bytes','sha256')):raise ValueError('Frozen prior corpus output descriptor differs')
        raw=path.read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Frozen prior corpus bytes differ')
        for line in raw.decode().splitlines():records+=1;known.update(sha(s.encode()) for s in original.preceding.context.earlier.original.text_values(json.loads(line)))
    return known,records


def qualified_units(text,p,known,covered=()):
    ss=p['selected_complete_original_units'];q=read(ROOT/p['source_scope_qualification']['path'])
    if q['selected_complete_original_units']!=ss or q['source_document']!=p['source_document'] or not 1<=len(ss)<=16:raise ValueError('Exact bounded complete paragraph source qualification required')
    blocks={(m.start(),m.end()):m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)}
    excluded=list(re.finditer(r'<!--.*?-->|<(style|script|pre|wpt|figure)\b[^>]*>.*?</\1>',text,re.I|re.S));units=[];seen=set();last=-1
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not last<a<b or (a,b) not in blocks or s['unit_kind']!='complete_original_paragraph' or s['source_blank_line_blocks']!=1:raise ValueError('Only ordered complete single original paragraphs allowed')
        last=b;raw=blocks[a,b]
        if any(lo<b and a<hi for lo,hi in covered):raise ValueError('Prior accepted Text source occurrence overlaps; separate reuse qualification required')
        if len(raw.encode())>32768 or sha(raw.encode())!=s['source_raw_unit_sha256'] or any(x.start()<b and a<x.end() for x in excluded):raise ValueError('Changed, incomplete, commented or executable source excluded')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original global UTF8 or line spans differ')
        h=list(re.finditer(r'<h[23]\b[^>]*>.*?</h[23]>',text[:a],re.S))[-1]
        if (h.start(),h.end(),h.group())!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or not re.search(r'\bid=[\'\"]'+re.escape(s['section_id_original'])+r'[\'\"]',h.group()) or s['section_informative_marker_original'] is not None:raise ValueError('Actual nearest Text heading and null marker required')
        derived,events=text_source.parse_unit(raw,a);h=sha(raw.encode());dh=sha(derived.encode())
        if h in known or dh in known or h in seen or dh in seen:raise ValueError('Existing complete raw or rendered paragraph requires separate occurrence reuse')
        seen.update((h,dh));units.append((s,raw,derived,events))
    pre=p['preflight_not_yet_materialized']
    if (len(units),sum(len(raw.encode()) for _,raw,_,_ in units))!=(pre['unique_complete_original_units'],pre['source_raw_unit_bytes']) or pre['source_blank_line_blocks']!=len(units) or pre['original_source_occurrences']!=len(units):raise ValueError('Qualified paragraph preflight counts differ')
    return units


def inputs(plan_path):
    p=read(plan_path);n=p['original_increment_version']
    if type(n)is not int or not 1<=n<=8:raise ValueError('Typed bounded Text original increment version required')
    if sha((ROOT/FIRST_PLAN).read_bytes())!=FIRST_SHA or n==1 and sha(plan_path.read_bytes())!=FIRST_SHA:raise ValueError('Exact accepted first post-association Text increment plan required')
    first=read(ROOT/FIRST_PLAN)
    if any(type(p[k])!=type(first[k]) or p[k]!=first[k] for k in FIXED):raise ValueError('Fixed full original corpus/source/license/cloud boundary differs')
    for key in ('frozen_tailoring_list_plan','frozen_original_knowledge_scope','source_scope_qualification','execution_anchor_manifest'):
        e=p[key]
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen base/corpus/qualification/execution anchor differs')
    _,bp,notices,mfs,files,_,text,*_=prior.inputs(ROOT/p['frozen_tailoring_list_plan']['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Actual fixed Text identity/data licence differs')
    previous=[output_name(v)+'/manifest.json' for v in range(1,n)]
    if p.get('previous_original_increment_manifests',[])!=previous:raise ValueError('Every previous Text increment required exactly once in order')
    for name in [first['execution_anchor_manifest']['path'],*previous]:
        path=ROOT/name;m,_=original.preceding.context.earlier.original.frozen(path);h=sha(path.read_bytes())
        if name==first['execution_anchor_manifest']['path'] and (h!=first['execution_anchor_manifest']['sha256'] or m['plan']!=p['frozen_tailoring_list_plan']['path']):raise ValueError('Exact accepted tailoring-list output required')
        if sha((ROOT/m['plan']).read_bytes())!=m['input_fingerprint']['plan_sha256']:raise ValueError('Accepted source plan differs')
        for script,expected in m['input_fingerprint']['scripts'].items():
            if sha((ROOT/'scripts'/script).read_bytes())!=expected:raise ValueError('Accepted adapter differs')
        e=next(e for e in m['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h};mfs[name]=h
        if name==first['execution_anchor_manifest']['path']:
            corpus=read(ROOT/p['frozen_original_knowledge_scope']['path'])
            if corpus['files']!=files or corpus['original_knowledge_files']!=107 or corpus['original_knowledge_records']!=2141 or corpus['new_original_knowledge_or_native_asset_counts_from_snapshot']!=0:raise ValueError('Full 107-file post-association original corpus must be included exactly once')
    anchor=p['execution_anchor_manifest'];expected=previous[-1] if previous else first['execution_anchor_manifest']['path']
    if anchor['path']!=expected or sha((ROOT/expected).read_bytes())!=anchor['sha256']:raise ValueError('Immediate accepted Text increment execution anchor required')
    known,records=verify_complete_corpus(files);expected_records=2141+sum(read(ROOT/name)['counts']['new_unique_original_typography_units'] for name in previous)
    pre=p['preflight_not_yet_materialized']
    if (len(files),records)!=(106+n,expected_records) or (len(files),records)!=(pre['existing_original_knowledge_files_checked'],pre['existing_original_knowledge_records_checked']):raise ValueError('Every prior original corpus and increment version required')
    covered=[]
    for name in mfs:
        om,og=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (om.get('source_repo'),om.get('source_revision'),om.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                sel=row['source_selector_original'];covered.append((sel['unicode_start'],sel['unicode_end']))
    return p,bp,notices,mfs,files,records,n,text,qualified_units(text,p,known,covered)


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,n,text,units=inputs(plan_path)
    if output!=ROOT/output_name(n):raise ValueError('Exact bounded versioned Text increment output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_tailoring_list_plan_sha256':p['frozen_tailoring_list_plan']['sha256'],'frozen_original_knowledge_scope_sha256':p['frozen_original_knowledge_scope']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/full corpus/plan/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=fp['plan_sha256']:raise ValueError('New Text increment must follow latest accepted exact plan')
    knowledge=[];occurrences=[];contexts=[];blocks=[];markup=[]
    for s,raw,derived,events in units:
        kid='w3c-text3-original-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-text3-occurrence-'+digest([kid,s]);cid='w3c-text3-context-'+digest([oid,s['section_id_original']])
        knowledge.append({'sample_id':kid,'source_raw_unit_original':raw,'source_raw_unit_sha256':sha(raw.encode()),'derived_plain_text':derived,'plaintext_transformation':'Reviewed literal inline/context tags removed with inert HTMLParser events; character references decoded and whitespace collapsed. Raw source is primary. No tree/paragraph closure/advisement scope, external targets, authorship or approval inferred.','knowledge_kind':s['unit_kind'],'original_prose_rewritten':False,'source_markup_or_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'source_blocks_or_examples_are_independent_training_samples':False})
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_unit_bytes_or_whitespace_rewritten':False})
        contexts.append({'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'literal_tag_events_do_not_infer_paragraph_closure_or_advisement_scope':True,'per_unit_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
        for index,match in enumerate(re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',raw),1):
            a,b=s['unicode_start']+match.start(),s['unicode_start']+match.end();body=match.group();blocks.append({'relation_id':'w3c-text3-source-block-'+digest([kid,index,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_source_unit':index,'source_raw_block_original':body,'source_raw_block_sha256':sha(body.encode()),'source_unicode_start':a,'source_unicode_end':b,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_block_is_independent_training_sample':False})
        for index,event in enumerate(events,1):
            a,b=event['source_unicode_start'],event['source_unicode_end'];markup.append({'relation_id':'w3c-text3-markup-'+digest([kid,index,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,**event,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_markup_interpreted_or_executed':False})
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged complete original CSS Text typography units.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Text Module Level 3; Status: ED; Work Status: Testing.\nDerivative changes: complete original unit selection, inert tag/plain-text rendering and literal block/markup/context-source relations. All raw bytes, notes, examples and omitted source end tags retained. No DOM/stylesheet/code execution, paragraph closure/advisement-scope or approval/authorship inference. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_new_Text_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'source-block-relations.jsonl':blocks,'literal-markup-relations.jsonl':markup,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_typography_units':len(units),'simple_original_paragraphs':sum(s['unit_kind']=='complete_original_paragraph' for s,_,_,_ in units),'complete_original_language_typography_passages':sum(s['unit_kind']=='complete_original_typography_language_passage' for s,_,_,_ in units),'new_original_source_occurrences':len(occurrences),'new_original_document_contexts':len(contexts),'literal_original_source_block_relations':len(blocks),'literal_original_markup_event_relations':len(markup),'source_raw_unit_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'new_independent_block_or_example_samples':0,'exact_prior_raw_or_rendered_unit_matches':0}
    m={'state':'qualified_complete_original_CSS_Text_increment_full_post_association_corpus_and_context_prepared','original_increment_version':n,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'source_document_candidate_previously_qualified_not_new_again':True,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
