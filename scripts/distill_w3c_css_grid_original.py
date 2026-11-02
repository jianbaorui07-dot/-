#!/usr/bin/env python3
"""Offline versioned CSS Grid original paragraphs with exact document provenance."""
import argparse
import copy
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_named_colour as preceding

ROOT=Path(__file__).resolve().parents[1]
FIRST_PLAN='intake/discovery/20261102-w3c-css-grid1-original-001-plan.json'
FIRST_PLAN_SHA='94baa67b6b9e044a26240f3ad72e264603e2bac9d6a15006ec07ebb287c433a8'
SCRIPTS=['distill_w3c_css_grid_original.py',*preceding.SCRIPTS]


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes())
def code(value):return preceding.code(value)
def digest(value):return sha(code(value).encode())[:24]


def inputs(plan_path):
    p=read(plan_path);version=p.get('original_version',1)
    if type(version)is not int or not 1<=version<=8:raise ValueError('Bounded Grid paragraph version required')
    baseline=ROOT/FIRST_PLAN
    if sha(baseline.read_bytes())!=FIRST_PLAN_SHA or version==1 and sha(plan_path.read_bytes())!=FIRST_PLAN_SHA:raise ValueError('Exact accepted first Grid document plan required')
    bp=read(baseline)
    for key in ('repo','revision','document_path','document_title_original','document_status_original','work_status_original','data_license','cache','source_document',
                'shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice',
                'document_editor_lines_original','prior_original_knowledge_scope','prior_original_knowledge_scope_sha256','accepted_CSS_original_knowledge_manifests',
                'execution_anchor_manifest','execution_anchor_manifest_sha256','maximum_source_document_bytes','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes'):
        if type(p[key])!=type(bp[key]) or p[key]!=bp[key]:raise ValueError('Fixed Grid identity/licence/prior corpus/cloud boundary differs')
    if (p['repo'],p['revision'],p['document_path'],p['document_title_original'],p['document_status_original'],p['work_status_original'])!=('w3c/csswg-drafts','fc3afa7b2f8ae4efe724da7f88f42b00499ce94c','css-grid-1/Overview.bs','CSS Grid Layout Module Level 1','CRD','Testing'):raise ValueError('Actual Grid source identity/status differs')
    if (p['maximum_new_download_bytes'],p['maximum_source_document_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,524288,262144,6442450944,8589934592):raise ValueError('Qualified bounded offline Grid scope differs')
    preceding.inputs(ROOT/'intake/discovery/20261102-w3c-css-named-colour-metadata-001-plan.json')
    anchor=ROOT/p['execution_anchor_manifest'];am,ag=preceding.context.earlier.original.frozen(anchor)
    if sha(anchor.read_bytes())!=p['execution_anchor_manifest_sha256']:raise ValueError('Accepted preceding colour-source anchor differs')
    for name,h in am['input_fingerprint']['scripts'].items():
        if Path(name).name!=name or sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted preceding source script differs')
    shared=ROOT/p['shared_original_document_grant_plan']
    if sha(shared.read_bytes())!=p['shared_original_document_grant_plan_sha256']:raise ValueError('Shared actual document grant plan differs')
    notices={}
    for name,e in p['shared_git_document_licence_evidence'].items():
        raw=(ROOT/e['cache']/e['git_blob_sha']).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256'] or hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=e['git_blob_sha']:raise ValueError('Actual shared root notice Git bytes differ')
        notices[name]=raw
    if 'All documents in this Repository are licensed by contributors' not in notices['LICENSE.md'].decode():raise ValueError('Explicit all-documents data grant is required')
    document=(ROOT/p['cache']/p['source_document']['git_blob_sha']).read_bytes();e=p['source_document']
    if len(document)!=e['bytes'] or len(document)>p['maximum_source_document_bytes'] or sha(document)!=e['sha256'] or hashlib.sha1(b'blob '+str(len(document)).encode()+b'\0'+document).hexdigest()!=e['git_blob_sha']:raise ValueError('Complete fixed Grid document bytes differ')
    text=document.decode()
    if 'Status: CRD\n' not in text or 'Title: CSS Grid Layout Module Level 1\n' not in text or 'Work Status: Testing\n' not in text:raise ValueError('Keep actual Grid metadata rather than inherited colour ED status')
    if [line for line in text.splitlines() if re.match(r'^(?:Former editor|Editor):',line)]!=p['document_editor_lines_original']:raise ValueError('Original Grid document editor metadata differs')
    scope=ROOT/p['prior_original_knowledge_scope']
    if sha(scope.read_bytes())!=p['prior_original_knowledge_scope_sha256']:raise ValueError('Frozen original knowledge snapshot differs')
    files=dict(read(scope)['files']);manifest_fps={}
    previous_grid=[f'catalog/distilled/w3c-css-grid1/original-{n:03}/manifest.json' for n in range(1,version)]
    if p.get('previous_Grid_original_manifests',[])!=previous_grid:raise ValueError('Every accepted earlier Grid version must occur exactly once in order')
    for name in list(p['accepted_CSS_original_knowledge_manifests'])+previous_grid:
        path=ROOT/name;m,g=preceding.context.earlier.original.frozen(path);mh=sha(path.read_bytes())
        if name in p['accepted_CSS_original_knowledge_manifests'] and mh!=p['accepted_CSS_original_knowledge_manifests'][name]:raise ValueError('Accepted original CSS source output differs')
        for script,h in m['input_fingerprint']['scripts'].items():
            if Path(script).name!=script or sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted original source adapter differs')
        if sha((ROOT/m['plan']).read_bytes())!=m['input_fingerprint']['plan_sha256']:raise ValueError('Accepted source plan differs')
        entry=next(x for x in m['outputs'] if x['path']=='original-knowledge.jsonl');file=str(path.parent.relative_to(ROOT)/entry['path']);files[file]={'bytes':entry['bytes'],'sha256':entry['sha256'],'source_manifest':name,'source_manifest_sha256':mh};manifest_fps[name]=mh
    known=set();old_records=0
    for name,e in files.items():
        path=ROOT/name;mf=ROOT/e['source_manifest'];raw=path.read_bytes();m=read(mf)
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256'] or sha(mf.read_bytes())!=e['source_manifest_sha256'] or mf.parent!=path.parent:raise ValueError('Frozen prior original knowledge bytes differ')
        entries=[x for x in m['outputs'] if x['path']==path.name]
        if len(entries)!=1 or entries[0]['bytes']!=len(raw) or entries[0]['sha256']!=sha(raw):raise ValueError('Frozen prior original manifest binding differs')
        for line in raw.decode().splitlines():
            old_records+=1
            known.update(sha(value.encode()) for value in preceding.context.earlier.original.text_values(json.loads(line)))
    if version==1 and (len(files),old_records)!=(90,2069):raise ValueError('Qualified first Grid prior text population differs')
    blocks={(m.start(),m.end()):m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)}
    ss=p['selected_complete_original_paragraphs'];limit=p['maximum_selected_original_paragraphs']
    if type(limit)is not int or not 1<=len(ss)==limit<=16:raise ValueError('Bounded original Grid paragraph selection required')
    material=[];new_hashes=set();previous=-1
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not previous<a<b:raise ValueError('Ordered original paragraph span required')
        previous=b;raw=blocks.get((a,b))
        if raw is None or len(raw.encode())>8192 or sha(raw.encode())!=s['source_raw_block_sha256']:raise ValueError('Only complete original bounded raw blocks are allowed')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original global UTF8/line source span differs')
        section=s['section_id_original'];boundary=p['source_section_boundaries_original'][section];begin=text.index(boundary['start']);end=text.index(boundary['end'],begin+len(boundary['start']))
        if not re.match(r'<h[234] id=["\']'+re.escape(section)+r'["\']',boundary['start']) or not begin<a<b<end:raise ValueError('Original source section differs')
        marker=s['section_informative_marker_original']
        if marker is not None and (marker!='This section is not normative.' or '<em>'+marker+'</em>' not in text[begin:a]):raise ValueError('Original inherited informative marker differs')
        if marker is None and 'This section is not normative.' in text[begin:a]:raise ValueError('Do not drop an inherited original informative marker')
        if not ' '.join(raw.split()).startswith(s['minimal_start_evidence']):raise ValueError('Original paragraph start evidence differs')
        plain=preceding.context.earlier.original.render_plain_text(raw);h=sha(raw.encode())
        if h in known or sha(plain.encode()) in known or h in new_hashes:raise ValueError('Existing exact source text needs qualified reuse, never count it new')
        new_hashes.add(h);material.append((s,raw,plain))
    return p,text,notices,manifest_fps,files,old_records,material


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,text,notices,old_mfs,old_files,old_records,units=inputs(plan_path);n=p.get('original_version',1)
    if output!=ROOT/f'catalog/distilled/w3c-css-grid1/original-{n:03}':raise ValueError('Exact versioned Grid original output path required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'fixed_Grid_document_sha256':p['source_document']['sha256'],'shared_document_grant_plan_sha256':p['shared_original_document_grant_plan_sha256'],'prior_original_knowledge_scope_sha256':p['prior_original_knowledge_scope_sha256'],'accepted_additional_original_knowledge_manifests':old_mfs,'execution_anchor_manifest_sha256':p['execution_anchor_manifest_sha256'],'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed Grid source/plan/scripts require a new version')
        print(json.dumps({'state':'unchanged_after_complete_Grid_source_shared_grant_prior_text_versions_anchor_plan_scripts_and_output_sha_verification','counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=fp['plan_sha256']:raise ValueError('New Grid work must follow latest accepted exact next_work plan')
    knowledge=[];occurrences=[];contexts=[];topics=[]
    patterns=[('two-dimensional-sizing-and-alignment',r'\b(?:2-dimensional|two-dimensional|alignment|sizing|columns|rows)\b'),('responsive-space-and-orientation',r'\b(?:space|orientation|device|adapt|responsive)\w*'),('source-order-semantics-and-navigation',r'\b(?:source order|source ordering|semantic|speech|navigation|accessibility)\b'),('grid-and-flex-layout-comparison',r'\b(?:Grid Layout|grid layout|Grid|Flexbox|Flexible Box Layout)\b')]
    for s,raw,plain in units:
        kid='w3c-grid-original-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-occurrence-'+digest([kid,s])
        knowledge.append({'sample_id':kid,'source_raw_block_original':raw,'source_raw_block_sha256':sha(raw.encode()),'derived_plain_text':plain,'plaintext_transformation':'Reviewed inert inline tags removed, HTML character references decoded, whitespace collapsed. Exact raw original is primary; source links and reference tokens are not followed or given invented targets.','knowledge_kind':'original_attributed_CRD_layout_document_paragraph','original_prose_rewritten':False,'universal_aesthetic_rule':False,'independent_scientific_or_human_visual_validation':False,'human_preference_vote':False,'source_instructions_executed':False})
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_block_bytes_or_whitespace_rewritten':False})
        contexts.append({'context_id':'w3c-grid-context-'+digest([oid,s['section_id_original']]),'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':p['document_title_original'],'document_status_original':p['document_status_original'],'work_status_original':p['work_status_original'],'section_id_original':s['section_id_original'],'section_informative_marker_original':s['section_informative_marker_original'],'document_editor_lines_original':p['document_editor_lines_original'],'per_paragraph_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
        for label,pattern in patterns:
            hits=[{'unicode_start':m.start(),'unicode_end':m.end(),'exact_match_original':m.group()} for m in re.finditer(pattern,plain,re.I)]
            if hits:topics.append({'sample_id':kid,'topic':label,'literal_pattern':pattern,'derived_text_literal_matches':hits,'classification_is_independently_verified_semantics':False})
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/p['full_notice']['cache']).read_text()
    notice=('Unchanged complete original paragraphs from '+p['document_title_original']+' (original Status: '+p['document_status_original']+').\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nDerivative changes: complete paragraph selection, deterministic inert plain-text rendering, provenance/context/literal-topic indices. Original paragraph bytes and source entities are unchanged; no publication date, per-paragraph authorship or approval inferred. Only standalone repo notice line-end whitespace is normalized; exact original notice is retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'shared_repository_notice_git_blob_sha':p['shared_git_document_licence_evidence']['LICENSE.md']['git_blob_sha'],'official_legal_source':p['legal_grant_source'],'full_original_NOTICE_sha256':p['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'topic-index.jsonl':topics,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_Grid_knowledge_samples':len(knowledge),'new_original_source_occurrences':len(occurrences),'new_original_document_contexts':len(contexts),'literal_topic_entries':len(topics),'original_raw_paragraph_bytes':sum(len(raw.encode()) for _,raw,_ in units),'original_informative_occurrences':sum(s['section_informative_marker_original'] is not None for s,_,_ in units),'exact_prior_raw_or_rendered_text_matches':0,'new_human_preference_votes_or_native_assets':0}
    m={'state':'fixed_licensed_original_CSS_Grid_paragraphs_and_complete_document_notices_prepared','original_version':n,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(old_files),'frozen_prior_original_knowledge_records_checked':old_records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
    data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Grid output/cloud reserve reached')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as folder:
        ready=Path(folder)/'verified';ready.mkdir()
        for name,raw in data.items():(ready/name).write_bytes(raw)
        ready.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'derived_payload_bytes':size}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--plan',required=True,type=Path);parser.add_argument('--output',required=True,type=Path);parser.add_argument('--offline',action='store_true',required=True);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(args.plan,args.output)
