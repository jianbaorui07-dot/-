#!/usr/bin/env python3
"""Complete cursive source prose/table-caption association; assets remain references only."""
import argparse
import fcntl
import hashlib
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_text_ligature_context as prior
import distill_w3c_css_text_original as text_source
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-text3-cursive-context-001-plan.json'
PLAN_SHA='533fa2a40355230014ad7cf89f5e3db4e088b43dbd2043a130ed1509f3a92faf'
OUTPUT='catalog/distilled/w3c-css-text3/cursive-context-001'
REPEAT='unchanged_after_complete_Text_cursive_prose_all_original_table_captions_reference_only_assets_all_prior_source_corpus_notices_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_text_cursive_context.py',*prior.SCRIPTS]
ASSETS=['images/arabic-stretch-'+stem+'.png' for stem in ('original','spaced','kashida','suppressed','unjoined')]
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertCaption(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag not in ('em','var') or attrs:raise ValueError('Only original inert em/var caption tokens allowed')
    def handle_endtag(self,tag):
        if tag not in ('em','var'):raise ValueError('Only original inert caption endings allowed')
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments are not original caption text')
    def handle_decl(self,data):raise ValueError('No caption declarations')
    def handle_pi(self,data):raise ValueError('No caption instructions')


def caption_plain(raw):
    p=InertCaption();p.feed(raw);p.close();return ' '.join(''.join(p.parts).split())


class InertOriginalTable(HTMLParser):
    def __init__(self,raw,start,text):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.text=text;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.rows=[];self.cells=[];self.row_open=False;self.image=None;self.table_open=0;self.table_closed=0;self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def finish_row(self,end):
        if not self.row_open:return
        if len(self.cells)!=3 or self.image is None:raise ValueError('All three original cells and one source-only image reference required')
        contents=[(c['content_start'],self.cells[i+1]['token_start'] if i<2 else end) for i,c in enumerate(self.cells)];labelraw=self.raw[slice(*contents[1])];captionraw=self.raw[slice(*contents[2])];image_raw=self.raw[slice(*contents[0])]
        if image_raw.strip()!=self.image['token'] or self.cells[0]['tag']!='td' or self.cells[1]['tag']!='td':raise ValueError('Keep original image/label/caption cell roles without inferred cells')
        a,b=self.start+contents[2][0],self.start+contents[2][1];attrs=dict(self.cells[1]['attrs']);label=unescape(labelraw.strip())
        self.rows.append({'ordinal_in_original_table':len(self.rows)+1,'source_label_original':labelraw,'derived_label_text':label,'source_label_class_original':attrs.get('class'),'source_caption_original':captionraw,'source_caption_sha256':sha(captionraw.encode()),'derived_caption_plain_text':caption_plain(captionraw),'caption_unicode_start':a,'caption_unicode_end':b,'caption_utf8_byte_start':len(self.text[:a].encode()),'caption_utf8_byte_end':len(self.text[:b].encode()),'source_relative_asset_path_original':self.image['src'],'source_image_tag_original':self.image['token'],'source_alt_original':self.image['alt'],'asset_state':'source_reference_only_not_downloaded_or_byte_SHA_verified','original_source_label_is_new_human_preference_vote':False,'current_visual_grounding_or_comparison_performed':False});self.cells=[];self.row_open=False;self.image=None
    def handle_starttag(self,tag,attrs):
        pos=self.pos();token=self.get_starttag_text()
        if tag=='table':
            if attrs!=[('class','data')] or self.table_open:raise ValueError('One exact original data table required')
            self.table_open+=1
        elif tag in ('thead','tbody'):
            if attrs:raise ValueError('Literal original group markers only')
            self.finish_row(pos)
        elif tag=='tr':
            if attrs:raise ValueError('Literal omitted-end original rows only')
            self.finish_row(pos);self.row_open=True
        elif tag in ('td','th'):
            if not self.row_open or attrs not in ([],[('class','no')],[('class','ok')]):raise ValueError('Only original cell/class tokens allowed')
            self.cells.append({'tag':tag,'attrs':attrs,'token_start':pos,'content_start':pos+len(token)})
        elif tag=='img':
            if len(self.cells)!=1 or self.image is not None or len(attrs)!=2 or attrs[0][0]!='src' or attrs[1]!=('alt','') or attrs[0][1] not in ASSETS:raise ValueError('Only the original reference-only image/empty-alt tag allowed')
            self.image={'src':attrs[0][1],'alt':attrs[1][1],'token':token}
        elif tag in ('em','var'):
            if len(self.cells)!=3 or attrs:raise ValueError('Only original inert caption markup allowed')
        else:raise ValueError('No executable/native/custom markup in the source table parser')
        self.events.append({'event_kind':'start_tag','source_token_original':token,'tag_original':tag,'source_attributes_as_inert_data':[list(v) for v in attrs],'source_unicode_start':self.start+pos,'source_unicode_end':self.start+pos+len(token)})
    def handle_endtag(self,tag):
        pos=self.pos();end=self.raw.index('>',pos)+1
        if tag=='table':self.finish_row(pos);self.table_closed+=1
        elif tag not in ('em','var'):raise ValueError('Original row/cell/group ends are omitted, never inserted or inferred')
        self.events.append({'event_kind':'end_tag','source_token_original':self.raw[pos:end],'tag_original':tag,'source_attributes_as_inert_data':[],'source_unicode_start':self.start+pos,'source_unicode_end':self.start+end})
    def handle_comment(self,data):raise ValueError('Original table has no hidden comment prose')
    def handle_decl(self,data):raise ValueError('No source table declarations')
    def handle_pi(self,data):raise ValueError('No source table instructions')


def parse_table(raw,start,text):
    p=InertOriginalTable(raw,start,text);p.feed(raw);p.close()
    if p.table_open!=p.table_closed or p.table_open!=1 or p.row_open or len(p.rows)!=5 or [r['source_relative_asset_path_original'] for r in p.rows]!=ASSETS or [r['derived_label_text'] for r in p.rows]!=['—','BAD','OK','OK','BAD']:raise ValueError('Complete original five-row table, order, labels and references required')
    if [r['source_label_class_original'] for r in p.rows]!=[None,'no','ok','ok','no'] or p.rows[0]['derived_caption_plain_text']!='Original text' or '∑letter-spacing' not in p.rows[2]['derived_caption_plain_text'] or 'non-Arabic characters' not in p.rows[3]['derived_caption_plain_text'] or 'typographic color and obfuscates word boundaries' not in p.rows[4]['derived_caption_plain_text']:raise ValueError('All original empty/null types and complete comparison captions required')
    return p.rows,p.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact qualified cursive-context plan required')
    p=read(plan_path);base=p['frozen_ligature_context_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen ligature/source qualification/anchor differs')
    _,bp,notices,mfs,files,_,text,*_=prior.inputs(ROOT/base['path'])
    if (p['repo'],p['revision'],p['document_path'],p['source_document'],p['data_license'])!=(bp['repo'],bp['revision'],bp['document_path'],bp['source_document'],bp['data_license']):raise ValueError('Actual fixed Text source and explicit document grant required')
    am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Exact accepted closing ligature context required')
    for script,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/script).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=prior.prior.prior.verify_complete_corpus(files)
    if (len(files),records)!=(116,2164):raise ValueError('Every prior original source context and corpus required exactly once')
    covered=[]
    for name in mfs:
        om,og=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (om.get('source_repo'),om.get('source_revision'),om.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=39:raise ValueError('All prior Text source occurrences protected')
    q=read(ROOT/scope['path']);old=q['previous_qualification'];oldq=read(ROOT/old['path'])
    if sha((ROOT/old['path']).read_bytes())!=old['sha256'] or any(q[k]!=p[k] for k in ('selected_original_prose_segments','mandatory_original_table_selector','source_envelope','source_component_gaps','original_table_rows_as_source_labels_captions_and_reference_only_asset_links')) or q['resolved_original_held_case']!=oldq['remaining_reviewed_source_cases_held_not_materialized'][0] or q['remaining_reviewed_source_cases_held_not_materialized']!=oldq['remaining_reviewed_source_cases_held_not_materialized'][1:] or len(q['remaining_reviewed_source_cases_held_not_materialized'])!=1:raise ValueError('Resolve only full cursive case, preserving boundary-shaping hold')
    blocks={(m.start(),m.end()):m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};forbidden=list(re.finditer(r'<!--.*?-->|<(style|script|pre|wpt|figure|xmp)\b[^>]*>.*?</\1>',text,re.I|re.S));segments=p['selected_original_prose_segments'];units=[];last=-1
    if len(segments)!=3:raise ValueError('All three original prose segments required')
    for s in segments:
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not last<a<b or (a,b) not in blocks or s['source_blank_line_blocks']!=1:raise ValueError('Ordered complete original prose required')
        last=b;raw=blocks[a,b]
        if sha(raw.encode())!=s['source_raw_segment_sha256'] or any(x.start()<b and a<x.end() for x in forbidden) or any(lo<b and a<hi for lo,hi in covered):raise ValueError('No changed/excluded/old-overlapping prose allowed')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original global UTF8/line span differs')
        h=prior.prior.literal_heading_chain(text,a)[-1]
        if h['source_heading_level']!=4 or (h['source_unicode_start'],h['source_unicode_end'],h['source_heading_original'])!=(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) or s['section_id_original']!='cursive-tracking' or s['section_informative_marker_original'] is not None:raise ValueError('Actual complete h4 Cursive Scripts and null context required')
        plain,events=text_source.parse_unit(raw,a)
        if sha(raw.encode()) in known or sha(plain.encode()) in known:raise ValueError('Existing original prose needs non-new reuse qualification')
        units.append((s,raw,plain,events))
    if not all(v in units[0][2] for v in ('If it is able','Otherwise','must not','Both cases will result in an effective spacing of zero')) or not all(v in units[2][2] for v in ('typeface','calligraphic preferences','U+0640 ـ ARABIC TATWEEL','outside the scope of CSS','non-interoperable results')):raise ValueError('Both alternatives and entire scope/non-interoperability warning required')
    table=p['mandatory_original_table_selector'];a,b=table['unicode_start'],table['unicode_end'];rawtable=text[a:b]
    if type(a)is not int or type(b)is not int or not segments[1]['unicode_end']<a<b<segments[2]['unicode_start'] or sha(rawtable.encode())!=table['source_raw_table_sha256'] or len(rawtable.encode())!=1165 or any(lo<b and a<hi for lo,hi in covered):raise ValueError('Whole unchanged original source table required')
    if (len(text[:a].encode()),len(text[:b].encode()))!=(table['utf8_byte_start'],table['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(table['source_start_line'],table['source_end_line']) or table['implicit_tr_td_th_end_tags_originally_omitted'] is not True or table['source_table_interpreted_rendered_or_executed'] is not False:raise ValueError('Exact literal table spans and omitted endings required')
    rows,table_events=parse_table(rawtable,a,text)
    if rows!=p['original_table_rows_as_source_labels_captions_and_reference_only_asset_links']:raise ValueError('All literal caption/label/null/asset-reference rows must match original source')
    components=[segments[0],segments[1],table,segments[2]];gaps=[]
    if len(p['source_component_gaps'])!=3:raise ValueError('All original component gaps required')
    for index,(left,right,g) in enumerate(zip(components,components[1:],p['source_component_gaps'])):
        a,b=left['unicode_end'],right['unicode_start'];raw=text[a:b]
        if (g['unicode_start'],g['unicode_end'])!=(a,b) or sha(raw.encode())!=g['source_gap_raw_sha256'] or (len(text[:a].encode()),len(text[:b].encode()))!=(g['utf8_byte_start'],g['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(g['source_start_line'],g['source_end_line']):raise ValueError('Exact complete structural gap required')
        if index<2:
            if g['gap_kind']!='original_blank_line_or_table_indent_separator' or not re.fullmatch(r'[ \t\r\n]+',raw):raise ValueError('No omitted source prose in whitespace gaps')
        elif g['gap_kind']!='literal_original_example_closing_div_provenance_without_inferred_scope' or not re.fullmatch(r'\s*</div>\s*',raw):raise ValueError('Only literal original example closure allowed')
        if g['training_prose'] is not False or g['source_markup_or_native_assets_executed_or_downloaded'] is not False:raise ValueError('No structural execution, training or native download')
        gaps.append((g,raw))
    a,b=segments[0]['unicode_start'],segments[-1]['unicode_end'];e=p['source_envelope']
    if (e['unicode_start'],e['unicode_end'])!=(a,b) or sha(text[a:b].encode())!=e['source_envelope_raw_sha256'] or len(text[a:b].encode())!=2760 or (len(text[:a].encode()),len(text[:b].encode()))!=(e['utf8_byte_start'],e['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(e['source_start_line'],e['source_end_line']):raise ValueError('Exact whole cursive source envelope required')
    derived=' '.join([units[0][2],units[1][2],*[' '.join((r['derived_label_text'],r['derived_caption_plain_text'])) for r in rows],units[2][2]])
    if sha(derived.encode()) in known:raise ValueError('Existing entire original association cannot be counted new')
    pre=p['preflight_not_yet_materialized']
    if (pre['included_original_prose_bytes'],pre['original_table_bytes'],pre['source_envelope_bytes'],pre['existing_original_knowledge_files_checked'],pre['existing_original_knowledge_records_checked'],pre['remaining_reviewed_held_case_groups'])!=(1579,1165,2760,116,2164,1):raise ValueError('Exact qualified cursive context counts required')
    return p,bp,notices,mfs,files,records,text,units,table,rawtable,rows,table_events,gaps,derived


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units,table,rawtable,rows,table_events,gaps,derived=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact bounded cursive-context output required')
    fp={'plan_sha256':PLAN_SHA,'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_ligature_context_plan_sha256':p['frozen_ligature_context_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/table/corpus/plan/scripts require a new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('New cursive association must follow latest accepted exact plan')
    kid='w3c-text3-cursive-context-'+digest([p['repo'],p['revision'],p['document_path'],[sha(raw.encode()) for _,raw,_,_ in units],sha(rawtable.encode())]);cid='w3c-text3-cursive-context-document-'+digest([kid,p['source_envelope']]);components=[('original_prose',units[0][0],units[0][3]),('original_prose',units[1][0],units[1][3]),('original_table_context',table,[]),('original_prose',units[2][0],units[2][3])];occurrences=[];relations=[]
    for index,(kind,s,events) in enumerate(components,1):
        oid='w3c-text3-cursive-occurrence-'+digest([kid,index,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_component_kind':kind,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_bytes_or_whitespace_rewritten':False});relations.append({'relation_id':'w3c-text3-cursive-mandatory-'+digest([kid,index,s]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'source_component_kind':kind,'ordinal_in_source_association':index,'role_in_association':s['role_in_association'],'original_component_mandatory':True,'source_unicode_start':s['unicode_start'],'source_unicode_end':s['unicode_end'],'source_utf8_byte_start':s['utf8_byte_start'],'source_utf8_byte_end':s['utf8_byte_end'],'literal_prose_markup_events_as_inert_data':events,'component_is_independent_training_sample':False})
    table_occurrence=occurrences[2]['occurrence_id'];image_events=[e for e in table_events if e['event_kind']=='start_tag' and e['tag_original']=='img'];captions=[];assets=[]
    for row,event in zip(rows,image_events):
        aid='w3c-text3-cursive-source-asset-ref-'+digest([kid,row['ordinal_in_original_table'],row['source_relative_asset_path_original']]);captions.append({'relation_id':'w3c-text3-cursive-original-caption-'+digest([kid,row]),'knowledge_sample_id':kid,'source_table_occurrence_id':table_occurrence,'source_asset_reference_id':aid,**row,'caption_or_label_is_independent_sample':False,'visual_grounding_requires_original_asset_not_verified_here':True});a,b=event['source_unicode_start'],event['source_unicode_end'];assets.append({'reference_id':aid,'knowledge_sample_id':kid,'source_table_occurrence_id':table_occurrence,'ordinal_in_original_table':row['ordinal_in_original_table'],'source_repo':p['repo'],'source_revision':p['revision'],'source_document_path':p['document_path'],'source_relative_asset_path_original':row['source_relative_asset_path_original'],'source_image_tag_original':row['source_image_tag_original'],'source_alt_original':row['source_alt_original'],'source_unicode_start':a,'source_unicode_end':b,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'native_asset_state':'source_reference_only_not_downloaded_or_byte_SHA_verified','native_data_licence_evidence_status':'not_inferred_from_document_grant','new_native_image_archived':False,'new_human_preference_vote':False,'pixels_normalized_or_visual_comparison_performed':False})
    prose=[{'role_in_association':s['role_in_association'],'source_raw_prose_segment_original':raw,'source_raw_prose_segment_sha256':sha(raw.encode()),'derived_prose_segment_plain_text':plain} for s,raw,plain,_ in units];caption_fields=('ordinal_in_original_table','source_label_original','derived_label_text','source_label_class_original','source_caption_original','source_caption_sha256','derived_caption_plain_text')
    knowledge=[{'sample_id':kid,'knowledge_kind':'complete_original_cursive_rules_scope_warning_and_original_caption_table_association','all_three_original_prose_segments_and_whole_table_context_mandatory':True,'source_prose_segments_original':prose,'source_caption_and_label_rows_original':[{k:r[k] for k in caption_fields} for r in rows],'derived_plain_text_in_original_component_order':derived,'source_envelope':p['source_envelope'],'derived_text_is_assembled_from_labelled_original_components_not_continuous_literal_quote':True,'source_table_labels_are_new_human_preference_votes':False,'table_captions_are_original_text_with_unresolved_visual_grounding':True,'original_image_rights_inferred_from_document_grant':False,'assets_downloaded_or_byte_SHA_verified':False,'synthetic_preference_pairs_created':False,'source_component_caption_or_label_is_independent_training_sample':False,'original_prose_rewritten':False,'source_instructions_executed':False,'Unicode_normalization_CSS_execution_shaping_rendering_or_visual_assessment_performed':False}]
    contexts=[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_ids':[r['occurrence_id'] for r in occurrences],'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'document_editor_lines_original':bp['document_editor_lines_original'],'literal_source_heading_chain_original':prior.prior.literal_heading_chain(text,units[0][0]['unicode_start']),'section_informative_marker_original':None,'all_three_original_prose_segments_and_whole_table_context_mandatory':True,'implicit_original_row_cell_endings_retained_without_DOM_inference':True,'example_opening_and_original_closing_div_in_separate_source_records':True,'source_only_native_image_references_not_visual_grounding':True,'source_BAD_OK_labels_not_new_votes_or_current_assessment':True,'per_association_authorship_approval_or_visual_judgement_verified':False}]
    table_provenance=[{'source_table_occurrence_id':table_occurrence,'knowledge_sample_id':kid,'source_table_selector_original':table,'source_raw_table_original_as_provenance_only':rawtable,'source_literal_table_tag_events_as_inert_data':table_events,'table_markup_rendered_executed_or_native_images_fetched':False,'raw_table_markup_is_training_prose':False,'implicit_end_tags_or_first_row_header_semantics_inferred':False}]
    gaprows=[{'gap_id':'w3c-text3-cursive-structural-gap-'+digest([kid,g]),'knowledge_sample_id':kid,**g,'source_gap_raw_original_as_provenance_only':raw,'gap_is_training_prose_or_independent_sample':False} for g,raw in gaps]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text()
    if sha(official.encode())!=bp['full_notice']['sha256']:raise ValueError('Full original official NOTICE differs')
    notice=('Unchanged original CSS Text cursive rules, example introduction, table-caption text and full scope warning.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: ED; Work Status: Testing.\nDerivative changes: complete original prose/table-caption association and exact source/heading/label/structural/image-reference relations. Source BAD/OK labels remain original text, not new votes or current visual assessment. Native images are unresolved references without downloaded bytes, SHA or inferred image licence; raw table/markup remains provenance, without DOM/row/cell inference, execution, normalization, shaping or rendering. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_and_caption_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Text_and_caption_source':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_image_font_Unicode_data_or_program_permissions_inferred':False,'source_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-source-component-relations.jsonl':relations,'original-caption-label-relations.jsonl':captions,'source-only-image-reference-relations.jsonl':assets,'table-source-provenance.jsonl':table_provenance,'source-structural-gap-provenance.jsonl':gaprows,'license-context.jsonl':licence};data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode()
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_prose_segments':3,'mandatory_original_table_contexts':1,'new_original_source_occurrences':4,'new_original_document_contexts':1,'mandatory_component_relations':4,'original_caption_and_label_row_relations_not_independent_samples':5,'source_only_image_reference_relations_not_verified_assets':5,'original_empty_alt_values_preserved':5,'original_null_reference_row_label_class_preserved':1,'included_original_prose_bytes':1579,'original_table_bytes':1165,'source_envelope_bytes':2760,'remaining_reviewed_held_case_groups':1,'new_independent_component_caption_label_or_asset_samples':0}
    m={'state':'qualified_complete_original_Text_cursive_rules_scope_warning_table_captions_and_reference_only_assets_prepared','cursive_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'raw_table_markup_and_asset_reference_payloads_outside_training_prose':['table-source-provenance.jsonl','source-only-image-reference-relations.jsonl','source-structural-gap-provenance.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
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
