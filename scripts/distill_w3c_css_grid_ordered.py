#!/usr/bin/env python3
"""Versioned bounded original Grid ordered passages with complete following context."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_grid_sizing as prior
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
FIRST_PLAN='intake/discovery/20261102-w3c-css-grid1-container-baselines-001-plan.json'
FIRST_SHA='05b67b1e51882c2594d917d377935ce1956f0429b94b2f524f4332883cd771fc'
REPEAT='unchanged_after_complete_Grid_ordered_source_members_all_following_context_prior_versions_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_grid_ordered.py',*prior.SCRIPTS]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]
def plain(raw):return original.preceding.context.earlier.original.render_plain_text(raw)
def output_name(n):return 'catalog/distilled/w3c-css-grid1/'+('container-baselines-001' if n==1 else f'ordered-{n:03}')


def materialize_units(p,text):
    s=p['selected_complete_original_passage'];a,b=s['unicode_start'],s['unicode_end']
    if type(a)is not int or type(b)is not int or not 0<a<b<=len(text):raise ValueError('Typed bounded source span required')
    raw=text[a:b]
    if len(raw.encode())>16384 or sha(raw.encode())!=s['source_raw_passage_sha256'] or text[a-2:a]!='\n\n' or text[b:b+2]!='\n\n':raise ValueError('Only full bounded original source blocks required')
    if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Exact original global UTF8/line boundaries required')
    blocks=[(a+m.start(),a+m.end(),m.group()) for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',raw)]
    if type(s['source_blank_line_block_count'])is not int or not 3<=len(blocks)==s['source_blank_line_block_count']<=24 or len(s['source_complete_blocks'])!=len(blocks):raise ValueError('All bounded source blocks required exactly once')
    for (lo,hi,block),e in zip(blocks,s['source_complete_blocks']):
        if (lo,hi,sha(block.encode()),text.count('\n',0,lo)+1,text.count('\n',0,hi)+1)!=(e['unicode_start'],e['unicode_end'],e['source_raw_block_sha256'],e['source_start_line'],e['source_end_line']):raise ValueError('Original complete block selector differs')
    members=s['original_ordered_Bikeshed_list_members'];count=s['original_ordered_member_count']
    if type(count)is not int or not 1<=len(members)==count<=8:raise ValueError('Bounded authored ordered source members required')
    starts={lo for lo,_,_ in blocks};ends={hi for _,hi,_ in blocks};first=members[0]['unicode_start'];last=members[-1]['unicode_end']
    if first not in starts or first<=a or last not in ends:raise ValueError('Full lead and whole ordered member source blocks required')
    lead=text[a:first];units=[];previous=None
    for i,member in enumerate(members,1):
        lo,hi=member['unicode_start'],member['unicode_end']
        if type(member['ordinal_original'])is not int or member['ordinal_original']!=i or lo not in starts or hi not in ends or not first<=lo<hi<=last or previous is not None and text[previous:lo]!='\n\n':raise ValueError('Every authored member must stay consecutive in original order')
        body=text[lo:hi];prefix=re.match(r'\t([1-8])\.\s+',body)
        if prefix is None or int(prefix.group(1))!=i or sha(body.encode())!=member['source_raw_block_sha256'] or (text.count('\n',0,lo)+1,text.count('\n',0,hi)+1)!=(member['source_start_line'],member['source_end_line']):raise ValueError('Exact complete original authored numbered member required')
        units.append((member,body,plain(body)));previous=hi
    following=[(lo,hi,block,plain(block)) for lo,hi,block in blocks if lo>last]
    if type(s['retained_after_list_blocks'])is not int or len(following)!=s['retained_after_list_blocks']:raise ValueError('All following source caveat/reference blocks required')
    # Reject unsupported blocks/tags rather than executing or flattening examples.
    lead_plain=plain(lead);derived=' '.join([lead_plain,*[u[2] for u in units],*[u[3] for u in following]])
    heading=list(re.finditer(r'<h[234]\b[^>]*>.*?</h[234]>',text[:a],re.S))[-1]
    if (heading.start(),heading.end(),heading.group())!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or not re.search(r'\bid=[\'\"]'+re.escape(s['section_id_original'])+r'[\'\"]',heading.group()) or s['section_informative_marker_original'] is not None:raise ValueError('Actual nearest source heading/null marker required')
    if any(c.start()<b and a<c.end() for c in re.finditer(r'<!--[\s\S]*?-->',text)):raise ValueError('Commented source proposals are excluded')
    return s,raw,lead_plain,units,following,derived


def inputs(plan_path):
    p=read(plan_path);n=p.get('ordered_passage_version',p.get('container_baselines_version'))
    if type(n)is not int or not 1<=n<=8:raise ValueError('Typed bounded ordered passage version required')
    if sha((ROOT/FIRST_PLAN).read_bytes())!=FIRST_SHA or n==1 and sha(plan_path.read_bytes())!=FIRST_SHA:raise ValueError('Exact accepted first ordered Grid plan required')
    first=read(ROOT/FIRST_PLAN)
    for key in ('repo','revision','document_path','source_document','data_license','frozen_sizing_passage_plan','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes'):
        if type(p[key])!=type(first[key]) or p[key]!=first[key]:raise ValueError('Fixed original source/grant/cloud boundary differs')
    base=p['frozen_sizing_passage_plan'];scope=p['source_scope_qualification']
    for e in (base,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen sizing plan or source qualification differs')
    _,bp,notices,mfs,files,_,_,_,_,_,_,_,_,_=prior.inputs(ROOT/base['path'])
    versions=[output_name(v)+'/manifest.json' for v in range(1,n)]
    if p.get('previous_ordered_manifests',[])!=versions:raise ValueError('Every earlier ordered passage version required exactly once in order')
    for name in [first['execution_anchor_manifest']['path'],*versions]:
        path=ROOT/name;m,g=original.preceding.context.earlier.original.frozen(path);mh=sha(path.read_bytes())
        if name==first['execution_anchor_manifest']['path'] and mh!=first['execution_anchor_manifest']['sha256']:raise ValueError('Accepted sizing base output differs')
        if sha((ROOT/m['plan']).read_bytes())!=m['input_fingerprint']['plan_sha256']:raise ValueError('Accepted original source plan differs')
        for script,h in m['input_fingerprint']['scripts'].items():
            if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted original adapter differs')
        e=next(e for e in m['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':mh};mfs[name]=mh
    anchor=p['execution_anchor_manifest'];expected=versions[-1] if versions else first['execution_anchor_manifest']['path']
    if anchor['path']!=expected or sha((ROOT/expected).read_bytes())!=anchor['sha256']:raise ValueError('Immediate accepted execution anchor required')
    known=set();records=0
    for name,e in files.items():
        data=(ROOT/name).read_bytes()
        if len(data)!=e['bytes'] or sha(data)!=e['sha256']:raise ValueError('Prior source text differs')
        for line in data.decode().splitlines():records+=1;known.update(sha(s.encode()) for s in original.preceding.context.earlier.original.text_values(json.loads(line)))
    if (len(files),records)!=(100+n,2131+n):raise ValueError('Every prior original file and one complete passage per version required')
    text=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text();q=read(ROOT/scope['path']);old=q['previous_scope']
    if sha((ROOT/old['path']).read_bytes())!=old['sha256'] or q['selected_complete_original_passage']!=p['selected_complete_original_passage']:raise ValueError('Exact qualified source selection required')
    held=read(ROOT/old['path'])['remaining_held_source_blocks_not_materialized']
    if q['remaining_held_source_blocks_not_materialized']!=held or len(held)!=3 or not all(h['in_original_source_HTML_comment'] for h in held) or q['resolved_old_held_blocks']!=0:raise ValueError('All three inactive commented source holds remain excluded')
    material=materialize_units(p,text)
    if sha(material[1].encode()) in known or sha(material[-1].encode()) in known:raise ValueError('Prior exact original raw or rendered text cannot be counted new')
    return p,bp,notices,mfs,files,records,n,material


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,n,material=inputs(plan_path);s,raw,lead,members,following,derived=material
    if output!=ROOT/output_name(n):raise ValueError('Exact versioned ordered Grid output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_sizing_passage_plan_sha256':p['frozen_sizing_passage_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/qualification/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=fp['plan_sha256']:raise ValueError('New ordered work must follow latest accepted exact plan')
    kid='w3c-grid-structured-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-structured-occurrence-'+digest([kid,s]);cid='w3c-grid-structured-context-'+digest([oid,s['section_id_original']])
    k=[{'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_plain_text':derived,'derived_original_lead_plain_text':lead,'literal_ordered_member_texts_in_source_order':[u[2] for u in members],'complete_following_source_block_plain_texts':[u[3] for u in following],'knowledge_kind':'complete_original_attributed_CRD_layout_ordered_passage_with_all_following_context','source_member_order_is_original_numbering':True,'members_or_context_blocks_are_independent_training_samples':False,'original_prose_rewritten':False,'source_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    o=[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_passage_bytes_or_whitespace_rewritten':False}]
    c=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'per_passage_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    text=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text();relations=[];context_blocks=[]
    for selector,body,body_plain in members:
        a,b=selector['unicode_start'],selector['unicode_end'];relations.append({'relation_id':'w3c-grid-ordered-member-'+digest([kid,selector['ordinal_original'],a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_original':selector['ordinal_original'],'source_raw_member_original':body,'source_raw_member_sha256':sha(body.encode()),'derived_original_member_plain_text':body_plain,'source_unicode_start':a,'source_unicode_end':b,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_member_is_independent_training_sample':False,'source_ordering_or_instructions_executed':False})
    for index,(a,b,body,body_plain) in enumerate(following,1):context_blocks.append({'relation_id':'w3c-grid-following-context-'+digest([kid,index,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_after_ordered_list':index,'source_raw_context_block_original':body,'source_raw_context_block_sha256':sha(body.encode()),'derived_original_context_plain_text':body_plain,'source_unicode_start':a,'source_unicode_end':b,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_context_block_is_independent_training_sample':False})
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged complete original Grid ordered source passage and all following context blocks.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: exact whole passage selection, inert inline/plain-text rendering and literal ordered-member/context-source relations. All source ordering, branches, exceptions, references, entities and raw blocks retained; source instructions not executed, no approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':k,'source-occurrences.jsonl':o,'document-contexts.jsonl':c,'ordered-member-relations.jsonl':relations,'following-context-relations.jsonl':context_blocks,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_complete_original_Grid_source_passages':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'source_blank_line_blocks':s['source_blank_line_block_count'],'original_ordered_member_relations':len(members),'complete_following_context_block_relations':len(following),'new_independent_member_or_context_samples':0,'source_raw_passage_bytes':len(raw.encode()),'resolved_old_held_source_blocks':0,'remaining_inactive_commented_source_blocks':3,'exact_prior_raw_or_rendered_passage_matches':0}
    m={'state':'qualified_complete_original_Grid_ordered_passage_and_all_context_prepared','ordered_passage_version':n,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
