#!/usr/bin/env python3
"""Complete Fonts ligature definitions; four image tags are inert source references only."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_kerning_context as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-ligatures-context-001-plan.json'
PLAN_SHA='b945a2209c6b54e40fea11bc21f400a93a890d790ac6365cfe58cc836c977faa'
OUTPUT='catalog/distilled/w3c-css-fonts4/ligatures-context-001'
REPEAT='unchanged_after_whole_Fonts_ligature_ten_values_defaults_designer_scope_required_script_exemption_inert_image_references_grammar_gaps_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_ligatures_context.py',*prior.SCRIPTS]
ROLES=['mandatory_full_ligatures_and_contextual_forms_harmonized_glyphs_intro','mandatory_complete_value_meanings_intro_and_all_ten_definitions_with_four_inert_image_references','mandatory_entire_required_complex_script_ligatures_unaffected_even_by_none_rule']
VALUES=['normal',"''font-variant-ligatures/none''",'common-ligatures','no-common-ligatures','discretionary-ligatures','no-discretionary-ligatures','historical-ligatures','no-historical-ligatures','contextual','no-contextual']
IMAGE_ATTRS=[['common ligature example','images/liga.png','300','69'],['discretionary ligature example','images/dlig.png','432','62'],['historical ligature example','images/hlig.png','300','87'],['contextual alternate example','images/calt.png','500','66']]
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_original_property_and_WPT_prefix','excluded_between_segment_source_gaps','source_ligature_definition_members','source_reference_only_images','source_grammar_productions','source_property_definition_metadata','source_WPT_metadata_selector')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertLigatureMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def position(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'p':[[],[('id','rlig-unaffected')]],'dl':[[('dfn-for','font-variant-ligatures'),('dfn-type','value')]],'dt':[[]],'dd':[[]],'dfn':[[],[('id','font-variant-ligatures-normal-value'),('title','normal!!font-variant-ligatures')],[('id','font-variant-ligatures-none-value')]],'a':[[('href','#font-feature-variation-resolution')]],'span':[[('class','tag')]],'em':[[]],'div':[[('class','featex')]],'img':[list(zip(('alt','src','width','height'),entry)) for entry in IMAGE_ATTRS]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert ligature source tags/attributes/reference images allowed')
        a=self.position();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('p','dl','dd','dfn','a','span','em','div'):raise ValueError('Only actual original explicit ligature endings allowed; dt/img endings never synthesized')
        a=self.position();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments outside active ligature prose')
    def handle_decl(self,data):raise ValueError('No active ligature declarations')
    def handle_pi(self,data):raise ValueError('No processing instructions')


def parse_rich(raw,start):
    parser=InertLigatureMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact whole ligature context plan required')
    p=read(plan_path);base=p['frozen_kerning_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen ligature scope/kerning anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole kerning closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(127,2180) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('Complete127-file2180-record corpus/fixed actual Fonts source required')
    if type(p['ligatures_context_version'])is not int or p['ligatures_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded ligature version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Complete ligature scope/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=33:raise ValueError('All33 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global source offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=3 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All three complete ligature spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(lo<b and a<hi for lo,hi in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active ligature spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    raw=units[1][1];start=ss[1]['unicode_start'];dts=list(re.finditer(r'<dt><dfn([^>]*)>([^<]+)</dfn>',raw));members=p['source_ligature_definition_members']
    if len(dts)!=10 or len(members)!=10 or [d.group(2) for d in dts]!=VALUES or raw.count('</dt>')!=0 or raw.count('</dd>')!=3:raise ValueError('All ten original values and mixed implicit/explicit dd endings required')
    for i,(d,v) in enumerate(zip(dts,members)):
        a,b=start+d.start(),start+(dts[i+1].start() if i+1<len(dts) else raw.index('</dl>'));piece=span(v,'source_raw_member_sha256')
        if (v['unicode_start'],v['unicode_end'],v['ordinal_in_original_definition_list'],v['source_value_original'],v['source_dfn_attributes_original'])!=(a,b,i+1,d.group(2),d.group(1)) or piece.count('<dd>')!=1 or v['source_explicit_dt_end_tag_present'] is not False or v['source_explicit_dd_end_tag_present']!=('</dd>' in piece) or v['source_member_is_independent_training_sample_or_human_vote'] is not False:raise ValueError('Whole member/source value/attributes/original endings required')
    imgs=list(re.finditer(r'<img alt="([^"]+)" src="([^"]+)" width="([^"]+)" height="([^"]+)">',raw))
    if len(imgs)!=len(p['source_reference_only_images']) or len(imgs)!=4:raise ValueError('All four reference-only images required')
    for i,(image,v) in enumerate(zip(imgs,p['source_reference_only_images'])):
        piece=span(v,'source_raw_image_tag_sha256');a,b=start+image.start(),start+image.end();attrs=[v[k] for k in ('source_alt_original','source_path_original','source_width_attribute_original','source_height_attribute_original')]
        if (v['unicode_start'],v['unicode_end'],v['ordinal_in_original_list'],v['source_definition_ordinal'])!=(a,b,i+1,[3,5,7,9][i]) or piece!=image.group() or list(image.groups())!=attrs or attrs!=IMAGE_ATTRS[i] or any(v[k] is not False for k in ('native_image_bytes_or_SHA_verified','image_fetched_embedded_rendered_or_executed','native_image_permissions_inferred_from_document_grant','source_image_is_new_vote_or_current_visual_grounding')):raise ValueError('Exact reference-only image attributes/association without native rights or visual inference required')
    prop=p['source_property_definition_metadata'];rp=span(prop['selector'],'source_raw_property_definition_sha256');fields=[]
    for line in rp.splitlines()[1:-1]:
        key,value=line.strip().split(': ',1);fields.append({'source_field_original':key,'source_value_original':value,'source_line_original':line})
    wpt=span(p['source_WPT_metadata_selector'],'source_raw_WPT_sha256')
    if fields!=prop['fields'] or len(fields)!=8 or prop['source_pre_is_inert_metadata_not_executed_or_independent_sample'] is not True or not wpt.startswith('\t<wpt>') or not wpt.endswith('</wpt>') or len(wpt.splitlines()[1:-1])!=18:raise ValueError('Whole property and WPT provenance required outside training')
    grammar=p['source_grammar_productions'];ids=['common-lig-values','discretionary-lig-values','historical-lig-values','contextual-alt-values']
    if len(grammar)!=4 or [v['source_production_id_original'] for v in grammar]!=ids:raise ValueError('All four source grammar productions required')
    for v in grammar:
        gr=span(v,'source_raw_grammar_sha256')
        if not gr.startswith('\t<pre class="prod"><dfn id="'+v['source_production_id_original']+'">') or not gr.endswith('</pre>') or v['source_grammar_is_inert_metadata_not_executed_or_independent_training_sample'] is not True:raise ValueError('Whole literal inert grammar production required')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');prefix=p['excluded_original_property_and_WPT_prefix'];gaps=p['excluded_between_segment_source_gaps'];gp=span(prefix,'source_raw_gap_sha256')
    if (prefix['unicode_start'],prefix['unicode_end'])!=(prop['selector']['unicode_start'],ss[0]['unicode_start']) or not re.fullmatch(re.escape(rp)+r'\s*'+re.escape(wpt)+r'\s*',gp) or len(gaps)!=2:raise ValueError('Exact property/WPT prefix and grammar/separator gaps required')
    for i,(v,left,right) in enumerate(zip(gaps,ss,ss[1:])):
        gr=span(v,'source_raw_gap_sha256');pattern=(r'\s*'+r'\s*'.join(re.escape(text[e['unicode_start']:e['unicode_end']]) for e in grammar)+r'\s*') if i==0 else r'\n\n'
        if (v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']) or not re.fullmatch(pattern,gr):raise ValueError('Exact whole grammar and separator gaps required')
    if any(v['training_prose'] is not False or v['source_code_or_WPT_executed'] is not False for v in [prefix,*gaps]) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(prefix['unicode_start'],ss[-1]['unicode_end']) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(v['utf8_byte_end']-v['utf8_byte_start'] for v in [prefix,*gaps]) or len(env.encode())!=p['preflight_not_yet_materialized']['source_envelope_bytes']:raise ValueError('Whole UTF8 source envelope/exclusions must exactly partition')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole ligature context output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_kerning_plan_sha256':p['frozen_kerning_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted ligature handoff required')
    kid='w3c-fonts4-ligatures-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-ligatures-occurrence-'+digest([kid,i,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_bytes_or_whitespace_rewritten':False});segments.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'event_columns':columns,'source_literal_event_rows':[[event[key] for key in columns] for event in events],'original_implicit_dt_and_mixed_dd_endings_retained_without_synthetic_closures':True,'source_image_tags_are_inert_references_never_fetched_or_rendered':True})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'derived_plain_text':' '.join('['+s['role_in_association']+'] '+plain for s,_,plain,_ in units),'plaintext_transformation':'One complete association, three labelled original spans, not a continuous literal quotation. All ten complete value definitions/defaults/feature tags/designer warning/conditional may-performance claim and required-script exemption kept together. Literal tags removed inertly, references decoded, whitespace collapsed; image alt attributes remain separate provenance and are not inserted into prose or invented captions. Raw DL retains four reference-only image tags, without fetching, embedding, rendering, execution, native image rights or visual grounding. Original implicit dt/mixed dd endings traced without invented DOM closures. Grammar/property/WPT outside training prose.','knowledge_kind':'complete_original_Fonts_ligature_defaults_value_feature_mapping_designer_scope_and_required_script_exemption_context','source_prose_rewritten':False,'source_markup_links_images_or_instructions_executed':False,'source_may_performance_claim_independently_benchmarked':False,'source_designer_statements_are_new_human_votes':False,'source_members_or_images_are_independent_training_samples':False,'native_image_visual_grounding_verified':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'segment_heading_chains_original':[s['section_heading_chain_original'] for s,_,_,_ in units],'source_envelope_original':p['source_envelope'],'original_mixed_explicit_and_implicit_source_endings_retained_without_DOM_inference':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    members=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[1]['occurrence_id'],'source_ligature_definition_members':p['source_ligature_definition_members'],'members_are_not_independent_samples_or_votes':True}]
    images=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[1]['occurrence_id'],**v,'source_image_tag_original':text[v['unicode_start']:v['unicode_end']],'source_image_is_reference_only_not_accepted_native_asset':True} for v in p['source_reference_only_images']]
    grammar=[{'knowledge_sample_id':kid,**v,'source_raw_grammar_original':text[v['unicode_start']:v['unicode_end']]} for v in p['source_grammar_productions']]
    prop=p['source_property_definition_metadata'];v=prop['selector'];properties=[{'knowledge_sample_id':kid,**prop,'source_raw_property_metadata_original':text[v['unicode_start']:v['unicode_end']],'source_property_metadata_is_independent_training_sample':False}]
    wpt=p['source_WPT_metadata_selector'];wpts=[{'knowledge_sample_id':kid,'source_WPT_metadata_selector':wpt,'source_raw_WPT_metadata_original':text[wpt['unicode_start']:wpt['unicode_end']],'source_WPT_executed_or_promoted_to_training':False}]
    gaps=[{'knowledge_sample_id':kid,**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in [p['excluded_original_property_and_WPT_prefix'],*p['excluded_between_segment_source_gaps']]]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts ligature context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: full introductory paragraph, whole ten-value definition list and entire required-complex-script ligature exemption associated with exact spans. All defaults, designer scope, conditional may-performance statement and actual mixed source endings/attributes preserved. Four original image tags retained solely as inert reference markup; alt not inserted into training text, no invented visual descriptions, fetching, rendering, execution or inferred native rights. Grammar/property/WPT separately retained as inert provenance, not independent training. Source statements are not new human votes or measured benchmarks. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_prose':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':segments,'source-ligature-definition-members.jsonl':members,'reference-only-image-contexts.jsonl':images,'source-grammar-provenance.jsonl':grammar,'source-property-metadata.jsonl':properties,'source-WPT-provenance.jsonl':wpts,'compact-literal-markup-provenance.jsonl':markup,'excluded-source-gap-provenance.jsonl':gaps,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':3,'new_original_source_occurrences':3,'new_original_document_contexts':1,'whole_original_value_definitions_not_samples':10,'original_explicit_dt_end_tags':0,'original_explicit_dd_end_tags':3,'reference_only_image_links_not_native_assets':4,'whole_source_grammar_productions_outside_training':4,'source_property_metadata_fields_not_samples':8,'excluded_complete_WPT_metadata_blocks_not_training':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_groups_not_new_samples':len(markup),'excluded_property_WPT_grammar_and_between_segment_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_definition_grammar_image_WPT_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'whole_original_Fonts_ligature_ten_values_defaults_designer_scope_required_script_exemption_and_inert_image_references_prepared','ligatures_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Bounded output or cloud reserve reached: '+str(size))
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
