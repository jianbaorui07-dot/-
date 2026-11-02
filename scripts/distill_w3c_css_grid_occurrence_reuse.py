#!/usr/bin/env python3
"""One qualified Grid baseline text at two axes, with its actual cycle-note occurrence."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-grid1-baseline-occurrence-reuse-001-plan.json'
PLAN_SHA='aa1b366510e6f5dbdf72e7ed11269290de26e250895eaba06f2bb1fae94fa29c'
OUTPUT='catalog/distilled/w3c-css-grid1/baseline-occurrence-reuse-001'
REPEAT='unchanged_after_complete_Grid_baseline_source_both_axes_actual_note_prior_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_grid_occurrence_reuse.py',*grid.SCRIPTS]


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes())
def code(value):return grid.code(value)
def digest(value):return sha(code(value).encode())[:24]


def select_units(p,text,introductions):
    """Exact reviewed case only; no general duplicate or held-text exemption."""
    ss=p['selected_source_occurrences']
    spans=[(149439,149987),(149989,150116),(150469,151017)]
    hashes=['e5e2cff614e6712935dcfb11d2951b080155169dfa5b1382d90ec35a542a6372','21e95253c727c052d03aa8e0ff13fafd720af36b239bddecb0d790718f546cc2','e5e2cff614e6712935dcfb11d2951b080155169dfa5b1382d90ec35a542a6372']
    if len(ss)!=3:raise ValueError('All three actual qualified occurrences are required')
    blocks={(m.start(),m.end()):m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)}
    material=[]
    for i,s in enumerate(ss):
        a,b=s['unicode_start'],s['unicode_end'];axis=['row-align','row-align','column-align'][i]
        if type(a)is not int or type(b)is not int or (a,b)!=spans[i] or s['source_raw_block_sha256']!=hashes[i]:raise ValueError('Exact complete source spans and reviewed hashes required')
        raw=blocks.get((a,b))
        if raw is None or sha(raw.encode())!=hashes[i]:raise ValueError('Original complete source paragraph bytes differ')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original global UTF8 or line span differs')
        headings=list(re.finditer(r'<h3 id=[\'\"]([^\'\"]+)[\'\"]>\n[^\n]+</h3>',text[:a]));h=headings[-1]
        if (h.start(),h.end(),h.group(),h.group(1))!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original'],s['section_id_original']) or h.group(1)!=axis:raise ValueError('Keep actual nearest source axis heading')
        if s['section_informative_marker_original'] is not None or s['selected_raw_block_outside_source_HTML_comments'] is not True:raise ValueError('Original null marker and active source scope required')
        if any(m.start()<b and a<m.end() for m in re.finditer(r'<!--[\s\S]*?-->',text)):raise ValueError('Commented source is excluded')
        intro=introductions.get(s['accepted_axis_introduction_occurrence_id'])
        if intro is None or intro['source_selector_original']['source_start_line']!=[3607,3607,3636][i]:raise ValueError('Actual accepted axis introduction occurrence required')
        kind='complete_cycle_note' if i==1 else 'complete_baseline_fallback_paragraph'
        if s['original_kind']!=kind:raise ValueError('Only actual complete baseline paragraphs and actual inline note qualify')
        if i==1 and not raw.endswith('if a cycle exists, it exists.'):raise ValueError('Complete cycle caveat required')
        if i!=1 and (text.count(raw)!=2 or '<<flex>>' not in raw or not raw.endswith('in the relevant axis.')):raise ValueError('Both complete baseline occurrences and flex/indefinite-size exception required')
        material.append((s,raw,grid.preceding.context.earlier.original.render_plain_text(raw)))
    if material[0][1]!=material[2][1] or material[0][1]==material[1][1]:raise ValueError('Exactly two canonical texts across three positions required')
    return material


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified baseline occurrence plan required')
    p=read(plan_path);base=p['frozen_document_plan'];anchor=p['execution_anchor_manifest'];scope=p['source_scope_qualification']
    for e in (base,anchor,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Accepted plan, source qualification or execution anchor differs')
    bp,text,notices,mfs,files,old_records,_=grid.inputs(ROOT/base['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Fixed source/document data grant differs')
    am,ag=grid.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['input_fingerprint']['plan_sha256']!=base['sha256'] or am['plan']!=base['path'] or am['original_version']!=6:raise ValueError('Accepted sixth Grid output required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Frozen source adapter changed')
    entry=next(x for x in am['outputs'] if x['path']=='original-knowledge.jsonl')
    files[str(Path(anchor['path']).parent/entry['path'])]={'bytes':entry['bytes'],'sha256':entry['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256']
    known=set();records=0
    for name,e in files.items():
        raw=(ROOT/name).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Prior original knowledge bytes differ')
        for line in raw.decode().splitlines():
            records+=1;known.update(sha(s.encode()) for s in grid.preceding.context.earlier.original.text_values(json.loads(line)))
    if (len(files),records)!=(96,2126):raise ValueError('Every prior original file/version is required exactly once')
    q=read(ROOT/scope['path']);old=q['previous_scope']
    if sha((ROOT/old['path']).read_bytes())!=old['sha256']:raise ValueError('Immutable original held scope differs')
    oldq=read(ROOT/old['path']);ss=p['selected_source_occurrences'];spans={(s['unicode_start'],s['unicode_end']) for s in ss}
    remaining=[h for h in oldq['held_source_blocks_not_materialized'] if (h['unicode_start'],h['unicode_end']) not in spans]
    if q['qualified_exact_source_occurrences']!=ss or q['remaining_held_source_blocks_not_materialized']!=remaining or len(remaining)!=17 or len(oldq['held_source_blocks_not_materialized'])!=20:raise ValueError('Only this qualified three-occurrence hold resolution is allowed')
    units=select_units(p,text,{o['occurrence_id']:o for o in ag['source-occurrences.jsonl']})
    if any(sha(raw.encode()) in known or sha(plain.encode()) in known for _,raw,plain in units):raise ValueError('Existing canonical original text cannot be counted new')
    return p,bp,notices,mfs,files,records,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact versioned bounded occurrence-reuse output required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'fixed_document_plan_sha256':p['frozen_document_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{s:sha((ROOT/'scripts'/s).read_bytes()) for s in SCRIPTS}}
    if output.exists():
        m,_=grid.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/qualification/plan/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    handoff=read(ROOT/'catalog/handoff-20261026.json');current=read(ROOT/handoff['latest_iteration']);nxt=current['next_work']
    if handoff['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New work must follow the exact latest accepted plan')
    knowledge=[];occurrences=[];contexts=[];ids={}
    for s,raw,plain in units:
        h=sha(raw.encode());kid='w3c-grid-original-'+digest([p['repo'],p['revision'],p['document_path'],h]);oid='w3c-grid-occurrence-'+digest([kid,s])
        if h not in ids:
            ids[h]=kid;knowledge.append({'sample_id':kid,'source_raw_block_original':raw,'source_raw_block_sha256':h,'derived_plain_text':plain,'plaintext_transformation':'Reviewed inert inline tags removed, HTML character references decoded, whitespace collapsed. Exact raw original is primary; source links and reference tokens are not followed or given invented targets.','knowledge_kind':'original_attributed_CRD_layout_document_paragraph','original_prose_rewritten':False,'universal_aesthetic_rule':False,'independent_scientific_or_human_visual_validation':False,'human_preference_vote':False,'source_instructions_executed':False})
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_block_bytes_or_whitespace_rewritten':False})
        contexts.append({'context_id':'w3c-grid-context-'+digest([oid,s['section_id_original']]),'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'original_kind':s['original_kind'],'accepted_axis_introduction_occurrence_id':s['accepted_axis_introduction_occurrence_id'],'document_editor_lines_original':bp['document_editor_lines_original'],'cycle_note_not_invented_at_second_axis':True,'per_paragraph_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
    original=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full official original NOTICE differs')
    notice=('Unchanged complete original Grid baseline paragraphs and actual cycle note.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: exact paragraph selection, one canonical raw-text ID for two baseline source occurrences, inert plain text and original axis/context links. The cycle note retains only its actual source occurrence. No authorship or approval inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(s.rstrip() for s in original.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original,'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'official_legal_source':bp['legal_grant_source'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_Grid_knowledge_samples':2,'new_original_source_occurrences':3,'new_original_document_contexts':3,'duplicate_source_occurrences_reusing_canonical_text':1,'unique_original_raw_paragraph_bytes':sum(len(k['source_raw_block_original'].encode()) for k in knowledge),'source_occurrence_raw_bytes':sum(len(raw.encode()) for _,raw,_ in units),'baseline_source_axis_contexts':2,'actual_cycle_note_source_occurrences':1,'remaining_held_source_blocks':17,'exact_prior_raw_or_rendered_text_matches':0}
    m={'state':'qualified_original_Grid_baseline_two_axis_occurrences_and_actual_cycle_note_prepared','occurrence_reuse_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
    data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Bounded output or cloud reserve reached')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as folder:
        ready=Path(folder)/'verified';ready.mkdir()
        for name,raw in data.items():(ready/name).write_bytes(raw)
        ready.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'derived_payload_bytes':size}))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--plan',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--offline',action='store_true',required=True);a=ap.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.plan,a.output)
