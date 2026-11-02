#!/usr/bin/env python3
"""Independent baseline source/duplicate-occurrence/axis/hold and full-NOTICE audit."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_grid_original as prior

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-grid1-baseline-occurrence-reuse-001-plan.json'
PLAN_SHA='aa1b366510e6f5dbdf72e7ed11269290de26e250895eaba06f2bb1fae94fa29c'


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=prior.preceding.prior_context.earlier.first.unique)
def digest(value):return prior.digest(value)


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';m,g=prior.preceding.frozen(mf);fp=m['input_fingerprint']
    assert m['state']=='qualified_original_Grid_baseline_two_axis_occurrences_and_actual_cycle_note_prepared'
    assert type(m['occurrence_reuse_version'])is int and m['occurrence_reuse_version']==1
    assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert p['schema']=='w3c-css-grid-baseline-occurrence-reuse-1'
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','fixed_document_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    scripts={'distill_w3c_css_grid_occurrence_reuse.py','distill_w3c_css_grid_original.py','distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    assert set(fp['scripts'])==scripts
    for script,h in fp['scripts'].items():assert Path(script).name==script and sha((ROOT/'scripts'/script).read_bytes())==h
    base,anchor,scope=p['frozen_document_plan'],p['execution_anchor_manifest'],p['source_scope_qualification']
    for e,key in [(base,'fixed_document_plan_sha256'),(anchor,'execution_anchor_manifest_sha256'),(scope,'qualified_source_scope_sha256')]:assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[key]
    assert anchor['path']=='catalog/distilled/w3c-css-grid1/original-006/manifest.json'
    previous=prior.validate((ROOT/anchor['path']).parent,verified)
    assert previous['manifest_sha256']==anchor['sha256'];am,ag=prior.preceding.frozen(ROOT/anchor['path']);bp=read(ROOT/base['path'])
    assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256'] and am['original_version']==6
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license'])
    assert p['source_document']==bp['source_document']
    parent=read(ROOT/p['preceding_iteration']);assert parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256']
    # Reconstruct every old knowledge file from the frozen snapshot and accepted prefix.
    oldscope=read(ROOT/bp['prior_original_knowledge_scope']);files=dict(oldscope['files']);mfs=dict(am['input_fingerprint']['accepted_additional_original_knowledge_manifests']);mfs[anchor['path']]=anchor['sha256']
    assert fp['accepted_original_manifests']==mfs
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=prior.preceding.frozen(path)
        entry=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');file=str(path.parent.relative_to(ROOT)/entry['path'])
        files[file]={'bytes':entry['bytes'],'sha256':entry['sha256'],'source_manifest':name,'source_manifest_sha256':h}
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256']
        entries=[e for e in read(oldmf)['outputs'] if e['path']==path.name];assert len(entries)==1 and all(entries[0][key]==e[key] for key in ('bytes','sha256'))
        rows=prior.preceding.prior_context.earlier.first.checked_jsonl(path,e);records+=len(rows)
        for row in rows:known.update(sha(s.encode()) for s in prior.preceding.prior_context.earlier.first.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==96 and records==m['frozen_prior_original_knowledge_records_checked']==2126
    rawdoc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=rawdoc.decode()
    assert sha(rawdoc)==p['source_document']['sha256'] and len(rawdoc)==328096
    assert hashlib.sha1(b'blob '+str(len(rawdoc)).encode()+b'\0'+rawdoc).hexdigest()==p['source_document']['git_blob_sha']
    q=read(ROOT/scope['path']);old=q['previous_scope'];assert sha((ROOT/old['path']).read_bytes())==old['sha256'];oldq=read(ROOT/old['path'])
    ss=p['selected_source_occurrences'];assert q['qualified_exact_source_occurrences']==ss and len(ss)==3
    spans={(s['unicode_start'],s['unicode_end']) for s in ss};assert spans=={(149439,149987),(149989,150116),(150469,151017)}
    remaining=[h for h in oldq['held_source_blocks_not_materialized'] if (h['unicode_start'],h['unicode_end']) not in spans]
    assert q['remaining_held_source_blocks_not_materialized']==remaining and len(remaining)==17 and len(oldq['held_source_blocks_not_materialized'])==20
    # Independent delimiter scan of comments and original blank-line paragraphs.
    comments=[];pos=0
    while True:
        start=text.find('<!--',pos)
        if start<0:break
        end=text.find('-->',start+4);assert end>=0;comments.append((start,end+3));pos=end+3
    assert len(comments)==34
    blocks={};pos=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):blocks[pos,pos+len(part)]=part
        pos+=len(part)
    assert pos==len(text)
    for held in remaining:
        a,b=held['unicode_start'],held['unicode_end'];assert sha(blocks[a,b].encode())==held['source_raw_block_sha256']
    introductions={o['occurrence_id']:o for o in ag['source-occurrences.jsonl']};expected_k=[];expected_o=[];expected_c=[];ids={};selected=[]
    hashes=['e5e2cff614e6712935dcfb11d2951b080155169dfa5b1382d90ec35a542a6372','21e95253c727c052d03aa8e0ff13fafd720af36b239bddecb0d790718f546cc2','e5e2cff614e6712935dcfb11d2951b080155169dfa5b1382d90ec35a542a6372']
    heading_re=re.compile(r'<h3 id=([\'\"])([^\'\"]+)\1>\n([^\n]+)</h3>')
    for i,s in enumerate(ss):
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int;raw=blocks[a,b];h=sha(raw.encode());plain=prior.preceding.prior_context.earlier.first.independent_plain(raw)
        assert h==hashes[i]==s['source_raw_block_sha256'] and h not in known and sha(plain.encode()) not in known
        assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end'])
        assert (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
        assert s['selected_raw_block_outside_source_HTML_comments'] is True and not any(lo<b and a<hi for lo,hi in comments)
        heading=list(heading_re.finditer(text[:a]))[-1];axis=['row-align','row-align','column-align'][i]
        assert heading.group(2)==axis==s['section_id_original'] and heading.group()==s['section_heading_original']
        assert (heading.start(),heading.end())==(s['section_heading_unicode_start'],s['section_heading_unicode_end']) and s['section_informative_marker_original'] is None
        assert introductions[s['accepted_axis_introduction_occurrence_id']]['source_selector_original']['source_start_line']==[3607,3607,3636][i]
        assert s['original_kind']==('complete_cycle_note' if i==1 else 'complete_baseline_fallback_paragraph')
        if i==1:assert text.count(raw)==1 and raw.endswith('if a cycle exists, it exists.')
        else:assert text.count(raw)==2 and '<<flex>>' in raw and raw.endswith('in the relevant axis.')
        selected.append(raw);kid='w3c-grid-original-'+digest([p['repo'],p['revision'],p['document_path'],h]);oid='w3c-grid-occurrence-'+digest([kid,s])
        if h not in ids:
            ids[h]=kid;expected_k.append({'sample_id':kid,'source_raw_block_original':raw,'source_raw_block_sha256':h,'derived_plain_text':plain,'plaintext_transformation':'Reviewed inert inline tags removed, HTML character references decoded, whitespace collapsed. Exact raw original is primary; source links and reference tokens are not followed or given invented targets.','knowledge_kind':'original_attributed_CRD_layout_document_paragraph','original_prose_rewritten':False,'universal_aesthetic_rule':False,'independent_scientific_or_human_visual_validation':False,'human_preference_vote':False,'source_instructions_executed':False})
        expected_o.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_block_bytes_or_whitespace_rewritten':False})
        expected_c.append({'context_id':'w3c-grid-context-'+digest([oid,axis]),'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':axis,'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'original_kind':s['original_kind'],'accepted_axis_introduction_occurrence_id':s['accepted_axis_introduction_occurrence_id'],'document_editor_lines_original':bp['document_editor_lines_original'],'cycle_note_not_invented_at_second_axis':True,'per_paragraph_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
    assert selected[0]==selected[2]!=selected[1] and len(ids)==2
    assert g['original-knowledge.jsonl']==expected_k and g['source-occurrences.jsonl']==expected_o and g['document-contexts.jsonl']==expected_c
    e=bp['shared_git_document_licence_evidence']['LICENSE.md'];original=(ROOT/e['cache']/e['git_blob_sha']).read_text();official=(ROOT/bp['full_notice']['cache']).read_text()
    assert sha(official.encode())==bp['full_notice']['sha256'] and sha(original.encode())==e['sha256']
    notice=('Unchanged complete original Grid baseline paragraphs and actual cycle note.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: exact paragraph selection, one canonical raw-text ID for two baseline source occurrences, inert plain text and original axis/context links. The cycle note retains only its actual source occurrence. No authorship or approval inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(s.rstrip() for s in original.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice
    assert g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original,'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'official_legal_source':bp['legal_grant_source'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    counts={'new_unique_original_Grid_knowledge_samples':2,'new_original_source_occurrences':3,'new_original_document_contexts':3,'duplicate_source_occurrences_reusing_canonical_text':1,'unique_original_raw_paragraph_bytes':sum(len(k['source_raw_block_original'].encode()) for k in expected_k),'source_occurrence_raw_bytes':sum(len(s.encode()) for s in selected),'baseline_source_axis_contexts':2,'actual_cycle_note_source_occurrences':1,'remaining_held_source_blocks':17,'exact_prior_raw_or_rendered_text_matches':0}
    assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed'
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    return {'state':'independent_Grid_baseline_canonical_text_two_actual_axes_cycle_note_exact_hold_resolution_prior_corpus_and_full_notice_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_six_prior_Grid_outputs_independently_audited':True,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'original_qualified_source_comment_ranges_checked':len(comments),'complete_cycle_note_preserved_only_at_actual_inline_axis':True,'remaining_17_original_held_blocks_verified_without_promotion':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{s:sha((ROOT/'scripts'/s).read_bytes()) for s in ['validate_w3c_css_grid_original.py','validate_w3c_css_named_colour.py','validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted report bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
