#!/usr/bin/env python3
"""One complete original multilingual tailoring list with exact Thai sequences and existing scope context."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_text_grapheme_context as prior
import distill_w3c_css_text_original as text_source
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-text3-tailoring-list-001-plan.json'
PLAN_SHA='a9bd1c16325b5b207bdbe54a87994cd9fdfcde48467403da90a5873dfba00db3'
OUTPUT='catalog/distilled/w3c-css-text3/tailoring-list-001'
REPEAT='unchanged_after_complete_Text_multilingual_tailoring_list_Thai_sequences_related_scope_prior_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_text_tailoring_list.py',*prior.SCRIPTS]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertTailoringList(text_source.InertOriginalMarkup):
    def __init__(self,raw,start):super().__init__(raw,start);self.ul_open=False;self.ul_count=0;self.ul_closed=0;self.member_start=None;self.members=[];self.lead_end=None
    def handle_starttag(self,tag,attrs):
        if tag=='ul':
            if attrs or self.ul_open or self.ul_count:raise ValueError('One original unordered ul without attributes required')
            self.ul_open=True;self.ul_count+=1;self.lead_end=self.pos()
        elif tag=='li':
            if attrs or not self.ul_open:raise ValueError('Actual implicit original li members required')
            if self.member_start is not None:self.members.append((self.member_start,self.pos()))
            self.member_start=self.pos()+len(self.get_starttag_text())
        else:super().handle_starttag(tag,attrs)
    def handle_endtag(self,tag):
        if tag=='ul':
            if not self.ul_open or self.member_start is None:raise ValueError('Complete original unordered list required')
            self.members.append((self.member_start,self.pos()));self.member_start=None;self.ul_open=False;self.ul_closed+=1
        elif tag=='li':raise ValueError('Keep omitted original li end tags without inserting them')
        else:super().handle_endtag(tag)


def parse_passage(raw,start):
    if not raw.startswith('\t<div class="example">') or not raw.endswith('</div>') or len(raw.split('\n\n'))!=6:raise ValueError('Complete original six-block example passage required')
    parser=InertTailoringList(raw,start);parser.feed(raw);parser.close()
    if parser.ul_count!=1 or parser.ul_closed!=1 or parser.ul_open or len(parser.members)!=3 or parser.lead_end is None:raise ValueError('All three complete original unordered members required')
    lead_raw=raw[:parser.lead_end];lead=text_source.parse_unit(lead_raw,start)[0];members=[]
    for i,(a,b) in enumerate(parser.members,1):
        body=raw[a:b];plain=text_source.parse_unit(body,start+a)[0];members.append({'ordinal_in_original_source':i,'source_unicode_start':start+a,'source_unicode_end':start+b,'source_content_fragment_original':body,'source_content_fragment_sha256':sha(body.encode()),'source_blank_line_fragment_count':len(body.strip().split('\n\n')),'derived_original_member_plain_text':plain})
    if [m['source_blank_line_fragment_count'] for m in members]!=[1,3,1]:raise ValueError('Full three-paragraph Thai/Lao member must remain intact')
    if 'more than one Unicode [=grapheme cluster=]' not in members[0]['derived_original_member_plain_text'] or 'less than a Unicode [=grapheme cluster=]' not in members[1]['derived_original_member_plain_text'] or 'giving U+0E19 + U+0E4D + U+0E49 + U+0E32' not in members[1]['derived_original_member_plain_text'] or 'Tibetan tsek and shad marks are kept with the preceding grapheme cluster' not in members[2]['derived_original_member_plain_text']:raise ValueError('All original multiple/smaller/Thai-reordering/upright-Tibetan conditions required')
    return lead,members,' '.join([lead,*[m['derived_original_member_plain_text'] for m in members]])


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified original Text tailoring-list plan required')
    p=read(plan_path);base=p['frozen_grapheme_context_plan'];anchor=p['execution_anchor_manifest'];scope=p['source_scope_qualification']
    for e in (base,anchor,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen prior plan, source qualification or execution anchor differs')
    oldp,bp,notices,mfs,files,_,text,_,_=prior.inputs(ROOT/base['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Fixed actual Text source/data licence differs')
    am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted complete grapheme/scope association output required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    related=p['related_original_scope_association']
    if related['manifest']!=anchor['path'] or related['manifest_sha256']!=anchor['sha256'] or len(ag['original-knowledge.jsonl'])!=1 or ag['original-knowledge.jsonl'][0]['sample_id']!=related['original_scope_association_sample_id'] or ag['original-knowledge.jsonl'][0]['both_original_segments_mandatory'] is not True or related['both_definition_and_scope_caveat_mandatory'] is not True or related['excluded_WPT_metadata_not_training_prose'] is not True:raise ValueError('Exact existing full grapheme/scope association must be linked, not copied or generalized')
    if ag['original-knowledge.jsonl'][0]['mandatory_original_scope_caveat_plain_text']!='Note: The rules for such tailorings are out of scope for CSS.':raise ValueError('Existing actual scope caveat is mandatory')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known=set();records=0
    for name,e in files.items():
        raw=(ROOT/name).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Prior original text differs')
        for line in raw.decode().splitlines():records+=1;known.update(sha(s.encode()) for s in original.preceding.context.earlier.original.text_values(json.loads(line)))
    if (len(files),records)!=(106,2140):raise ValueError('Every prior original knowledge file/version required exactly once')
    s=p['selected_complete_original_passage'];a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
    if (a,b)!=(17275,18924) or sha(raw.encode())!=s['source_raw_passage_sha256'] or len(raw.encode())!=1675 or text[a-2:a]!='\n\n' or text[b:b+2]!='\n\n':raise ValueError('Exact whole original multilingual example passage required')
    if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original global UTF8/line spans differ')
    h=list(re.finditer(r'<h[23]\b[^>]*>.*?</h[23]>',text[:a],re.S))[-1]
    if (h.start(),h.end(),h.group())!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or s['section_id_original']!='characters' or s['section_informative_marker_original'] is not None or s['source_list_tag_original']!='ul' or s['source_list_is_numbered'] is not False or s['explicit_li_end_tags_originally_omitted'] is not True:raise ValueError('Actual source heading/null marker/unordered list and omitted endings required')
    q=read(ROOT/scope['path']);old=q['previous_qualification'];oq=read(ROOT/old['path'])
    if sha((ROOT/old['path']).read_bytes())!=old['sha256'] or q['selected_complete_original_passage']!=s or q['related_original_scope_association']!=related or q['resolved_original_held_case']!=oq['remaining_held_source_cases_not_materialized'][0] or q['remaining_held_source_cases_not_materialized']!=[]:raise ValueError('Resolve only the exact full multilingual list held case')
    lead,members,derived=parse_passage(raw,a)
    for member,selector in zip(members,s['original_member_content_selectors']):
        if {k:member[k] for k in ('ordinal_in_original_source','source_unicode_start','source_unicode_end','source_content_fragment_sha256','source_blank_line_fragment_count')}!={k:selector[k] for k in ('ordinal_in_original_source','source_unicode_start','source_unicode_end','source_content_fragment_sha256','source_blank_line_fragment_count')}:raise ValueError('Exact original list grouping and full member content spans required')
    for g in s['source_literal_Thai_sequences']:
        token=g['source_literal_sequence']
        if token not in raw or ['U+'+format(ord(c),'04X') for c in token]!=g['unicode_codepoints_in_literal_order'] or g['normalization_or_shaping_performed'] is not False:raise ValueError('Preserve exact original Thai codepoint/combining/space sequences without normalization')
    if sha(raw.encode()) in known or sha(derived.encode()) in known:raise ValueError('Existing original complete passage cannot be counted new')
    return p,bp,notices,mfs,files,records,text,s,raw,lead,members,derived


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,s,raw,lead,members,derived=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded Text tailoring-list output required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_grapheme_context_plan_sha256':p['frozen_grapheme_context_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'related_scope_association_sample_id':p['related_original_scope_association']['original_scope_association_sample_id'],'accepted_original_manifests':mfs,'scripts':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/qualification/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New tailoring work must follow latest accepted exact plan')
    kid='w3c-text3-structured-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-text3-structured-occurrence-'+digest([kid,s]);cid='w3c-text3-structured-context-'+digest([oid,s['section_id_original']]);related=p['related_original_scope_association']
    k=[{'sample_id':kid,'knowledge_kind':'complete_original_multilingual_typographic_tailoring_unordered_list_with_related_scope','source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_plain_text':derived,'derived_original_lead_plain_text':lead,'literal_members_in_original_source_order':[m['derived_original_member_plain_text'] for m in members],'source_list_tag_original':'ul','source_list_is_numbered':False,'explicit_li_end_tags_originally_omitted':True,'related_original_scope_association_sample_id':related['original_scope_association_sample_id'],'related_scope_copied_or_recounted_as_new_knowledge':False,'Unicode_normalization_shaping_or_font_rendering_performed':False,'members_or_Thai_examples_are_independent_training_samples':False,'source_markup_or_instructions_executed':False,'original_prose_rewritten':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    o=[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_passage_bytes_or_whitespace_rewritten':False}]
    c=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'related_original_scope_association':related,'per_passage_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    relations=[];glyphs=[]
    for member in members:
        a,b=member['source_unicode_start'],member['source_unicode_end'];relations.append({'relation_id':'w3c-text3-list-member-'+digest([kid,member['ordinal_in_original_source'],a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,**member,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_list_is_numbered':False,'member_is_independent_training_sample':False,'member_order_is_procedural_sequence':False})
    for g in s['source_literal_Thai_sequences']:
        token=g['source_literal_sequence'];matches=[m.start() for m in re.finditer(re.escape(token),raw)];glyphs.append({'relation_id':'w3c-text3-literal-sequence-'+digest([kid,token]),'knowledge_sample_id':kid,'source_occurrence_id':oid,**g,'all_literal_occurrences_in_source_passage':[{'source_unicode_start':s['unicode_start']+pos,'source_unicode_end':s['unicode_start']+pos+len(token),'source_utf8_byte_start':len(text[:s['unicode_start']+pos].encode()),'source_utf8_byte_end':len(text[:s['unicode_start']+pos+len(token)].encode())} for pos in matches],'literal_sequence_is_independent_training_sample_or_native_asset':False})
    scope_rel=[{'relation_id':'w3c-text3-related-scope-'+digest([kid,related]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'related_original_scope_association':related,'existing_scope_must_remain_available_for_context':True,'related_scope_is_new_knowledge_or_vote':False}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged complete original CSS Text multilingual typographic-tailoring example list.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: ED; Work Status: Testing.\nDerivative changes: whole six-block example passage selection, inert plain text, original unordered-member/Thai-sequence/source-context relations and link to the existing full scope association. All original glyph/combining/space sequences and omitted li endings retained; no normalization, shaping, font rendering or source instruction execution. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Text_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'Unicode_or_native_font_image_permissions_inferred':False,'source_WPT_code_contact_or_link_instructions_executed':False}]
    groups={'original-knowledge.jsonl':k,'source-occurrences.jsonl':o,'document-contexts.jsonl':c,'unordered-member-relations.jsonl':relations,'literal-Thai-sequence-relations.jsonl':glyphs,'related-scope-relations.jsonl':scope_rel,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_complete_original_source_passages':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'source_blank_line_blocks':6,'unordered_original_member_relations':3,'second_original_member_paragraphs':3,'source_literal_Thai_sequence_relations':4,'existing_original_scope_association_references':1,'source_raw_passage_bytes':len(raw.encode()),'new_independent_member_sequence_or_scope_samples':0,'reviewed_held_source_cases_remaining':0,'exact_prior_raw_or_rendered_passage_matches':0}
    m={'state':'qualified_complete_original_Text_multilingual_unordered_tailoring_list_Thai_sequences_and_related_scope_prepared','tailoring_list_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
