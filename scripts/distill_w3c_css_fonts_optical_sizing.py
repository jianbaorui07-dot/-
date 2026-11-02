#!/usr/bin/env python3
"""One complete optical-size source association, implicit definitions and source-only figure."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_language_override as prior
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-optical-sizing-context-001-plan.json'
PLAN_SHA='4f9ea5380e3ef7576327b5bdfb48786efd13617e82958c5951ed186f2d04a284'
OUTPUT='catalog/distilled/w3c-css-fonts4/optical-sizing-context-001'
REPEAT='unchanged_after_complete_original_Fonts_optical_sizing_definitions_caption_all_rules_notes_reference_only_figure_exact_gaps_full_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_optical_sizing.py',*prior.SCRIPTS]
ROLES=['mandatory_original_variable_font_terminology_note','mandatory_complete_original_auto_and_none_definition_list','mandatory_complete_original_optical_size_figure_caption','mandatory_all_following_optical_size_rules_notes_limits_and_adjusted_size_interaction']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertDefinitions(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'dl':[[('dfn-type','value'),('dfn-for','font-optical-sizing')]],'dt':[[]],'dd':[[]],'dfn':[[('id','font-optical-sizing-auto-value')],[('id','font-optical-sizing-none-value')]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only original inert optical definition tags/attributes allowed')
        lo=self.pos();token=self.get_starttag_text();self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':token,'source_unicode_start':self.start+lo,'source_unicode_end':self.start+lo+len(token),'source_attributes_as_inert_data':[list(x) for x in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('dfn','dl'):raise ValueError('Only literal original definition endings; no invented dt/dd closures')
        lo=self.pos();z=self.raw.index('>',lo)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[lo:z],'source_unicode_start':self.start+lo,'source_unicode_end':self.start+z,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Inactive comments outside definitions')
    def handle_decl(self,data):raise ValueError('Declarations outside definitions')
    def handle_pi(self,data):raise ValueError('Processing instructions outside definitions')


def parse_definitions(raw,start):
    parser=InertDefinitions(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def parse_caption(raw,start):
    op=raw.index('<figcaption>');cl=raw.index('</figcaption>')
    if raw[:op].strip() or raw[cl+len('</figcaption>'):].strip() or raw.count('<figcaption>')!=1 or raw.count('</figcaption>')!=1:raise ValueError('One entire literal original caption wrapper required')
    plain,events=prior.prior.source.parse_unit(raw[op+len('<figcaption>'):cl],start+op+len('<figcaption>'))
    def token(kind,a,b):return {'event_kind':kind,'tag_original':'figcaption','source_token_original':raw[a:b],'source_unicode_start':start+a,'source_unicode_end':start+b,'source_attributes_as_inert_data':[]}
    return plain,[token('start_tag',op,op+len('<figcaption>')),*events,token('end_tag',cl,cl+len('</figcaption>'))]


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact accepted complete optical context plan required')
    p=read(plan_path);base=p['frozen_language_override_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen source qualification/preceding plan/anchor differs')
    _,bp,notices,mfs,files,records,text,*_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Closing accepted language-override source required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted original adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=prior.prior.prior.corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(121,2172) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All prior original corpus/actual fixed Fonts source required')
    if type(p['optical_sizing_context_version'])is not int or p['optical_sizing_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded optical version/cloud limits required')
    q=read(ROOT/scope['path']);keys=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','source_definition_members','source_property_definition_metadata','original_figure_context_with_reference_only_image','related_existing_optical_rationale_reference_not_new_knowledge')
    if any(q[k]!=p[k] for k in keys) or q['remaining_reviewed_local_cases_held_not_materialized']!=[] or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Full original optical scope without global completion claim required')
    ss=p['mandatory_original_segments']
    if len(ss)!=4 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All four mandatory complete optical source segments required')
    covered=[]
    for name in mfs:
        om,og=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (om.get('source_repo'),om.get('source_revision'),om.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=6:raise ValueError('All six accepted Fonts source occurrences required')
    allblocks={(v.start(),v.end()):v.group() for v in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)};starts={a for a,b in allblocks};ends={b for a,b in allblocks};units=[];last=-1;seen=set()
    for i,s in enumerate(ss):
        a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
        if type(a)is not int or type(b)is not int or not last<a<b or any(lo<b and a<hi for lo,hi in covered) or sha(raw.encode())!=s['source_raw_segment_sha256']:raise ValueError('Exact ordered unique optical source ranges required')
        last=b
        if (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']) or prior.prior.headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Exact source UTF8/line/complete heading chain required')
        if '<!--' in raw or re.search(r'<(?:script|style|pre|wpt|img|figure)\b',raw,re.I):raise ValueError('Code/comment/native markup must stay outside training source segments')
        if i==1:
            if a not in starts or b not in ends or not raw.startswith('\t<dl dfn-type=value dfn-for=font-optical-sizing>') or not raw.endswith('</dl>') or raw.count('<dt>')!=2 or raw.count('<dd>')!=2:raise ValueError('Entire original auto/none definition list required')
            plain,events=parse_definitions(raw,a)
        elif i==2:plain,events=parse_caption(raw,a)
        else:
            if a not in starts or b not in ends or (len(raw.split('\n\n'))!=(1 if i==0 else 7)):raise ValueError('Whole terminology note and all seven following rules/notes required')
            plain,events=prior.prior.source.parse_unit(raw,a)
        rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Existing optical source raw/plain paragraph requires reference not recount')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    dlraw=units[1][1];ds=ss[1]['unicode_start'];dts=list(re.finditer(r'<dt><dfn id="([^"]+)">([^<]+)</dfn>\n\t\t<dd>\n',dlraw));members=p['source_definition_members']
    if len(dts)!=len(members) or [d.group(2) for d in dts]!=['auto','none'] or '</dt>' in dlraw or '</dd>' in dlraw:raise ValueError('Both original implicit-ended auto/none definitions required')
    for i,(d,member) in enumerate(zip(dts,members)):
        a=ds+d.start();b=ds+(dts[i+1].start() if i==0 else dlraw.index('</dl>'));body=text[a:b]
        if member['source_definition_raw_original']!=body or sha(body.encode())!=member['source_raw_definition_sha256'] or (member['unicode_start'],member['unicode_end'],member['ordinal_in_original_definition_list'],member['source_value_original'],member['source_dfn_id_original'])!=(a,b,i+1,d.group(2),d.group(1)) or member['explicit_dt_dd_end_tags_originally_omitted'] is not True or member['source_member_is_independent_training_sample'] is not False:raise ValueError('Literal whole definition members/implicit ends required')
    env=p['source_envelope'];gaps=p['excluded_between_segment_source_gaps'];ea,eb=env['unicode_start'],env['unicode_end']
    if (ea,eb)!=(ss[0]['unicode_start'],ss[-1]['unicode_end']) or sha(text[ea:eb].encode())!=env['source_raw_envelope_sha256'] or len(gaps)!=3:raise ValueError('Whole original source envelope and all gaps required')
    for left,right,gap in zip(ss,ss[1:],gaps):
        a,b=left['unicode_end'],right['unicode_start']
        if (a,b)!=(gap['unicode_start'],gap['unicode_end']) or sha(text[a:b].encode())!=gap['source_raw_gap_sha256'] or gap['training_prose'] is not False or gap['source_scripts_styles_tests_or_instructions_executed'] is not False:raise ValueError('Exact excluded original gaps required')
    prop=p['source_property_definition_metadata'];ps=prop['selector'];rawprop=text[ps['unicode_start']:ps['unicode_end']];fields=[]
    for line in rawprop.splitlines()[1:-1]:
        key,value=line.strip().split(': ',1);fields.append({'source_field_original':key,'source_value_original':value,'source_line_original':line})
    if sha(rawprop.encode())!=ps['source_raw_property_definition_sha256'] or not rawprop.startswith('\t<pre class="propdef">') or not rawprop.endswith('</pre>') or fields!=prop['fields'] or len(fields)!=8 or prop['original_pre_block_is_data_not_executed_code'] is not True or prop['property_definition_is_independent_training_sample'] is not False:raise ValueError('Entire literal eight-field source property metadata required')
    fig=p['original_figure_context_with_reference_only_image'];fs=fig['source_figure_selector'];rawfig=text[fs['unicode_start']:fs['unicode_end']];image=re.search(r'<img alt="([^"]*)" src="([^"]*)" width="([^"]*)" height="([^"]*)">',rawfig)
    if sha(rawfig.encode())!=fs['source_raw_figure_sha256'] or not rawfig.startswith('\t<figure id="optical-size-example">') or not rawfig.endswith('</figure>') or not image or (image.group(),*image.groups())!=(fig['source_img_tag_original'],fig['source_image_alt_original'],fig['source_image_path_original'],fig['source_width_original'],fig['source_height_original']) or fig['source_image_path_original']!='images/Century_Expanded-a-normalized.jpg' or any(fig[k] is not False for k in ('native_image_bytes_or_SHA_verified','native_image_data_licence_inferred_from_document_grant','caption_is_current_human_visual_review_or_preference_vote')):raise ValueError('Exact original figure caption and reference-only image required')
    related=p['related_existing_optical_rationale_reference_not_new_knowledge'];rm,rg=original.preceding.context.earlier.original.frozen(ROOT/related['manifest']);matches=[r for r in rg['original-knowledge.jsonl'] if r['sample_id']==related['original_knowledge_sample_id']]
    if sha((ROOT/related['manifest']).read_bytes())!=related['manifest_sha256'] or len(matches)!=1 or 'Typographically, text rendered at different sizes' not in matches[0]['derived_plain_text'] or related['copied_or_recounted_as_new_knowledge'] is not False or matches[0]['source_raw_unit_original'] not in text[gaps[0]['unicode_start']:gaps[0]['unicode_end']]:raise ValueError('Existing rationale source reference required without copy/recount')
    if len(text[ea:eb].encode())!=sum(len(r.encode()) for _,r,_,_ in units)+sum(len(text[g['unicode_start']:g['unicode_end']].encode()) for g in gaps) or p['preflight_not_yet_materialized']['source_envelope_bytes']!=len(text[ea:eb].encode()):raise ValueError('Full UTF8 source envelope must exactly partition')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact optical context output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_language_override_plan_sha256':p['frozen_language_override_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact optical handoff required')
    kid='w3c-fonts4-optical-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);cid='w3c-fonts4-optical-context-'+digest([kid,p['source_envelope']]);occurrences=[];segments=[];markup=[];tailblocks=[]
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-optical-occurrence-'+digest([kid,i,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_original_bytes_or_whitespace_rewritten':False});segments.append({'relation_id':'w3c-fonts4-optical-segment-'+digest([kid,i,s]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'mandatory_original_segment_is_independent_training_sample':False})
        for j,event in enumerate(events,1):
            a,b=event['source_unicode_start'],event['source_unicode_end'];markup.append({'relation_id':'w3c-fonts4-optical-markup-'+digest([kid,i,j,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,**event,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_markup_interpreted_or_executed':False})
        if i==4:
            for j,match in enumerate(re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',raw),1):
                a,b=s['unicode_start']+match.start(),s['unicode_start']+match.end();tailblocks.append({'relation_id':'w3c-fonts4-optical-following-block-'+digest([kid,j,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_complete_following_passage':j,'source_raw_block_original':match.group(),'source_raw_block_sha256':sha(match.group().encode()),'source_unicode_start':a,'source_unicode_end':b,'source_block_is_independent_training_sample':False})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'derived_plain_text':' '.join('['+s['role_in_association']+'] '+plain for s,_,plain,_ in units),'plaintext_transformation':'One complete original source association with four mandatory segments. Labels distinguish source spans, not a continuous literal quotation. Literal definition/caption/inline tags removed inertly, character references decoded and whitespace collapsed. Original terminology grammar, implicit dt/dd endings, full definitions/caption/all seven following rules-notes retained; existing rationale linked, not copied.','knowledge_kind':'complete_original_optical_sizing_definitions_caption_rules_notes_and_reference_only_figure_context','source_prose_rewritten':False,'source_program_markup_or_instructions_executed':False,'source_claim_about_experiments_is_newly_verified_research':False,'source_segments_definitions_caption_or_following_blocks_are_independent_samples':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'native_image_visual_grounding_verified':False}]
    contexts=[{'context_id':cid,'knowledge_sample_id':kid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'segment_heading_chains_original':[s['section_heading_chain_original'] for s,_,_,_ in units],'source_envelope_original':p['source_envelope'],'explicit_definition_end_tags_or_DOM_scope_inferred':False,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    definitions=[{'relation_id':'w3c-fonts4-optical-definition-'+digest([kid,d]),'knowledge_sample_id':kid,'source_occurrence_id':occurrences[1]['occurrence_id'],**d,'source_definition_is_new_human_vote_or_native_asset':False} for d in p['source_definition_members']]
    captions=[{'relation_id':'w3c-fonts4-optical-caption-'+digest([kid,units[2][0]]),'knowledge_sample_id':kid,'source_occurrence_id':occurrences[2]['occurrence_id'],'source_caption_original':units[2][1],'derived_caption_plain_text':units[2][2],'source_figure_id_original':'optical-size-example','caption_is_independent_training_sample_or_new_human_vote':False,'current_human_visual_review_verified':False}]
    figure=[{'relation_id':'w3c-fonts4-optical-source-only-image-'+digest([kid,p['original_figure_context_with_reference_only_image']]),'knowledge_sample_id':kid,**p['original_figure_context_with_reference_only_image'],'source_only_reference_not_accepted_native_asset':True,'source_image_downloaded_or_rendered':False}]
    gaps=[{'provenance_id':'w3c-fonts4-optical-gap-'+digest([kid,i,gap]),'knowledge_sample_id':kid,**gap,'source_raw_gap_original':text[gap['unicode_start']:gap['unicode_end']]} for i,gap in enumerate(p['excluded_between_segment_source_gaps'],1)]
    prop=p['source_property_definition_metadata'];ps=prop['selector'];properties=[{'provenance_id':'w3c-fonts4-optical-property-'+digest([kid,prop]),'knowledge_sample_id':kid,**prop,'source_raw_property_metadata_original':text[ps['unicode_start']:ps['unicode_end']],'source_property_instructions_executed':False}]
    ref=p['related_existing_optical_rationale_reference_not_new_knowledge'];references=[{'relation_id':'w3c-fonts4-optical-rationale-ref-'+digest([kid,ref]),'knowledge_sample_id':kid,**ref,'reference_is_independent_new_sample_or_human_vote':False}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts optical-sizing source context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: complete original terminology, auto/none definitions, figure caption and all following rules/notes associated with exact source spans and inert literal markup. Property metadata, source gaps, reference-only image and existing rationale kept separately as provenance, not native assets or independent samples. Original implicit dt/dd endings retained without DOM closure inference. No source program/test/style/font/image execution, download, shaping, rendering or current visual review. Only standalone repository notice line-end whitespace normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_document_and_caption_text':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_native_image_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':segments,'source-definition-relations.jsonl':definitions,'source-caption-relation.jsonl':captions,'following-rule-note-block-relations.jsonl':tailblocks,'literal-markup-relations.jsonl':markup,'excluded-source-gap-provenance.jsonl':gaps,'source-property-metadata.jsonl':properties,'reference-only-image-context.jsonl':figure,'related-existing-source-reference.jsonl':references,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':4,'new_original_source_occurrences':4,'new_original_document_contexts':1,'original_definition_member_relations_not_samples':2,'original_caption_relations_not_new_votes':1,'reference_only_image_links_not_native_assets':1,'mandatory_following_rules_notes_blocks_not_independent_samples':7,'original_property_definition_metadata_fields_not_samples':8,'existing_rationale_reference_not_new_knowledge':1,'excluded_between_segment_source_gaps':3,'literal_original_markup_events':len(markup),'source_raw_included_segment_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_definition_caption_gap_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_optical_sizing_definitions_caption_all_rules_notes_and_reference_only_figure_prepared','optical_sizing_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'source_only_gaps_property_figure_and_references_not_training':['excluded-source-gap-provenance.jsonl','source-property-metadata.jsonl','reference-only-image-context.jsonl','related-existing-source-reference.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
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
