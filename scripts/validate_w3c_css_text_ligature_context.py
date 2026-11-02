#!/usr/bin/env python3
"""Independent full ligature prose, exact figure provenance, corpus and NOTICE audit."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_text_source_association as prior
import validate_w3c_css_text_original as text_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-text3-ligature-context-001-plan.json'
PLAN_SHA='0f074987b13e3907455ebf08ed394fdb6b9f165a8f2a9f3f87cc19f986cce830'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def digest(v):return grid.digest(v)


def independent_figure_labels(raw,start,text):
    opening='<strong style="letter-spacing: 0.5em">';closing='</strong>';found=[];previous=0
    while True:
        lo=raw.find(opening,previous)
        if lo<0:break
        a=lo+len(opening);b=raw.index(closing,a);found.append((a,b,raw[a:b]));previous=b+len(closing)
    assert len(found)==2 and [token for _,_,token in found]==['filial','ﬁlial'] and raw.count('<strong')==raw.count('</strong>')==2
    assert re.fullmatch(r'\s*<figure>\s*'+re.escape(opening+'filial'+closing)+' vs '+re.escape(opening+'ﬁlial'+closing)+r'\s*</figure>\s*</div>\s*',raw)
    labels=[]
    for order,(a,b,token) in enumerate(found,1):
        lo,hi=start+a,start+b;labels.append({'ordinal_in_original_figure':order,'source_literal_label_original':token,'unicode_codepoints_in_literal_order':['U+'+format(ord(c),'04X') for c in token],'source_style_attribute_original_as_inert_data':'letter-spacing: 0.5em','unicode_start':lo,'unicode_end':hi,'utf8_byte_start':len(text[:lo].encode()),'utf8_byte_end':len(text[:hi].encode()),'normalization_shaping_rendering_or_visual_comparison_performed':False})
    assert labels[1]['unicode_codepoints_in_literal_order'][0]=='U+FB01';return labels


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='qualified_complete_original_Text_ligature_rule_example_exception_and_literal_figure_provenance_prepared' and type(m['ligature_context_version'])is int and m['ligature_context_version']==1
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','mandatory-source-segment-relations.jsonl','excluded-source-metadata.jsonl','literal-figure-label-relations.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert m['training_prose_payload_files']==['original-knowledge.jsonl'] and m['figure_label_and_source_gap_payloads_outside_training_prose']==['excluded-source-metadata.jsonl','literal-figure-label-relations.jsonl']
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_source_association_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    base,scope,anchor=[p[k] for k in ('frozen_source_association_plan','source_scope_qualification','execution_anchor_manifest')]
    for e,key in [(base,'frozen_source_association_plan_sha256'),(scope,'qualified_source_scope_sha256'),(anchor,'execution_anchor_manifest_sha256')]:assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[key]
    av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256']
    scripts={'distill_w3c_css_text_ligature_context.py',*am['input_fingerprint']['scripts']};assert set(fp['scripts'])==scripts
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    bp=read(ROOT/text_source.FIRST_PLAN);assert sha((ROOT/text_source.FIRST_PLAN).read_bytes())==text_source.FIRST_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    oldp=read(ROOT/base['path']);increment=read(ROOT/oldp['frozen_original_increment_plan']['path']);corpus=read(ROOT/increment['frozen_original_knowledge_scope']['path']);files=dict(corpus['files']);assert len(files)==107 and corpus['original_knowledge_records']==2141
    mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[anchor['path']]=anchor['sha256'];assert fp['accepted_original_manifests']==mfs;covered=[]
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;om,og=grid.preceding.frozen(path);e=next(e for e in om['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
        if (om.get('source_repo'),om.get('source_revision'),om.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];entries=[x for x in read(oldmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'));oldrows=FIRST.checked_jsonl(path,e);records+=len(oldrows)
        for row in oldrows:known.update(sha(s.encode()) for s in FIRST.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==115 and records==m['frozen_prior_original_knowledge_records_checked']==2163 and len(covered)==36
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();assert len(doc)==p['source_document']['bytes']==317103 and sha(doc)==p['source_document']['sha256'] and hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==p['source_document']['git_blob_sha']
    q=read(ROOT/scope['path']);assert all(q[k]==p[k] for k in ('selected_original_segments','source_envelope','excluded_source_gaps','literal_figure_labels_as_provenance_not_visual_judgements'));old=q['previous_qualification'];assert sha((ROOT/old['path']).read_bytes())==old['sha256'];oldq=read(ROOT/old['path']);held=oldq['remaining_reviewed_source_cases_held_not_materialized'];assert len(held)==3 and q['resolved_original_held_case']==held[0] and held[0]['case']=='optional_ligature_rule_and_complete_OpenType_exception_note' and q['remaining_reviewed_source_cases_held_not_materialized']==held[1:] and len(held[1:])==2
    allblocks={};pos=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):allblocks[pos,pos+len(part)]=part
        pos+=len(part)
    assert pos==len(text);ss=p['selected_original_segments'];gaps=p['excluded_source_gaps'];assert len(ss)==3 and len(gaps)==2;forbidden=list(re.finditer(r'<!--.*?-->|<(style|script|pre|wpt|figure|xmp)\b[^>]*>.*?</\1>',text,re.I|re.S));units=[];last=-1
    roles=['complete_original_optional_ligature_condition_and_font_feature_override','mandatory_complete_original_example_prose_with_literal_opening_div','mandatory_complete_original_OpenType_required_optional_and_broken_font_exception_note'];assert [s['role_in_association'] for s in ss]==roles
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and last<a<b and (a,b) in allblocks;last=b;raw=allblocks[a,b];assert sha(raw.encode())==s['source_raw_segment_sha256'] and s['source_blank_line_blocks']==1 and not any(x.start()<b and a<x.end() for x in forbidden) and not any(lo<b and a<hi for lo,hi in covered)
        assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
        h=prior.independent_heading_chain(text,a)[-1];assert (h['source_unicode_start'],h['source_unicode_end'],h['source_heading_original'])==(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) and s['section_id_original']=='letter-spacing-property' and s['section_informative_marker_original'] is None
        plain,events=text_source.independent_unit(raw,a);assert sha(raw.encode()) not in known and sha(plain.encode()) not in known;units.append((s,raw,plain,events))
    assert all(token in units[0][2] for token in ('not zero','optional ligatures',"'font-feature-settings'",'take precedence over this rule')) and all(token in units[2][2] for token in ('rlig','broken fonts','does not define or override such exceptional handling')) and 'as it will prevent even spacing of the text' in units[1][2] and units[1][1].startswith('\t<div class="example">') and '</div>' not in units[1][1]
    gap_info=[];labels=[]
    for index,(left,right,gap) in enumerate(zip(ss,ss[1:],gaps)):
        a,b=left['unicode_end'],right['unicode_start'];raw=text[a:b];assert (gap['unicode_start'],gap['unicode_end'])==(a,b) and sha(raw.encode())==gap['source_gap_raw_sha256'] and (len(text[:a].encode()),len(text[:b].encode()))==(gap['utf8_byte_start'],gap['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(gap['source_start_line'],gap['source_end_line'])
        assert gap['training_prose'] is False and gap['source_styles_tests_or_markup_executed'] is False and gap['native_assets_downloaded'] is False
        if index==0:
            matches=list(re.finditer(r'<wpt\b[^>]*>[\s\S]*?</wpt>',raw));assert gap['gap_kind']=='complete_original_WPT_metadata_excluded_from_training_prose' and len(matches)==1 and raw.count('<wpt')==raw.count('</wpt>')==1 and not raw[:matches[0].start()].strip() and not raw[matches[0].end():].strip()
        else:assert gap['gap_kind']=='exact_original_literal_ligature_figure_and_example_closure_provenance_not_training_or_rendering';labels=independent_figure_labels(raw,a,text)
        gap_info.append((gap,raw))
    assert labels==p['literal_figure_labels_as_provenance_not_visual_judgements'];a,b=ss[0]['unicode_start'],ss[-1]['unicode_end'];e=p['source_envelope'];assert (e['unicode_start'],e['unicode_end'])==(a,b) and sha(text[a:b].encode())==e['source_envelope_raw_sha256'] and (len(text[:a].encode()),len(text[:b].encode()))==(e['utf8_byte_start'],e['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(e['source_start_line'],e['source_end_line']) and len(text[a:b].encode())==1361
    derived=' '.join(plain for _,_,plain,_ in units);assert sha(derived.encode()) not in known;pre=p['preflight_not_yet_materialized'];assert (pre['included_original_prose_bytes'],pre['source_envelope_bytes'],pre['existing_original_knowledge_files_checked'],pre['existing_original_knowledge_records_checked'],pre['remaining_reviewed_held_case_groups'])==(994,1361,115,2163,2)
    kid='w3c-text3-ligature-context-'+digest([p['repo'],p['revision'],p['document_path'],[sha(raw.encode()) for _,raw,_,_ in units]]);cid='w3c-text3-ligature-context-document-'+digest([kid,p['source_envelope']]);labelled=[{'role_in_association':s['role_in_association'],'source_raw_prose_segment_original':raw,'source_raw_prose_segment_sha256':sha(raw.encode()),'derived_prose_segment_plain_text':plain} for s,raw,plain,_ in units]
    assert g['original-knowledge.jsonl']==[{'sample_id':kid,'knowledge_kind':'complete_original_ligature_rule_example_and_OpenType_exception_association','all_three_original_prose_segments_mandatory':True,'source_prose_segments_original':labelled,'derived_plain_text':derived,'source_envelope':p['source_envelope'],'derived_text_is_assembled_from_labelled_segments_not_a_continuous_literal_quote':True,'WPT_figure_style_and_closure_payload_is_training_prose':False,'source_segment_note_figure_label_is_independent_training_sample':False,'original_prose_rewritten':False,'source_instructions_executed':False,'Unicode_normalization_shaping_rendering_or_visual_comparison_performed':False,'human_preference_vote':False,'universal_ligature_prohibition':False}]
    expected_o=[];expected_r=[]
    for index,(s,raw,plain,events) in enumerate(units,1):
        sid='w3c-text3-ligature-segment-'+digest([kid,index,s]);oid='w3c-text3-ligature-occurrence-'+digest([sid,s]);expected_o.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_segment_id':sid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_prose_bytes_or_whitespace_rewritten':False});expected_r.append({'relation_id':'w3c-text3-ligature-mandatory-'+digest([kid,sid]),'knowledge_sample_id':kid,'source_segment_id':sid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_in_source_association':index,'role_in_association':s['role_in_association'],'original_prose_segment_mandatory':True,'source_raw_prose_segment_sha256':sha(raw.encode()),'source_unicode_start':s['unicode_start'],'source_unicode_end':s['unicode_end'],'source_utf8_byte_start':s['utf8_byte_start'],'source_utf8_byte_end':s['utf8_byte_end'],'literal_markup_events_as_inert_data':events,'segment_is_independent_training_sample':False})
    assert g['source-occurrences.jsonl']==expected_o and g['mandatory-source-segment-relations.jsonl']==expected_r
    assert g['document-contexts.jsonl']==[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_ids':[r['occurrence_id'] for r in expected_o],'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'document_editor_lines_original':bp['document_editor_lines_original'],'literal_source_heading_chain_original':prior.independent_heading_chain(text,units[0][0]['unicode_start']),'section_informative_marker_original':None,'all_three_original_prose_segments_mandatory':True,'example_opening_tag_and_original_closure_in_separate_source_records':True,'DOM_scope_or_close_tags_inferred':False,'gap_figure_label_payload_is_training_prose':False,'per_association_authorship_formal_approval_or_visual_judgement_verified':False}]
    expected_g=[{'gap_id':'w3c-text3-ligature-provenance-gap-'+digest([kid,gap]),'knowledge_sample_id':kid,**gap,'source_gap_raw_original_as_provenance_only':raw,'gap_payload_is_training_prose_or_new_sample':False} for gap,raw in gap_info];assert g['excluded-source-metadata.jsonl']==expected_g
    assert g['literal-figure-label-relations.jsonl']==[{'relation_id':'w3c-text3-literal-ligature-figure-label-'+digest([kid,row]),'knowledge_sample_id':kid,'source_figure_provenance_gap_id':expected_g[1]['gap_id'],**row,'label_is_native_asset_preference_vote_or_independent_sample':False,'font_metrics_or_rendered_comparison_verified':False} for row in labels]
    ne=bp['shared_git_document_licence_evidence']['LICENSE.md'];original_notice=(ROOT/ne['cache']/ne['git_blob_sha']).read_text();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(original_notice.encode())==ne['sha256'] and sha(official.encode())==bp['full_notice']['sha256'] and 'All documents in this Repository are licensed by contributors' in original_notice
    notice=('Unchanged original CSS Text ligature rule, complete example prose and OpenType exception note.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: ED; Work Status: Testing.\nDerivative changes: three mandatory original prose segments with exact source/heading/gap/figure-label relations. WPT and one exact original textual figure/style/closing-div fragment remain provenance outside training prose. Literal tags/Unicode labels/styles preserved without DOM closure inference, normalization, CSS execution, shaping, rendering or visual judgement. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice and g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Text_source':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_font_image_Unicode_data_or_program_permissions_inferred':False,'source_instructions_executed':False}]
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_prose_segments':3,'new_original_source_occurrences':3,'new_original_document_contexts':1,'mandatory_prose_relations':3,'excluded_WPT_metadata_gaps':1,'excluded_exact_literal_figure_and_closure_fragments':1,'literal_figure_label_relations_not_samples_or_native_assets':2,'included_original_prose_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':len(text[a:b].encode()),'remaining_reviewed_held_case_groups':len(held)-1,'new_independent_segment_note_figure_or_label_samples':0,'exact_prior_original_prose_or_association_matches':0};assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for key in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[key])is int and m[key]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed' and sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    helpers=['validate_w3c_css_text_source_association.py',*av['independent_helper_fingerprints']]
    return {'state':'independent_complete_Text_ligature_condition_override_example_OpenType_exception_exact_inert_figure_prior_corpus_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'all_prior_Text_source_occurrence_ranges_verified':len(covered),'all_three_complete_original_prose_segments_mandatory':True,'exact_literal_figure_styles_labels_and_closure_preserved_outside_training_prose':True,'Unicode_normalization_CSS_execution_shaping_rendering_or_visual_judgement_performed':False,'only_qualified_ligature_held_case_resolved_other_two_preserved':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in helpers}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted audit bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
