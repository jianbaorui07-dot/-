#!/usr/bin/env python3
"""Bounded offline original Grid auto-margin lead-in and complete unordered list."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_grid_occurrence_reuse as prior

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-grid1-auto-margin-structured-001-plan.json'
PLAN_SHA='47b430dbe0fa7edc5ac58f4f52a85e6b55f93486dbf5d3bc2ef27b34543fc704'
OUTPUT='catalog/distilled/w3c-css-grid1/structured-001'
REPEAT='unchanged_after_complete_Grid_auto_margin_source_unordered_list_all_conditions_prior_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_grid_structured.py',*prior.SCRIPTS]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return prior.code(v)
def digest(v):return sha(code(v).encode())[:24]
def plain(raw):return prior.grid.preceding.context.earlier.original.render_plain_text(raw)


class OriginalUnorderedList(HTMLParser):
    """Inspect literal tags without a browser, DOM, CSS or source-code evaluation."""
    def __init__(self,raw):
        super().__init__(convert_charrefs=False);self.raw=raw;self.line_starts=[0]+[m.end() for m in re.finditer('\n',raw)];self.open=False;self.closed=False;self.lead_end=None;self.member_start=None;self.members=[]
    def pos(self):
        line,column=self.getpos();return self.line_starts[line-1]+column
    def handle_starttag(self,tag,attrs):
        pos=self.pos()
        if tag=='ul':
            if attrs or self.open or self.closed or self.lead_end is not None:raise ValueError('One original unordered ul without attributes required')
            self.lead_end=pos;self.open=True
        elif tag=='li':
            if attrs or not self.open:raise ValueError('Original implicit li members required')
            if self.member_start is not None:self.members.append((self.member_start,pos))
            self.member_start=pos+len(self.get_starttag_text())
        elif tag not in {'a','abbr','dfn','em','strong','code','span','b','i'}:raise ValueError('Only reviewed inert inline tags and original ul/li allowed')
    def handle_endtag(self,tag):
        if tag=='ul':
            if not self.open or self.member_start is None:raise ValueError('Complete original ul with members required')
            self.members.append((self.member_start,self.pos()));self.member_start=None;self.open=False;self.closed=True
            if self.raw[self.pos()+len('</ul>'):].strip():raise ValueError('No extra trailing source content allowed')
        elif tag=='li':raise ValueError('Keep actual omitted li closing tags; no synthetic source closure')
        elif tag not in {'a','abbr','dfn','em','strong','code','span','b','i'}:raise ValueError('Unexpected source structure')
    def handle_comment(self,data):raise ValueError('Commented source is excluded')
    def handle_decl(self,decl):raise ValueError('Declarations are excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions are excluded')


def parse_passage(raw,global_start):
    parser=OriginalUnorderedList(raw);parser.feed(raw);parser.close()
    if parser.open or not parser.closed or len(parser.members)!=3 or parser.lead_end is None:raise ValueError('Complete lead-in and all three original unordered members required')
    lead=plain(raw[:parser.lead_end]);items=[]
    if not lead.startswith('Auto [=margins=]') or not lead.endswith('auto margins in [=block layout=]:'):raise ValueError('Complete original auto-margin lead-in required')
    for i,(a,b) in enumerate(parser.members,1):
        fragment=raw[a:b];items.append({'ordinal_in_source':i,'source_unicode_start':global_start+a,'source_unicode_end':global_start+b,'source_content_fragment_original':fragment,'source_content_fragment_sha256':sha(fragment.encode()),'derived_plain_text':plain(fragment)})
    return lead,items


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified Grid structured-list plan required')
    p=read(plan_path);base=p['frozen_document_plan'];rp=p['prior_occurrence_reuse_plan'];anchor=p['execution_anchor_manifest'];scope=p['source_scope_qualification']
    for e in (base,rp,anchor,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen prior plan, source scope or execution anchor differs')
    oldp,bp,notices,mfs,files,records,_=prior.inputs(ROOT/rp['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Fixed document identity/data grant differs')
    if base!=oldp['frozen_document_plan']:raise ValueError('Frozen document plan differs')
    am,ag=prior.grid.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=rp['path'] or am['input_fingerprint']['plan_sha256']!=rp['sha256']:raise ValueError('Accepted occurrence-reuse source output required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    entry=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');file=str(Path(anchor['path']).parent/entry['path']);files[file]={'bytes':entry['bytes'],'sha256':entry['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256']
    known=set();records=0
    for name,e in files.items():
        raw=(ROOT/name).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Frozen prior text differs')
        for line in raw.decode().splitlines():
            records+=1;known.update(sha(s.encode()) for s in prior.grid.preceding.context.earlier.original.text_values(json.loads(line)))
    if (len(files),records)!=(97,2128):raise ValueError('All prior source texts are required exactly once')
    text=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text();ss=p['selected_complete_original_passages']
    if len(ss)!=1:raise ValueError('Only the one qualified whole source passage is allowed')
    s=ss[0];a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
    if (a,b)!=(148183,148940) or sha(raw.encode())!=s['source_raw_passage_sha256']:raise ValueError('Exact full auto-margin source passage required')
    if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Global original UTF8/line span differs')
    if text[a-2:a]!='\n\n' or text[b:b+2]!='\n\n' or len(re.split(r'\n\n+',raw))!=4:raise ValueError('Keep all four full source blocks')
    if s['section_id_original']!='auto-margins' or s['section_heading_original'] not in text[:a] or s['section_informative_marker_original'] is not None or s['source_list_tag_original']!='ul' or s['source_list_is_numbered'] is not False or s['implicit_li_closing_tags_originally_omitted'] is not True:raise ValueError('Literal unordered source structure and null marker required')
    if any(m.start()<b and a<m.end() for m in re.finditer(r'<!--[\s\S]*?-->',text)):raise ValueError('Commented source is excluded')
    q=read(ROOT/scope['path']);old=q['previous_scope'];oq=read(ROOT/old['path'])
    if sha((ROOT/old['path']).read_bytes())!=old['sha256'] or q['selected_complete_original_passage']!=s:raise ValueError('Exact held-source qualification required')
    qualified=[h for h in oq['remaining_held_source_blocks_not_materialized'] if a<=h['unicode_start']<h['unicode_end']<=b]
    remaining=[h for h in oq['remaining_held_source_blocks_not_materialized'] if h not in qualified]
    if len(qualified)!=4 or q['qualified_four_original_held_blocks']!=qualified or len(remaining)!=13 or q['remaining_held_source_blocks_not_materialized']!=remaining:raise ValueError('Resolve only the four exact whole-list source blocks')
    lead,items=parse_passage(raw,a)
    derived=lead+' '+' '.join(i['derived_plain_text'] for i in items)
    if sha(raw.encode()) in known or sha(derived.encode()) in known:raise ValueError('Existing original passage cannot be counted new')
    return p,bp,notices,mfs,files,records,s,raw,lead,items


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,s,raw,lead,items=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded structured Grid output path required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'fixed_document_plan_sha256':p['frozen_document_plan']['sha256'],'prior_occurrence_reuse_plan_sha256':p['prior_occurrence_reuse_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in SCRIPTS}}
    if output.exists():
        m,_=prior.grid.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/qualification/plan/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New structured work must follow latest accepted exact plan')
    kid='w3c-grid-structured-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-structured-occurrence-'+digest([kid,s]);contextid='w3c-grid-structured-context-'+digest([oid,s['section_id_original']])
    knowledge=[{'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_lead_in_plain_text':lead,'derived_plain_text':lead+' '+' '.join(i['derived_plain_text'] for i in items),'source_list_tag_original':'ul','source_list_is_numbered':False,'literal_members_in_source_order':[i['derived_plain_text'] for i in items],'implicit_li_closing_tags_originally_omitted':True,'knowledge_kind':'complete_original_attributed_CRD_layout_document_lead_and_unordered_list','original_prose_rewritten':False,'derived_member_order_is_procedural_sequence':False,'source_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    occurrences=[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_passage_bytes_or_whitespace_rewritten':False}]
    contexts=[{'context_id':contextid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'per_passage_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    members=[];doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text()
    for item in items:
        a,b=item['source_unicode_start'],item['source_unicode_end'];members.append({'relation_id':'w3c-grid-list-member-'+digest([kid,item['ordinal_in_source'],a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':contextid,'source_list_tag_original':'ul','source_list_is_numbered':False,'member_is_standalone_training_sample':False,'derived_member_order_is_procedural_sequence':False,**item,'source_utf8_byte_start':len(doc[:a].encode()),'source_utf8_byte_end':len(doc[:b].encode()),'source_start_line':doc.count('\n',0,a)+1,'source_end_line':doc.count('\n',0,b)+1})
    original=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged complete original Grid auto-margin lead-in and unordered list.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: one complete passage selection, inert plain text, literal unordered-list member/source-context indices. Raw source, omitted li endings, unordered-list identity and all conditions retained. Source order is not a numbered procedure; no approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'list-member-relations.jsonl':members,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_complete_original_Grid_source_passages':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'source_blank_line_blocks':4,'literal_unordered_list_member_relations':3,'new_independent_list_member_training_samples':0,'source_raw_passage_bytes':len(raw.encode()),'resolved_exact_source_held_blocks':4,'remaining_held_source_blocks':13,'exact_prior_raw_or_rendered_passage_matches':0}
    m={'state':'qualified_complete_original_Grid_auto_margin_unordered_list_passage_prepared','structured_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
