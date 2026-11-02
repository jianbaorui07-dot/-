#!/usr/bin/env python3
"""Complete original caps rules; malformed source p and external quotation hold remain explicit."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_position_context as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-caps-context-001-plan.json'
PLAN_SHA='ed9c20869429674d3f0d6d9ac337cd8f4b387a01204d28956b792a0b71c93bac'
OUTPUT='catalog/distilled/w3c-css-fonts4/caps-context-001'
REPEAT='unchanged_after_whole_Fonts_caps_seven_values_availability_fallback_feature_settings_caseless_case_rules_malformed_p_reference_images_inert_styles_external_quote_hold_code_gaps_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_caps_context.py',*prior.SCRIPTS]
ROLES=['mandatory_full_capital_glyph_selection_weight_and_readability_definition','mandatory_whole_seven_value_definitions_with_reference_only_small_caps_image','mandatory_both_feature_availability_per_script_not_character_and_CSS21_small_caps_fallback_paragraphs','mandatory_whole_synthetic_vs_real_small_caps_source_figure_caption_reference_only','mandatory_entire_feature_settings_rule_with_actual_malformed_p_ending_preserved','mandatory_complete_supported_vs_unsupported_font_example_explanation_for_both_CSS_settings','mandatory_entire_caseless_glyph_alternates_and_no_synthetic_caseless_rule','mandatory_whole_caseless_character_source_figure_caption_reference_only','mandatory_all_petite_unicase_titling_script_case_availability_casing_transform_and_last_resort_rules','mandatory_whole_acronym_readability_source_figure_caption_reference_only']
VALUES=['normal','small-caps','all-small-caps','petite-caps','all-petite-caps','unicase','titling-caps']
IMAGE_ATTRS=[[None,'small-caps example','images/smcp.png','300','65'],['hires','synthetic vs. real small-caps','images/synthetic-vs-real-small-caps.png','512','116'],['hires','caseless characters with small-caps, all-small-caps enabled','images/small-capitals-variations.png','418','317'],['hires','using all-small-caps in acronym-laden text','images/acronym-laden-text.png','596','325']]
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_original_property_and_WPT_prefix','excluded_between_segment_source_gaps','source_caps_definition_members','source_reference_only_images','source_complete_caption_selectors','source_malformed_p_boundary','source_CSS_example_block','source_property_definition_metadata','source_WPT_metadata_selector','held_external_quote_example')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertCapsMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        imgs=[(([('class',v[0])] if v[0]is not None else [])+list(zip(('alt','src','width','height'),v[1:]))) for v in IMAGE_ATTRS];allowed={'p':[[],[('class','caption')]],'div':[[('class','featex')],[('class','figure'),('style','padding: 0; margin: auto;')]],'img':imgs,'dl':[[('dfn-for','font-variant-caps'),('dfn-type','value')]],'dt':[[]],'dd':[[]],'dfn':[[],[('id','font-variant-caps-normal-value'),('title','normal!!font-variant-caps')]],'span':[[('class','tag')],[('class','property')]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert caps tags/attributes/reference images/original non-executed styles allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('p','div','dl','dd','dfn','span'):raise ValueError('Only actual original caps endings; implicit dt/void image/malformed p endings never synthesized')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments outside selected caps context')
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_rich(raw,start):
    parser=InertCapsMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete caps rule plan required')
    p=read(plan_path);base=p['frozen_position_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen caps scope/position anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole position closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(130,2183) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All130 original files2183 records/actual fixed Fonts source required')
    if type(p['caps_context_version'])is not int or p['caps_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded caps version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified caps rule scope/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=55:raise ValueError('All55 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global caps source offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=10 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All ten complete caps rule spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Complete unique active caps rule spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain caps text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    dl=units[1][1];ds=ss[1]['unicode_start'];dts=list(re.finditer(r'<dt><dfn([^>]*)>([^<]+)</dfn>',dl));members=p['source_caps_definition_members']
    if len(dts)!=len(members) or len(dts)!=7 or [v.group(2) for v in dts]!=VALUES or dl.count('</dt>')!=0 or dl.count('</dd>')!=7:raise ValueError('All seven whole definitions/original implicit dt and explicit dd endings required')
    for i,(v,entry) in enumerate(zip(dts,members)):
        a,b=ds+v.start(),ds+(dts[i+1].start() if i+1<len(dts) else dl.index('</dl>'))
        if span(entry,'source_raw_member_sha256')!=text[a:b] or (entry['unicode_start'],entry['unicode_end'],entry['ordinal_in_original_list'],entry['source_value_original'],entry['source_dfn_attributes_original'])!=(a,b,i+1,v.group(2),v.group(1)) or entry['source_explicit_dt_end_tag_present'] is not False or entry['source_explicit_dd_end_tag_present'] is not True or entry['source_member_is_independent_training_sample_or_vote'] is not False:raise ValueError('Whole original caps member/value/attributes/endings required')
    if len(p['source_reference_only_images'])!=4 or len(p['source_complete_caption_selectors'])!=3:raise ValueError('All four image references/three whole captions required')
    for i,(v,attrs,ordinal) in enumerate(zip(p['source_reference_only_images'],IMAGE_ATTRS,(2,4,8,10)),1):
        ri=span(v,'source_raw_image_tag_sha256');actual=[v[k] for k in ('source_class_attribute_original','source_alt_original','source_path_original','source_width_attribute_original','source_height_attribute_original')];expected='<img '+('class="hires" ' if attrs[0]is not None else '')+' '.join(k+'="'+value+'"' for k,value in zip(('alt','src','width','height'),attrs[1:]))+'>'
        if (v['source_image_ordinal'],v['source_segment_ordinal'])!=(i,ordinal) or actual!=attrs or ri!=expected or ri not in units[ordinal-1][1] or any(v[k] is not False for k in ('native_image_bytes_or_SHA_verified','image_fetched_embedded_rendered_or_executed','native_image_permissions_inferred_from_document_grant','source_caption_or_image_is_new_vote_or_current_visual_grounding')):raise ValueError('Exact class/null/path/alt/string dimensions/source association without native rights required')
    for v,ordinal in zip(p['source_complete_caption_selectors'],(4,8,10)):
        if span(v,'source_raw_caption_sha256') not in units[ordinal-1][1]:raise ValueError('All whole original captions/source figure associations required')
    bad=p['source_malformed_p_boundary'];rb=span(bad,'source_raw_malformed_paragraph_sha256')
    if rb!=units[4][1] or rb.count('<p>')!=2 or '</p>' in rb or bad['source_open_p_tag_count']!=2 or bad['source_explicit_p_end_tag_count']!=0 or bad['synthetic_end_tag_inserted_or_DOM_scope_inferred'] is not False or not rb.endswith('(unlike CSS Fonts 3).<p>'):raise ValueError('Actual malformed p boundary required without repair or DOM inference')
    prop=p['source_property_definition_metadata'];rp=span(prop['selector'],'source_raw_property_definition_sha256');fields=[]
    for i,line in enumerate(rp.splitlines()[1:-1],2):
        if not line.strip():continue
        v=re.fullmatch(r'\t([^:\n]+):[ \t]*(.*)',line)
        if not v:raise ValueError('Original property field syntax required')
        fields.append({'source_field_original':v.group(1),'source_value_original':v.group(2),'source_line_original':line,'source_line_ordinal_within_property_block':i})
    wpt=span(p['source_WPT_metadata_selector'],'source_raw_WPT_sha256');css=p['source_CSS_example_block'];rc=span(css,'source_raw_code_sha256')
    if fields!=prop['fields'] or len(fields)!=8 or prop['source_blank_lines_and_tab_separated_Value_retained_in_literal_block'] is not True or len(wpt.splitlines()[1:-1])!=14 or not wpt.startswith('\t<wpt>') or not wpt.endswith('</wpt>') or not rc.startswith('\t\t<pre>#example1') or not rc.endswith('</pre>') or css['source_CSS_is_inert_provenance_not_executed_or_training_prose'] is not True:raise ValueError('Whole literal blank-line/tab property/WPT/non-quote CSS provenance required')
    external=p['held_external_quote_example'];eraw=span(external,'source_raw_held_example_sha256')
    if external['unicode_start']<=ss[-1]['unicode_end'] or not eraw.startswith('\t<div class="example" id="ex-quote-italic-small-caps">') or not eraw.endswith('</div>') or external['upstream_quoted_message_reference']!='https://lists.w3.org/Archives/Public/www-style/2009Dec/0036.html' or any(external[k] is not False for k in ('held_external_example_text_or_code_copied_to_training_or_provenance_payload','external_message_quotation_permission_inferred_from_document_grant','upstream_message_or_image_downloaded')):raise ValueError('Final external quotation example must remain held by source metadata only')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');prefix=p['excluded_original_property_and_WPT_prefix'];gaps=p['excluded_between_segment_source_gaps'];gp=span(prefix,'source_raw_gap_sha256')
    if (prefix['unicode_start'],prefix['unicode_end'])!=(prop['selector']['unicode_start'],ss[0]['unicode_start']) or not re.fullmatch(re.escape(rp)+r'\s*'+re.escape(wpt)+r'\s*',gp) or len(gaps)!=9:raise ValueError('Whole caps property/WPT prefix/all nine gaps required')
    patterns=[r'\n\n',r'\n\n',r'\n\n',r'\n\n',r'\s*<div class="example" id="ex-small-caps">\s*'+re.escape(rc)+r'\s*',r'\s*</div>\s*',r'\n\n',r'\n\n',r'\n\n']
    for v,left,right,pattern in zip(gaps,ss,ss[1:],patterns):
        if (v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']) or not re.fullmatch(pattern,span(v,'source_raw_gap_sha256')):raise ValueError('Exact caps whitespace/example/CSS gaps required')
    if any(v['training_prose'] is not False or v['source_CSS_WPT_style_or_instructions_executed'] is not False for v in [prefix,*gaps]) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(prefix['unicode_start'],ss[-1]['unicode_end']) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(v['utf8_byte_end']-v['utf8_byte_start'] for v in [prefix,*gaps]) or len(env.encode())!=p['preflight_not_yet_materialized']['source_envelope_bytes']:raise ValueError('Whole caps rule UTF8 envelope/exclusions must exactly partition')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact complete caps rule context output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_position_plan_sha256':p['frozen_position_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted caps handoff required')
    kid='w3c-fonts4-caps-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-caps-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector,'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible ten-span association covering complete original caps property rules/definitions/fallbacks/feature-settings example outcomes. Not a continuous quotation or entire section including held external example. Preserve exact malformed two-opening-p/no-closing-p source and original apostrophe typo; remove actual tags inertly, decode references and collapse whitespace without inserting synthetic endings or DOM scope. All style/class/image attributes retained as inert provenance, not rendered/executed; image alt not inserted into prose, no invented visual grounding. Whole non-quote CSS/property/WPT/gaps outside training; final external quotation example held by source metadata only.','knowledge_kind':'complete_original_Fonts_caps_values_all_fallbacks_feature_settings_caseless_scope_and_literal_malformed_boundary_context','source_prose_rewritten':False,'source_markup_styles_CSS_links_images_or_instructions_executed':False,'source_malformed_p_boundary_repaired_or_DOM_scope_inferred':False,'held_external_quotation_copied_or_permission_inferred':False,'source_segments_definitions_captions_images_or_examples_are_independent_samples':False,'native_image_visual_grounding_verified':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chain_original':units[0][0]['section_heading_chain_original'],'full_source_selectors_retained_in_accepted_plan':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_section_with_held_external_example_or_continuous_task_completed':False}]
    mc=list(p['source_caps_definition_members'][0]);members=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[1]['occurrence_id'],'source_definition_columns':mc,'source_definition_rows_in_original_order':[[v[k] for k in mc] for v in p['source_caps_definition_members']],'source_members_are_not_independent_samples_or_votes':True}]
    images=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[v['source_segment_ordinal']-1]['occurrence_id'],**v,'source_image_tag_original':text[v['unicode_start']:v['unicode_end']],'source_image_is_reference_only_not_accepted_native_asset':True} for v in p['source_reference_only_images']]
    captions=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[ordinal-1]['occurrence_id'],'source_caption_selector':v,'source_caption_original':text[v['unicode_start']:v['unicode_end']],'source_caption_is_independent_sample_new_vote_or_current_visual_review':False} for v,ordinal in zip(p['source_complete_caption_selectors'],(4,8,10))]
    bad=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[4]['occurrence_id'],**p['source_malformed_p_boundary'],'literal_original_boundary_tokens':['<p>','<p>'],'source_malformed_boundary_repaired':False}]
    v=p['source_CSS_example_block'];css=[{'knowledge_sample_id':kid,**v,'source_raw_CSS_original':text[v['unicode_start']:v['unicode_end']]}]
    prop=p['source_property_definition_metadata'];v=prop['selector'];properties=[{'knowledge_sample_id':kid,**prop,'source_raw_property_metadata_original':text[v['unicode_start']:v['unicode_end']],'source_property_metadata_is_independent_training_sample':False}]
    wpt=p['source_WPT_metadata_selector'];wpts=[{'knowledge_sample_id':kid,'source_WPT_metadata_selector':wpt,'source_raw_WPT_metadata_original':text[wpt['unicode_start']:wpt['unicode_end']],'source_WPT_executed_or_promoted_to_training':False}]
    gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in [p['excluded_original_property_and_WPT_prefix'],*p['excluded_between_segment_source_gaps']]];gap_columns=list(gaps[0]);compact_gaps=[{'knowledge_sample_id':kid,'gap_columns':gap_columns,'source_gap_rows_in_original_order':[[v[k] for k in gap_columns] for v in gaps]}];sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments]}];compact_markup=[{'knowledge_sample_id':kid,'event_columns':columns,'source_occurrence_event_groups_in_original_order':markup,'literal_malformed_p_and_implicit_dt_endings_retained_no_DOM_repair':True,'source_styles_attributes_and_markup_not_executed':True}]
    holds=[{'knowledge_sample_id':kid,**p['held_external_quote_example'],'held_example_is_not_a_training_sample':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts caps property-rule context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: ten spans associated as one inseparable property-rule unit with all seven definitions/full fallback and feature-settings conditions/caseless and casing limits/three complete original captions. Exact malformed p boundary/implicit dt and explicit dd endings/styles/class/null attributes/original apostrophe typo preserved without DOM repair. Source-only images not fetched/rendered/executed or accepted under inferred native rights/visual grounding. Whole non-quote CSS/property/WPT/gaps outside training. Final external-mail-quotation example held by source metadata only, no copied quotation or inferred external permission; whole section remains open. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_rules_and_captions':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    ic=[k for k in images[0] if k!='knowledge_sample_id'];compact_images=[{'knowledge_sample_id':kid,'image_columns':ic,'source_image_rows_in_original_order':[[v[k] for k in ic] for v in images]}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'source-caps-definition-members.jsonl':members,'reference-only-image-contexts.jsonl':compact_images,'source-caption-relations.jsonl':captions,'literal-malformed-p-provenance.jsonl':bad,'source-CSS-example-provenance.jsonl':css,'source-property-metadata.jsonl':properties,'source-WPT-provenance.jsonl':wpts,'compact-literal-markup-provenance.jsonl':compact_markup,'excluded-source-gap-provenance.jsonl':compact_gaps,'held-external-quote-context.jsonl':holds,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':10,'new_original_source_occurrences':10,'new_original_document_contexts':1,'whole_original_caps_value_definitions_not_samples':7,'source_explicit_dt_end_tags':0,'source_explicit_dd_end_tags':7,'reference_only_image_links_not_native_assets':4,'complete_original_source_figure_captions_not_votes':3,'literal_malformed_p_boundaries_not_repaired':1,'whole_source_CSS_code_blocks_outside_training':1,'source_property_metadata_fields_not_samples':8,'excluded_complete_WPT_metadata_blocks_not_training':1,'held_external_quote_examples_not_copied':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_occurrence_groups_not_new_samples':len(markup),'excluded_property_WPT_CSS_wrapper_and_between_segment_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_definition_caption_image_CSS_quote_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_caps_rule_values_fallbacks_literal_malformed_boundary_and_external_quote_hold_context_prepared','caps_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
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
