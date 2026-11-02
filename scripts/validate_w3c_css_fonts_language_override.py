#!/usr/bin/env python3
"""Independent whole active paragraph/exact inactive prefix/related source audit."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_fonts_original as prior
import validate_w3c_css_text_original as source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-fonts4-language-override-context-001-plan.json'
PLAN_SHA='65da54f224d33d4b9a71b1d72bd760c21563d8921de9f667f948328bd0b63110'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='complete_active_Fonts_language_override_original_paragraph_exact_inactive_comment_quarantine_and_existing_contexts_prepared' and type(m['language_override_context_version'])is int and m['language_override_context_version']==1
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','quarantined-inactive-comment-prefix.jsonl','related-existing-source-contexts.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert m['training_prose_payload_files']==['original-knowledge.jsonl'] and m['inactive_comment_payload_outside_training_prose']=='quarantined-inactive-comment-prefix.jsonl'
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_Fonts_original_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_Fonts_original_plan','frozen_Fonts_original_plan_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    anchor=p['execution_anchor_manifest'];av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);base=p['frozen_Fonts_original_plan'];bp=read(ROOT/base['path']);assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256'] and am['typography_original_version']==2
    assert set(fp['scripts'])=={'distill_w3c_css_fonts_language_override.py',*am['input_fingerprint']['scripts']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    corpus=read(ROOT/bp['frozen_original_knowledge_scope']['path']);files=dict(corpus['files']);assert len(files)==118 and corpus['original_knowledge_records']==2166;mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[anchor['path']]=anchor['sha256'];covered=[]
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;old,og=grid.preceding.frozen(path);e=next(e for e in old['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];descs=[v for v in read(oldmf)['outputs'] if v['path']==path.name];assert len(descs)==1 and all(descs[0][k]==e[k] for k in ('bytes','sha256'));rows=FIRST.checked_jsonl(path,e);records+=len(rows)
        for row in rows:known.update(sha(v.encode()) for v in FIRST.strings(row))
    assert mfs==fp['accepted_original_manifests'] and len(files)==m['frozen_prior_original_knowledge_files_checked']==120 and records==m['frozen_prior_original_knowledge_records_checked']==2171 and len(covered)==5
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();e=p['source_document'];assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha'])
    q=read(ROOT/p['source_scope_qualification']['path']);keys=('selected_complete_active_original_paragraph','source_blank_line_envelope','quarantined_inactive_migration_comment_prefix','related_existing_original_language_context_references');assert all(q[k]==p[k] for k in keys);oq=read(ROOT/bp['source_scope_qualification']['path']);assert q['resolved_held_case']==oq['next_reviewed_work_candidates_held_not_materialized'][0] and q['remaining_reviewed_cases_held_not_materialized']==oq['next_reviewed_work_candidates_held_not_materialized'][1:] and q['whole_document_or_continuous_task_completed'] is False
    selector=p['selected_complete_active_original_paragraph'];envelope=p['source_blank_line_envelope'];prefix_selector=p['quarantined_inactive_migration_comment_prefix'];a,b=selector['unicode_start'],selector['unicode_end'];ea,eb=envelope['unicode_start'],envelope['unicode_end'];raw=text[a:b];prefix=text[ea:a];whole=text[ea:eb];allblocks={};pos=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):allblocks[pos,pos+len(part)]=part
        pos+=len(part)
    assert pos==len(text) and (ea,eb) in allblocks and eb==b and ea<a<b and not any(lo<b and a<hi for lo,hi in covered)
    comments=list(re.finditer(r'<!--[\s\S]*?-->',prefix));assert len(comments)==1 and comments[0].group()=='<!-- previously in level 3, now moved to Level 4 -->'==prefix_selector['source_inactive_comment_original'] and prefix[:comments[0].start()]=='\t' and prefix[comments[0].end():]=='\n'
    assert prefix_selector['training_prose'] is False and prefix_selector['comment_promoted_to_active_original_knowledge'] is False and (prefix_selector['unicode_start'],prefix_selector['unicode_end'])==(ea,a)
    for sel,lo,hi,key in [(selector,a,b,'source_raw_segment_sha256'),(envelope,ea,eb,'source_raw_envelope_sha256'),(prefix_selector,ea,a,'source_raw_prefix_sha256')]:assert sha(text[lo:hi].encode())==sel[key] and (len(text[:lo].encode()),len(text[:hi].encode()),text.count('\n',0,lo)+1,text.count('\n',0,hi)+1)==(sel['utf8_byte_start'],sel['utf8_byte_end'],sel['source_start_line'],sel['source_end_line'])
    assert raw==whole[len(prefix):] and '\n\n' not in raw and '<!--' not in raw and raw.startswith('\tFor OpenType fonts, in some cases it may be necessary to explicitly\n') and raw.endswith('purpose.')
    plain,events=source.independent_unit(raw,a);assert all(v in plain for v in ('in some cases it may be necessary','typographic conventions of another language','font does not explicitly support a given language','shares common typographic conventions',"'font-language-override!!property'")) and sha(raw.encode()) not in known and sha(plain.encode()) not in known
    chain=prior.headings.independent_heading_chain(text,a);h=chain[-1];assert chain==selector['section_heading_chain_original'] and (h['source_unicode_start'],h['source_unicode_end'],h['source_heading_original'])==(selector['section_heading_unicode_start'],selector['section_heading_unicode_end'],selector['section_heading_original']) and selector['section_id_original']=='language-specific-support' and selector['section_informative_marker_original'] is None
    refs=p['related_existing_original_language_context_references'];assert len(refs)==2
    for ref,needle in zip(refs,['OpenType also supports language-specific glyph selection','If the content language of the element is known']):
        assert ref['manifest']==anchor['path'] and ref['manifest_sha256']==anchor['sha256'] and ref['copied_or_recounted_as_new_knowledge'] is False;matches=[r for r in ag['original-knowledge.jsonl'] if r['sample_id']==ref['original_knowledge_sample_id']];assert len(matches)==1 and needle in matches[0]['derived_plain_text']
    assert any("'font-language-override!!property'" in line for line in bp['document_at_risk_lines_original'])
    notices={name:(ROOT/e['cache']/e['git_blob_sha']).read_bytes() for name,e in bp['shared_git_document_licence_evidence'].items()};assert b'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    # Static output schema projections are filled below from independently parsed source.
    s=p['selected_complete_active_original_paragraph'];gap=p['quarantined_inactive_migration_comment_prefix'];env=p['source_blank_line_envelope'];kid='w3c-fonts4-active-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-fonts4-override-occurrence-'+digest([kid,s]);cid='w3c-fonts4-override-context-'+digest([oid,s['section_id_original']])
    knowledge=[{'sample_id':kid,'source_raw_active_paragraph_original':raw,'source_raw_active_paragraph_sha256':sha(raw.encode()),'derived_plain_text':plain,'plaintext_transformation':'Entire active original paragraph selected after the exact quarantined inactive migration-comment prefix; inert literal inline tags removed, character references decoded, whitespace collapsed. Full active paragraph unchanged, no source comments, instructions, shaping or rendering executed.','knowledge_kind':'complete_original_active_language_override_paragraph_with_existing_context_references','original_prose_rewritten':False,'source_markup_or_instructions_executed':False,'inactive_migration_comment_is_active_or_training_knowledge':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'existing_context_references_are_independent_new_samples':False}]
    occurrences=[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_blank_line_envelope_original':env,'source_active_paragraph_bytes_or_whitespace_rewritten':False}]
    contexts=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'section_heading_chain_original':s['section_heading_chain_original'],'section_informative_marker_original':None,'per_unit_human_authorship_or_formal_approval_verified':False,'At_Risk_property_in_source_not_inferred_stable_or_approved':True,'synthetic_question_answer_or_preference_target_created':False}]
    gaps=[{'provenance_id':'w3c-fonts4-inactive-prefix-'+digest([kid,gap]),'knowledge_sample_id':kid,'source_occurrence_id':oid,**gap,'source_raw_prefix_original':text[gap['unicode_start']:gap['unicode_end']],'source_program_or_comment_instructions_executed':False}]
    refs=[{'relation_id':'w3c-fonts4-existing-context-'+digest([kid,index,ref]),'knowledge_sample_id':kid,**ref,'reference_is_new_human_vote_or_native_asset':False} for index,ref in enumerate(p['related_existing_original_language_context_references'],1)]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts active language-override paragraph.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: whole active original paragraph selected after an exact inactive migration-comment prefix quarantined solely as provenance; two existing original context references linked without copy/recount. Both override cases, raw bytes, full source headings and actual editor/At Risk metadata retained. No source program/style/test/font/image download, shaping or rendering. Only standalone repository notice line-end whitespace normalized; exact original notice stays in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Fonts_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    counts={'new_unique_original_knowledge_units':1,'complete_active_original_paragraphs':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'inactive_migration_comments_not_active_or_training_knowledge':1,'related_existing_source_references_not_new_samples':2,'source_raw_active_paragraph_bytes':len(raw.encode()),'source_envelope_bytes':env['utf8_byte_end']-env['utf8_byte_start'],'new_independent_comment_or_reference_samples':0}
    expected={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'quarantined-inactive-comment-prefix.jsonl':gaps,'related-existing-source-contexts.jsonl':refs,'license-context.jsonl':licence,'LICENSE-NOTICE.txt':notice};assert all(code(g[k])==code(v) for k,v in expected.items())
    assert code(m['counts'])==code(counts) and m['whole_Fonts_document_or_continuous_task_completed'] is False
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']==m['human_visual_review']=='not_performed'
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_complete_active_Fonts_language_override_paragraph_exact_inactive_migration_prefix_existing_contexts_full_corpus_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'whole_original_blank_line_envelope_partition_verified':True,'inactive_comment_excluded_from_sole_training_prose_file':True,'both_override_cases_and_source_At_Risk_metadata_retained':True,'existing_language_context_references_verified_without_copy_or_recount':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_fonts_original.py':sha((ROOT/'scripts/validate_w3c_css_fonts_original.py').read_bytes()),**av['independent_helper_fingerprints']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(v,ensure_ascii=False))
