#!/usr/bin/env python3
"""Independent literal-tag/span audit of the complete original Grid auto-margin list."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_grid_occurrence_reuse as prior

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-grid1-auto-margin-structured-001-plan.json'
PLAN_SHA='47b430dbe0fa7edc5ac58f4f52a85e6b55f93486dbf5d3bc2ef27b34543fc704'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=prior.prior.preceding.prior_context.earlier.first.unique)
def digest(v):return prior.digest(v)


def validate(output,verified=None):
    mf=output.resolve()/'manifest.json';m,g=prior.prior.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='qualified_complete_original_Grid_auto_margin_unordered_list_passage_prepared' and type(m['structured_version'])is int and m['structured_version']==1
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','list-member-relations.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','fixed_document_plan_sha256','prior_occurrence_reuse_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    assert set(fp['scripts'])=={'distill_w3c_css_grid_structured.py','distill_w3c_css_grid_occurrence_reuse.py','distill_w3c_css_grid_original.py','distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    base,rp,anchor,scope=[p[k] for k in ('frozen_document_plan','prior_occurrence_reuse_plan','execution_anchor_manifest','source_scope_qualification')]
    for e,key in [(base,'fixed_document_plan_sha256'),(rp,'prior_occurrence_reuse_plan_sha256'),(anchor,'execution_anchor_manifest_sha256'),(scope,'qualified_source_scope_sha256')]:assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[key]
    av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=prior.prior.preceding.frozen(ROOT/anchor['path']);bp=read(ROOT/base['path'])
    assert am['plan']==rp['path'] and am['input_fingerprint']['plan_sha256']==rp['sha256'] and p['frozen_document_plan']==read(ROOT/rp['path'])['frozen_document_plan']
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license'])
    assert p['source_document']==bp['source_document'];parent=read(ROOT/p['preceding_iteration']);assert parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA and parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256']
    files=dict(read(ROOT/bp['prior_original_knowledge_scope'])['files']);mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[anchor['path']]=anchor['sha256'];assert fp['accepted_original_manifests']==mfs
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=prior.prior.preceding.frozen(path);entry=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');file=str(path.parent.relative_to(ROOT)/entry['path']);files[file]={'bytes':entry['bytes'],'sha256':entry['sha256'],'source_manifest':name,'source_manifest_sha256':h}
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];entries=[x for x in read(oldmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'))
        rows=prior.prior.preceding.prior_context.earlier.first.checked_jsonl(path,e);records+=len(rows)
        for row in rows:known.update(sha(s.encode()) for s in prior.prior.preceding.prior_context.earlier.first.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==97 and records==m['frozen_prior_original_knowledge_records_checked']==2128
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();assert len(doc)==328096 and sha(doc)==p['source_document']['sha256'] and hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==p['source_document']['git_blob_sha']
    ss=p['selected_complete_original_passages'];assert len(ss)==1;s=ss[0];a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and (a,b)==(148183,148940);raw=text[a:b]
    assert sha(raw.encode())==s['source_raw_passage_sha256'] and text[a-2:a]=='\n\n' and text[b:b+2]=='\n\n'
    assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
    blocks=re.split(r'\n{2,}',raw);assert len(blocks)==s['source_blank_line_block_count']==4
    assert s['source_list_tag_original']=='ul' and s['source_list_is_numbered'] is False and s['implicit_li_closing_tags_originally_omitted'] is True and s['original_list_member_count']==3 and s['section_informative_marker_original'] is None
    headings=list(re.finditer(r'<h3\b[^>]*>.*?</h3>',text[:a],re.S));assert headings[-1].group()==s['section_heading_original'] and "id='auto-margins'" in headings[-1].group() and s['section_id_original']=='auto-margins'
    comments=list(re.finditer(r'<!--.*?-->',text,re.S));assert len(comments)==34 and not any(c.start()<b and a<c.end() for c in comments)
    q=read(ROOT/scope['path']);old=q['previous_scope'];assert sha((ROOT/old['path']).read_bytes())==old['sha256'];oq=read(ROOT/old['path']);qualified=[h for h in oq['remaining_held_source_blocks_not_materialized'] if a<=h['unicode_start']<h['unicode_end']<=b];remaining=[h for h in oq['remaining_held_source_blocks_not_materialized'] if h not in qualified]
    assert q['qualified_four_original_held_blocks']==qualified and len(qualified)==4 and q['remaining_held_source_blocks_not_materialized']==remaining and len(remaining)==13 and q['selected_complete_original_passage']==s
    for h in qualified+remaining:assert sha(text[h['unicode_start']:h['unicode_end']].encode())==h['source_raw_block_sha256']
    # Independent literal delimiters, rather than the producer's HTMLParser state machine.
    ul=list(re.finditer(r'<ul>',raw));end=list(re.finditer(r'</ul>',raw));lis=list(re.finditer(r'<li>',raw));assert len(ul)==len(end)==1 and len(lis)==3 and '</li>' not in raw and not raw[end[0].end():].strip()
    assert ul[0].end()<lis[0].start()<lis[1].start()<lis[2].start()<end[0].start()
    plain=prior.prior.preceding.prior_context.earlier.first.independent_plain;lead=plain(raw[:ul[0].start()]);items=[]
    for i,li in enumerate(lis):
        lo=li.end();hi=lis[i+1].start() if i<2 else end[0].start();fragment=raw[lo:hi];items.append({'ordinal_in_source':i+1,'source_unicode_start':a+lo,'source_unicode_end':a+hi,'source_content_fragment_original':fragment,'source_content_fragment_sha256':sha(fragment.encode()),'derived_plain_text':plain(fragment)})
    derived=lead+' '+' '.join(i['derived_plain_text'] for i in items);assert sha(raw.encode()) not in known and sha(derived.encode()) not in known
    assert 'are treated as' in items[0]['derived_plain_text'] and 'positive free space' in items[1]['derived_plain_text'] and 'disabling' in items[1]['derived_plain_text'] and items[2]['derived_plain_text'].startswith('Overflowing')
    kid='w3c-grid-structured-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-structured-occurrence-'+digest([kid,s]);cid='w3c-grid-structured-context-'+digest([oid,s['section_id_original']])
    assert g['original-knowledge.jsonl']==[{'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_lead_in_plain_text':lead,'derived_plain_text':derived,'source_list_tag_original':'ul','source_list_is_numbered':False,'literal_members_in_source_order':[i['derived_plain_text'] for i in items],'implicit_li_closing_tags_originally_omitted':True,'knowledge_kind':'complete_original_attributed_CRD_layout_document_lead_and_unordered_list','original_prose_rewritten':False,'derived_member_order_is_procedural_sequence':False,'source_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    assert g['source-occurrences.jsonl']==[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_passage_bytes_or_whitespace_rewritten':False}]
    assert g['document-contexts.jsonl']==[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'per_passage_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    members=[]
    for item in items:
        lo,hi=item['source_unicode_start'],item['source_unicode_end'];members.append({'relation_id':'w3c-grid-list-member-'+digest([kid,item['ordinal_in_source'],lo,hi]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'source_list_tag_original':'ul','source_list_is_numbered':False,'member_is_standalone_training_sample':False,'derived_member_order_is_procedural_sequence':False,**item,'source_utf8_byte_start':len(text[:lo].encode()),'source_utf8_byte_end':len(text[:hi].encode()),'source_start_line':text.count('\n',0,lo)+1,'source_end_line':text.count('\n',0,hi)+1})
    assert g['list-member-relations.jsonl']==members
    e=bp['shared_git_document_licence_evidence']['LICENSE.md'];original=(ROOT/e['cache']/e['git_blob_sha']).read_text();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(original.encode())==e['sha256'] and sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original Grid auto-margin lead-in and unordered list.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: one complete passage selection, inert plain text, literal unordered-list member/source-context indices. Raw source, omitted li endings, unordered-list identity and all conditions retained. Source order is not a numbered procedure; no approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice and g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    counts={'new_unique_complete_original_Grid_source_passages':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'source_blank_line_blocks':4,'literal_unordered_list_member_relations':3,'new_independent_list_member_training_samples':0,'source_raw_passage_bytes':len(raw.encode()),'resolved_exact_source_held_blocks':4,'remaining_held_source_blocks':13,'exact_prior_raw_or_rendered_passage_matches':0}
    assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed'
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    return {'state':'independent_complete_original_Grid_auto_margin_unordered_list_all_conditions_members_source_scope_prior_corpus_and_full_notice_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'all_six_Grid_original_batches_and_baseline_occurrence_reuse_independently_audited':True,'literal_unordered_list_not_changed_to_procedural_sequence':True,'track_sizing_positive_space_self_alignment_and_overflow_conditions_retained':True,'remaining_13_original_held_blocks_verified_without_promotion':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{s:sha((ROOT/'scripts'/s).read_bytes()) for s in ['validate_w3c_css_grid_occurrence_reuse.py','validate_w3c_css_grid_original.py','validate_w3c_css_named_colour.py','validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted report bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
