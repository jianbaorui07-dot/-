#!/usr/bin/env python3
"""Whole East Asian values and all font-context, width and ruby conditions; reference images remain source data."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_feature_values_syntax as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-east-asian-context-001-plan.json'
PLAN_SHA='65e1415aea376b80edf600b51bc4a5ebe09854289e9d1268061ea3763a54c6f5'
OUTPUT='catalog/distilled/w3c-css-fonts4/east-asian-context-001'
REPEAT='unchanged_after_complete_East_Asian_ten_values_JIS_standards_font_context_width_ruby_glyph_only_no_scaling_no_layout_missing_end_tags_entity_images_primary_grammar_property_WPT_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_east_asian_context.py',*prior.SCRIPTS]
ROLES=['mandatory_whole_East_Asian_glyph_substitution_and_sizing_property_intro','mandatory_entire_ten_value_definition_list_with_all_JIS_simplified_traditional_font_context_width_ruby_glyph_only_no_scaling_no_line_layout_and_source_image_descriptions']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','source_definition_members','source_reference_only_images','source_property_definition','source_WPT_metadata','source_primary_grammar_selectors')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


VALUES=['normal','jis78','jis83','jis90','jis04','simplified','traditional','full-width','proportional-width','ruby']
FEATURE_TOKENS=[None,'jp78','jp83','jp90','jp04','smpl','trad','fwid','pwid','&#x0072;uby']
IMAGE_ATTRS=[['JIS78 form example','images/jp78.png','350','78'],['traditional form example','images/trad.png','350','74'],['proportionally spaced Japanese example','images/pwid.png','700','64'],['ruby variant example','images/rubyshinkansen.png','226','272']]

class InertEastAsianMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def position(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'p':[[]],'dl':[[('dfn-for','font-variant-east-asian'),('dfn-type','value')]],'dt':[[]],'dd':[[]],'dfn':[[],[('id','font-variant-east-asian-normal-value'),('title','normal!!font-variant-east-asian')]],'span':[[('class','tag')]],'div':[[('class','featex')]],'img':[list(zip(('alt','src','width','height'),entry)) for entry in IMAGE_ATTRS]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert East Asian source tags/attributes/reference images allowed')
        a=self.position();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('p','dl','dd','dfn','span','div'):raise ValueError('Only actual original explicit East Asian endings allowed; dt/img endings never synthesized')
        a=self.position();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments outside active East Asian prose')
    def handle_decl(self,data):raise ValueError('No active East Asian declarations')
    def handle_pi(self,data):raise ValueError('No processing instructions')


def parse_rich(raw,start):
    parser=InertEastAsianMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete East Asian context plan required')
    p=read(plan_path);base=p['frozen_feature_values_syntax_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen feature syntax scope/rationale anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole feature syntax closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(135,2188) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All135 original files2188 records/actual fixed Fonts source required')
    if type(p['east_asian_context_version'])is not int or p['east_asian_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded syntax version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified syntax scope/exact literal types/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=90:raise ValueError('All90 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global feature syntax offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=2 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('Both complete East Asian spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active syntax spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain syntax text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))

    env=span(p['source_envelope'],'source_raw_envelope_sha256');gaps=p['excluded_between_segment_source_gaps']
    if len(gaps)!=1 or (gaps[0]['unicode_start'],gaps[0]['unicode_end'])!=(ss[0]['unicode_end'],ss[1]['unicode_start']) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(ss[0]['unicode_start'],ss[-1]['unicode_end']):raise ValueError('Complete East Asian envelope/one exact grammar gap required')
    gap=span(gaps[0],'source_raw_gap_sha256')
    if len(env.encode())!=sum(len(u[1].encode()) for u in units)+len(gap.encode()) or len(env.encode())!=3499 or sum(len(u[1].encode()) for u in units)!=3194 or gaps[0]['training_prose'] is not False or gaps[0]['source_grammar_WPT_or_instructions_executed'] is not False:raise ValueError('Exact3194 raw3499 envelope/grammar outside training required')
    members=p['source_definition_members'];starts=list(re.finditer(r'\t\t<dt>',units[1][1]));base=ss[1]['unicode_start']
    if len(members)!=10 or len(starts)!=10 or [v['source_value_name_original'] for v in members]!=VALUES or [v['source_feature_tag_token_original'] for v in members]!=FEATURE_TOKENS:raise ValueError('All ten exact East Asian values/feature tokens required')
    for i,v in enumerate(members):
        raw=span(v,'source_raw_definition_member_sha256');a=base+starts[i].start();b=base+starts[i+1].start() if i<9 else text.index('\t</dl>',a,ss[1]['unicode_end']);b-=len(text[a:b])-len(text[a:b].rstrip('\n'));name=re.search(r'<dfn\b[^>]*>([^<]+)</dfn>',raw);tag=re.search(r'<span class="tag">([^<]+)</span>',raw)
        if (v['unicode_start'],v['unicode_end'])!=(a,b) or not name or name.group(1)!=VALUES[i] or (None if tag is None else tag.group(1))!=FEATURE_TOKENS[i] or v['derived_feature_tag_text']!=(None if tag is None else ('ruby' if i==9 else tag.group(1))) or v['source_explicit_dt_end_count']!=0 or type(v['source_explicit_dt_end_count'])is not int or type(v['source_explicit_dd_end_count'])is not int or v['source_explicit_dd_end_count']!=raw.count('</dd>') or v['source_missing_end_tags_repaired'] is not False:raise ValueError('Complete original value member bounds/token/entity/missing dt-dd endings required')
    if sum(v['source_explicit_dd_end_count'] for v in members)!=9 or members[5]['source_explicit_dd_end_count']!=0:raise ValueError('Original implicit dt and simplified dd endings cannot be repaired')
    conditions=['different Japanese national standards.','to match signage for example.','The exact set of characters and glyph forms will vary to some degree by the context for which a given font was designed.','proportionally-spaced variants','Only glyph selection is affected, there is no associated font scaling or other change that affects line layout.','default glyphs (top)','ruby variant glyphs (bottom).','slight difference in stroke thickness.']
    if any(v not in units[1][2] for v in conditions) or '&#x0072;uby' not in units[1][1] or 'OpenType feature: ruby' not in units[1][2]:raise ValueError('All whole national-standard/font-context/width/ruby conditions and original entity required')
    images=p['source_reference_only_images']
    if len(images)!=4 or [v['source_definition_member_ordinal'] for v in images]!=[2,7,9,10]:raise ValueError('All four source-only image references/members required')
    for v,attrs in zip(images,IMAGE_ATTRS):
        raw=span(v,'source_raw_image_tag_sha256');member=members[v['source_definition_member_ordinal']-1]
        if [v[k] for k in ('source_alt_original','source_path_original','source_width_attribute_original','source_height_attribute_original')]!=attrs or raw!='<img '+ ' '.join(k+'="'+value+'"' for k,value in zip(('alt','src','width','height'),attrs))+'>' or raw not in text[member['unicode_start']:member['unicode_end']] or v['source_caption_selector'] is not None or any(v[k] is not False for k in ('native_image_bytes_or_SHA_verified','image_fetched_embedded_rendered_or_executed','native_image_permissions_inferred_from_document_grant','source_color_readability_cultural_or_glyph_claims_newly_visually_or_empirically_verified')):raise ValueError('Only original source images with actual null captions/no native rights or visual claims allowed')
    prop=p['source_property_definition'];rp=span(prop,'source_raw_property_definition_sha256');fields=[]
    for i,line in enumerate(rp.splitlines()):
        match=re.fullmatch(r'\t([^:\t]+):([\s\S]*)',line)
        if match:fields.append({'source_field_name_original':match.group(1),'source_value_after_colon_original':match.group(2),'ordinal_line_in_original_block':i+1})
    if fields!=prop['source_property_fields_in_original_order'] or len(fields)!=8 or '\tName: font-variant-east-asian' not in rp or '\tValue:\tnormal | [ <<east-asian-variant-values>> || <<east-asian-width-values>> || ruby ]' not in rp:raise ValueError('Exact whole property header/8 original fields required outside training')
    w=p['source_WPT_metadata'];rw=span(w,'source_raw_WPT_sha256')
    if [s.strip() for s in rw.splitlines()[1:-1]]!=w['source_WPT_paths_in_original_order'] or len(w['source_WPT_paths_in_original_order'])!=14 or not prop['unicode_end']<w['unicode_start']<w['unicode_end']<ss[0]['unicode_start']:raise ValueError('Whole14-path WPT source block not executed required')
    grammar=p['source_primary_grammar_selectors']
    if len(grammar)!=2:raise ValueError('Both complete value grammar selectors required')
    for v in grammar:
        raw=span(v,'source_raw_grammar_sha256')
        if not gaps[0]['unicode_start']<=v['unicode_start']<v['unicode_end']<=gaps[0]['unicode_end'] or v['primary_source_gap_ordinal']!=1 or not raw.startswith('\t<pre class="prod">') or not raw.endswith('</pre>') or v['source_grammar_is_inert_provenance_not_executed_or_training_prose'] is not True:raise ValueError('Exact whole inert grammar stored in sole primary gap required')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole East Asian output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_feature_values_syntax_plan_sha256':p['frozen_feature_values_syntax_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted East Asian handoff required')
    kid='w3c-fonts4-east-asian-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-east-asian-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector,'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible two-span East Asian property association: whole intro and ten-value DL with all national-standard/signage/simplified-traditional font-design-context/width/ruby conditions and original example claims. Only glyph selection, no associated scaling or line-layout change preserved. Strip actual tags inertly, decode references (including exact source &#x0072;uby) and collapse whitespace; source raw bytes/entities/actual missing dt and simplified dd endings unchanged, no DOM repair. Four original image tags/alt attributes/null captions source-only; no native assets, image rights, current visual/readability/cultural-preference proof or new votes. Full property/WPT/two grammars outside training, grammar raw stored once in primary gap with selector references, no execution. Previous quotation holds and unresolved named-feature source differences remain.','knowledge_kind':'complete_original_Fonts_East_Asian_ten_value_JIS_font_context_width_and_ruby_glyph_only_no_scaling_or_layout_context','source_prose_rewritten':False,'source_missing_dt_dd_endings_entities_or_case_repaired':False,'source_markup_grammars_WPT_images_or_instructions_executed':False,'source_readability_red_text_stroke_cultural_or_glyph_claims_newly_verified':False,'source_segments_values_members_images_or_feature_tags_are_independent_samples_or_native_assets':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'all_four_original_image_captions_are_null_no_caption_elements_in_context':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    members=[{'source_definition_member_ordinal':i,**v,'source_occurrence_id':occurrences[1]['occurrence_id'],'definition_member_is_independent_training_sample':False} for i,v in enumerate(p['source_definition_members'],1)];mc=list(members[0]);compact_members=[{'knowledge_sample_id':kid,'member_columns':mc,'source_definition_member_rows_in_original_order':[[v[k] for k in mc] for v in members],'exact_member_raw_content_is_in_whole_knowledge_DL_not_duplicated_here':True}]
    images=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[1]['occurrence_id'],**v,'source_image_tag_original':text[v['unicode_start']:v['unicode_end']],'source_image_is_reference_only_not_accepted_native_asset':True} for v in p['source_reference_only_images']]
    prop=p['source_property_definition'];property_metadata=[{'knowledge_sample_id':kid,**prop,'source_raw_property_definition_original':text[prop['unicode_start']:prop['unicode_end']],'property_syntax_metadata_not_original_training_prose':True}];w=p['source_WPT_metadata'];wpt=[{'knowledge_sample_id':kid,**w,'source_raw_WPT_original':text[w['unicode_start']:w['unicode_end']],'source_WPT_paths_are_provenance_not_tests_executed':True}]
    gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in p['excluded_between_segment_source_gaps']];gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_two_grammar_raw_content_stored_only_here':True}];grammar=[{'knowledge_sample_id':kid,**v,'primary_raw_file':'primary-excluded-source-gaps.jsonl','raw_content_duplicated_in_this_reference':False} for v in p['source_primary_grammar_selectors']]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments]}];compact_markup=[{'knowledge_sample_id':kid,'event_columns':columns,'source_occurrence_event_groups_in_original_order':markup,'original_entity_missing_dt_and_dd_endings_inert_not_repaired':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts East Asian property context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:two spans associated as one inseparable unit, whole intro/ten-value DL/all JIS standards/signage/simplified-traditional font-context/width/ruby glyph-only-no-scaling-no-layout and original source example descriptions retained. Original missing dt/dd ends and entity &#x0072;uby preserved; tags stripped inertly, references decoded and whitespace collapsed, no DOM repair. Four original images/alt attributes/null captions are source-only; no native rights/readability/color/cultural/glyph/visual proof inferred. Whole property8fields/WPT14paths outside training, both grammar blocks stored once in exact primary gap with selector references, not executed. Prior external quotation hold and unresolved source syntax scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'source-value-definition-relations.jsonl':compact_members,'reference-only-image-context.jsonl':images,'source-property-metadata.jsonl':property_metadata,'source-WPT-provenance.jsonl':wpt,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-primary-grammar-references.jsonl':grammar,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':2,'new_original_source_occurrences':2,'new_original_document_contexts':1,'complete_original_value_definitions_not_samples':10,'source_explicit_dt_end_tags':0,'source_explicit_dd_end_tags':9,'reference_only_image_links_not_native_assets':4,'all_original_image_caption_selectors_null':4,'source_grammar_blocks_outside_training':2,'source_property_definition_fields_not_training':8,'source_WPT_paths_not_tests_executed':14,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_occurrence_groups_not_new_samples':len(markup),'primary_excluded_source_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_definition_feature_tag_image_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_East_Asian_ten_values_font_context_width_ruby_conditions_prepared','east_asian_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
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
