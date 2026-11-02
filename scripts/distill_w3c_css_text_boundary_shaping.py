#!/usr/bin/env python3
"""All original boundary-shaping conditions/cases; WPT and inactive comment stay provenance."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_text_cursive_context as prior
import distill_w3c_css_text_source_association as source_context
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_original as text_source
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-text3-boundary-shaping-001-plan.json'
PLAN_SHA='e5af7a0219ba4e69f5b7e06e4bfdcc1dd104d4f979505657571a4def9908fc3f'
OUTPUT='catalog/distilled/w3c-css-text3/boundary-shaping-001'
REPEAT='unchanged_after_complete_Text_boundary_shaping_all_any_conditions_practical_cases_exact_WPT_inactive_comment_gaps_prior_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_text_boundary_shaping.py',*prior.SCRIPTS]
ROLES=['mandatory_original_must_break_when_any_condition_applies_intro',*[f'mandatory_original_unordered_any_condition_{i}' for i in (1,2,3)],'mandatory_original_must_not_break_without_effective_glyph_change','mandatory_original_otherwise_should_not_reasonable_possible_font_technology_rule','mandatory_complete_original_reasonable_and_possible_Arabic_shaping_case','mandatory_complete_original_possible_but_unreasonable_twenty_character_context_case','mandatory_complete_original_impossible_partial_font_weight_and_ampersand_ligature_case']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertBoundaryProse(text_source.InertOriginalMarkup):
    def handle_starttag(self,tag,attrs):
        if tag=='li':
            if attrs:raise ValueError('Only the literal original li opening token allowed')
            lo=self.pos();token=self.get_starttag_text();self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':token,'source_unicode_start':self.start+lo,'source_unicode_end':self.start+lo+len(token),'source_attributes_as_inert_data':[]})
        else:super().handle_starttag(tag,attrs)
    def handle_endtag(self,tag):
        if tag=='li':raise ValueError('Retain omitted original li endings without invented closure')
        super().handle_endtag(tag)


def parse_prose(raw,start):
    p=InertBoundaryProse(raw,start);p.feed(raw);p.close();return ' '.join(''.join(p.parts).split()),p.events


def exact_gap(raw,kind,index):
    if index==0:
        if kind!='literal_original_unordered_list_opening_not_training_prose' or not re.fullmatch(r'\s*<ul>\s*',raw):raise ValueError('Exact original unordered list opening only')
    elif index in (1,2,3,4,5):
        expected='complete_original_WPT_metadata'+('_and_literal_unordered_list_closure' if index==3 else '')+'_outside_training_prose';pattern=r'\s*<wpt\b[^>]*>[\s\S]*?</wpt>\s*'+(r'</ul>\s*' if index==3 else '')
        if kind!=expected or not re.fullmatch(pattern,raw) or raw.count('<wpt')!=raw.count('</wpt>') or raw.count('<wpt')!=1 or '<!--' in raw:raise ValueError('Exactly one whole original WPT block and qualified literal closure only')
    elif kind!='original_blank_line_separator' or raw!='\n\n':raise ValueError('Only exact original blank-line separators allowed')


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified complete boundary-shaping plan required')
    p=read(plan_path);base=p['frozen_cursive_context_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen cursive context/source qualification/anchor differs')
    _,bp,notices,mfs,files,_,text,*_=prior.inputs(ROOT/base['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Actual fixed Text source/document data grant required')
    am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Exact accepted closing cursive context required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(117,2165):raise ValueError('All prior context/source/corpus files required exactly once')
    covered=[]
    for name in mfs:
        om,og=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (om.get('source_repo'),om.get('source_revision'),om.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=43:raise ValueError('Every prior original Text range must be protected')
    q=read(ROOT/scope['path']);old=q['previous_qualification'];oldq=read(ROOT/old['path'])
    keys=('selected_original_source_prose_segments','source_envelope','excluded_between_segment_source_gaps','excluded_trailing_inactive_comment_and_closure','source_unordered_list_selector','related_existing_adjacency_exception_reference_not_new_knowledge')
    if sha((ROOT/old['path']).read_bytes())!=old['sha256'] or any(q[k]!=p[k] for k in keys) or len(oldq['remaining_reviewed_source_cases_held_not_materialized'])!=1 or q['resolved_original_held_case']!=oldq['remaining_reviewed_source_cases_held_not_materialized'][0] or q['remaining_reviewed_source_cases_held_not_materialized']!=[] or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Resolve only reviewed boundary case, never whole source/task')
    related=p['related_existing_adjacency_exception_reference_not_new_knowledge'];rm,rg=original.preceding.context.earlier.original.frozen(ROOT/related['manifest'])
    if sha((ROOT/related['manifest']).read_bytes())!=related['manifest_sha256'] or not any(k['sample_id']==related['original_knowledge_sample_id'] and 'With respect to text shaping, however, see [[#boundary-shaping]].' in k['derived_plain_text'] for k in rg['original-knowledge.jsonl']):raise ValueError('Exact existing adjacency exception source reference required, without copy/recount')
    segments=p['selected_original_source_prose_segments'];gaps=p['excluded_between_segment_source_gaps'];ul=p['source_unordered_list_selector'];ua,ub=ul['unicode_start'],ul['unicode_end'];ulraw=text[ua:ub];lis=[ua+m.start() for m in re.finditer('<li>',ulraw)]
    if len(segments)!=9 or len(gaps)!=8 or [s['role_in_association'] for s in segments]!=ROLES or sha(ulraw.encode())!=ul['source_raw_list_sha256'] or len(lis)!=3 or '</li>' in ulraw or not ulraw.startswith('<ul>') or not ulraw.endswith('</ul>') or ul['source_list_tag_original']!='ul' or ul['source_list_is_numbered'] is not False or ul['any_condition_is_sufficient_not_procedural_order'] is not True:raise ValueError('Whole original unordered any-of-three list and all nine mandatory roles required')
    blocks={(m.start(),m.end()):m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};forbidden=list(re.finditer(r'<!--.*?-->|<(style|script|pre|wpt|figure|xmp)\b[^>]*>.*?</\1>',text,re.I|re.S));units=[];last=-1;seen=set()
    for index,s in enumerate(segments):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not last<a<b:raise ValueError('Ordered exact original rule/member/case spans required')
        last=b;raw=text[a:b]
        if index in (1,2,3):
            if a!=lis[index-1] or b!=text.index('\n\n',a) or not raw.startswith('<li>') or s['ordinal_in_original_unordered_list']!=index or s['explicit_li_end_tag_originally_omitted'] is not True or s['source_segment_kind']!='complete_original_unordered_condition_member_with_literal_li_opening':raise ValueError('All literal original complete member prose and omitted endings required')
        elif (a,b) not in blocks or s['source_segment_kind']!='complete_original_rule_or_practical_case_paragraph':raise ValueError('Whole original rule and practical-case paragraphs required')
        if sha(raw.encode())!=s['source_raw_segment_sha256'] or any(x.start()<b and a<x.end() for x in forbidden) or any(lo<b and a<hi for lo,hi in covered):raise ValueError('No changed/excluded/old-overlapping active prose')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Exact global original UTF8/line span required')
        h=source_context.literal_heading_chain(text,a)[-1]
        if (h['source_unicode_start'],h['source_unicode_end'],h['source_heading_original'])!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or s['section_id_original']!='boundary-shaping' or s['section_informative_marker_original'] is not None:raise ValueError('Actual boundary-shaping heading/null context required')
        plain,events=parse_prose(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Existing original rule/case/member needs non-new reuse qualification')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    checks={0:['must be broken','any of the following'],1:["'margin'/'border'/'padding'",'non-zero'],2:["'vertical-align'",'not its [=initial value=]'],3:['bidi isolation boundary'],4:['must not be broken','no effective change in formatting','do not affect the glyphs'],5:['should not be broken','reasonable and possible','limitations of the font technology'],6:['reasonable and possible','font engine','U+200D','U+200C','initial/medial/final/isolated'],7:['possible but not reasonable','20 characters of context','not required to'],8:['impossible','font weight','ampersand glyph']}
    if any(any(v not in units[i][2] for v in values) for i,values in checks.items()):raise ValueError('Every complete condition, modality and practical-case limitation required')
    gap_info=[]
    for index,(left,right,g) in enumerate(zip(segments,segments[1:],gaps)):
        a,b=left['unicode_end'],right['unicode_start'];raw=text[a:b]
        if (g['unicode_start'],g['unicode_end'])!=(a,b) or sha(raw.encode())!=g['source_gap_raw_sha256'] or (len(text[:a].encode()),len(text[:b].encode()))!=(g['utf8_byte_start'],g['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(g['source_start_line'],g['source_end_line']) or g['training_prose'] is not False or g['source_instructions_tests_or_styles_executed'] is not False:raise ValueError('Every original metadata/delimiter gap must be exact and inert')
        exact_gap(raw,g['gap_kind'],index);gap_info.append((g,raw))
    tail=p['excluded_trailing_inactive_comment_and_closure'];a,b=tail['unicode_start'],tail['unicode_end'];raw=text[a:b]
    if a!=segments[-1]['unicode_end'] or sha(raw.encode())!=tail['source_gap_raw_sha256'] or (len(text[:a].encode()),len(text[:b].encode()))!=(tail['utf8_byte_start'],tail['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(tail['source_start_line'],tail['source_end_line']) or tail['training_prose'] is not False or tail['commented_text_promoted_as_active_knowledge'] is not False or tail['source_instructions_tests_or_styles_executed'] is not False:raise ValueError('Inactive comment and actual closure are quarantined source provenance')
    if not re.fullmatch(r'\s*<!--[\s\S]*?-->\s*</div>',raw) or raw.count('<!--')!=1 or 'partway-bold single glyph' not in raw:raise ValueError('Only exact inactive source comment and original example closure allowed')
    gap_info.append((tail,raw));e=p['source_envelope'];a,b=e['unicode_start'],e['unicode_end'];envelope=text[a:b]
    if (a,b)!=(segments[0]['unicode_start'],tail['unicode_end']) or sha(envelope.encode())!=e['source_envelope_raw_sha256'] or len(envelope.encode())!=4532 or (len(text[:a].encode()),len(text[:b].encode()))!=(e['utf8_byte_start'],e['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(e['source_start_line'],e['source_end_line']) or len(envelope.encode())!=sum(len(v.encode()) for _,v,_,_ in units)+sum(len(v.encode()) for _,v in gap_info):raise ValueError('Exact complete source envelope partition required')
    derived=' '.join(plain for _,_,plain,_ in units)
    if sha(derived.encode()) in known:raise ValueError('Existing entire original association cannot be counted new')
    pre=p['preflight_not_yet_materialized']
    if (pre['included_original_prose_and_member_bytes'],pre['source_envelope_bytes'],pre['existing_original_knowledge_files_checked'],pre['existing_original_knowledge_records_checked'],pre['remaining_reviewed_local_held_case_groups'],pre['whole_document_or_continuous_task_completed'])!=(2290,4532,117,2165,0,False):raise ValueError('Exact qualified source/corpus/local-held counts required, goal remains open')
    return p,bp,notices,mfs,files,records,text,units,gap_info,derived


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units,gaps,derived=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded complete boundary-shaping output required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_cursive_context_plan_sha256':p['frozen_cursive_context_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'related_existing_adjacency_reference_manifest_sha256':p['related_existing_adjacency_exception_reference_not_new_knowledge']['manifest_sha256'],'accepted_original_manifests':mfs,'scripts':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/context/corpus/plan/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New boundary-shaping association must follow latest accepted exact plan')
    kid='w3c-text3-boundary-shaping-'+digest([p['repo'],p['revision'],p['document_path'],[sha(raw.encode()) for _,raw,_,_ in units]]);cid='w3c-text3-boundary-shaping-context-'+digest([kid,p['source_envelope']]);related=p['related_existing_adjacency_exception_reference_not_new_knowledge'];source_segments=[{'role_in_association':s['role_in_association'],'source_segment_kind':s['source_segment_kind'],'source_raw_prose_or_member_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_segment_plain_text':plain} for s,raw,plain,_ in units]
    knowledge=[{'sample_id':kid,'knowledge_kind':'complete_original_boundary_shaping_modal_rules_all_unordered_conditions_and_all_practical_cases_association','all_nine_original_rule_member_and_case_segments_mandatory':True,'source_segments_original':source_segments,'derived_plain_text':derived,'source_envelope':p['source_envelope'],'derived_text_is_assembled_from_labelled_original_segments_not_continuous_literal_quote':True,'all_original_condition_descriptions_mandatory_for_context':True,'any_one_original_condition_sufficient_for_must_break_rule':True,'must_break_rule_requires_all_conditions_simultaneously':False,'condition_order_is_procedural_sequence':False,'conditions_or_practical_cases_are_independent_training_samples':False,'WPT_inactive_comment_or_structural_gap_payload_is_training_prose':False,'inactive_comment_promoted_as_active_knowledge':False,'related_existing_adjacency_exception_reference_not_new_knowledge':related,'related_original_prose_copied_or_counted_as_new':False,'original_prose_rewritten':False,'source_instructions_executed':False,'Unicode_normalization_font_shaping_or_visual_assessment_performed':False,'human_preference_vote':False,'universal_shaping_prohibition':False}]
    occurrences=[];relations=[]
    for index,(s,raw,plain,events) in enumerate(units,1):
        sid='w3c-text3-boundary-segment-'+digest([kid,index,s]);oid='w3c-text3-boundary-occurrence-'+digest([sid,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_segment_id':sid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_prose_or_member_bytes_or_whitespace_rewritten':False});relations.append({'relation_id':'w3c-text3-boundary-mandatory-'+digest([kid,sid]),'knowledge_sample_id':kid,'source_segment_id':sid,'source_occurrence_id':oid,'original_document_context_id':cid,'ordinal_in_source_association':index,'role_in_association':s['role_in_association'],'source_segment_kind':s['source_segment_kind'],'original_segment_mandatory':True,'source_unicode_start':s['unicode_start'],'source_unicode_end':s['unicode_end'],'source_utf8_byte_start':s['utf8_byte_start'],'source_utf8_byte_end':s['utf8_byte_end'],'literal_markup_events_as_inert_data':events,'segment_is_independent_training_sample':False})
    conditions=[{'relation_id':'w3c-text3-original-any-condition-'+digest([kid,index+1]),'knowledge_sample_id':kid,'source_occurrence_id':occurrences[index+1]['occurrence_id'],'mandatory_source_segment_relation_id':relations[index+1]['relation_id'],'ordinal_in_original_unordered_list':index+1,'source_list_selector_original':p['source_unordered_list_selector'],'all_original_condition_descriptions_mandatory_for_context':True,'any_one_original_condition_sufficient':True,'rule_requires_all_conditions_simultaneously':False,'member_order_is_procedural_sequence':False,'condition_is_independent_training_sample':False} for index in range(3)]
    cases=[{'relation_id':'w3c-text3-original-shaping-practical-case-'+digest([kid,index+1]),'knowledge_sample_id':kid,'source_occurrence_id':occurrences[index+6]['occurrence_id'],'mandatory_source_segment_relation_id':relations[index+6]['relation_id'],'ordinal_in_original_example':index+1,'source_case_description_kind':kind,'complete_original_case_and_qualifications_mandatory':True,'source_case_is_independent_sample_vote_or_current_font_engine_assessment':False} for index,kind in enumerate(['reasonable_and_possible','possible_but_not_reasonable','impossible'])]
    contexts=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_ids':[o['occurrence_id'] for o in occurrences],'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'document_editor_lines_original':bp['document_editor_lines_original'],'literal_source_heading_chain_original':source_context.literal_heading_chain(text,units[0][0]['unicode_start']),'section_informative_marker_original':None,'all_nine_original_rule_member_and_case_segments_mandatory':True,'all_three_unordered_any_conditions_and_all_three_practical_cases_present':True,'original_ul_li_div_delimiters_kept_without_DOM_or_closure_inference':True,'WPT_and_inactive_comment_payload_is_training_prose':False,'related_existing_adjacency_exception_reference_not_new_knowledge':related,'per_association_authorship_approval_or_current_visual_judgement_verified':False}]
    gaprows=[{'gap_id':'w3c-text3-boundary-source-gap-'+digest([kid,g]),'knowledge_sample_id':kid,**g,'source_gap_raw_original_as_provenance_only':raw,'gap_is_training_prose_or_independent_sample':False} for g,raw in gaps]
    related_rows=[{'relation_id':'w3c-text3-existing-adjacency-boundary-reference-'+digest([kid,related]),'knowledge_sample_id':kid,'related_existing_adjacency_exception_reference':related,'related_source_manifest_and_original_sample_available_and_verified':True,'related_original_prose_copied_or_counted_as_new':False,'relation_is_independent_knowledge_sample_or_preference_vote':False}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged original CSS Text complete boundary-shaping rules, all unordered conditions and practical cases.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: ED; Work Status: Testing.\nDerivative changes: one complete source association with nine mandatory original prose/member/case segments and exact context/any-condition/practical-case/reference/gap relations. Five WPT blocks, literal list/example delimiters and one inactive comment remain provenance outside training text; inactive prose is not promoted as an active rule. No original bytes rewritten, DOM closure inferred, source tests/links/instructions executed or font shaping/visual judgement performed. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Text_source':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_font_image_Unicode_data_or_program_permissions_inferred':False,'source_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-source-segment-relations.jsonl':relations,'original-unordered-any-condition-relations.jsonl':conditions,'original-practical-case-relations.jsonl':cases,'excluded-source-gap-provenance.jsonl':gaprows,'related-existing-source-reference-relations.jsonl':related_rows,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_rule_member_and_practical_case_segments':9,'new_original_source_occurrences':9,'new_original_document_contexts':1,'mandatory_segment_relations':9,'original_unordered_any_condition_relations_not_samples':3,'complete_original_practical_case_relations_not_samples':3,'related_existing_source_references_not_new_knowledge':1,'excluded_complete_WPT_metadata_blocks':5,'excluded_inactive_comment_blocks_not_training_or_active_rules':1,'original_metadata_delimiter_and_inactive_comment_gaps':9,'included_original_prose_and_member_bytes':2290,'source_envelope_bytes':4532,'remaining_reviewed_local_held_case_groups':0,'new_independent_condition_case_gap_or_reference_samples':0}
    m={'state':'qualified_complete_original_Text_boundary_shaping_all_conditions_cases_and_quarantined_metadata_prepared','boundary_shaping_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'source_gap_and_inactive_comment_payload_outside_training_prose':'excluded-source-gap-provenance.jsonl','frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Text_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
