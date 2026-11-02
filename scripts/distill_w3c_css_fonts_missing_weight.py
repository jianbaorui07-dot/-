#!/usr/bin/env python3
"""Whole missing-weight source context and captions; original image paths stay reference-only."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_weight_context as prior
import distill_w3c_css_fonts_optical_sizing as caption_source
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-missing-weight-context-001-plan.json'
PLAN_SHA='033b108f7149a4368b6571f97eec3a6f3aff0442e89c849c1fd2782ba7a53d86'
OUTPUT='catalog/distilled/w3c-css-fonts4/missing-weight-context-001'
REPEAT='unchanged_after_complete_Fonts_missing_weight_nearby_variable_fractional_synthetic_rules_all_captions_reference_only_images_exact_gaps_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_missing_weight.py',*prior.SCRIPTS]
ROLES=['mandatory_complete_missing_face_nearby_weight_directions_and_precise_algorithm_reference','mandatory_complete_original_image_dependent_example_intro_and_Grey_missing_face_explanation','mandatory_complete_original_400_700_900_weight_family_figure_caption','mandatory_complete_original_300_600_weight_family_figure_caption','mandatory_complete_variable_weight_range_as_individual_faces_wght_and_fractional_weight_rule','mandatory_complete_synthesized_bold_source_claim_matching_treatment_and_font_synthesis_opt_out']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact accepted missing-weight context plan required')
    p=read(plan_path);base=p['frozen_weight_definition_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen complete source qualification/preceding plan/anchor differs')
    _,bp,notices,mfs,files,records,text,_,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Closing complete numeric-relative source required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=prior.prior.corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(124,2177) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All124 prior original files2177 records/fixed Fonts identity required')
    if type(p['missing_weight_context_version'])is not int or p['missing_weight_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed narrow missing-weight version/cloud boundaries required')
    q=read(ROOT/scope['path']);keys=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','source_only_original_figure_contexts','related_existing_numeric_weight_context_reference')
    if any(q[k]!=p[k] for k in keys) or q['whole_document_or_continuous_task_completed'] is not False or len(q['remaining_reviewed_cases_held_not_materialized'])!=1:raise ValueError('Full source scope/family-name hold/open task required')
    ss=p['mandatory_original_segments']
    if len(ss)!=6 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All six whole missing-weight source segments required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=18:raise ValueError('All eighteen old Fonts source ranges required')
    allblocks={(v.start(),v.end()):v.group() for v in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};starts={a for a,b in allblocks};ends={b for a,b in allblocks};units=[];seen=set();last=-1
    for i,s in enumerate(ss):
        a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
        if type(a)is not int or type(b)is not int or not last<a<b or any(lo<b and a<hi for lo,hi in covered) or sha(raw.encode())!=s['source_raw_segment_sha256']:raise ValueError('Exact ordered unique missing-weight source ranges required')
        last=b
        if (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']) or prior.prior.headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Exact global UTF8/line/full headings/null source metadata required')
        if '<!--' in raw or re.search(r'<(?:script|style|pre|wpt|img|figure)\b',raw,re.I):raise ValueError('Source image/code/comment instructions stay outside training segments')
        if i in (2,3):plain,events=caption_source.parse_caption(raw,a)
        else:
            if i==1:
                opening='\t<div class="example" id="ex-nearby-weights">\n';ea=a-len(opening)
                if text[ea:a]!=opening or (ea,b) not in allblocks:raise ValueError('Whole original example prose after exact div opening required')
            elif (a,b) not in allblocks:raise ValueError('Whole original nearby/variable/synthetic rule paragraphs required')
            plain,events=prior.prior.source.parse_unit(raw,a)
        rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Existing missing-weight source requires reference not recount')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    figs=p['source_only_original_figure_contexts'];expected=['images/optimaweights.png','images/hiraginoweights.png']
    if len(figs)!=2:raise ValueError('Both complete original figure/image contexts required')
    for i,(fig,path) in enumerate(zip(figs,expected),1):
        sel=fig['source_figure_selector'];a,b=sel['unicode_start'],sel['unicode_end'];raw=text[a:b];image=re.search(r'<img alt="([^"]*)" src="([^"]*)" width="([^"]*)" height="([^"]*)">',raw)
        if sha(raw.encode())!=sel['source_raw_figure_sha256'] or not raw.startswith('\t\t<figure>') or not raw.endswith('</figure>') or not image or (image.group(),*image.groups())!=(fig['source_img_tag_original'],fig['source_image_alt_original'],fig['source_image_path_original'],fig['source_width_original'],fig['source_height_original']) or fig['source_image_path_original']!=path or fig['ordinal_in_original_example']!=i or any(fig[k] is not False for k in ('native_image_bytes_or_SHA_verified','native_image_data_licence_inferred_from_document_grant','source_caption_or_typographer_statement_is_new_human_vote_or_current_visual_review')) or units[i+1][1] not in raw:raise ValueError('Exact original caption and reference-only image data required')
    env=p['source_envelope'];ea,eb=env['unicode_start'],env['unicode_end'];gaps=p['excluded_between_segment_source_gaps']
    if (ea,eb)!=(ss[0]['unicode_start'],ss[-1]['unicode_end']) or sha(text[ea:eb].encode())!=env['source_raw_envelope_sha256'] or len(gaps)!=5:raise ValueError('Whole original missing-weight source envelope required')
    patterns=[r'\s*<div class="example" id="ex-nearby-weights">\s*',r'\s*<figure>\s*'+re.escape(figs[0]['source_img_tag_original'])+r'\s*',r'\s*</figure>\s*<figure>\s*'+re.escape(figs[1]['source_img_tag_original'])+r'\s*',r'\s*</figure>\s*</div>\s*',r'\n\n']
    for left,right,gap,pattern in zip(ss,ss[1:],gaps,patterns):
        a,b=left['unicode_end'],right['unicode_start'];raw=text[a:b]
        if (gap['unicode_start'],gap['unicode_end'])!=(a,b) or sha(raw.encode())!=gap['source_raw_gap_sha256'] or not re.fullmatch(pattern,raw) or gap['training_prose'] is not False or gap['source_program_styles_or_image_instructions_executed'] is not False:raise ValueError('Exact excluded div/figure/image/whitespace gap partition required')
    if len(text[ea:eb].encode())!=sum(len(raw.encode()) for _,raw,_,_ in units)+sum(len(text[g['unicode_start']:g['unicode_end']].encode()) for g in gaps) or p['preflight_not_yet_materialized']['source_envelope_bytes']!=len(text[ea:eb].encode()):raise ValueError('Complete UTF8 source envelope must exactly partition')
    ref=p['related_existing_numeric_weight_context_reference'];matches=[r for r in ag['original-knowledge.jsonl'] if r['sample_id']==ref['original_knowledge_sample_id']]
    if ref['manifest']!=anchor['path'] or ref['manifest_sha256']!=anchor['sha256'] or len(matches)!=1 or 'numeric_and_relative_weight' not in matches[0]['knowledge_kind'] or ref['copied_or_recounted_as_new_knowledge'] is not False:raise ValueError('Existing full numeric-relative source context reference required unchanged')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact missing-weight context output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_weight_definition_plan_sha256':p['frozen_weight_definition_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted missing-weight handoff required')
    kid='w3c-fonts4-missing-weight-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-missing-weight-occurrence-'+digest([kid,i,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_bytes_or_whitespace_rewritten':False});segments.append({'relation_id':'w3c-fonts4-missing-weight-segment-'+digest([kid,i,s]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'segment_is_independent_training_sample':False})
        if events:markup.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'event_columns':columns,'source_literal_event_rows':[[event[key] for key in columns] for event in events],'source_tags_or_references_interpreted_or_executed':False,'implicit_paragraph_or_DOM_scope_inferred':False})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'derived_plain_text':' '.join('['+s['role_in_association']+'] '+plain for s,_,plain,_ in units),'plaintext_transformation':'One complete source association with six labelled original spans, not a continuous literal quotation. Source example prose and both complete captions retained together without claiming native visual grounding. Literal caption/inline tags removed inertly, references decoded and whitespace collapsed; all nearby-face/variable-range/individual-weights/wght/fractional/synthesized-bold/matching-treatment/opt-out conditions retained. Original div/figure/image structure is provenance only, no DOM closure or rendering inference.','knowledge_kind':'complete_original_missing_weight_nearby_variable_fractional_and_synthetic_rules_with_source_only_caption_context','source_prose_rewritten':False,'source_markup_styles_or_instructions_executed':False,'source_typographer_statement_is_new_human_preference_vote':False,'source_typographer_statement_independently_verified':False,'original_image_dependent_example_prose_is_standalone_visually_grounded_sample':False,'source_segments_captions_or_images_are_independent_training_samples':False,'full_font_matching_algorithm_claimed_delivered':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'native_image_visual_grounding_verified':False}]
    contexts=[{'knowledge_sample_id':kid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'segment_heading_chains_original':[s['section_heading_chain_original'] for s,_,_,_ in units],'source_envelope_original':p['source_envelope'],'native_images_or_current_visual_review_verified':False,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    captions=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[i+2]['occurrence_id'],'ordinal_in_original_example':i+1,'source_caption_original':units[i+2][1],'derived_caption_plain_text':units[i+2][2],'source_image_path_original':fig['source_image_path_original'],'caption_is_independent_training_sample_or_new_human_vote':False,'native_visual_grounding_or_current_visual_review_verified':False} for i,fig in enumerate(p['source_only_original_figure_contexts'])]
    figures=[{'knowledge_sample_id':kid,**fig,'source_image_downloaded_or_rendered':False,'source_only_reference_not_accepted_native_asset':True} for fig in p['source_only_original_figure_contexts']]
    gaps=[{'knowledge_sample_id':kid,**gap,'source_raw_gap_original':text[gap['unicode_start']:gap['unicode_end']]} for gap in p['excluded_between_segment_source_gaps']]
    ref=p['related_existing_numeric_weight_context_reference'];refs=[{'knowledge_sample_id':kid,**ref,'reference_is_independent_new_sample_or_human_vote':False}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts missing-weight source context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: entire nearby-face, variable-range/fractional and synthesized-bold source rules associated with complete original example prose and both captions. Exact original image tags/alt/path/string dimensions and div/figure delimiters kept separately as provenance/reference-only data, without native bytes/SHA/image-permission/visual-grounding inference. Original typographer statement is source text, not new human votes or an independently verified universal claim. Existing numeric-relative context linked without copy/recount; precise font-matching algorithm remains a source reference. No source program/style/test/font/image download, execution, shaping or rendering. Only standalone repository notice line-end whitespace normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_rule_and_caption_text':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':segments,'source-caption-relations.jsonl':captions,'reference-only-image-contexts.jsonl':figures,'compact-literal-markup-provenance.jsonl':markup,'excluded-source-gap-provenance.jsonl':gaps,'related-existing-source-reference.jsonl':refs,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':6,'new_original_source_occurrences':6,'new_original_document_contexts':1,'mandatory_original_figure_captions_not_new_votes':2,'reference_only_image_links_not_native_assets':2,'existing_numeric_weight_context_references_not_new_samples':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_groups_not_new_samples':len(markup),'excluded_between_segment_source_gaps':5,'source_raw_included_segment_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_example_caption_image_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_missing_weight_nearby_variable_fractional_synthetic_rules_captions_reference_only_images_prepared','missing_weight_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Bounded output or cloud reserve reached')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as folder:
        ready=Path(folder)/'verified';ready.mkdir()
        for name,b in data.items():(ready/name).write_bytes(b)
        ready.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'derived_payload_bytes':size}))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--plan',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--offline',action='store_true',required=True);a=ap.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.plan,a.output)
