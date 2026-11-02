#!/usr/bin/env python3
"""Independent source/token/fragmentation/hold/prior-text/licence audit, without producer imports."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_grid_structured as prior

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-grid1-content-distribution-token-001-plan.json'
PLAN_SHA='4cd3bbe0ffe65940c23e0bcefbdbc495ff1e30dbce7f629f7321bd865b2a2280'
TOKEN="''<content-distribution>/stretch''"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=prior.prior.prior.preceding.prior_context.earlier.first.unique)
def digest(v):return prior.digest(v)


def independent_render(raw):
    # Protect one qualified literal reference with a non-HTML sentinel, then use the
    # independent regex/entity renderer. The producer temporarily escapes entities.
    sentinel='W3C_CONTENT_DISTRIBUTION_LITERAL_REFERENCE_SENTINEL'
    assert sentinel not in raw and raw.count(TOKEN)==1 and raw.count('<content-distribution>')==1
    plain=prior.prior.prior.preceding.prior_context.earlier.first.independent_plain(raw.replace(TOKEN,sentinel))
    assert plain.count(sentinel)==1
    return plain.replace(sentinel,TOKEN)


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';m,g=prior.prior.prior.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='qualified_complete_original_Grid_content_distribution_literal_token_paragraph_prepared' and type(m['token_paragraph_version'])is int and m['token_paragraph_version']==1
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','literal-token-relations.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_structured_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    assert set(fp['scripts'])=={'distill_w3c_css_grid_token_paragraph.py','distill_w3c_css_grid_structured.py','distill_w3c_css_grid_occurrence_reuse.py','distill_w3c_css_grid_original.py','distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    for script,h in fp['scripts'].items():assert Path(script).name==script and sha((ROOT/'scripts'/script).read_bytes())==h
    sp,anchor,scope=[p[k] for k in ('frozen_structured_plan','execution_anchor_manifest','source_scope_qualification')]
    for e,key in [(sp,'frozen_structured_plan_sha256'),(anchor,'execution_anchor_manifest_sha256'),(scope,'qualified_source_scope_sha256')]:assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[key]
    av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=prior.prior.prior.preceding.frozen(ROOT/anchor['path']);oldp=read(ROOT/sp['path']);bp=read(ROOT/oldp['frozen_document_plan']['path'])
    assert am['plan']==sp['path'] and am['input_fingerprint']['plan_sha256']==sp['sha256']
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    files=dict(read(ROOT/bp['prior_original_knowledge_scope'])['files']);mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[anchor['path']]=anchor['sha256'];assert fp['accepted_original_manifests']==mfs
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=prior.prior.prior.preceding.frozen(path);e=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];entries=[x for x in read(oldmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'));rows=prior.prior.prior.preceding.prior_context.earlier.first.checked_jsonl(path,e);records+=len(rows)
        for row in rows:known.update(sha(s.encode()) for s in prior.prior.prior.preceding.prior_context.earlier.first.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==98 and records==m['frozen_prior_original_knowledge_records_checked']==2129
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();assert len(doc)==328096 and sha(doc)==p['source_document']['sha256'] and hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==p['source_document']['git_blob_sha']
    s=p['selected_complete_original_paragraph'];a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and (a,b)==(152095,152490);raw=text[a:b]
    assert sha(raw.encode())==s['source_raw_block_sha256']=='9cfe84ffc789339e11a43f449145913977b194115ec30a154ec8f700c7ffe8a0' and '\n\n' not in raw and text[a-2:a]=='\n\n' and text[b:b+2]=='\n\n'
    assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
    heading=list(re.finditer(r'<h3\b[^>]*>.*?</h3>',text[:a],re.S))[-1];assert (heading.start(),heading.end(),heading.group())==(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) and s['section_id_original']=='grid-align' and s['section_informative_marker_original'] is None
    comments=list(re.finditer(r'<!--.*?-->',text,re.S));assert len(comments)==34 and not any(c.start()<b and a<c.end() for c in comments)
    assert s['literal_Bikeshed_token_original']==TOKEN and (raw.index(TOKEN),raw.index(TOKEN)+len(TOKEN))==(s['literal_token_unicode_start_in_original_block'],s['literal_token_unicode_end_in_original_block'])
    assert raw.endswith('any such additional spacing between those tracks must be suppressed.')
    q=read(ROOT/scope['path']);old=q['previous_scope'];assert sha((ROOT/old['path']).read_bytes())==old['sha256'];oq=read(ROOT/old['path']);qualified=[h for h in oq['remaining_held_source_blocks_not_materialized'] if (h['unicode_start'],h['unicode_end'])==(a,b)];remaining=[h for h in oq['remaining_held_source_blocks_not_materialized'] if h not in qualified]
    assert len(qualified)==1 and q['qualified_one_original_held_block']==qualified[0] and q['selected_complete_original_paragraph']==s and q['remaining_held_source_blocks_not_materialized']==remaining and len(remaining)==12
    for h in remaining:assert sha(text[h['unicode_start']:h['unicode_end']].encode())==h['source_raw_block_sha256']
    derived=independent_render(raw);assert sha(raw.encode()) not in known and sha(derived.encode()) not in known
    kid='w3c-grid-original-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-occurrence-'+digest([kid,s]);cid='w3c-grid-context-'+digest([oid,s['section_id_original']])
    assert g['original-knowledge.jsonl']==[{'sample_id':kid,'source_raw_block_original':raw,'source_raw_block_sha256':sha(raw.encode()),'derived_plain_text':derived,'plaintext_transformation':'Only the exact quoted Bikeshed content-distribution token is temporarily entity-escaped for inert inline rendering; its original visible token is retained unchanged. Other reviewed inline tags removed, character references decoded, whitespace collapsed. Exact raw original remains primary.','knowledge_kind':'original_attributed_CRD_layout_document_paragraph','original_prose_rewritten':False,'universal_aesthetic_rule':False,'independent_scientific_or_human_visual_validation':False,'human_preference_vote':False,'source_instructions_executed':False}]
    assert g['source-occurrences.jsonl']==[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_block_bytes_or_whitespace_rewritten':False}]
    assert g['document-contexts.jsonl']==[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'per_paragraph_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    lo=a+raw.index(TOKEN);hi=lo+len(TOKEN)
    assert g['literal-token-relations.jsonl']==[{'relation_id':'w3c-grid-literal-token-'+digest([kid,lo,hi]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'source_literal_token_original':TOKEN,'source_unicode_start':lo,'source_unicode_end':hi,'source_utf8_byte_start':len(text[:lo].encode()),'source_utf8_byte_end':len(text[:hi].encode()),'derived_literal_token_unicode_start':derived.index(TOKEN),'derived_literal_token_unicode_end':derived.index(TOKEN)+len(TOKEN),'token_interpreted_as_HTML_or_executed':False,'token_reference_target_resolved':False}]
    e=bp['shared_git_document_licence_evidence']['LICENSE.md'];original=(ROOT/e['cache']/e['git_blob_sha']).read_text();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(original.encode())==e['sha256'] and sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original Grid content-distribution paragraph and fragmentation caveat.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: complete paragraph selection, bounded inert inline rendering preserving the literal Bikeshed token, token/source-context indices. Raw bytes and all conditions retained; no HTML execution, reference resolution, approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice and g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    counts={'new_unique_original_Grid_knowledge_samples':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'literal_Bikeshed_token_preservation_relations':1,'original_raw_paragraph_bytes':len(raw.encode()),'resolved_exact_source_held_blocks':1,'remaining_held_source_blocks':12,'exact_prior_raw_or_rendered_text_matches':0};assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed'
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    return {'state':'independent_Grid_original_content_distribution_literal_token_full_fragmentation_caveat_source_scope_prior_corpus_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'all_prior_Grid_original_occurrence_reuse_and_structured_outputs_independently_audited':True,'literal_token_preserved_without_HTML_execution_or_target_invention':True,'complete_spacing_resizing_and_fragmentation_caveat_retained':True,'remaining_12_original_held_blocks_verified_without_promotion':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in ['validate_w3c_css_grid_structured.py','validate_w3c_css_grid_occurrence_reuse.py','validate_w3c_css_grid_original.py','validate_w3c_css_named_colour.py','validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted audit bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
