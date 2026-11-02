#!/usr/bin/env python3
"""Independent bounded Grid ordered passage/context/prefix/prior-corpus/NOTICE audit."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_grid_sizing as prior
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
FIRST_PLAN='intake/discovery/20261102-w3c-css-grid1-container-baselines-001-plan.json'
FIRST_SHA='05b67b1e51882c2594d917d377935ce1956f0429b94b2f524f4332883cd771fc'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def digest(v):return grid.digest(v)
def output_name(n):return 'catalog/distilled/w3c-css-grid1/'+('container-baselines-001' if n==1 else f'ordered-{n:03}')


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified
    if str(mf) in verified:return verified[str(mf)]
    m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];ppath=ROOT/m['plan'];p=read(ppath);n=m['ordered_passage_version']
    assert type(n)is int and 1<=n<=8 and p.get('ordered_passage_version',p.get('container_baselines_version'))==n and sha(ppath.read_bytes())==fp['plan_sha256']
    assert sha((ROOT/FIRST_PLAN).read_bytes())==FIRST_SHA;first=read(ROOT/FIRST_PLAN)
    if n==1:assert fp['plan_sha256']==FIRST_SHA
    for key in ('repo','revision','document_path','source_document','data_license','frozen_sizing_passage_plan','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes'):assert type(p[key])==type(first[key]) and p[key]==first[key]
    assert m['state']=='qualified_complete_original_Grid_ordered_passage_and_all_context_prepared'
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','ordered-member-relations.jsonl','following-context-relations.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_sizing_passage_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    scripts={'distill_w3c_css_grid_ordered.py','distill_w3c_css_grid_sizing.py','distill_w3c_css_grid_painting_note.py','distill_w3c_css_grid_token_paragraph.py','distill_w3c_css_grid_structured.py','distill_w3c_css_grid_occurrence_reuse.py','distill_w3c_css_grid_original.py','distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    assert set(fp['scripts'])==scripts
    for script,h in fp['scripts'].items():assert Path(script).name==script and sha((ROOT/'scripts'/script).read_bytes())==h
    base,scope,anchor=[p[k] for k in ('frozen_sizing_passage_plan','source_scope_qualification','execution_anchor_manifest')]
    for e,key in [(base,'frozen_sizing_passage_plan_sha256'),(scope,'qualified_source_scope_sha256'),(anchor,'execution_anchor_manifest_sha256')]:assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[key]
    bm_path=ROOT/first['execution_anchor_manifest']['path'];bm,bg=grid.preceding.frozen(bm_path)
    if 'Grid_ordered_sizing_base' not in verified:verified['Grid_ordered_sizing_base']=prior.validate(bm_path.parent,verified)
    assert sha(bm_path.read_bytes())==first['execution_anchor_manifest']['sha256'] and bm['plan']==base['path'] and bm['input_fingerprint']['plan_sha256']==base['sha256']
    sizing=read(ROOT/base['path']);painting=read(ROOT/sizing['frozen_painting_note_plan']['path']);token=read(ROOT/painting['frozen_token_paragraph_plan']['path']);structured=read(ROOT/token['frozen_structured_plan']['path']);bp=read(ROOT/structured['frozen_document_plan']['path'])
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    previous=[output_name(v)+'/manifest.json' for v in range(1,n)];assert p.get('previous_ordered_manifests',[])==previous
    assert anchor['path']==(previous[-1] if previous else first['execution_anchor_manifest']['path'])
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==m['plan'] and parent['next_work']['plan_sha256']==fp['plan_sha256']
    files=dict(read(ROOT/bp['prior_original_knowledge_scope'])['files']);mfs=dict(bm['input_fingerprint']['accepted_original_manifests']);mfs[str(bm_path.relative_to(ROOT))]=sha(bm_path.read_bytes())
    for name in previous:
        path=ROOT/name;validate(path.parent,verified);mfs[name]=sha(path.read_bytes())
    assert fp['accepted_original_manifests']==mfs
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=grid.preceding.frozen(path);e=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];entries=[x for x in read(oldmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'));oldrows=FIRST.checked_jsonl(path,e);records+=len(oldrows)
        for row in oldrows:known.update(sha(s.encode()) for s in FIRST.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==100+n and records==m['frozen_prior_original_knowledge_records_checked']==2131+n
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();assert len(doc)==328096 and sha(doc)==p['source_document']['sha256'] and hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==p['source_document']['git_blob_sha']
    s=p['selected_complete_original_passage'];a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and 0<a<b<=len(text);raw=text[a:b]
    assert len(raw.encode())<=16384 and sha(raw.encode())==s['source_raw_passage_sha256'] and text[a-2:a]=='\n\n' and text[b:b+2]=='\n\n'
    assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
    blocks=[];position=a
    for part in re.split(r'(\n{2,})',raw):
        if part and not part.startswith('\n\n'):blocks.append((position,position+len(part),part))
        position+=len(part)
    assert position==b and type(s['source_blank_line_block_count'])is int and 3<=len(blocks)==s['source_blank_line_block_count']<=24
    expected_blocks=[{'unicode_start':lo,'unicode_end':hi,'source_start_line':text.count('\n',0,lo)+1,'source_end_line':text.count('\n',0,hi)+1,'source_raw_block_sha256':sha(block.encode())} for lo,hi,block in blocks];assert s['source_complete_blocks']==expected_blocks
    heading=list(re.finditer(r'<h[234]\b[^>]*>.*?</h[234]>',text[:a],re.S))[-1];assert (heading.start(),heading.end(),heading.group())==(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) and re.search(r'\bid=[\'\"]'+re.escape(s['section_id_original'])+r'[\'\"]',heading.group()) and s['section_informative_marker_original'] is None
    comments=list(re.finditer(r'<!--.*?-->',text,re.S));assert len(comments)==34 and not any(c.start()<b and a<c.end() for c in comments)
    q=read(ROOT/scope['path']);old=q['previous_scope'];assert sha((ROOT/old['path']).read_bytes())==old['sha256'];held=read(ROOT/old['path'])['remaining_held_source_blocks_not_materialized'];assert q['selected_complete_original_passage']==s and q['remaining_held_source_blocks_not_materialized']==held and len(held)==3 and type(q['resolved_old_held_blocks'])is int and q['resolved_old_held_blocks']==0
    for h in held:assert h['in_original_source_HTML_comment'] is True and sha(text[h['unicode_start']:h['unicode_end']].encode())==h['source_raw_block_sha256'] and any(lo<=h['unicode_start']<h['unicode_end']<=hi for lo,hi in [(c.start(),c.end()) for c in comments])
    # Derive authored list starts from source lines, independently of selectors.
    numbered=[];cursor=a
    for line in raw.splitlines(keepends=True):
        match=re.match(r'^\t([1-8])\.\s+',line)
        if match:numbered.append((int(match.group(1)),cursor))
        cursor+=len(line)
    selectors=s['original_ordered_Bikeshed_list_members'];count=s['original_ordered_member_count'];assert type(count)is int and 1<=count==len(selectors)==len(numbered)<=8 and [x[0] for x in numbered]==list(range(1,count+1))
    starts={lo for lo,_,_ in blocks};ends={hi for _,hi,_ in blocks};assert numbered[0][1] in starts and numbered[0][1]>a
    members=[];last=None
    for i,selector in enumerate(selectors,1):
        lo,hi=selector['unicode_start'],selector['unicode_end'];assert type(selector['ordinal_original'])is int and selector['ordinal_original']==i and (i,lo)==numbered[i-1] and lo in starts and hi in ends
        if last is not None:assert text[last:lo]=='\n\n'
        body=text[lo:hi];assert sha(body.encode())==selector['source_raw_block_sha256'] and (text.count('\n',0,lo)+1,text.count('\n',0,hi)+1)==(selector['source_start_line'],selector['source_end_line']);members.append((selector,body,FIRST.independent_plain(body)));last=hi
    following=[(lo,hi,body,FIRST.independent_plain(body)) for lo,hi,body in blocks if lo>last];assert type(s['retained_after_list_blocks'])is int and len(following)==s['retained_after_list_blocks'];lead=FIRST.independent_plain(text[a:numbered[0][1]]);derived=' '.join([lead,*[u[2] for u in members],*[u[3] for u in following]])
    assert sha(raw.encode()) not in known and sha(derived.encode()) not in known
    kid='w3c-grid-structured-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-structured-occurrence-'+digest([kid,s]);cid='w3c-grid-structured-context-'+digest([oid,s['section_id_original']])
    assert g['original-knowledge.jsonl']==[{'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_plain_text':derived,'derived_original_lead_plain_text':lead,'literal_ordered_member_texts_in_source_order':[u[2] for u in members],'complete_following_source_block_plain_texts':[u[3] for u in following],'knowledge_kind':'complete_original_attributed_CRD_layout_ordered_passage_with_all_following_context','source_member_order_is_original_numbering':True,'members_or_context_blocks_are_independent_training_samples':False,'original_prose_rewritten':False,'source_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    assert g['source-occurrences.jsonl']==[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_passage_bytes_or_whitespace_rewritten':False}]
    assert g['document-contexts.jsonl']==[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'per_passage_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    relations=[];context_blocks=[]
    for selector,body,body_plain in members:
        lo,hi=selector['unicode_start'],selector['unicode_end'];relations.append({'relation_id':'w3c-grid-ordered-member-'+digest([kid,selector['ordinal_original'],lo,hi]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_original':selector['ordinal_original'],'source_raw_member_original':body,'source_raw_member_sha256':sha(body.encode()),'derived_original_member_plain_text':body_plain,'source_unicode_start':lo,'source_unicode_end':hi,'source_utf8_byte_start':len(text[:lo].encode()),'source_utf8_byte_end':len(text[:hi].encode()),'source_member_is_independent_training_sample':False,'source_ordering_or_instructions_executed':False})
    for index,(lo,hi,body,body_plain) in enumerate(following,1):context_blocks.append({'relation_id':'w3c-grid-following-context-'+digest([kid,index,lo,hi]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_after_ordered_list':index,'source_raw_context_block_original':body,'source_raw_context_block_sha256':sha(body.encode()),'derived_original_context_plain_text':body_plain,'source_unicode_start':lo,'source_unicode_end':hi,'source_utf8_byte_start':len(text[:lo].encode()),'source_utf8_byte_end':len(text[:hi].encode()),'source_context_block_is_independent_training_sample':False})
    assert g['ordered-member-relations.jsonl']==relations and g['following-context-relations.jsonl']==context_blocks
    e=bp['shared_git_document_licence_evidence']['LICENSE.md'];original_notice=(ROOT/e['cache']/e['git_blob_sha']).read_text();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(original_notice.encode())==e['sha256'] and sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original Grid ordered source passage and all following context blocks.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: exact whole passage selection, inert inline/plain-text rendering and literal ordered-member/context-source relations. All source ordering, branches, exceptions, references, entities and raw blocks retained; source instructions not executed, no approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice and g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    counts={'new_unique_complete_original_Grid_source_passages':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'source_blank_line_blocks':s['source_blank_line_block_count'],'original_ordered_member_relations':len(members),'complete_following_context_block_relations':len(following),'new_independent_member_or_context_samples':0,'source_raw_passage_bytes':len(raw.encode()),'resolved_old_held_source_blocks':0,'remaining_inactive_commented_source_blocks':3,'exact_prior_raw_or_rendered_passage_matches':0};assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for key in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[key])is int and m[key]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed' and sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    report={'state':'independent_complete_Grid_original_ordered_passage_authored_members_all_following_context_prefix_source_scope_prior_corpus_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'earlier_ordered_versions_independently_audited':n-1,'all_complete_original_ordered_members_and_following_source_context_verified':True,'remaining_three_inactive_commented_proposals_preserved':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in ['validate_w3c_css_grid_sizing.py','validate_w3c_css_grid_painting_note.py','validate_w3c_css_grid_token_paragraph.py','validate_w3c_css_grid_structured.py','validate_w3c_css_grid_occurrence_reuse.py','validate_w3c_css_grid_original.py','validate_w3c_css_named_colour.py','validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}
    verified[str(mf)]=report;return report


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted audit bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
