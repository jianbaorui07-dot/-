#!/usr/bin/env python3
"""Complete original Grid painting order and its actual p.note, bounded offline."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_grid_token_paragraph as prior

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-grid1-painting-note-001-plan.json'
PLAN_SHA='55c50bdad667cc2291106f1475c98a1d514ab1a16ba1cf49b84431a031b1db1b'
OUTPUT='catalog/distilled/w3c-css-grid1/painting-note-001'
REPEAT='unchanged_after_complete_Grid_painting_order_actual_note_source_scope_prior_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_grid_painting_note.py',*prior.SCRIPTS]
NOTE="<p class='note'>"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return prior.code(v)
def digest(v):return sha(code(v).encode())[:24]


def parse_passage(raw):
    parts=raw.split('\n\n')
    if len(parts)!=2 or parts[1].count(NOTE)!=1 or not parts[1].lstrip().startswith(NOTE) or '</p>' in raw or '<div' in raw:raise ValueError('Both complete actual blocks and original omitted p end tag required')
    main,note=parts;note_body=note[note.index(NOTE)+len(NOTE):]
    main_text=prior.prior.plain(main);note_text=prior.prior.plain(note_body)
    if not main_text.startswith('Grid items can overlap') or not main_text.endswith('control the z-axis order of grid items.'):raise ValueError('Complete original painting-order paragraph required')
    if not note_text.startswith('Note: Descendants that are positioned outside a grid item') or not note_text.endswith('any stacking context established by the grid item.'):raise ValueError('Complete actual outside-descendant stacking caveat required')
    return main_text,note_text


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified Grid painting-note plan required')
    p=read(plan_path);tp=p['frozen_token_paragraph_plan'];anchor=p['execution_anchor_manifest'];scope=p['source_scope_qualification']
    for e in (tp,anchor,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen prior plan, source qualification or execution anchor differs')
    oldp,bp,notices,mfs,files,_,_,_,_=prior.inputs(ROOT/tp['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Fixed source identity and document data grant differ')
    am,ag=prior.prior.prior.grid.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=tp['path'] or am['input_fingerprint']['plan_sha256']!=tp['sha256']:raise ValueError('Accepted token-paragraph output required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known=set();records=0
    for name,e in files.items():
        raw=(ROOT/name).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Prior original source text differs')
        for line in raw.decode().splitlines():records+=1;known.update(sha(s.encode()) for s in prior.prior.prior.grid.preceding.context.earlier.original.text_values(json.loads(line)))
    if (len(files),records)!=(99,2130):raise ValueError('Every prior original knowledge file is required exactly once')
    text=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text();s=p['selected_complete_original_passage'];a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
    if (a,b)!=(48391,49176) or sha(raw.encode())!=s['source_raw_passage_sha256'] or text[a-2:a]!='\n\n' or not text[b:].startswith('\n\n\t<div class="example">'):raise ValueError('Exact two full blocks ending before the example required')
    if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Exact global UTF8/line spans required')
    h=list(re.finditer(r'<h3\b[^>]*>.*?</h3>',text[:a],re.S))[-1]
    if (h.start(),h.end(),h.group())!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or s['section_id_original']!='z-order' or s['section_informative_marker_original'] is not None or s['original_note_opening_tag']!=NOTE or s['original_note_explicit_closing_tag_omitted'] is not True:raise ValueError('Keep actual z-order heading, null marker and omitted p closing tag')
    if any(c.start()<b and a<c.end() for c in re.finditer(r'<!--[\s\S]*?-->',text)):raise ValueError('Commented source is excluded')
    q=read(ROOT/scope['path']);old=q['previous_scope'];oq=read(ROOT/old['path'])
    if sha((ROOT/old['path']).read_bytes())!=old['sha256'] or q['selected_complete_original_passage']!=s:raise ValueError('Exact original held-source scope required')
    selected=[h for h in oq['remaining_held_source_blocks_not_materialized'] if a<=h['unicode_start']<h['unicode_end']<=b];remaining=[h for h in oq['remaining_held_source_blocks_not_materialized'] if h not in selected]
    if len(selected)!=2 or q['qualified_two_original_held_blocks']!=selected or q['remaining_held_source_blocks_not_materialized']!=remaining or len(remaining)!=10 or s['main_original_block']!=selected[0] or s['note_original_block']!=selected[1]:raise ValueError('Resolve only the two exact whole painting/note source blocks')
    for h in selected:
        if sha(text[h['unicode_start']:h['unicode_end']].encode())!=h['source_raw_block_sha256']:raise ValueError('Original full block bytes differ')
    main,note=parse_passage(raw)
    if sha(raw.encode()) in known or sha((main+' '+note).encode()) in known:raise ValueError('Existing whole source passage cannot be counted new')
    return p,bp,notices,mfs,files,records,s,raw,main,note


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,s,raw,main,note=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded painting-note output required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_token_paragraph_plan_sha256':p['frozen_token_paragraph_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=prior.prior.prior.grid.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/qualification/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New painting-note work must follow latest accepted exact plan')
    kid='w3c-grid-structured-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-structured-occurrence-'+digest([kid,s]);cid='w3c-grid-structured-context-'+digest([oid,s['section_id_original']])
    k=[{'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_plain_text':main+' '+note,'derived_original_main_paragraph_plain_text':main,'derived_actual_note_plain_text':note,'original_note_opening_tag':NOTE,'original_note_explicit_closing_tag_omitted':True,'knowledge_kind':'complete_original_attributed_CRD_layout_painting_order_with_actual_note','note_is_independent_training_sample':False,'original_prose_rewritten':False,'source_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    o=[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_passage_bytes_or_whitespace_rewritten':False}]
    c=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'per_passage_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    ns=s['note_original_block'];doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text();a,b=ns['unicode_start'],ns['unicode_end']
    relations=[{'relation_id':'w3c-grid-note-member-'+digest([kid,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'relation_kind':'actual_source_note_member_of_complete_passage','original_note_opening_tag':NOTE,'original_note_explicit_closing_tag_omitted':True,'source_note_block_original':doc[a:b],'source_note_block_sha256':sha(doc[a:b].encode()),'source_unicode_start':a,'source_unicode_end':b,'source_utf8_byte_start':len(doc[:a].encode()),'source_utf8_byte_end':len(doc[:b].encode()),'derived_actual_note_plain_text':note,'note_is_independent_training_sample':False,'original_source_closing_tag_inserted':False}]
    original=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged complete original Grid painting-order paragraph and actual descendant-stacking note.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: exact two-block passage selection, inert inline/plain-text rendering and actual note/source-context relation. Original p note markup and omitted explicit end tag retained; no following example, figures or code included, no approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':k,'source-occurrences.jsonl':o,'document-contexts.jsonl':c,'note-member-relations.jsonl':relations,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_complete_original_Grid_source_passages':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'source_blank_line_blocks':2,'actual_original_note_membership_relations':1,'new_independent_note_training_samples':0,'source_raw_passage_bytes':len(raw.encode()),'resolved_exact_source_held_blocks':2,'remaining_held_source_blocks':10,'exact_prior_raw_or_rendered_passage_matches':0}
    m={'state':'qualified_complete_original_Grid_painting_order_and_actual_note_passage_prepared','painting_note_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
