#!/usr/bin/env python3
"""One qualified original Grid paragraph with an inert single-angle Bikeshed token."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_grid_structured as prior

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-grid1-content-distribution-token-001-plan.json'
PLAN_SHA='4cd3bbe0ffe65940c23e0bcefbdbc495ff1e30dbce7f629f7321bd865b2a2280'
OUTPUT='catalog/distilled/w3c-css-grid1/content-distribution-token-001'
TOKEN="''<content-distribution>/stretch''"
REPEAT='unchanged_after_complete_Grid_content_distribution_literal_token_paragraph_caveat_prior_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_grid_token_paragraph.py',*prior.SCRIPTS]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return prior.code(v)
def digest(v):return sha(code(v).encode())[:24]


def render_literal_token(raw):
    if raw.count(TOKEN)!=1 or raw.count('<content-distribution>')!=1:raise ValueError('Only the one exact quoted Bikeshed token is qualified')
    derived=prior.plain(raw.replace('<content-distribution>','&lt;content-distribution&gt;'))
    if derived.count(TOKEN)!=1:raise ValueError('Do not strip or reinterpret the literal original token')
    return derived


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified Grid token-paragraph plan required')
    p=read(plan_path);sp=p['frozen_structured_plan'];anchor=p['execution_anchor_manifest'];scope=p['source_scope_qualification']
    for e in (sp,anchor,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen structured plan, source scope or execution anchor differs')
    oldp,bp,notices,mfs,files,_,_,_,_,_=prior.inputs(ROOT/sp['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Fixed original document identity/data grant differs')
    am,ag=prior.prior.grid.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=sp['path'] or am['input_fingerprint']['plan_sha256']!=sp['sha256']:raise ValueError('Accepted complete unordered-list source output required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    entry=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');file=str(Path(anchor['path']).parent/entry['path']);files[file]={'bytes':entry['bytes'],'sha256':entry['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256']
    known=set();records=0
    for name,e in files.items():
        raw=(ROOT/name).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Prior original text differs')
        for line in raw.decode().splitlines():records+=1;known.update(sha(s.encode()) for s in prior.prior.grid.preceding.context.earlier.original.text_values(json.loads(line)))
    if (len(files),records)!=(98,2129):raise ValueError('Every original prior knowledge file/version is required exactly once')
    text=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text();s=p['selected_complete_original_paragraph'];a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
    if (a,b)!=(152095,152490) or sha(raw.encode())!=s['source_raw_block_sha256'] or sha(raw.encode())!='9cfe84ffc789339e11a43f449145913977b194115ec30a154ec8f700c7ffe8a0':raise ValueError('Only the exact whole original content-distribution paragraph qualifies')
    if text[a-2:a]!='\n\n' or text[b:b+2]!='\n\n' or '\n\n' in raw:raise ValueError('Complete blank-line source paragraph required')
    if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original global UTF8/line boundaries differ')
    heading=list(re.finditer(r'<h3\b[^>]*>.*?</h3>',text[:a],re.S))[-1]
    if (heading.start(),heading.end(),heading.group())!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or s['section_id_original']!='grid-align' or s['section_informative_marker_original'] is not None:raise ValueError('Original nearest heading/null marker required')
    if any(m.start()<b and a<m.end() for m in re.finditer(r'<!--[\s\S]*?-->',text)):raise ValueError('Commented source is excluded')
    if s['literal_Bikeshed_token_original']!=TOKEN or (raw.index(TOKEN),raw.index(TOKEN)+len(TOKEN))!=(s['literal_token_unicode_start_in_original_block'],s['literal_token_unicode_end_in_original_block']):raise ValueError('Exact original token and local source span required')
    if not raw.endswith('any such additional spacing between those tracks must be suppressed.'):raise ValueError('Full fragmented-track suppression exception required')
    q=read(ROOT/scope['path']);old=q['previous_scope'];oq=read(ROOT/old['path'])
    if sha((ROOT/old['path']).read_bytes())!=old['sha256'] or q['selected_complete_original_paragraph']!=s:raise ValueError('Exact previous source-scope binding required')
    qualified=[h for h in oq['remaining_held_source_blocks_not_materialized'] if (h['unicode_start'],h['unicode_end'])==(a,b)];remaining=[h for h in oq['remaining_held_source_blocks_not_materialized'] if h not in qualified]
    if len(qualified)!=1 or q['qualified_one_original_held_block']!=qualified[0] or len(remaining)!=12 or q['remaining_held_source_blocks_not_materialized']!=remaining:raise ValueError('Resolve only the one exact source hold')
    derived=render_literal_token(raw)
    if sha(raw.encode()) in known or sha(derived.encode()) in known:raise ValueError('Prior exact raw or rendered original cannot be counted new')
    return p,bp,notices,mfs,files,records,s,raw,derived


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,s,raw,derived=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded token-paragraph output required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_structured_plan_sha256':p['frozen_structured_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=prior.prior.grid.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/qualification/plan/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New token work must follow latest accepted exact plan')
    kid='w3c-grid-original-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-occurrence-'+digest([kid,s]);cid='w3c-grid-context-'+digest([oid,s['section_id_original']])
    k=[{'sample_id':kid,'source_raw_block_original':raw,'source_raw_block_sha256':sha(raw.encode()),'derived_plain_text':derived,'plaintext_transformation':'Only the exact quoted Bikeshed content-distribution token is temporarily entity-escaped for inert inline rendering; its original visible token is retained unchanged. Other reviewed inline tags removed, character references decoded, whitespace collapsed. Exact raw original remains primary.','knowledge_kind':'original_attributed_CRD_layout_document_paragraph','original_prose_rewritten':False,'universal_aesthetic_rule':False,'independent_scientific_or_human_visual_validation':False,'human_preference_vote':False,'source_instructions_executed':False}]
    o=[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_block_bytes_or_whitespace_rewritten':False}]
    c=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'per_paragraph_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    a=s['unicode_start']+s['literal_token_unicode_start_in_original_block'];b=s['unicode_start']+s['literal_token_unicode_end_in_original_block'];doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text()
    refs=[{'relation_id':'w3c-grid-literal-token-'+digest([kid,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'source_literal_token_original':TOKEN,'source_unicode_start':a,'source_unicode_end':b,'source_utf8_byte_start':len(doc[:a].encode()),'source_utf8_byte_end':len(doc[:b].encode()),'derived_literal_token_unicode_start':derived.index(TOKEN),'derived_literal_token_unicode_end':derived.index(TOKEN)+len(TOKEN),'token_interpreted_as_HTML_or_executed':False,'token_reference_target_resolved':False}]
    original=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full official original NOTICE differs')
    notice=('Unchanged complete original Grid content-distribution paragraph and fragmentation caveat.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: complete paragraph selection, bounded inert inline rendering preserving the literal Bikeshed token, token/source-context indices. Raw bytes and all conditions retained; no HTML execution, reference resolution, approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':k,'source-occurrences.jsonl':o,'document-contexts.jsonl':c,'literal-token-relations.jsonl':refs,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_Grid_knowledge_samples':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'literal_Bikeshed_token_preservation_relations':1,'original_raw_paragraph_bytes':len(raw.encode()),'resolved_exact_source_held_blocks':1,'remaining_held_source_blocks':12,'exact_prior_raw_or_rendered_text_matches':0}
    m={'state':'qualified_complete_original_Grid_content_distribution_literal_token_paragraph_prepared','token_paragraph_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
