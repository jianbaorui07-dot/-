#!/usr/bin/env python3
"""One complete Grid self-alignment sizing passage, definitions and informative table."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_grid_painting_note as prior
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-grid1-self-alignment-sizing-001-plan.json'
PLAN_SHA='c16c0fa86d9352e4d7b2ea751dba8fe09342cd9cf50c0dbe74b3930652900ebb'
OUTPUT='catalog/distilled/w3c-css-grid1/self-alignment-sizing-001'
REPEAT='unchanged_after_complete_Grid_sizing_definitions_all_branches_aspect_ratio_warning_informative_table_prior_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_grid_sizing.py',*prior.SCRIPTS]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]
def plain(raw):return original.preceding.context.earlier.original.render_plain_text(raw)


class OriginalSummaryTable(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=False);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.rows=[];self.row=None;self.cell=None;self.caption=False;self.caption_start=None;self.caption_end=None;self.table_seen=0;self.table_ended=0
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def finish_cell(self,pos):
        if self.cell is not None:
            s=self.cell;s['source_content_fragment_original']=self.raw[s.pop('_start'):pos];s['source_unicode_end']=self.start+pos;s['derived_plain_text']=plain(s['source_content_fragment_original']);self.row.append(s);self.cell=None
    def handle_starttag(self,tag,attrs):
        pos=self.pos()
        if tag=='div':
            if attrs!=[('class','note')]:raise ValueError('Only actual local informative div.note allowed')
        elif tag=='table':
            if attrs!=[('class','data')] or self.table_seen:raise ValueError('One actual literal data table required')
            self.table_seen+=1
        elif tag=='caption':
            if attrs or self.caption_start is not None:raise ValueError('One original caption required')
            self.caption=True;self.caption_start=pos+len(self.get_starttag_text())
        elif tag in ('thead','tbody'):
            if attrs:raise ValueError('Original table group attributes differ')
            self.finish_cell(pos)
        elif tag=='tr':
            if attrs:raise ValueError('Original row attributes differ')
            self.finish_cell(pos);self.row=[];self.rows.append(self.row)
        elif tag in ('th','td'):
            self.finish_cell(pos)
            if self.row is None or attrs not in ([],[('scope','row')]):raise ValueError('Original implicit cell structure required')
            begin=pos+len(self.get_starttag_text());self.cell={'source_cell_tag_original':tag,'source_opening_tag_original':self.get_starttag_text(),'source_unicode_start':self.start+begin,'_start':begin}
        else:raise ValueError('Only exact source summary table structure allowed')
    def handle_endtag(self,tag):
        if tag=='caption':self.caption=False;self.caption_end=self.pos()
        elif tag=='table':self.finish_cell(self.pos());self.table_ended+=1
        elif tag!='div':raise ValueError('Preserve original omitted cell/row/group end tags')
    def handle_comment(self,data):raise ValueError('Source comments excluded')
    def handle_decl(self,data):raise ValueError('Source declarations excluded')


def parse_passage(raw,start):
    marker='<div class="note">'
    if raw.count(marker)!=1 or len(raw.split('\n\n'))!=8:raise ValueError('Complete eight-block sizing source passage required')
    summary_at=raw.index(marker);first=re.search(r'^\t: ',raw,re.M)
    if first is None:raise ValueError('Original Bikeshed definitions required')
    lead=plain(raw[:first.start()]);definitions=[]
    matches=list(re.finditer(r'^\t: (?P<term>[^\n]+)\n\t::',raw,re.M))
    if [m.group('term') for m in matches]!=["''align-self/normal''","''align-self/stretch''",'all other values']:raise ValueError('All three original definition terms required')
    for i,m in enumerate(matches):
        end=matches[i+1].start() if i<2 else summary_at;begin=m.end();fragment=raw[begin:end]
        definitions.append({'ordinal_in_source':i+1,'source_term_original':m.group('term'),'source_term_unicode_start':start+m.start('term'),'source_term_unicode_end':start+m.end('term'),'source_definition_marker_original':'::','source_definition_content_original':fragment,'source_definition_unicode_start':start+begin,'source_definition_unicode_end':start+end,'derived_definition_plain_text':plain(fragment)})
    if 'Otherwise,' not in definitions[0]['derived_definition_plain_text'] or 'This can distort the aspect ratio' not in definitions[1]['derived_definition_plain_text']:raise ValueError('All normal branches and full stretch warning required')
    summary=raw[summary_at:];parser=OriginalSummaryTable(summary,start+summary_at);parser.feed(summary);parser.close()
    if parser.table_seen!=1 or parser.table_ended!=1 or [len(r) for r in parser.rows]!=[3,3,3,3] or parser.caption_end is None:raise ValueError('Complete caption/header/three-row summary table required')
    caption=plain(summary[parser.caption_start:parser.caption_end]);statement=plain(summary[len(marker):summary.index('<table')])
    if statement!='The following informative table summarizes the automatic sizing of grid items:' or caption!='Summary of automatic sizing behavior of grid items':raise ValueError('Keep actual informative scope and complete source caption')
    if [c['derived_plain_text'] for c in parser.rows[0]]!=['Alignment','Non-replaced Element Size','Replaced Element Size']:raise ValueError('All actual source table headers required')
    return lead,definitions,statement,caption,parser.rows


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified Grid self-alignment sizing plan required')
    p=read(plan_path);pp=p['frozen_painting_note_plan'];anchor=p['execution_anchor_manifest'];scope=p['source_scope_qualification']
    for e in (pp,anchor,scope):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen prior plan, source scope or execution anchor differs')
    oldp,bp,notices,mfs,files,_,_,_,_,_=prior.inputs(ROOT/pp['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Fixed source identity/data grant differs')
    am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=pp['path'] or am['input_fingerprint']['plan_sha256']!=pp['sha256']:raise ValueError('Accepted whole painting-note output required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known=set();records=0
    for name,e in files.items():
        raw=(ROOT/name).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Prior original text differs')
        for line in raw.decode().splitlines():records+=1;known.update(sha(s.encode()) for s in original.preceding.context.earlier.original.text_values(json.loads(line)))
    if (len(files),records)!=(100,2131):raise ValueError('Every original prior knowledge file/version required exactly once')
    text=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text();s=p['selected_complete_original_passage'];a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
    if (a,b)!=(44301,45906) or sha(raw.encode())!=s['source_raw_passage_sha256'] or text[a-2:a]!='\n\n' or text[b:b+2]!='\n\n':raise ValueError('Exact complete eight-block source passage required')
    if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original global UTF8/line spans differ')
    h=list(re.finditer(r'<h3\b[^>]*>.*?</h3>',text[:a],re.S))[-1]
    if (h.start(),h.end(),h.group())!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or s['section_id_original']!='grid-item-sizing' or s['section_informative_marker_original'] is not None:raise ValueError('Keep actual nearest sizing heading and original null section marker')
    if any(c.start()<b and a<c.end() for c in re.finditer(r'<!--[\s\S]*?-->',text)):raise ValueError('Commented source is excluded')
    q=read(ROOT/scope['path']);old=q['previous_scope'];oq=read(ROOT/old['path'])
    if sha((ROOT/old['path']).read_bytes())!=old['sha256'] or q['selected_complete_original_passage']!=s:raise ValueError('Exact original held-source qualification required')
    selected=[h for h in oq['remaining_held_source_blocks_not_materialized'] if a<=h['unicode_start']<h['unicode_end']<=b];remaining=[h for h in oq['remaining_held_source_blocks_not_materialized'] if h not in selected]
    if len(selected)!=7 or q['qualified_seven_original_held_blocks']!=selected or len(remaining)!=3 or q['remaining_held_source_blocks_not_materialized']!=remaining or not all(h['in_original_source_HTML_comment'] for h in remaining):raise ValueError('Resolve only exact seven holds and keep inactive proposals excluded')
    for h in s['source_complete_blocks']:
        if sha(text[h['unicode_start']:h['unicode_end']].encode())!=h['source_raw_block_sha256']:raise ValueError('All eight original source blocks required')
    lead,defs,statement,caption,rows=parse_passage(raw,a);derived=' '.join([lead,*[d['source_term_original']+' '+d['derived_definition_plain_text'] for d in defs],statement,caption,*[c['derived_plain_text'] for row in rows for c in row]])
    if sha(raw.encode()) in known or sha(derived.encode()) in known:raise ValueError('Existing whole original passage cannot be counted new')
    return p,bp,notices,mfs,files,records,s,raw,lead,defs,statement,caption,rows,derived


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,s,raw,lead,defs,statement,caption,rows,derived=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded Grid sizing passage output required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_painting_note_plan_sha256':p['frozen_painting_note_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/qualification/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New sizing work must follow latest accepted exact plan')
    kid='w3c-grid-structured-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-structured-occurrence-'+digest([kid,s]);cid='w3c-grid-structured-context-'+digest([oid,s['section_id_original']])
    k=[{'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_plain_text':derived,'derived_original_lead_plain_text':lead,'original_definition_terms':[d['source_term_original'] for d in defs],'derived_definitions_in_source_order':[d['derived_definition_plain_text'] for d in defs],'original_summary_informative_statement':statement,'original_summary_caption':caption,'literal_table_rows_in_source_order':[[c['derived_plain_text'] for c in row] for row in rows],'original_table_cell_end_tags_omitted':True,'summary_informative_label_applied_to_whole_section':False,'knowledge_kind':'complete_original_attributed_CRD_layout_sizing_definitions_warning_and_informative_summary','definitions_or_cells_are_independent_training_samples':False,'original_prose_rewritten':False,'source_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    o=[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_passage_bytes_or_whitespace_rewritten':False}]
    c=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'local_summary_informative_statement_original':statement,'document_editor_lines_original':bp['document_editor_lines_original'],'per_passage_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_text();definitions=[];cells=[]
    for d in defs:
        a,b=d['source_definition_unicode_start'],d['source_definition_unicode_end'];definitions.append({'relation_id':'w3c-grid-definition-'+digest([kid,d['ordinal_in_source'],a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,**d,'source_definition_utf8_byte_start':len(doc[:a].encode()),'source_definition_utf8_byte_end':len(doc[:b].encode()),'definition_is_independent_training_sample':False})
    for ri,row in enumerate(rows):
        for ci,cell in enumerate(row):
            a,b=cell['source_unicode_start'],cell['source_unicode_end'];cells.append({'relation_id':'w3c-grid-sizing-cell-'+digest([kid,ri,ci,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'row_position_in_source':ri,'column_position_in_source':ci+1,'literal_cell_role':'header' if ri==0 else 'row_header' if ci==0 else 'data','local_summary_informative_statement_original':statement,'original_summary_caption':caption,**cell,'source_utf8_byte_start':len(doc[:a].encode()),'source_utf8_byte_end':len(doc[:b].encode()),'cell_is_independent_training_sample':False})
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged complete original Grid self-alignment sizing definitions, aspect-ratio warning and informative table.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: exact whole eight-block passage selection, inert plain text, literal definition/table-cell/source-context relations. All branches, warnings, colon markers and omitted table end tags retained. The informative label remains local to the summary; no universal rule, approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':k,'source-occurrences.jsonl':o,'document-contexts.jsonl':c,'definition-relations.jsonl':definitions,'summary-cell-relations.jsonl':cells,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in records).encode() for name,records in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_complete_original_Grid_source_passages':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'source_blank_line_blocks':8,'original_term_definition_relations':3,'literal_summary_table_cell_relations':12,'informative_summary_body_data_cells':6,'new_independent_definition_or_cell_samples':0,'source_raw_passage_bytes':len(raw.encode()),'resolved_exact_source_held_blocks':7,'remaining_inactive_commented_source_blocks':3,'exact_prior_raw_or_rendered_passage_matches':0}
    m={'state':'qualified_complete_original_Grid_self_alignment_sizing_definitions_warning_and_informative_table_prepared','sizing_passage_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
