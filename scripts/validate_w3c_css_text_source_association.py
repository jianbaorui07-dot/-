#!/usr/bin/env python3
"""Independent full Text source/mandatory-context/gap/corpus/version/NOTICE audit."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_text_increment as prior
import validate_w3c_css_text_original as text_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
FIRST_PLAN='intake/discovery/20261102-w3c-css-text3-source-association-001-plan.json'
FIRST_SHA='417142b740f2576f54bb550644bdb39f0871c150d67cd455607322812e635404'
FIXED=('schema','repo','revision','document_path','source_document','data_license','frozen_original_increment_plan','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def digest(v):return grid.digest(v)
def output_name(n):return f'catalog/distilled/w3c-css-text3/source-association-{n:03}'


def independent_heading_chain(text,end):
    levels={}
    for h in re.finditer(r'(?m)^<h(?P<level>[2-6])\b[^>]*>[\s\S]*?</h(?P=level)>',text[:end]):
        level=int(h['level'])
        for k in list(levels):
            if k>=level:del levels[k]
        levels[level]={'source_heading_level':level,'source_heading_original':h.group(),'source_unicode_start':h.start(),'source_unicode_end':h.end()}
    return [levels[k] for k in sorted(levels)]


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified
    if str(mf) in verified:return verified[str(mf)]
    m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];ppath=ROOT/m['plan'];p=read(ppath);n=m['source_association_version']
    assert type(n)is int and 1<=n<=8 and type(p['source_association_version'])is int and p['source_association_version']==n and sha(ppath.read_bytes())==fp['plan_sha256']
    assert sha((ROOT/FIRST_PLAN).read_bytes())==FIRST_SHA;first=read(ROOT/FIRST_PLAN)
    if n==1:assert fp['plan_sha256']==FIRST_SHA and m['plan']==FIRST_PLAN
    assert all(type(p[k])==type(first[k]) and p[k]==first[k] for k in FIXED)
    assert m['state']=='qualified_complete_original_Text_mandatory_source_paragraph_association_and_excluded_gap_provenance_prepared'
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','mandatory-source-segment-relations.jsonl','excluded-source-metadata.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert m['training_prose_payload_files']==['original-knowledge.jsonl'] and m['source_gap_payload_file_outside_training_prose']=='excluded-source-metadata.jsonl'
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_original_increment_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,outkey in [('frozen_original_increment_plan','frozen_original_increment_plan_sha256'),('source_scope_qualification','qualified_source_scope_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[outkey]
    initial=first['execution_anchor_manifest'];av=prior.validate((ROOT/initial['path']).parent,verified);assert av['manifest_sha256']==initial['sha256'];am,ag=grid.preceding.frozen(ROOT/initial['path']);assert am['plan']==p['frozen_original_increment_plan']['path'] and am['input_fingerprint']['plan_sha256']==p['frozen_original_increment_plan']['sha256']
    bp=read(ROOT/text_source.FIRST_PLAN);assert sha((ROOT/text_source.FIRST_PLAN).read_bytes())==text_source.FIRST_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    scripts={'distill_w3c_css_text_source_association.py',*am['input_fingerprint']['scripts']};assert set(fp['scripts'])==scripts
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    anchor=p['execution_anchor_manifest'];previous=[output_name(v)+'/manifest.json' for v in range(1,n)];assert p.get('previous_source_association_manifests',[])==previous and anchor['path']==(previous[-1] if previous else initial['path'])
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==m['plan'] and parent['next_work']['plan_sha256']==fp['plan_sha256']
    original_increment_plan=read(ROOT/p['frozen_original_increment_plan']['path']);corpus=read(ROOT/original_increment_plan['frozen_original_knowledge_scope']['path']);files=dict(corpus['files']);assert len(files)==107 and corpus['original_knowledge_records']==2141
    mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[initial['path']]=initial['sha256']
    for name in previous:validate((ROOT/name).parent,verified);mfs[name]=sha((ROOT/name).read_bytes())
    assert fp['accepted_original_manifests']==mfs;covered=[]
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=grid.preceding.frozen(path);e=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
        if (pm.get('source_repo'),pm.get('source_revision'),pm.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in pg['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];entries=[x for x in read(oldmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'));oldrows=FIRST.checked_jsonl(path,e);records+=len(oldrows)
        for row in oldrows:known.update(sha(s.encode()) for s in FIRST.strings(row))
    pre=p['preflight_not_yet_materialized'];assert len(files)==m['frozen_prior_original_knowledge_files_checked']==pre['existing_original_knowledge_files_checked']==110+n and records==m['frozen_prior_original_knowledge_records_checked']==pre['existing_original_knowledge_records_checked']==2159+n-1
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();assert len(doc)==p['source_document']['bytes']==317103 and sha(doc)==p['source_document']['sha256'] and hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==p['source_document']['git_blob_sha']
    q=read(ROOT/p['source_scope_qualification']['path']);assert all(q[k]==p[k] for k in ('selected_original_segments','excluded_source_gaps','source_envelope'))
    if n==1:
        oldq=read(ROOT/q['previous_qualification']['path']);assert sha((ROOT/q['previous_qualification']['path']).read_bytes())==q['previous_qualification']['sha256'];held=oldq['reviewed_cases_held_for_separate_complete_source_associations_not_materialized'];assert q['resolved_original_held_case']==held[0] and q['remaining_reviewed_source_cases_held_not_materialized']==held[1:] and len(held[1:])==pre['remaining_reviewed_held_case_groups']==3
    allblocks={};pos=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):allblocks[pos,pos+len(part)]=part
        pos+=len(part)
    assert pos==len(text);forbidden=list(re.finditer(r'<!--.*?-->|<(style|script|pre|wpt|figure|xmp)\b[^>]*>.*?</\1>',text,re.I|re.S));ss=p['selected_original_segments'];gaps=p['excluded_source_gaps'];assert 2<=len(ss)<=8 and len(gaps)==len(ss)-1;units=[];roles=set();last=-1
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and last<a<b and (a,b) in allblocks;last=b;raw=allblocks[a,b];assert 0<len(raw.encode())<=8192 and sha(raw.encode())==s['source_raw_segment_sha256'] and s['source_blank_line_blocks']==1
        role=s['role_in_association'];assert type(role)is str and role and role not in roles;roles.add(role)
        assert not any(x.start()<b and a<x.end() for x in forbidden) and not any(lo<b and a<hi for lo,hi in covered)
        assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
        heading=independent_heading_chain(text,a)[-1];assert heading['source_heading_level'] in (2,3,4) and (heading['source_unicode_start'],heading['source_unicode_end'],heading['source_heading_original'])==(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) and re.search(r'\bid=[\'\"]'+re.escape(s['section_id_original'])+r'[\'\"]',heading['source_heading_original']) and s['section_informative_marker_original'] is None
        plain,events=text_source.independent_unit(raw,a);assert sha(raw.encode()) not in known and sha(plain.encode()) not in known;units.append((s,raw,plain,events))
    assert len({s['section_heading_original'] for s,_,_,_ in units})==1;gap_info=[];WPT=0
    for left,right,gap in zip(ss,ss[1:],gaps):
        a,b=left['unicode_end'],right['unicode_start'];raw=text[a:b];assert (gap['unicode_start'],gap['unicode_end'])==(a,b) and sha(raw.encode())==gap['source_gap_raw_sha256']
        assert (len(text[:a].encode()),len(text[:b].encode()))==(gap['utf8_byte_start'],gap['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(gap['source_start_line'],gap['source_end_line']) and gap['training_prose'] is False and gap['WPT_files_downloaded_or_executed'] is False
        if gap['gap_kind']=='complete_original_WPT_metadata_excluded_from_training_prose':
            matches=list(re.finditer(r'<wpt\b[^>]*>[\s\S]*?</wpt>',raw));assert len(matches)==1 and not raw[:matches[0].start()].strip() and not raw[matches[0].end():].strip() and raw.count('<wpt')==raw.count('</wpt>')==1 and '<!--' not in raw;WPT+=1
        else:assert gap['gap_kind']=='original_blank_line_separator' and raw and all(c in ' \t\r\n' for c in raw)
        gap_info.append((gap,raw))
    a,b=ss[0]['unicode_start'],ss[-1]['unicode_end'];e=p['source_envelope'];assert (e['unicode_start'],e['unicode_end'])==(a,b) and len(text[a:b].encode())<=16384 and sha(text[a:b].encode())==e['source_envelope_raw_sha256'] and (len(text[:a].encode()),len(text[:b].encode()))==(e['utf8_byte_start'],e['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(e['source_start_line'],e['source_end_line'])
    derived=' '.join(plain for _,_,plain,_ in units);assert sha(derived.encode()) not in known
    assert (pre['unique_original_knowledge_associations'],pre['mandatory_original_segments'],pre['original_source_occurrences'],pre['original_document_contexts'],pre['excluded_WPT_metadata_gaps_not_training_samples'],pre['included_original_segment_bytes'],pre['source_envelope_bytes'])==(1,len(units),len(units),1,WPT,sum(len(raw.encode()) for _,raw,_,_ in units),len(text[a:b].encode()))
    kid='w3c-text3-context-association-'+digest([p['repo'],p['revision'],p['document_path'],[sha(raw.encode()) for _,raw,_,_ in units]]);cid='w3c-text3-context-association-context-'+digest([kid,p['source_envelope']]);labelled=[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_segment_plain_text':plain} for s,raw,plain,_ in units]
    assert g['original-knowledge.jsonl']==[{'sample_id':kid,'knowledge_kind':'complete_original_Text_source_paragraph_association_with_all_mandatory_context','all_original_segments_mandatory':True,'source_segments_original':labelled,'derived_plain_text':derived,'derived_text_is_assembled_from_labelled_source_segments_not_a_continuous_literal_quote':True,'source_segments_noncontiguous_due_to_excluded_WPT_metadata':WPT>0,'source_envelope':p['source_envelope'],'source_segment_or_note_is_independent_training_sample':False,'source_WPT_or_reference_instructions_executed':False,'original_prose_rewritten':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    expected_o=[];expected_r=[]
    for index,(s,raw,plain,events) in enumerate(units,1):
        sid='w3c-text3-context-segment-'+digest([kid,index,s]);oid='w3c-text3-context-occurrence-'+digest([sid,s]);expected_o.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_segment_id':sid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_segment_bytes_or_whitespace_rewritten':False})
        expected_r.append({'relation_id':'w3c-text3-mandatory-context-'+digest([kid,sid]),'knowledge_sample_id':kid,'source_segment_id':sid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_in_source_association':index,'role_in_association':s['role_in_association'],'original_segment_mandatory':True,'source_raw_segment_sha256':sha(raw.encode()),'source_unicode_start':s['unicode_start'],'source_unicode_end':s['unicode_end'],'source_utf8_byte_start':s['utf8_byte_start'],'source_utf8_byte_end':s['utf8_byte_end'],'literal_markup_events_as_inert_data':events,'segment_is_independent_training_sample':False})
    assert g['source-occurrences.jsonl']==expected_o and g['mandatory-source-segment-relations.jsonl']==expected_r
    assert g['document-contexts.jsonl']==[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_ids':[o['occurrence_id'] for o in expected_o],'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'document_editor_lines_original':bp['document_editor_lines_original'],'literal_source_heading_chain_original':independent_heading_chain(text,units[0][0]['unicode_start']),'section_informative_marker_original':None,'all_original_segments_mandatory':True,'source_gap_payload_is_training_prose':False,'per_association_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    assert g['excluded-source-metadata.jsonl']==[{'gap_id':'w3c-text3-excluded-context-gap-'+digest([kid,gap]),'knowledge_sample_id':kid,**gap,'source_gap_raw_original_as_provenance_only':raw,'gap_payload_is_training_prose_or_new_sample':False} for gap,raw in gap_info]
    ne=bp['shared_git_document_licence_evidence']['LICENSE.md'];original_notice=(ROOT/ne['cache']/ne['git_blob_sha']).read_text();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(original_notice.encode())==ne['sha256'] and sha(official.encode())==bp['full_notice']['sha256'] and 'All documents in this Repository are licensed by contributors' in original_notice
    notice=('Unchanged complete original CSS Text paragraphs associated with all mandatory context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: ED; Work Status: Testing.\nDerivative changes: complete paragraph selection, inert plain text and exact mandatory segment/source/heading/gap relations. Source segments are explicitly labelled and are not a fabricated continuous quote. Exact whitespace/WPT gaps remain provenance outside training prose; no source instructions, tests or external references executed or downloaded. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice and g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Text_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'Unicode_WPT_native_image_font_or_external_reference_permissions_inferred':False,'source_instructions_executed':False}]
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_segments':len(units),'new_original_source_occurrences':len(expected_o),'new_original_document_association_contexts':1,'mandatory_segment_relations':len(expected_r),'excluded_source_metadata_gaps_not_training_samples':len(gap_info),'excluded_WPT_metadata_gaps':WPT,'included_original_segment_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':len(text[a:b].encode()),'new_independent_segment_note_or_gap_samples':0,'exact_prior_raw_or_rendered_segment_or_association_matches':0};assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for key in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[key])is int and m[key]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed' and sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    helpers=['validate_w3c_css_text_increment.py',*av['independent_helper_fingerprints']]
    report={'state':'independent_complete_Text_mandatory_context_association_exact_excluded_gaps_all_prior_corpus_versions_and_full_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Text_source_occurrence_ranges_checked':len(covered),'earlier_source_association_versions_independently_audited':n-1,'all_original_segments_and_notes_mandatory_not_independent_samples':True,'noncontiguous_source_and_exact_WPT_metadata_outside_training_prose_verified':True,'actual_literal_h2_h3_h4_heading_chain_and_ED_null_context_verified':True,'source_code_WPT_figures_xmp_comments_excluded_from_selected_prose':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in helpers}}
    verified[str(mf)]=report;return report


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted audit bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
