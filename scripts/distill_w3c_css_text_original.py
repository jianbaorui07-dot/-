#!/usr/bin/env python3
"""Bounded original CSS Text typography units and inert literal markup/source links."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_grid_ordered as prior
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
FIRST_PLAN='intake/discovery/20261102-w3c-css-text3-typography-original-001-plan.json'
FIRST_SHA='c87355562bfbb37c1557d83c5b4604941f925da66de33bf993ec91bc6a08a154'
REPEAT='unchanged_after_complete_fixed_CSS_Text_source_actual_ED_metadata_all_typography_context_prior_versions_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_text_original.py',*prior.SCRIPTS]
ALLOWED={'p','div','strong','a','dfn','cite','code','span','em','b','i','abbr'}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]
def output_name(n):return f'catalog/distilled/w3c-css-text3/original-{n:03}'


class InertOriginalMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        if tag not in ALLOWED or any(k.lower().startswith('on') or k.lower()=='style' for k,v in attrs):raise ValueError('Only reviewed inert original typography markup allowed')
        if tag in ('p','div') and attrs not in ([('class','advisement')],[('class','note')],[('class','example')]):raise ValueError('Only observed literal p/div context classes allowed')
        lo=self.pos();token=self.get_starttag_text();self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':token,'source_unicode_start':self.start+lo,'source_unicode_end':self.start+lo+len(token),'source_attributes_as_inert_data':[list(pair) for pair in attrs]})
    def handle_endtag(self,tag):
        if tag not in ALLOWED:raise ValueError('Unexpected original typography end tag')
        lo=self.pos();end=self.raw.index('>',lo)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[lo:end],'source_unicode_start':self.start+lo,'source_unicode_end':self.start+end,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Commented source excluded')
    def handle_decl(self,data):raise ValueError('Source declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_unit(raw,start):
    parser=InertOriginalMarkup(raw,start);parser.feed(raw);parser.close()
    return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    p=read(plan_path);n=p['typography_original_version']
    if type(n)is not int or not 1<=n<=8:raise ValueError('Typed bounded typography original version required')
    if sha((ROOT/FIRST_PLAN).read_bytes())!=FIRST_SHA or n==1 and sha(plan_path.read_bytes())!=FIRST_SHA:raise ValueError('Exact accepted first CSS Text document plan required')
    first=read(ROOT/FIRST_PLAN)
    for key in ('repo','revision','document_path','document_title_original','document_status_original','work_status_original','document_editor_lines_original','data_license','cache','source_document','shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice','frozen_Grid_ordered_plan','maximum_source_document_bytes','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes'):
        if type(p[key])!=type(first[key]) or p[key]!=first[key]:raise ValueError('Fixed CSS Text identity/data grant/source metadata/cloud boundary differs')
    base=p['frozen_Grid_ordered_plan'];scope=p['source_scope_qualification']
    for e in (base,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen prior source plan or typography qualification differs')
    _,bp,notices,mfs,files,_,_,_=prior.inputs(ROOT/base['path'])
    for key in ('shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice','data_license'):
        if p[key]!=bp[key]:raise ValueError('Actual shared all-documents grant or full official NOTICE differs')
    if 'All documents in this Repository are licensed by contributors' not in notices['LICENSE.md'].decode():raise ValueError('Explicit document data grant required')
    doc=(ROOT/p['cache']/p['source_document']['git_blob_sha']).read_bytes();e=p['source_document']
    if len(doc)!=e['bytes'] or len(doc)>p['maximum_source_document_bytes'] or sha(doc)!=e['sha256'] or hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()!=e['git_blob_sha']:raise ValueError('Complete fixed CSS Text Git document bytes differ')
    text=doc.decode()
    if (p['repo'],p['revision'],p['document_path'],p['document_title_original'],p['document_status_original'],p['work_status_original'])!=('w3c/csswg-drafts','fc3afa7b2f8ae4efe724da7f88f42b00499ce94c','css-text-3/Overview.bs','CSS Text Module Level 3','ED','Testing') or 'Status: ED\n' not in text or 'Title: CSS Text Module Level 3\n' not in text or 'Work Status: Testing\n' not in text:raise ValueError('Keep actual Text ED Testing metadata rather than Grid CRD')
    if [line for line in text.splitlines() if line.startswith('Editor:')]!=p['document_editor_lines_original']:raise ValueError('Actual document editor metadata differs')
    previous=[output_name(v)+'/manifest.json' for v in range(1,n)]
    if p.get('previous_typography_original_manifests',[])!=previous:raise ValueError('Every prior typography version required exactly once in order')
    for name in [first['execution_anchor_manifest']['path'],*previous]:
        path=ROOT/name;m,g=original.preceding.context.earlier.original.frozen(path);mh=sha(path.read_bytes())
        if name==first['execution_anchor_manifest']['path'] and mh!=first['execution_anchor_manifest']['sha256']:raise ValueError('Accepted preceding Grid output differs')
        if sha((ROOT/m['plan']).read_bytes())!=m['input_fingerprint']['plan_sha256']:raise ValueError('Accepted prior original source plan differs')
        for script,h in m['input_fingerprint']['scripts'].items():
            if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
        e=next(e for e in m['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':mh};mfs[name]=mh
    anchor=p['execution_anchor_manifest'];expected=previous[-1] if previous else first['execution_anchor_manifest']['path']
    if anchor['path']!=expected or sha((ROOT/expected).read_bytes())!=anchor['sha256']:raise ValueError('Immediate accepted execution anchor required')
    known=set();records=0
    for name,e in files.items():
        raw=(ROOT/name).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Prior original knowledge bytes differ')
        for line in raw.decode().splitlines():records+=1;known.update(sha(s.encode()) for s in original.preceding.context.earlier.original.text_values(json.loads(line)))
    expected_records=2134+sum(read(ROOT/name)['counts']['new_unique_original_typography_units'] for name in previous)
    if (len(files),records)!=(102+n,expected_records):raise ValueError('Every prior original knowledge file/version required')
    ss=p['selected_complete_original_units'];q=read(ROOT/scope['path'])
    if q['selected_complete_original_units']!=ss or q['source_document']!=p['source_document'] or not 1<=len(ss)<=16:raise ValueError('Exact bounded source units qualification required')
    allblocks={(m.start(),m.end()):m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};starts={a for a,b in allblocks};ends={b for a,b in allblocks};units=[];seen=set();last=-1
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not last<a<b or a not in starts or b not in ends:raise ValueError('Ordered complete original unit boundaries required')
        last=b;raw=text[a:b]
        if len(raw.encode())>32768 or sha(raw.encode())!=s['source_raw_unit_sha256'] or len(raw.split('\n\n'))!=s['source_blank_line_blocks']:raise ValueError('Complete bounded original unit/source blocks required')
        if s['unit_kind'] not in ('complete_original_paragraph','complete_original_typography_language_passage') or s['unit_kind']=='complete_original_paragraph' and s['source_blank_line_blocks']!=1:raise ValueError('Only qualified complete paragraph or complete language passage allowed')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original global UTF8/line span differs')
        heading=list(re.finditer(r'<h[23]\b[^>]*>.*?</h[23]>',text[:a],re.S))[-1]
        if (heading.start(),heading.end(),heading.group())!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or not re.search(r'\bid=[\'\"]'+re.escape(s['section_id_original'])+r'[\'\"]',heading.group()) or s['section_informative_marker_original'] is not None:raise ValueError('Actual nearest Text heading and null marker required')
        if any(c.start()<b and a<c.end() for c in re.finditer(r'<!--[\s\S]*?-->',text)):raise ValueError('Commented source excluded')
        derived,events=parse_unit(raw,a);h=sha(raw.encode())
        if h in known or sha(derived.encode()) in known or h in seen:raise ValueError('Existing raw/rendered original unit requires separate qualified reuse')
        seen.add(h);units.append((s,raw,derived,events))
    return p,notices,mfs,files,records,n,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,notices,mfs,files,records,n,text,units=inputs(plan_path)
    if output!=ROOT/output_name(n):raise ValueError('Exact bounded versioned CSS Text output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'fixed_CSS_Text_document_sha256':p['source_document']['sha256'],'shared_document_grant_plan_sha256':p['shared_original_document_grant_plan_sha256'],'frozen_Grid_ordered_plan_sha256':p['frozen_Grid_ordered_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/qualification/plan/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=fp['plan_sha256']:raise ValueError('New typography work must follow latest accepted exact plan')
    knowledge=[];occurrences=[];contexts=[];blocks=[];markup=[]
    for s,raw,derived,events in units:
        kid='w3c-text3-original-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-text3-occurrence-'+digest([kid,s]);cid='w3c-text3-context-'+digest([oid,s['section_id_original']])
        knowledge.append({'sample_id':kid,'source_raw_unit_original':raw,'source_raw_unit_sha256':sha(raw.encode()),'derived_plain_text':derived,'plaintext_transformation':'Reviewed literal inline/context tags removed with inert HTMLParser events; character references decoded and whitespace collapsed. Raw source is primary. No tree/paragraph closure/advisement scope, external targets, authorship or approval inferred.','knowledge_kind':s['unit_kind'],'original_prose_rewritten':False,'source_markup_or_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'source_blocks_or_examples_are_independent_training_samples':False})
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_unit_bytes_or_whitespace_rewritten':False})
        contexts.append({'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':p['document_title_original'],'document_status_original':p['document_status_original'],'work_status_original':p['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':p['document_editor_lines_original'],'literal_tag_events_do_not_infer_paragraph_closure_or_advisement_scope':True,'per_unit_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
        for index,match in enumerate(re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',raw),1):
            a,b=s['unicode_start']+match.start(),s['unicode_start']+match.end();body=match.group();blocks.append({'relation_id':'w3c-text3-source-block-'+digest([kid,index,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_source_unit':index,'source_raw_block_original':body,'source_raw_block_sha256':sha(body.encode()),'source_unicode_start':a,'source_unicode_end':b,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_block_is_independent_training_sample':False})
        for index,event in enumerate(events,1):
            a,b=event['source_unicode_start'],event['source_unicode_end'];markup.append({'relation_id':'w3c-text3-markup-'+digest([kid,index,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,**event,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_markup_interpreted_or_executed':False})
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/p['full_notice']['cache']).read_text()
    if sha(official.encode())!=p['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged complete original CSS Text typography units.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Text Module Level 3; Status: ED; Work Status: Testing.\nDerivative changes: complete original unit selection, inert tag/plain-text rendering and literal block/markup/context-source relations. All raw bytes, notes, examples and omitted source end tags retained. No DOM/stylesheet/code execution, paragraph closure/advisement-scope or approval/authorship inference. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':p['legal_grant_source'],'full_original_NOTICE_sha256':p['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_new_Text_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'source-block-relations.jsonl':blocks,'literal-markup-relations.jsonl':markup,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_typography_units':len(units),'simple_original_paragraphs':sum(s['unit_kind']=='complete_original_paragraph' for s,_,_,_ in units),'complete_original_language_typography_passages':sum(s['unit_kind']=='complete_original_typography_language_passage' for s,_,_,_ in units),'new_original_source_occurrences':len(occurrences),'new_original_document_contexts':len(contexts),'literal_original_source_block_relations':len(blocks),'literal_original_markup_event_relations':len(markup),'source_raw_unit_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'new_independent_block_or_example_samples':0,'exact_prior_raw_or_rendered_unit_matches':0}
    m={'state':'qualified_complete_original_CSS_Text_typography_units_actual_ED_context_and_literal_markup_prepared','typography_original_version':n,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'source_document_candidate_previously_qualified_not_new_again':True,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
