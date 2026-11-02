#!/usr/bin/env python3
"""One complete active Fonts paragraph; exact inactive migration prefix is provenance."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_original as prior
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-language-override-context-001-plan.json'
PLAN_SHA='65da54f224d33d4b9a71b1d72bd760c21563d8921de9f667f948328bd0b63110'
OUTPUT='catalog/distilled/w3c-css-fonts4/language-override-context-001'
REPEAT='unchanged_after_complete_active_Fonts_override_original_paragraph_exact_inactive_comment_prefix_existing_context_refs_prior_corpus_grant_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_language_override.py',*prior.SCRIPTS]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact accepted language-override plan required')
    p=read(plan_path);base=p['frozen_Fonts_original_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen source scope/Fonts plan/anchor differs')
    bp,notices,mfs,files,records,n,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if n!=2 or am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted closing Fonts original002 required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source script differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=prior.prior.corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(120,2171) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All prior original corpus/actual fixed Fonts source required')
    if type(p['language_override_context_version'])is not int or p['language_override_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed narrow version and cloud boundaries required')
    q=read(ROOT/scope['path']);keys=('selected_complete_active_original_paragraph','source_blank_line_envelope','quarantined_inactive_migration_comment_prefix','related_existing_original_language_context_references')
    if any(q[k]!=p[k] for k in keys) or q['remaining_reviewed_cases_held_not_materialized']!=[read(ROOT/bp['source_scope_qualification']['path'])['next_reviewed_work_candidates_held_not_materialized'][1]] or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Full original scope and remaining optical case required')
    s=p['selected_complete_active_original_paragraph'];env=p['source_blank_line_envelope'];gap=p['quarantined_inactive_migration_comment_prefix'];a,z=s['unicode_start'],s['unicode_end'];ea,ez=env['unicode_start'],env['unicode_end'];raw=text[a:z];prefix=text[ea:a];whole=text[ea:ez]
    allblocks={(v.start(),v.end()) for v in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)}
    if (ea,ez) not in allblocks or ez!=z or not ea<a<z or sha(whole.encode())!=env['source_raw_envelope_sha256'] or prefix!='\t<!-- previously in level 3, now moved to Level 4 -->\n' or gap['source_inactive_comment_original']!='<!-- previously in level 3, now moved to Level 4 -->':raise ValueError('Whole original blank-line envelope/exact inactive comment prefix required')
    if (gap['unicode_start'],gap['unicode_end'])!=(ea,a) or sha(prefix.encode())!=gap['source_raw_prefix_sha256'] or gap['training_prose'] is not False or gap['comment_promoted_to_active_original_knowledge'] is not False:raise ValueError('Inactive comment must stay outside training prose')
    for sel,start,end,key in [(s,a,z,'source_raw_segment_sha256'),(gap,ea,a,'source_raw_prefix_sha256'),(env,ea,ez,'source_raw_envelope_sha256')]:
        if sha(text[start:end].encode())!=sel[key] or (len(text[:start].encode()),len(text[:end].encode()),text.count('\n',0,start)+1,text.count('\n',0,end)+1)!=(sel['utf8_byte_start'],sel['utf8_byte_end'],sel['source_start_line'],sel['source_end_line']):raise ValueError('Exact source UTF8/line/raw spans required')
    chain=prior.headings.literal_heading_chain(text,a);h=chain[-1]
    if chain!=s['section_heading_chain_original'] or (h['source_unicode_start'],h['source_unicode_end'],h['source_heading_original'])!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or s['section_id_original']!='language-specific-support' or s['section_informative_marker_original'] is not None:raise ValueError('Actual complete language-specific heading chain required')
    if '\n\n' in raw or not raw.startswith('\tFor OpenType fonts, in some cases it may be necessary to explicitly\n') or not raw.endswith('purpose.') or '<!--' in raw:raise ValueError('One whole active original paragraph required')
    plain,events=prior.source.parse_unit(raw,a)
    if any(v not in plain for v in ('typographic conventions of another language','font does not explicitly support a given language','shares common typographic conventions',"'font-language-override!!property'")) or sha(raw.encode()) in known or sha(plain.encode()) in known:raise ValueError('Both complete override cases, property name and unique source prose required')
    covered=[]
    for name in mfs:
        om,og=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (om.get('source_repo'),om.get('source_revision'),om.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                old=row['source_selector_original'];covered.append((old['unicode_start'],old['unicode_end']))
    if len(covered)!=5 or any(lo<z and a<hi for lo,hi in covered):raise ValueError('All prior Fonts occurrences protected against overlap')
    refs=p['related_existing_original_language_context_references'];needles=['OpenType also supports language-specific glyph selection','If the content language of the element is known']
    if len(refs)!=2:raise ValueError('Both existing original language contexts required')
    for ref,needle in zip(refs,needles):
        rm,rg=original.preceding.context.earlier.original.frozen(ROOT/ref['manifest']);matches=[r for r in rg['original-knowledge.jsonl'] if r['sample_id']==ref['original_knowledge_sample_id']]
        if ref['manifest']!=anchor['path'] or ref['manifest_sha256']!=anchor['sha256'] or len(matches)!=1 or needle not in matches[0]['derived_plain_text'] or ref['copied_or_recounted_as_new_knowledge'] is not False:raise ValueError('Unchanged existing context reference SHA/ID/body required')
    return p,bp,notices,mfs,files,records,text,raw,plain,events


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,raw,plain,events=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded language-override output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_Fonts_original_plan_sha256':p['frozen_Fonts_original_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted handoff plan required')
    s=p['selected_complete_active_original_paragraph'];gap=p['quarantined_inactive_migration_comment_prefix'];env=p['source_blank_line_envelope'];kid='w3c-fonts4-active-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-fonts4-override-occurrence-'+digest([kid,s]);cid='w3c-fonts4-override-context-'+digest([oid,s['section_id_original']])
    knowledge=[{'sample_id':kid,'source_raw_active_paragraph_original':raw,'source_raw_active_paragraph_sha256':sha(raw.encode()),'derived_plain_text':plain,'plaintext_transformation':'Entire active original paragraph selected after the exact quarantined inactive migration-comment prefix; inert literal inline tags removed, character references decoded, whitespace collapsed. Full active paragraph unchanged, no source comments, instructions, shaping or rendering executed.','knowledge_kind':'complete_original_active_language_override_paragraph_with_existing_context_references','original_prose_rewritten':False,'source_markup_or_instructions_executed':False,'inactive_migration_comment_is_active_or_training_knowledge':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'existing_context_references_are_independent_new_samples':False}]
    occurrences=[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_blank_line_envelope_original':env,'source_active_paragraph_bytes_or_whitespace_rewritten':False}]
    contexts=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'section_heading_chain_original':s['section_heading_chain_original'],'section_informative_marker_original':None,'per_unit_human_authorship_or_formal_approval_verified':False,'At_Risk_property_in_source_not_inferred_stable_or_approved':True,'synthetic_question_answer_or_preference_target_created':False}]
    gaps=[{'provenance_id':'w3c-fonts4-inactive-prefix-'+digest([kid,gap]),'knowledge_sample_id':kid,'source_occurrence_id':oid,**gap,'source_raw_prefix_original':text[gap['unicode_start']:gap['unicode_end']],'source_program_or_comment_instructions_executed':False}]
    refs=[{'relation_id':'w3c-fonts4-existing-context-'+digest([kid,index,ref]),'knowledge_sample_id':kid,**ref,'reference_is_new_human_vote_or_native_asset':False} for index,ref in enumerate(p['related_existing_original_language_context_references'],1)]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts active language-override paragraph.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: whole active original paragraph selected after an exact inactive migration-comment prefix quarantined solely as provenance; two existing original context references linked without copy/recount. Both override cases, raw bytes, full source headings and actual editor/At Risk metadata retained. No source program/style/test/font/image download, shaping or rendering. Only standalone repository notice line-end whitespace normalized; exact original notice stays in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Fonts_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'quarantined-inactive-comment-prefix.jsonl':gaps,'related-existing-source-contexts.jsonl':refs,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();counts={'new_unique_original_knowledge_units':1,'complete_active_original_paragraphs':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'inactive_migration_comments_not_active_or_training_knowledge':1,'related_existing_source_references_not_new_samples':2,'source_raw_active_paragraph_bytes':len(raw.encode()),'source_envelope_bytes':env['utf8_byte_end']-env['utf8_byte_start'],'new_independent_comment_or_reference_samples':0}
    m={'state':'complete_active_Fonts_language_override_original_paragraph_exact_inactive_comment_quarantine_and_existing_contexts_prepared','language_override_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'inactive_comment_payload_outside_training_prose':'quarantined-inactive-comment-prefix.jsonl','frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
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
