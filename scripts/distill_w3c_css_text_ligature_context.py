#!/usr/bin/env python3
"""One narrowly qualified original ligature rule/example/exception association."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_text_source_association as prior
import distill_w3c_css_text_original as text_source
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-text3-ligature-context-001-plan.json'
PLAN_SHA='0f074987b13e3907455ebf08ed394fdb6b9f165a8f2a9f3f87cc19f986cce830'
OUTPUT='catalog/distilled/w3c-css-text3/ligature-context-001'
REPEAT='unchanged_after_complete_Text_ligature_rule_example_exception_exact_literal_figure_provenance_all_prior_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_text_ligature_context.py',*prior.SCRIPTS]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


def exact_literal_figure_labels(raw,start,text):
    if not re.fullmatch(r'\s*<figure>\s*<strong style="letter-spacing: 0.5em">filial</strong> vs <strong style="letter-spacing: 0.5em">ﬁlial</strong>\s*</figure>\s*</div>\s*',raw):raise ValueError('Only the exact original inert filial/fi-ligature figure and source closure allowed')
    labels=[]
    for order,m in enumerate(re.finditer(r'<strong style="(letter-spacing: 0.5em)">([^<]+)</strong>',raw),1):
        a,b=start+m.start(2),start+m.end(2);token=m.group(2);labels.append({'ordinal_in_original_figure':order,'source_literal_label_original':token,'unicode_codepoints_in_literal_order':[f'U+{ord(c):04X}' for c in token],'source_style_attribute_original_as_inert_data':m.group(1),'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(text[:a].encode()),'utf8_byte_end':len(text[:b].encode()),'normalization_shaping_rendering_or_visual_comparison_performed':False})
    if len(labels)!=2 or labels[1]['unicode_codepoints_in_literal_order'][0]!='U+FB01':raise ValueError('Exact original distinct codepoint labels required without normalization')
    return labels


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified ligature-context plan required')
    p=read(plan_path);base=p['frozen_source_association_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen source-association/qualification/anchor differs')
    _,bp,notices,mfs,files,_,_,text,*_=prior.inputs(ROOT/base['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Actual fixed Text document and data grant required')
    am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Exact accepted closing source association output required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=prior.prior.verify_complete_corpus(files)
    if (len(files),records)!=(115,2163):raise ValueError('All prior source associations/increments and original corpus required exactly once')
    covered=[]
    for name in mfs:
        om,og=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (om.get('source_repo'),om.get('source_revision'),om.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=36:raise ValueError('Every previous original Text source occurrence must be protected')
    q=read(ROOT/scope['path']);oldq=read(ROOT/q['previous_qualification']['path'])
    if sha((ROOT/q['previous_qualification']['path']).read_bytes())!=q['previous_qualification']['sha256'] or any(q[k]!=p[k] for k in ('selected_original_segments','source_envelope','excluded_source_gaps','literal_figure_labels_as_provenance_not_visual_judgements')) or q['resolved_original_held_case']!=oldq['remaining_reviewed_source_cases_held_not_materialized'][0] or q['remaining_reviewed_source_cases_held_not_materialized']!=oldq['remaining_reviewed_source_cases_held_not_materialized'][1:]:raise ValueError('Resolve only the exact full ligature held case, preserving the other two')
    segments=p['selected_original_segments'];gaps=p['excluded_source_gaps']
    if len(segments)!=3 or len(gaps)!=2:raise ValueError('Exactly three complete mandatory prose segments/two source gaps required')
    blocks={(m.start(),m.end()):m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};forbidden=list(re.finditer(r'<!--.*?-->|<(style|script|pre|wpt|figure|xmp)\b[^>]*>.*?</\1>',text,re.I|re.S));units=[];last=-1
    for s in segments:
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not last<a<b or (a,b) not in blocks or s['source_blank_line_blocks']!=1:raise ValueError('Ordered complete unchanged prose paragraphs required')
        last=b;raw=blocks[a,b]
        if sha(raw.encode())!=s['source_raw_segment_sha256'] or any(x.start()<b and a<x.end() for x in forbidden) or any(lo<b and a<hi for lo,hi in covered):raise ValueError('Prose cannot contain excluded metadata or overlap previous Text source')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Exact global original UTF8/line span required')
        h=prior.literal_heading_chain(text,a)[-1]
        if (h['source_unicode_start'],h['source_unicode_end'],h['source_heading_original'])!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or s['section_id_original']!='letter-spacing-property' or s['section_informative_marker_original'] is not None:raise ValueError('Actual letter-spacing heading and null marker required')
        plain,events=text_source.parse_unit(raw,a)
        if sha(raw.encode()) in known or sha(plain.encode()) in known:raise ValueError('Existing original prose requires non-new reuse qualification')
        units.append((s,raw,plain,events))
    if [s['role_in_association'] for s,_,_,_ in units]!=['complete_original_optional_ligature_condition_and_font_feature_override','mandatory_complete_original_example_prose_with_literal_opening_div','mandatory_complete_original_OpenType_required_optional_and_broken_font_exception_note']:raise ValueError('All original rule/example/exception roles required')
    if not all(token in units[0][2] for token in ('not zero','optional ligatures',"'font-feature-settings'",'take precedence over this rule')) or not all(token in units[2][2] for token in ('rlig','broken fonts','does not define or override such exceptional handling')) or 'as it will prevent even spacing of the text' not in units[1][2]:raise ValueError('Full original condition/override/example/exception prose required')
    if not units[1][1].startswith('\t<div class="example">') or '</div>' in units[1][1]:raise ValueError('Keep actual literal opening div without inventing its closure')
    gap_info=[];labels=[]
    for index,(left,right,g) in enumerate(zip(segments,segments[1:],gaps)):
        a,b=left['unicode_end'],right['unicode_start'];raw=text[a:b]
        if (g['unicode_start'],g['unicode_end'])!=(a,b) or sha(raw.encode())!=g['source_gap_raw_sha256'] or (len(text[:a].encode()),len(text[:b].encode()))!=(g['utf8_byte_start'],g['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(g['source_start_line'],g['source_end_line']):raise ValueError('Exact complete gap source provenance required')
        if index==0:
            if g['gap_kind']!='complete_original_WPT_metadata_excluded_from_training_prose' or not re.fullmatch(r'\s*<wpt\b[^>]*>[\s\S]*?</wpt>\s*',raw) or raw.count('<wpt')!=raw.count('</wpt>') or raw.count('<wpt')!=1:raise ValueError('Only the complete original inert WPT metadata gap required')
        else:
            if g['gap_kind']!='exact_original_literal_ligature_figure_and_example_closure_provenance_not_training_or_rendering':raise ValueError('Only exact original literal figure/closure provenance allowed')
            labels=exact_literal_figure_labels(raw,a,text)
        if g['training_prose'] is not False or g['source_styles_tests_or_markup_executed'] is not False or g['native_assets_downloaded'] is not False:raise ValueError('Source gaps are provenance only, never training/rendering/native assets')
        gap_info.append((g,raw))
    if labels!=p['literal_figure_labels_as_provenance_not_visual_judgements']:raise ValueError('Exact literal glyph/style labels must remain inert original data')
    a,b=segments[0]['unicode_start'],segments[-1]['unicode_end'];e=p['source_envelope']
    if (e['unicode_start'],e['unicode_end'])!=(a,b) or sha(text[a:b].encode())!=e['source_envelope_raw_sha256'] or (len(text[:a].encode()),len(text[:b].encode()))!=(e['utf8_byte_start'],e['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(e['source_start_line'],e['source_end_line']) or len(text[a:b].encode())!=1361:raise ValueError('Exact complete ligature context source envelope required')
    derived=' '.join(plain for _,_,plain,_ in units)
    if sha(derived.encode()) in known:raise ValueError('Existing whole original association cannot be counted new')
    pre=p['preflight_not_yet_materialized']
    if (pre['included_original_prose_bytes'],pre['source_envelope_bytes'],pre['existing_original_knowledge_files_checked'],pre['existing_original_knowledge_records_checked'],pre['remaining_reviewed_held_case_groups'])!=(994,1361,115,2163,2):raise ValueError('Exact qualified source/corpus/remaining-held counts required')
    return p,bp,notices,mfs,files,records,text,units,gap_info,labels,derived


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units,gaps,labels,derived=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded ligature-context output required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_source_association_plan_sha256':p['frozen_source_association_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/corpus/plan/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New ligature association must follow latest accepted exact plan')
    kid='w3c-text3-ligature-context-'+digest([p['repo'],p['revision'],p['document_path'],[sha(raw.encode()) for _,raw,_,_ in units]]);cid='w3c-text3-ligature-context-document-'+digest([kid,p['source_envelope']]);labelled=[{'role_in_association':s['role_in_association'],'source_raw_prose_segment_original':raw,'source_raw_prose_segment_sha256':sha(raw.encode()),'derived_prose_segment_plain_text':plain} for s,raw,plain,_ in units]
    knowledge=[{'sample_id':kid,'knowledge_kind':'complete_original_ligature_rule_example_and_OpenType_exception_association','all_three_original_prose_segments_mandatory':True,'source_prose_segments_original':labelled,'derived_plain_text':derived,'source_envelope':p['source_envelope'],'derived_text_is_assembled_from_labelled_segments_not_a_continuous_literal_quote':True,'WPT_figure_style_and_closure_payload_is_training_prose':False,'source_segment_note_figure_label_is_independent_training_sample':False,'original_prose_rewritten':False,'source_instructions_executed':False,'Unicode_normalization_shaping_rendering_or_visual_comparison_performed':False,'human_preference_vote':False,'universal_ligature_prohibition':False}]
    occurrences=[];relations=[]
    for index,(s,raw,plain,events) in enumerate(units,1):
        sid='w3c-text3-ligature-segment-'+digest([kid,index,s]);oid='w3c-text3-ligature-occurrence-'+digest([sid,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_segment_id':sid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_prose_bytes_or_whitespace_rewritten':False});relations.append({'relation_id':'w3c-text3-ligature-mandatory-'+digest([kid,sid]),'knowledge_sample_id':kid,'source_segment_id':sid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_in_source_association':index,'role_in_association':s['role_in_association'],'original_prose_segment_mandatory':True,'source_raw_prose_segment_sha256':sha(raw.encode()),'source_unicode_start':s['unicode_start'],'source_unicode_end':s['unicode_end'],'source_utf8_byte_start':s['utf8_byte_start'],'source_utf8_byte_end':s['utf8_byte_end'],'literal_markup_events_as_inert_data':events,'segment_is_independent_training_sample':False})
    contexts=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_ids':[r['occurrence_id'] for r in occurrences],'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'document_editor_lines_original':bp['document_editor_lines_original'],'literal_source_heading_chain_original':prior.literal_heading_chain(text,units[0][0]['unicode_start']),'section_informative_marker_original':None,'all_three_original_prose_segments_mandatory':True,'example_opening_tag_and_original_closure_in_separate_source_records':True,'DOM_scope_or_close_tags_inferred':False,'gap_figure_label_payload_is_training_prose':False,'per_association_authorship_formal_approval_or_visual_judgement_verified':False}]
    gaprows=[{'gap_id':'w3c-text3-ligature-provenance-gap-'+digest([kid,g]),'knowledge_sample_id':kid,**g,'source_gap_raw_original_as_provenance_only':raw,'gap_payload_is_training_prose_or_new_sample':False} for g,raw in gaps]
    figure=[{'relation_id':'w3c-text3-literal-ligature-figure-label-'+digest([kid,row]),'knowledge_sample_id':kid,'source_figure_provenance_gap_id':gaprows[1]['gap_id'],**row,'label_is_native_asset_preference_vote_or_independent_sample':False,'font_metrics_or_rendered_comparison_verified':False} for row in labels]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged original CSS Text ligature rule, complete example prose and OpenType exception note.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: ED; Work Status: Testing.\nDerivative changes: three mandatory original prose segments with exact source/heading/gap/figure-label relations. WPT and one exact original textual figure/style/closing-div fragment remain provenance outside training prose. Literal tags/Unicode labels/styles preserved without DOM closure inference, normalization, CSS execution, shaping, rendering or visual judgement. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Text_source':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_font_image_Unicode_data_or_program_permissions_inferred':False,'source_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-source-segment-relations.jsonl':relations,'excluded-source-metadata.jsonl':gaprows,'literal-figure-label-relations.jsonl':figure,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_prose_segments':3,'new_original_source_occurrences':3,'new_original_document_contexts':1,'mandatory_prose_relations':3,'excluded_WPT_metadata_gaps':1,'excluded_exact_literal_figure_and_closure_fragments':1,'literal_figure_label_relations_not_samples_or_native_assets':2,'included_original_prose_bytes':994,'source_envelope_bytes':1361,'remaining_reviewed_held_case_groups':2,'new_independent_segment_note_figure_or_label_samples':0,'exact_prior_original_prose_or_association_matches':0}
    m={'state':'qualified_complete_original_Text_ligature_rule_example_exception_and_literal_figure_provenance_prepared','ligature_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'figure_label_and_source_gap_payloads_outside_training_prose':['excluded-source-metadata.jsonl','literal-figure-label-relations.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
