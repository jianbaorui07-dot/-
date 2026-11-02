#!/usr/bin/env python3
"""Whole kerning rules/values/CJK modes; explicit source endings and source-only SVG preserved."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_family_context as prior
import distill_w3c_css_fonts_optical_sizing as caption_source
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-kerning-context-001-plan.json'
PLAN_SHA='a49d21c318a8c8323dbdea5c973167aec72e34da0b105969d23dc460cc2b4343'
OUTPUT='catalog/distilled/w3c-css-fonts4/kerning-context-001'
REPEAT='unchanged_after_complete_Fonts_kerning_definition_values_CJK_modes_legacy_table_letter_spacing_order_auto_scope_source_only_SVG_exact_gaps_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_kerning_context.py',*prior.SCRIPTS]
ROLES=['mandatory_complete_kerning_proportional_glyph_definition_fixed_width_error_and_metric_data_scope','mandatory_whole_auto_normal_none_kerning_definition_list_with_original_explicit_endings','mandatory_complete_original_proportional_Latin_kerning_figure_caption','mandatory_all_no_data_CJK_palt_apkn_modes_legacy_table_letter_spacing_order_auto_normal_and_performance_scope_paragraphs']
FEATURE_URLS=['https://learn.microsoft.com/en-us/typography/opentype/spec/features_pt','https://learn.microsoft.com/ja-jp/typography/opentype/spec/features_ko#tag-kern','https://learn.microsoft.com/ja-jp/typography/opentype/spec/features_ae#apkn']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertKerningMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'p':[[]],'dl':[[('dfn-for','font-kerning'),('dfn-type','value')]],'dt':[[]],'dd':[[]],'dfn':[[('id','font-kerning-'+value+'-value'),('title',value+'!!font-kerning')] for value in ('auto','normal','none')],'a':[[('href',url)] for url in FEATURE_URLS],'span':[[('class','tag')]],'em':[[]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only original inert kerning tags/attributes/source feature URLs allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(x) for x in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('p','dl','dt','dd','dfn','a','span','em'):raise ValueError('Only actual explicit kerning source endings allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments excluded from active kerning source')
    def handle_decl(self,data):raise ValueError('Declarations excluded from active kerning source')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded from active kerning source')


def parse_rich(raw,start):
    parser=InertKerningMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact accepted whole kerning context plan required')
    p=read(plan_path);base=p['frozen_family_definition_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen kerning scope/closing family plan/anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted closing whole family source required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted original adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=prior.prior.prior.prior.corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(126,2179) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All126 prior original files2179 records/actual fixed Fonts source required')
    if type(p['kerning_context_version'])is not int or p['kerning_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded kerning version/cloud limits required')
    q=read(ROOT/scope['path']);keys=('mandatory_original_segments','source_envelope','excluded_original_property_and_WPT_prefix','excluded_between_segment_source_gaps','source_kerning_definition_members','source_property_definition_metadata','source_WPT_metadata_selector','original_figure_with_reference_only_SVG_object')
    if any(q[k]!=p[k] for k in keys) or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Complete kerning source scope/open task required')
    ss=p['mandatory_original_segments']
    if len(ss)!=4 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All four complete kerning source spans required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=29:raise ValueError('All twenty-nine prior Fonts source ranges required')
    units=[];last=-1;seen=set()
    for i,s in enumerate(ss):
        a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
        if type(a)is not int or type(b)is not int or not last<a<b or any(lo<b and a<hi for lo,hi in covered) or sha(raw.encode())!=s['source_raw_segment_sha256']:raise ValueError('Exact ordered complete unique kerning source ranges required')
        last=b
        if (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']) or prior.prior.prior.prior.headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Exact global UTF8/line/full heading chain/null source marker required')
        if re.search(r'<!--|<(?:script|style|pre|wpt|img|figure|object)\b',raw,re.I):raise ValueError('SVG/object/source code/WPT must stay outside training spans')
        if i==2:plain,events=caption_source.parse_caption(raw,a)
        else:
            if i in (0,3) and (len(re.findall(r'<p>',raw))!=(2 if i==0 else 4) or raw.count('</p>')!=(2 if i==0 else 4)):raise ValueError('All six whole original explicit-p paragraphs required')
            plain,events=parse_rich(raw,a)
        rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Existing kerning raw/plain source requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    dl=units[1][1];ds=ss[1]['unicode_start'];matches=list(re.finditer(r'<dt><dfn id="([^"]+)" title="([^"]+)">(auto|normal|none)</dfn></dt>\n\t\t<dd>([^\n]+)</dd>',dl));members=p['source_kerning_definition_members']
    if len(matches)!=len(members) or [m.group(3) for m in matches]!=['auto','normal','none'] or dl.count('</dt>')!=3 or dl.count('</dd>')!=3:raise ValueError('All three whole source definitions with actual explicit endings required')
    for i,(entry,match) in enumerate(zip(members,matches),1):
        a,b=ds+match.start(),ds+match.end()
        if entry['source_raw_definition_original']!=match.group() or sha(match.group().encode())!=entry['source_raw_definition_sha256'] or (entry['unicode_start'],entry['unicode_end'],entry['ordinal_in_original_definition_list'],entry['source_value_original'],entry['source_dfn_id_original'],entry['source_dfn_title_original'])!=(a,b,i,match.group(3),match.group(1),match.group(2)) or entry['explicit_dt_dd_end_tags_originally_present'] is not True or entry['source_definition_is_independent_training_sample_or_human_vote'] is not False:raise ValueError('Exact source value/title/id/explicit ending context required')
    prop=p['source_property_definition_metadata'];ps=prop['selector'];rawprop=text[ps['unicode_start']:ps['unicode_end']];fields=[]
    for line in rawprop.splitlines()[1:-1]:
        key,value=line.strip().split(': ',1);fields.append({'source_field_original':key,'source_value_original':value,'source_line_original':line})
    if sha(rawprop.encode())!=ps['source_raw_property_definition_sha256'] or fields!=prop['fields'] or len(fields)!=8 or prop['source_pre_is_inert_metadata_not_executed_or_independent_sample'] is not True:raise ValueError('All eight literal source property fields required')
    wpt=p['source_WPT_metadata_selector'];rawwpt=text[wpt['unicode_start']:wpt['unicode_end']]
    if sha(rawwpt.encode())!=wpt['source_raw_WPT_sha256'] or not rawwpt.startswith('\t<wpt>') or not rawwpt.endswith('</wpt>'):raise ValueError('Whole original WPT metadata required outside training')
    fig=p['original_figure_with_reference_only_SVG_object'];sel=fig['source_figure_selector'];rawfig=text[sel['unicode_start']:sel['unicode_end']];obj=re.search(r'<object data="([^"]+)" type="([^"]+)"></object>',rawfig)
    if sha(rawfig.encode())!=sel['source_raw_figure_sha256'] or not obj or (obj.group(),*obj.groups())!=(fig['source_object_tag_original'],fig['source_object_path_original'],fig['source_object_MIME_original']) or obj.groups()!=('images/kerning.svg','image/svg+xml') or units[2][1] not in rawfig or any(fig[k] is not False for k in ('native_SVG_bytes_or_SHA_verified','native_SVG_or_embedded_program_permissions_inferred_from_document_grant','source_object_fetched_embedded_or_executed','source_caption_is_new_human_vote_or_current_visual_review')):raise ValueError('Exact original caption/SVG object reference without native/execution inference required')
    env=p['source_envelope'];ea,eb=env['unicode_start'],env['unicode_end'];prefix=p['excluded_original_property_and_WPT_prefix'];gaps=p['excluded_between_segment_source_gaps']
    if (prefix['unicode_start'],prefix['unicode_end'])!=(ea,ss[0]['unicode_start']) or sha(text[ea:ss[0]['unicode_start']].encode())!=prefix['source_raw_gap_sha256'] or not re.fullmatch(re.escape(rawprop)+r'\s*'+re.escape(rawwpt)+r'\s*',text[ea:ss[0]['unicode_start']]) or prefix['training_prose'] is not False or prefix['source_property_or_WPT_executed_or_promoted_to_training'] is not False:raise ValueError('Exact whole property/WPT prefix outside training required')
    if len(gaps)!=3:raise ValueError('All original kerning source gaps required')
    patterns=[r'\n\n',r'\s*<figure>\s*'+re.escape(obj.group())+r'\s*',r'\s*</figure>\s*']
    for left,right,gap,pattern in zip(ss,ss[1:],gaps,patterns):
        a,b=left['unicode_end'],right['unicode_start']
        if (gap['unicode_start'],gap['unicode_end'])!=(a,b) or sha(text[a:b].encode())!=gap['source_raw_gap_sha256'] or not re.fullmatch(pattern,text[a:b]) or gap['training_prose'] is not False or gap['source_object_code_styles_or_instructions_executed'] is not False:raise ValueError('Exact original figure/object/whitespace source gaps required')
    if (ea,eb)!=(ps['unicode_start'],ss[-1]['unicode_end']) or sha(text[ea:eb].encode())!=env['source_raw_envelope_sha256'] or len(text[ea:eb].encode())!=sum(len(raw.encode()) for _,raw,_,_ in units)+sum(len(text[e['unicode_start']:e['unicode_end']].encode()) for e in [prefix,*gaps]) or p['preflight_not_yet_materialized']['source_envelope_bytes']!=len(text[ea:eb].encode()):raise ValueError('Whole kerning UTF8 source envelope must exactly partition')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact complete kerning context output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_family_definition_plan_sha256':p['frozen_family_definition_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted kerning handoff required')
    kid='w3c-fonts4-kerning-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];paragraphs=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-kerning-occurrence-'+digest([kid,i,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_bytes_or_whitespace_rewritten':False});segments.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'event_columns':columns,'source_literal_event_rows':[[event[key] for key in columns] for event in events],'actual_explicit_p_dt_dd_endings_and_all_attributes_retained':True,'source_links_or_markup_interpreted_or_executed':False})
        if i in (1,4):
            for match in re.finditer(r'\t<p>[\s\S]*?</p>',raw):
                a,b=s['unicode_start']+match.start(),s['unicode_start']+match.end();paragraphs.append({'ordinal_in_complete_source_association':len(paragraphs)+1,'source_occurrence_id':oid,'source_raw_paragraph_original':match.group(),'source_raw_paragraph_sha256':sha(match.group().encode()),'source_unicode_start':a,'source_unicode_end':b,'original_explicit_p_end_tag_present':True,'source_paragraph_is_independent_training_sample':False})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'derived_plain_text':' '.join('['+s['role_in_association']+'] '+plain for s,_,plain,_ in units),'plaintext_transformation':'One complete source association with four labelled original spans, not a continuous literal quotation. All six explicit-p paragraphs, three complete explicit-ended definitions and full caption retained. Literal tags removed inertly, references decoded and whitespace collapsed. Fixed-width/CJK/mode/legacy-table/order/UA-auto-normal/source performance conditions remain together; original id/title/span/href and explicit p/dt/dd endings separately traced without DOM or rendering inference. Source SVG object/property/WPT remain provenance only.','knowledge_kind':'complete_original_kerning_definition_values_CJK_feature_modes_spacing_order_and_auto_scope_context','source_prose_rewritten':False,'source_markup_links_styles_or_instructions_executed':False,'source_performance_claim_independently_benchmarked':False,'source_author_preference_statements_are_new_human_votes':False,'source_segments_paragraphs_values_or_caption_are_independent_samples':False,'native_SVG_visual_grounding_verified':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'segment_heading_chains_original':[s['section_heading_chain_original'] for s,_,_,_ in units],'source_envelope_original':p['source_envelope'],'actual_explicit_source_endings_preserved_no_DOM_scope_inferred':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    definitions=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[1]['occurrence_id'],'source_kerning_definition_members':p['source_kerning_definition_members'],'definitions_are_independent_training_samples_or_votes':False}]
    caption=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[2]['occurrence_id'],'source_caption_original':units[2][1],'derived_caption_plain_text':units[2][2],'caption_is_independent_sample_new_vote_or_current_visual_review':False}]
    svg=[{'knowledge_sample_id':kid,**p['original_figure_with_reference_only_SVG_object'],'source_object_is_reference_only_not_accepted_native_asset':True,'SVG_fetched_embedded_rendered_or_executed':False}]
    prop=p['source_property_definition_metadata'];sel=prop['selector'];properties=[{'knowledge_sample_id':kid,**prop,'source_raw_property_metadata_original':text[sel['unicode_start']:sel['unicode_end']],'source_property_metadata_is_independent_training_sample':False}]
    wpt=p['source_WPT_metadata_selector'];wpts=[{'knowledge_sample_id':kid,'source_WPT_metadata_selector':wpt,'source_raw_WPT_metadata_original':text[wpt['unicode_start']:wpt['unicode_end']],'source_WPT_executed_or_promoted_to_training':False}]
    exclusions=[p['excluded_original_property_and_WPT_prefix'],*p['excluded_between_segment_source_gaps']];gaps=[{'knowledge_sample_id':kid,**entry,'source_raw_gap_original':text[entry['unicode_start']:entry['unicode_end']]} for entry in exclusions]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts kerning source context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: both full definition/scope paragraphs, all three definitions, caption and all four following CJK/mode/order/UA-scope paragraphs associated with exact spans. All conditions and actual explicit endings/id/title/span/href attributes retained. Source SVG object/property/WPT kept separately as inert provenance, not fetched/embedded/executed/rendered or accepted under native image/program rights. Source performance/preference statements are not newly verified benchmarks or new human votes. Only standalone repository notice line-end whitespace normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_rule_and_caption_text':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_SVG_images_fonts_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':segments,'explicit-source-paragraph-relations.jsonl':paragraphs,'source-kerning-definition-members.jsonl':definitions,'source-caption-relation.jsonl':caption,'reference-only-SVG-object-context.jsonl':svg,'source-property-metadata.jsonl':properties,'source-WPT-provenance.jsonl':wpts,'compact-literal-markup-provenance.jsonl':markup,'excluded-source-gap-provenance.jsonl':gaps,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':4,'new_original_source_occurrences':4,'new_original_document_contexts':1,'complete_original_explicit_p_definition_and_rule_paragraphs_not_independent_samples':6,'source_explicit_ended_kerning_value_definitions_not_samples':3,'complete_original_figure_captions_not_new_votes':1,'reference_only_SVG_object_links_not_native_assets':1,'source_property_metadata_fields_not_samples':8,'excluded_complete_WPT_metadata_blocks_not_training':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_groups_not_new_samples':len(markup),'excluded_property_WPT_and_between_segment_source_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_paragraph_definition_caption_SVG_WPT_or_source_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_kerning_definitions_CJK_modes_legacy_table_spacing_order_auto_scope_reference_only_SVG_prepared','kerning_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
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
