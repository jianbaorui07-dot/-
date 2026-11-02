#!/usr/bin/env python3
"""Independent exact Text grapheme segment/caveat association and excluded-WPT-gap audit."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_text_original as prior
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-text3-grapheme-context-001-plan.json'
PLAN_SHA='7b8b2d2464e0c94f023f6cf5346e278dfbddc2b49b017c87ae0b80ab87fd01a5'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def digest(v):return grid.digest(v)


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='qualified_original_Text_grapheme_definition_scope_caveat_association_and_excluded_WPT_gap_prepared' and type(m['grapheme_context_version'])is int and m['grapheme_context_version']==1
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','mandatory-segment-relations.jsonl','excluded-source-metadata.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_typography_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    scripts={'distill_w3c_css_text_grapheme_context.py','distill_w3c_css_text_original.py','distill_w3c_css_grid_ordered.py','distill_w3c_css_grid_sizing.py','distill_w3c_css_grid_painting_note.py','distill_w3c_css_grid_token_paragraph.py','distill_w3c_css_grid_structured.py','distill_w3c_css_grid_occurrence_reuse.py','distill_w3c_css_grid_original.py','distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    assert set(fp['scripts'])==scripts
    for script,h in fp['scripts'].items():assert Path(script).name==script and sha((ROOT/'scripts'/script).read_bytes())==h
    base,anchor,scope=[p[k] for k in ('frozen_typography_plan','execution_anchor_manifest','source_scope_qualification')]
    for e,key in [(base,'frozen_typography_plan_sha256'),(anchor,'execution_anchor_manifest_sha256'),(scope,'qualified_source_scope_sha256')]:assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[key]
    av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);bp=read(ROOT/base['path'])
    assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256']
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    prior_ordered=read(ROOT/bp['frozen_Grid_ordered_plan']['path']);sizing=read(ROOT/prior_ordered['frozen_sizing_passage_plan']['path']);painting=read(ROOT/sizing['frozen_painting_note_plan']['path']);token=read(ROOT/painting['frozen_token_paragraph_plan']['path']);structured=read(ROOT/token['frozen_structured_plan']['path']);grid_base=read(ROOT/structured['frozen_document_plan']['path'])
    files=dict(read(ROOT/grid_base['prior_original_knowledge_scope'])['files']);mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[anchor['path']]=anchor['sha256'];assert fp['accepted_original_manifests']==mfs
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=grid.preceding.frozen(path);e=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];entries=[x for x in read(oldmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'));oldrows=FIRST.checked_jsonl(path,e);records+=len(oldrows)
        for row in oldrows:known.update(sha(s.encode()) for s in FIRST.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==105 and records==m['frozen_prior_original_knowledge_records_checked']==2139
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();assert len(doc)==317103 and sha(doc)==p['source_document']['sha256'] and hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==p['source_document']['git_blob_sha']
    envelope=p['source_envelope'];a,b=envelope['unicode_start'],envelope['unicode_end'];assert type(a)is type(b)is int and (a,b)==(16475,17273) and sha(doc[envelope['utf8_byte_start']:envelope['utf8_byte_end']])==envelope['source_envelope_sha256'] and len(text[a:b].encode())==envelope['source_envelope_bytes']==798
    assert (len(text[:a].encode()),len(text[:b].encode()))==(envelope['utf8_byte_start'],envelope['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(431,449)
    heading=list(re.finditer(r'<h[23]\b[^>]*>.*?</h[23]>',text[:a],re.S))[-1];assert (heading.start(),heading.end(),heading.group())==(envelope['section_heading_unicode_start'],envelope['section_heading_unicode_end'],envelope['section_heading_original']) and envelope['section_id_original']=='characters' and envelope['section_informative_marker_original'] is None
    q=read(ROOT/scope['path']);old=q['previous_qualification'];assert sha((ROOT/old['path']).read_bytes())==old['sha256'];oq=read(ROOT/old['path'])
    assert q['source_envelope']==envelope and q['selected_original_segments']==p['selected_original_segments'] and q['excluded_original_metadata_gap']==p['excluded_original_metadata_gap'] and q['resolved_original_held_case']==oq['held_source_cases_not_materialized'][0] and q['remaining_held_source_cases_not_materialized']==oq['held_source_cases_not_materialized'][1:] and len(q['remaining_held_source_cases_not_materialized'])==1
    # Independently derive all three envelope blocks and exactly one forbidden WPT block.
    blocks=[];pos=a
    for part in re.split(r'(\n{2,})',text[a:b]):
        if part and not part.startswith('\n\n'):blocks.append((pos,pos+len(part),part))
        pos+=len(part)
    assert pos==b and len(blocks)==envelope['source_envelope_blank_line_blocks']==3
    selectors=p['selected_original_segments'];assert len(selectors)==2;units=[]
    for i,block_index in enumerate((0,2)):
        lo,hi,raw=blocks[block_index];s=selectors[i];role=['original_definition_and_tailoring_conditions','mandatory_original_scope_caveat'][i]
        assert (lo,hi)==(s['unicode_start'],s['unicode_end']) and sha(raw.encode())==s['source_raw_segment_sha256'] and s['role_in_association']==role
        assert (len(text[:lo].encode()),len(text[:hi].encode()))==(s['utf8_byte_start'],s['utf8_byte_end']) and (text.count('\n',0,lo)+1,text.count('\n',0,hi)+1)==(s['source_start_line'],s['source_end_line'])
        plain,events=prior.independent_unit(raw,lo);assert sha(raw.encode()) not in known and sha(plain.encode()) not in known;units.append((s,raw,plain))
    assert [(s['source_start_line'],s['source_end_line']) for s,raw,plain in units]==[(431,442),(449,449)]
    assert 'must use the extended grapheme cluster (not legacy grapheme cluster)' in units[0][2] and units[0][2].endswith('depending on the operation as needed.') and units[1][2]=='Note: The rules for such tailorings are out of scope for CSS.'
    gap=p['excluded_original_metadata_gap'];glo,ghi,wpt=blocks[1];gap_raw=text[blocks[0][1]:blocks[2][0]]
    assert (gap['unicode_start'],gap['unicode_end'])==(blocks[0][1],blocks[2][0]) and sha(gap_raw.encode())==gap['source_gap_sha256'] and (gap['WPT_block_unicode_start'],gap['WPT_block_unicode_end'])==(glo,ghi) and sha(wpt.encode())==gap['WPT_block_sha256'] and gap_raw=='\n\n'+wpt+'\n\n'
    wpt_match=re.fullmatch(r'\s*<wpt>\s*([^<]+)</wpt>',wpt);assert wpt_match;refs=[line.strip() for line in wpt_match.group(1).splitlines() if line.strip()];assert refs==gap['WPT_file_references_as_inert_metadata']==['line-breaking/line-breaking-013.html','line-breaking/line-breaking-014.html'] and gap['included_in_training_prose'] is False and gap['WPT_files_downloaded_or_executed'] is False
    forbidden=list(re.finditer(r'<(style|script|pre|wpt|figure)\b[^>]*>.*?</\1>',text,re.I|re.S));inside=[c for c in forbidden if c.start()<b and a<c.end()];assert len(inside)==1 and inside[0].group(1).lower()=='wpt' and inside[0].start()==glo+1 and inside[0].end()==ghi
    for s,raw,plain in units:assert not any(c.start()<s['unicode_end'] and s['unicode_start']<c.end() for c in forbidden)
    hashes=[sha(raw.encode()) for s,raw,plain in units];kid='w3c-text3-associated-'+digest([p['repo'],p['revision'],p['document_path'],hashes]);cid='w3c-text3-associated-context-'+digest([kid,envelope]);gapid='w3c-text3-excluded-gap-'+digest([kid,gap]);segment_ids=['w3c-text3-associated-segment-'+digest([kid,s]) for s,raw,plain in units]
    assert g['original-knowledge.jsonl']==[{'sample_id':kid,'knowledge_kind':'complete_original_grapheme_definition_and_scope_caveat_from_two_exact_source_segments','original_source_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode())} for s,raw,plain in units],'derived_original_definition_plain_text':units[0][2],'mandatory_original_scope_caveat_plain_text':units[1][2],'derived_training_prose':'\n\n'.join(plain for s,raw,plain in units),'plaintext_transformation':'Two mandatory exact source segments rendered inertly and joined with a labelled paragraph break; intervening WPT metadata is excluded and separately mapped. The source segments are not contiguous. No original words rewritten, external reference resolved or source instruction executed.','original_source_segments_are_contiguous':False,'both_original_segments_mandatory':True,'excluded_metadata_gap_id':gapid,'source_segment_ids_in_original_order':segment_ids,'original_prose_rewritten':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'source_markup_or_instructions_executed':False}]
    occurrences=[];relations=[]
    for index,(s,raw,plain) in enumerate(units):
        sid=segment_ids[index];oid='w3c-text3-associated-occurrence-'+digest([sid,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_segment_id':sid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_segment_bytes_or_whitespace_rewritten':False});relations.append({'relation_id':sid,'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_in_original_source':index+1,'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_original_segment_plain_text':plain,'source_selector_original':s,'segment_is_independent_training_sample':False,'segment_is_mandatory_for_complete_knowledge_unit':True})
    assert g['source-occurrences.jsonl']==occurrences and g['mandatory-segment-relations.jsonl']==relations
    assert g['document-contexts.jsonl']==[{'context_id':cid,'original_knowledge_sample_id':kid,'source_segment_occurrence_ids':[o['occurrence_id'] for o in occurrences],'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'document_editor_lines_original':bp['document_editor_lines_original'],'source_envelope_original':envelope,'original_source_segments_are_contiguous':False,'excluded_metadata_gap_id':gapid,'per_unit_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    assert g['excluded-source-metadata.jsonl']==[{'gap_id':gapid,'knowledge_sample_id':kid,'source_envelope_original':envelope,'source_metadata_gap_original_selector':gap,'source_gap_original_as_inert_metadata':gap_raw,'source_gap_sha256':sha(gap_raw.encode()),'included_in_training_prose':False,'source_gap_is_knowledge_sample':False,'WPT_files_downloaded_or_executed':False}]
    e=bp['shared_git_document_licence_evidence']['LICENSE.md'];original_notice=(ROOT/e['cache']/e['git_blob_sha']).read_text();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(original_notice.encode())==e['sha256'] and sha(official.encode())==bp['full_notice']['sha256'] and 'All documents in this Repository' in original_notice
    notice=('Unchanged original CSS Text grapheme definition and mandatory scope caveat from two noncontiguous source segments.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: ED; Work Status: Testing.\nDerivative changes: exact mandatory segment selection, inert plain text and explicit source-envelope/segment/WPT-gap provenance. Intervening WPT metadata stays outside training prose; no contiguous-source quotation, external target, approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice and g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Text_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'Unicode_UAX29_or_native_asset_permissions_inferred':False,'source_WPT_code_contact_or_link_instructions_executed':False}]
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_segments':2,'new_original_source_segment_occurrences':2,'new_original_document_association_contexts':1,'excluded_inert_WPT_metadata_gaps':1,'source_envelope_bytes':798,'included_original_segment_bytes':sum(len(raw.encode()) for s,raw,plain in units),'new_independent_segment_or_gap_samples':0,'exact_prior_raw_or_rendered_segment_matches':0};assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    assert m['training_prose_payload_files']==['original-knowledge.jsonl'] and m['provenance_metadata_payload_not_independent_training_samples']==['source-occurrences.jsonl','document-contexts.jsonl','mandatory-segment-relations.jsonl','excluded-source-metadata.jsonl','license-context.jsonl']
    for key in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[key])is int and m[key]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed' and sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    return {'state':'independent_Text_grapheme_two_mandatory_source_segments_full_scope_caveat_excluded_WPT_gap_prior_corpus_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'both_original_segments_mandatory_and_not_falsely_contiguous':True,'single_exact_WPT_gap_excluded_from_training_prose_and_not_executed':True,'extended_legacy_tailoring_operation_and_scope_conditions_complete':True,'actual_ED_source_explicit_document_grant_and_full_NOTICE_verified':True,'remaining_multilingual_tailoring_list_held_unchanged':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in ['validate_w3c_css_text_original.py','validate_w3c_css_grid_ordered.py','validate_w3c_css_grid_sizing.py','validate_w3c_css_grid_painting_note.py','validate_w3c_css_grid_token_paragraph.py','validate_w3c_css_grid_structured.py','validate_w3c_css_grid_occurrence_reuse.py','validate_w3c_css_grid_original.py','validate_w3c_css_named_colour.py','validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted audit bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
