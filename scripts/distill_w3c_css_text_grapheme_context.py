#!/usr/bin/env python3
"""One original grapheme knowledge association with two mandatory segments and an excluded WPT gap."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_text_original as prior
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-text3-grapheme-context-001-plan.json'
PLAN_SHA='7b8b2d2464e0c94f023f6cf5346e278dfbddc2b49b017c87ae0b80ab87fd01a5'
OUTPUT='catalog/distilled/w3c-css-text3/grapheme-context-001'
REPEAT='unchanged_after_complete_Text_grapheme_two_mandatory_segments_excluded_WPT_gap_prior_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_text_grapheme_context.py',*prior.SCRIPTS]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


def select_association(p,text):
    e=p['source_envelope'];a,b=e['unicode_start'],e['unicode_end']
    if (a,b)!=(16475,17273) or sha(text[a:b].encode())!=e['source_envelope_sha256'] or len(text[a:b].encode())!=e['source_envelope_bytes']:raise ValueError('Exact full grapheme source envelope required')
    segments=p['selected_original_segments'];gap=p['excluded_original_metadata_gap']
    if len(segments)!=2 or [(s['source_start_line'],s['source_end_line']) for s in segments]!=[(431,442),(449,449)]:raise ValueError('Both mandatory complete definition and scope-caveat segments required')
    blocks={(m.start(),m.end()):m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};material=[]
    for i,s in enumerate(segments):
        lo,hi=s['unicode_start'],s['unicode_end'];raw=blocks.get((lo,hi));role=['original_definition_and_tailoring_conditions','mandatory_original_scope_caveat'][i]
        if raw is None or sha(raw.encode())!=s['source_raw_segment_sha256'] or s['role_in_association']!=role:raise ValueError('Exact mandatory original full source block and role required')
        if (len(text[:lo].encode()),len(text[:hi].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,lo)+1,text.count('\n',0,hi)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Exact global segment UTF8/line spans required')
        plain,events=prior.parse_unit(raw,lo);material.append((s,raw,plain))
    if segments[0]['unicode_start']!=a or segments[-1]['unicode_end']!=b or (gap['unicode_start'],gap['unicode_end'])!=(segments[0]['unicode_end'],segments[1]['unicode_start']):raise ValueError('Exact mapped noncontiguous source segment gap required')
    gap_raw=text[gap['unicode_start']:gap['unicode_end']];wpt=text[gap['WPT_block_unicode_start']:gap['WPT_block_unicode_end']]
    if sha(gap_raw.encode())!=gap['source_gap_sha256'] or sha(wpt.encode())!=gap['WPT_block_sha256'] or gap_raw!='\n\n'+wpt+'\n\n' or not wpt.startswith('\t<wpt>') or not wpt.endswith('</wpt>'):raise ValueError('Only the exact intervening original WPT metadata gap is excluded')
    refs=['line-breaking/line-breaking-013.html','line-breaking/line-breaking-014.html']
    if gap['WPT_file_references_as_inert_metadata']!=refs or [line.strip() for line in wpt.splitlines()[1:-1]]!=refs or gap['included_in_training_prose'] is not False or gap['WPT_files_downloaded_or_executed'] is not False:raise ValueError('Original WPT references remain excluded inert metadata')
    if 'extended grapheme cluster' not in material[0][2] or 'not legacy grapheme cluster' not in material[0][2] or not material[0][2].endswith('depending on the operation as needed.'):raise ValueError('Complete original extended/legacy/tailoring/operation conditions required')
    if material[1][2]!='Note: The rules for such tailorings are out of scope for CSS.':raise ValueError('Mandatory full original scope caveat required')
    return material,gap_raw


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified grapheme context association plan required')
    p=read(plan_path);base=p['frozen_typography_plan'];anchor=p['execution_anchor_manifest'];scope=p['source_scope_qualification']
    for e in (base,anchor,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen prior plan, exact source qualification or execution anchor differs')
    bp,notices,mfs,files,_,_,text,_=prior.inputs(ROOT/base['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Fixed Text source identity/data licence differs')
    am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted current Text original output required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known=set();records=0
    for name,e in files.items():
        raw=(ROOT/name).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Prior original source text differs')
        for line in raw.decode().splitlines():records+=1;known.update(sha(s.encode()) for s in original.preceding.context.earlier.original.text_values(json.loads(line)))
    if (len(files),records)!=(105,2139):raise ValueError('Every prior original knowledge file/version required exactly once')
    q=read(ROOT/scope['path']);old=q['previous_qualification'];oq=read(ROOT/old['path'])
    if sha((ROOT/old['path']).read_bytes())!=old['sha256'] or q['source_envelope']!=p['source_envelope'] or q['selected_original_segments']!=p['selected_original_segments'] or q['excluded_original_metadata_gap']!=p['excluded_original_metadata_gap']:raise ValueError('Exact qualified source association/gap required')
    if q['resolved_original_held_case']!=oq['held_source_cases_not_materialized'][0] or q['remaining_held_source_cases_not_materialized']!=oq['held_source_cases_not_materialized'][1:] or len(q['remaining_held_source_cases_not_materialized'])!=1:raise ValueError('Resolve only exact grapheme/caveat held source case')
    units,gap_raw=select_association(p,text)
    if any(sha(raw.encode()) in known or sha(plain.encode()) in known for s,raw,plain in units):raise ValueError('Prior exact source segment cannot be counted new')
    return p,bp,notices,mfs,files,records,text,units,gap_raw


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units,gap_raw=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded grapheme context output required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_typography_plan_sha256':p['frozen_typography_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/qualification/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New grapheme association work must follow latest accepted exact plan')
    hashes=[sha(raw.encode()) for s,raw,plain in units];kid='w3c-text3-associated-'+digest([p['repo'],p['revision'],p['document_path'],hashes]);cid='w3c-text3-associated-context-'+digest([kid,p['source_envelope']]);gapid='w3c-text3-excluded-gap-'+digest([kid,p['excluded_original_metadata_gap']])
    segment_ids=['w3c-text3-associated-segment-'+digest([kid,s]) for s,raw,plain in units]
    knowledge=[{'sample_id':kid,'knowledge_kind':'complete_original_grapheme_definition_and_scope_caveat_from_two_exact_source_segments','original_source_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode())} for s,raw,plain in units],'derived_original_definition_plain_text':units[0][2],'mandatory_original_scope_caveat_plain_text':units[1][2],'derived_training_prose':'\n\n'.join(plain for s,raw,plain in units),'plaintext_transformation':'Two mandatory exact source segments rendered inertly and joined with a labelled paragraph break; intervening WPT metadata is excluded and separately mapped. The source segments are not contiguous. No original words rewritten, external reference resolved or source instruction executed.','original_source_segments_are_contiguous':False,'both_original_segments_mandatory':True,'excluded_metadata_gap_id':gapid,'source_segment_ids_in_original_order':segment_ids,'original_prose_rewritten':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'source_markup_or_instructions_executed':False}]
    occurrences=[];relations=[]
    for index,(s,raw,plain) in enumerate(units):
        sid=segment_ids[index];oid='w3c-text3-associated-occurrence-'+digest([sid,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_segment_id':sid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_segment_bytes_or_whitespace_rewritten':False});relations.append({'relation_id':sid,'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_in_original_source':index+1,'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_original_segment_plain_text':plain,'source_selector_original':s,'segment_is_independent_training_sample':False,'segment_is_mandatory_for_complete_knowledge_unit':True})
    contexts=[{'context_id':cid,'original_knowledge_sample_id':kid,'source_segment_occurrence_ids':[o['occurrence_id'] for o in occurrences],'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'document_editor_lines_original':bp['document_editor_lines_original'],'source_envelope_original':p['source_envelope'],'original_source_segments_are_contiguous':False,'excluded_metadata_gap_id':gapid,'per_unit_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    gaps=[{'gap_id':gapid,'knowledge_sample_id':kid,'source_envelope_original':p['source_envelope'],'source_metadata_gap_original_selector':p['excluded_original_metadata_gap'],'source_gap_original_as_inert_metadata':gap_raw,'source_gap_sha256':sha(gap_raw.encode()),'included_in_training_prose':False,'source_gap_is_knowledge_sample':False,'WPT_files_downloaded_or_executed':False}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged original CSS Text grapheme definition and mandatory scope caveat from two noncontiguous source segments.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: ED; Work Status: Testing.\nDerivative changes: exact mandatory segment selection, inert plain text and explicit source-envelope/segment/WPT-gap provenance. Intervening WPT metadata stays outside training prose; no contiguous-source quotation, external target, approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Text_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'Unicode_UAX29_or_native_asset_permissions_inferred':False,'source_WPT_code_contact_or_link_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':relations,'excluded-source-metadata.jsonl':gaps,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_segments':2,'new_original_source_segment_occurrences':2,'new_original_document_association_contexts':1,'excluded_inert_WPT_metadata_gaps':1,'source_envelope_bytes':p['source_envelope']['source_envelope_bytes'],'included_original_segment_bytes':sum(len(raw.encode()) for s,raw,plain in units),'new_independent_segment_or_gap_samples':0,'exact_prior_raw_or_rendered_segment_matches':0}
    m={'state':'qualified_original_Text_grapheme_definition_scope_caveat_association_and_excluded_WPT_gap_prepared','grapheme_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'training_prose_payload_files':['original-knowledge.jsonl'],'provenance_metadata_payload_not_independent_training_samples':['source-occurrences.jsonl','document-contexts.jsonl','mandatory-segment-relations.jsonl','excluded-source-metadata.jsonl','license-context.jsonl'],'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
