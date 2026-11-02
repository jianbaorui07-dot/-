#!/usr/bin/env python3
"""Bounded complete Text paragraph associations with mandatory context and inert gaps."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_text_increment as prior
import distill_w3c_css_text_original as text_source
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
FIRST_PLAN='intake/discovery/20261102-w3c-css-text3-source-association-001-plan.json'
FIRST_SHA='417142b740f2576f54bb550644bdb39f0871c150d67cd455607322812e635404'
REPEAT='unchanged_after_complete_Text_mandatory_paragraph_association_exact_inert_gaps_all_prior_versions_corpus_source_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_text_source_association.py',*prior.SCRIPTS]
FIXED=('schema','repo','revision','document_path','source_document','data_license','frozen_original_increment_plan','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]
def output_name(n):return f'catalog/distilled/w3c-css-text3/source-association-{n:03}'


def literal_heading_chain(text,end):
    chain=[]
    for h in re.finditer(r'^<h([2-6])\b[^>]*>.*?</h\1>',text[:end],re.M|re.S):
        level=int(h.group(1));chain=[v for v in chain if v['source_heading_level']<level];chain.append({'source_heading_level':level,'source_heading_original':h.group(),'source_unicode_start':h.start(),'source_unicode_end':h.end()})
    return chain


def association_units(text,p,known,covered):
    segments=p['selected_original_segments'];gaps=p['excluded_source_gaps'];q=read(ROOT/p['source_scope_qualification']['path'])
    if any(q[k]!=p[k] for k in ('selected_original_segments','excluded_source_gaps','source_envelope')) or not 2<=len(segments)<=8 or len(gaps)!=len(segments)-1:raise ValueError('Exact complete mandatory-segment and gap qualification required')
    blocks={(m.start(),m.end()):m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};excluded=list(re.finditer(r'<!--.*?-->|<(style|script|pre|wpt|figure|xmp)\b[^>]*>.*?</\1>',text,re.I|re.S));units=[];roles=set();last=-1
    for s in segments:
        a,b=s['unicode_start'],s['unicode_end'];role=s['role_in_association']
        if type(a)is not int or type(b)is not int or not last<a<b or (a,b) not in blocks or type(role)is not str or not role or role in roles or s['source_blank_line_blocks']!=1:raise ValueError('Ordered complete original paragraphs and distinct qualified roles required')
        last=b;roles.add(role);raw=blocks[a,b]
        if any(lo<b and a<hi for lo,hi in covered):raise ValueError('Existing Text source subrange requires separate non-new reuse qualification')
        if len(raw.encode())>8192 or sha(raw.encode())!=s['source_raw_segment_sha256'] or any(x.start()<b and a<x.end() for x in excluded):raise ValueError('Complete unchanged source prose outside code/WPT/figures required')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Exact global original UTF8/line span required')
        h=literal_heading_chain(text,a)[-1]
        if h['source_heading_level'] not in (2,3,4) or (h['source_unicode_start'],h['source_unicode_end'],h['source_heading_original'])!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or not re.search(r'\bid=[\'\"]'+re.escape(s['section_id_original'])+r'[\'\"]',h['source_heading_original']) or s['section_informative_marker_original'] is not None:raise ValueError('Actual complete h2/h3/h4 heading and null marker required')
        derived,events=text_source.parse_unit(raw,a)
        if sha(raw.encode()) in known or sha(derived.encode()) in known:raise ValueError('Existing original segment or note cannot be counted as new knowledge')
        units.append((s,raw,derived,events))
    if len({s['section_heading_original'] for s,_,_,_ in units})!=1:raise ValueError('One association must retain the same actual source heading')
    gap_info=[]
    for left,right,g in zip(segments,segments[1:],gaps):
        a,b=left['unicode_end'],right['unicode_start'];raw=text[a:b]
        if (g['unicode_start'],g['unicode_end'])!=(a,b) or sha(raw.encode())!=g['source_gap_raw_sha256'] or (len(text[:a].encode()),len(text[:b].encode()))!=(g['utf8_byte_start'],g['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(g['source_start_line'],g['source_end_line']):raise ValueError('Every complete source gap must be mapped exactly')
        if g['gap_kind']=='complete_original_WPT_metadata_excluded_from_training_prose':
            if not re.fullmatch(r'\s*<wpt\b[^>]*>[\s\S]*?</wpt>\s*',raw) or len(re.findall(r'<wpt\b',raw))!=1 or raw.count('</wpt>')!=1 or '<!--' in raw:raise ValueError('Only one complete inert WPT container may be excluded')
        elif g['gap_kind']=='original_blank_line_separator':
            if not re.fullmatch(r'[ \t\r\n]+',raw):raise ValueError('Whitespace gap cannot omit original prose')
        else:raise ValueError('Unqualified source omission or example gap excluded')
        if g['training_prose'] is not False or g['WPT_files_downloaded_or_executed'] is not False:raise ValueError('Source gaps are inert provenance, never training prose or executed files')
        gap_info.append((g,raw))
    a,b=segments[0]['unicode_start'],segments[-1]['unicode_end'];e=p['source_envelope'];raw=text[a:b]
    if (e['unicode_start'],e['unicode_end'])!=(a,b) or sha(raw.encode())!=e['source_envelope_raw_sha256'] or (len(text[:a].encode()),len(text[:b].encode()))!=(e['utf8_byte_start'],e['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(e['source_start_line'],e['source_end_line']) or len(raw.encode())>16384:raise ValueError('Complete bounded original source envelope required')
    derived=' '.join(unit[2] for unit in units)
    if sha(derived.encode()) in known:raise ValueError('Existing complete original association cannot be counted new')
    pre=p['preflight_not_yet_materialized']
    if (pre['unique_original_knowledge_associations'],pre['mandatory_original_segments'],pre['original_source_occurrences'],pre['original_document_contexts'],pre['excluded_WPT_metadata_gaps_not_training_samples'],pre['included_original_segment_bytes'],pre['source_envelope_bytes'])!=(1,len(units),len(units),1,sum(g['gap_kind'].startswith('complete_original_WPT') for g,_ in gap_info),sum(len(raw.encode()) for _,raw,_,_ in units),len(text[a:b].encode())):raise ValueError('Exact qualified association counts required')
    return units,gap_info,derived


def inputs(plan_path):
    p=read(plan_path);n=p['source_association_version']
    if type(n)is not int or not 1<=n<=8:raise ValueError('Typed bounded Text source-association version required')
    if sha((ROOT/FIRST_PLAN).read_bytes())!=FIRST_SHA or n==1 and sha(plan_path.read_bytes())!=FIRST_SHA:raise ValueError('Exact first Text source-association plan required')
    first=read(ROOT/FIRST_PLAN)
    if any(type(p[k])!=type(first[k]) or p[k]!=first[k] for k in FIXED):raise ValueError('Fixed original corpus/source/grant/cloud boundary differs')
    for key in ('frozen_original_increment_plan','source_scope_qualification','execution_anchor_manifest'):
        e=p[key]
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen increment/qualification/anchor differs')
    _,bp,notices,mfs,files,_,_,text,_=prior.inputs(ROOT/p['frozen_original_increment_plan']['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Actual fixed Text source and explicit document grant required')
    previous=[output_name(v)+'/manifest.json' for v in range(1,n)]
    if p.get('previous_source_association_manifests',[])!=previous:raise ValueError('Every previous source association required exactly once in order')
    for name in [first['execution_anchor_manifest']['path'],*previous]:
        path=ROOT/name;m,_=original.preceding.context.earlier.original.frozen(path);mh=sha(path.read_bytes())
        if name==first['execution_anchor_manifest']['path'] and (mh!=first['execution_anchor_manifest']['sha256'] or m['plan']!=p['frozen_original_increment_plan']['path']):raise ValueError('Exact accepted closing Text increment required')
        if sha((ROOT/m['plan']).read_bytes())!=m['input_fingerprint']['plan_sha256']:raise ValueError('Accepted source plan differs')
        for script,h in m['input_fingerprint']['scripts'].items():
            if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted adapter differs')
        e=next(e for e in m['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':mh};mfs[name]=mh
    expected=previous[-1] if previous else first['execution_anchor_manifest']['path'];anchor=p['execution_anchor_manifest']
    if anchor['path']!=expected or sha((ROOT/expected).read_bytes())!=anchor['sha256']:raise ValueError('Immediate accepted source association anchor required')
    known,records=prior.verify_complete_corpus(files);pre=p['preflight_not_yet_materialized']
    if (len(files),records)!=(110+n,2159+n-1) or (len(files),records)!=(pre['existing_original_knowledge_files_checked'],pre['existing_original_knowledge_records_checked']):raise ValueError('All closing Text increments/original corpus/association versions required')
    covered=[]
    for name in mfs:
        om,og=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (om.get('source_repo'),om.get('source_revision'),om.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    units,gaps,derived=association_units(text,p,known,covered)
    return p,bp,notices,mfs,files,records,n,text,units,gaps,derived


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,n,text,units,gaps,derived=inputs(plan_path)
    if output!=ROOT/output_name(n):raise ValueError('Exact bounded source-association output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_original_increment_plan_sha256':p['frozen_original_increment_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/corpus/plan/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=fp['plan_sha256']:raise ValueError('New association must follow latest accepted exact plan')
    kid='w3c-text3-context-association-'+digest([p['repo'],p['revision'],p['document_path'],[sha(raw.encode()) for _,raw,_,_ in units]]);cid='w3c-text3-context-association-context-'+digest([kid,p['source_envelope']]);noncontiguous=any(g['gap_kind'].startswith('complete_original_WPT') for g,_ in gaps)
    labelled=[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_segment_plain_text':plain} for s,raw,plain,_ in units]
    knowledge=[{'sample_id':kid,'knowledge_kind':'complete_original_Text_source_paragraph_association_with_all_mandatory_context','all_original_segments_mandatory':True,'source_segments_original':labelled,'derived_plain_text':derived,'derived_text_is_assembled_from_labelled_source_segments_not_a_continuous_literal_quote':True,'source_segments_noncontiguous_due_to_excluded_WPT_metadata':noncontiguous,'source_envelope':p['source_envelope'],'source_segment_or_note_is_independent_training_sample':False,'source_WPT_or_reference_instructions_executed':False,'original_prose_rewritten':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    occurrences=[];relations=[]
    for index,(s,raw,plain,events) in enumerate(units,1):
        sid='w3c-text3-context-segment-'+digest([kid,index,s]);oid='w3c-text3-context-occurrence-'+digest([sid,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_segment_id':sid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_segment_bytes_or_whitespace_rewritten':False})
        relations.append({'relation_id':'w3c-text3-mandatory-context-'+digest([kid,sid]),'knowledge_sample_id':kid,'source_segment_id':sid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_in_source_association':index,'role_in_association':s['role_in_association'],'original_segment_mandatory':True,'source_raw_segment_sha256':sha(raw.encode()),'source_unicode_start':s['unicode_start'],'source_unicode_end':s['unicode_end'],'source_utf8_byte_start':s['utf8_byte_start'],'source_utf8_byte_end':s['utf8_byte_end'],'literal_markup_events_as_inert_data':events,'segment_is_independent_training_sample':False})
    contexts=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_ids':[o['occurrence_id'] for o in occurrences],'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'document_editor_lines_original':bp['document_editor_lines_original'],'literal_source_heading_chain_original':literal_heading_chain(text,units[0][0]['unicode_start']),'section_informative_marker_original':None,'all_original_segments_mandatory':True,'source_gap_payload_is_training_prose':False,'per_association_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    gaprows=[{'gap_id':'w3c-text3-excluded-context-gap-'+digest([kid,g]),'knowledge_sample_id':kid,**g,'source_gap_raw_original_as_provenance_only':raw,'gap_payload_is_training_prose_or_new_sample':False} for g,raw in gaps]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged complete original CSS Text paragraphs associated with all mandatory context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: ED; Work Status: Testing.\nDerivative changes: complete paragraph selection, inert plain text and exact mandatory segment/source/heading/gap relations. Source segments are explicitly labelled and are not a fabricated continuous quote. Exact whitespace/WPT gaps remain provenance outside training prose; no source instructions, tests or external references executed or downloaded. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Text_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'Unicode_WPT_native_image_font_or_external_reference_permissions_inferred':False,'source_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-source-segment-relations.jsonl':relations,'excluded-source-metadata.jsonl':gaprows,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_segments':len(units),'new_original_source_occurrences':len(occurrences),'new_original_document_association_contexts':1,'mandatory_segment_relations':len(relations),'excluded_source_metadata_gaps_not_training_samples':len(gaps),'excluded_WPT_metadata_gaps':sum(g['gap_kind'].startswith('complete_original_WPT') for g,_ in gaps),'included_original_segment_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':len(text[p['source_envelope']['unicode_start']:p['source_envelope']['unicode_end']].encode()),'new_independent_segment_note_or_gap_samples':0,'exact_prior_raw_or_rendered_segment_or_association_matches':0}
    m={'state':'qualified_complete_original_Text_mandatory_source_paragraph_association_and_excluded_gap_provenance_prepared','source_association_version':n,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'source_gap_payload_file_outside_training_prose':'excluded-source-metadata.jsonl','frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
