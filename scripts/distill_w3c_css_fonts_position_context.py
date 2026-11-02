#!/usr/bin/env python3
"""Complete at-risk sub/superscript source context; inactive comments never become active rules."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_width_context as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-position-context-001-plan.json'
PLAN_SHA='77a3eedbd3c28bebe69e9c5c9f8a10e74d9c6a090fc0cd5fae222684ab54c8dd'
OUTPUT='catalog/distilled/w3c-css-fonts4/position-context-001'
REPEAT='unchanged_after_complete_at_risk_Fonts_position_run_fallback_all_scope_limits_compatibility_active_should_OpenType_must_inactive_comments_images_code_gaps_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_position_context.py',*prior.SCRIPTS]
ROLES=['mandatory_entire_same_em_box_baseline_readability_and_no_line_height_change_definition','mandatory_whole_subscript_source_figure_and_full_caption_reference_only','mandatory_whole_normal_sub_super_value_definitions_with_original_explicit_endings','mandatory_entire_run_wide_fallback_active_should_OpenType_must_rule_with_inactive_inline_must_comment_preserved','mandatory_whole_superscript_source_figure_and_full_caption_reference_only','mandatory_all_eight_decoration_compatibility_size_scaling_OS2_metric_subset_non_cumulative_usage_scope_and_baseline_paragraphs','mandatory_whole_original_typical_UA_sub_style_example_intro','mandatory_whole_original_conditional_backwards_compatibility_example_intro','mandatory_whole_original_supported_vs_older_UA_example_consequence']
IMAGE_ATTRS=[['comparison between real subscript glyphs and synthesized ones','images/realsubscripts.png','649','250'],['alternate superscripts vs. glyphs synthesized using superscript metrics','images/superscript-alt-synth.png','762','157']]
ACTIVE_SPAN_COMMENTS=[' must '," due to lack of consensus, couldn't resolve on exact positioning of text decorations:\n\thttp://www.w3.org/2013/06/06-css-minutes.html#item03 "]
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_original_property_and_WPT_prefix','excluded_between_segment_source_gaps','excluded_original_suffix','source_position_definition_members','source_reference_only_images','source_inactive_comments','source_example_CSS_blocks','source_property_definition_metadata','source_WPT_metadata_selector','source_complete_paragraph_selectors')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertPositionMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'p':[[],[('class','note')],[('class','caption')]],'div':[[('class','figure')]],'img':[list(zip(('alt','src','width','height'),v)) for v in IMAGE_ATTRS],'dl':[[('dfn-for','font-variant-position'),('dfn-type','value')]],'dt':[[]],'dd':[[]],'dfn':[[],[('id','font-variant-position-normal-value'),('title','normal!!font-variant-position')]],'span':[[('class','tag')]],'em':[[]],'code':[[],[('title','HTML sub element')],[('title','HTML sup element')]],'a':[[('href','https://docs.microsoft.com/en-us/typography/opentype/spec/os2')]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert position source markup/reference images allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('p','div','dl','dt','dd','dfn','span','em','code','a'):raise ValueError('Only actual explicit position endings; void image endings never synthesized')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):
        if data not in ACTIVE_SPAN_COMMENTS:raise ValueError('Only exact original inactive position comments allowed')
        a=self.pos();b=self.raw.index('-->',a)+3;self.events.append({'event_kind':'inactive_comment_not_active_text_or_instruction','tag_original':None,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_rich(raw,start):
    parser=InertPositionMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete position plan required')
    p=read(plan_path);base=p['frozen_width_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen position scope/width anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole width closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(129,2182) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All129 original files2182 records/actual fixed Fonts source required')
    if type(p['position_context_version'])is not int or p['position_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded position version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Whole qualified position scope/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=46:raise ValueError('All46 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global position source offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=9 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All nine whole position source spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique position spans/exact source heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain position text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    dl=units[2][1];ds=ss[2]['unicode_start'];dts=list(re.finditer(r'<dt><dfn([^>]*)>([^<]+)</dfn></dt>\n\t\t<dd>[\s\S]*?</dd>',dl));members=p['source_position_definition_members']
    if len(dts)!=len(members) or len(dts)!=3 or [v.group(2) for v in dts]!=['normal','sub','super'] or dl.count('</dt>')!=3 or dl.count('</dd>')!=3:raise ValueError('All three complete explicit-ended position definitions required')
    for i,(v,entry) in enumerate(zip(dts,members),1):
        if span(entry,'source_raw_member_sha256')!=v.group() or (entry['unicode_start'],entry['unicode_end'],entry['ordinal_in_original_list'],entry['source_value_original'],entry['source_dfn_attributes_original'])!=(ds+v.start(),ds+v.end(),i,v.group(2),v.group(1)) or entry['source_explicit_dt_dd_endings_present'] is not True or entry['source_member_is_independent_training_sample_or_vote'] is not False:raise ValueError('Whole original member value/attributes/endings required')
    for i,(v,attrs,unit) in enumerate(zip(p['source_reference_only_images'],IMAGE_ATTRS,(units[1],units[4])),1):
        ri=span(v,'source_raw_image_tag_sha256');caption=span(v['source_caption_selector'],'source_raw_caption_sha256')
        if (v['source_figure_ordinal'],[v[k] for k in ('source_alt_original','source_path_original','source_width_attribute_original','source_height_attribute_original')])!=(i,attrs) or ri!='<img '+ ' '.join(k+'="'+value+'"' for k,value in zip(('alt','src','width','height'),attrs))+'>' or ri not in unit[1] or caption not in unit[1] or any(v[k] is not False for k in ('native_image_bytes_or_SHA_verified','image_fetched_embedded_rendered_or_executed','native_image_permissions_inferred_from_document_grant','source_caption_is_new_vote_or_current_visual_grounding')):raise ValueError('Both complete source figures/captions and exact reference-only image attributes required')
    if len(p['source_reference_only_images'])!=2 or len(p['source_inactive_comments'])!=3 or len(p['source_complete_paragraph_selectors'])!=16:raise ValueError('All source images/comments/sixteen paragraphs required')
    for i,v in enumerate(p['source_inactive_comments']):
        raw=span(v,'source_raw_comment_sha256');inside=any(s['unicode_start']<=v['unicode_start']<v['unicode_end']<=s['unicode_end'] for s in ss)
        if not raw.startswith('<!--') or not raw.endswith('-->') or inside!=[True,False,True][i] or v['comment_in_literal_training_span_original_only'] is not inside or v['comment_is_inactive_source_data_not_rule_or_instruction'] is not True or v['comment_content_is_excluded_from_active_derived_training_prose'] is not True:raise ValueError('All exact inactive comments must remain data outside active plaintext')
    paragraphs=[]
    for v in p['source_complete_paragraph_selectors']:
        raw=span(v,'source_raw_paragraph_sha256')
        if not re.fullmatch(r'\t+<p(?: class="[^"]+")?>[\s\S]*?</p>',raw) or not any(s['unicode_start']<=v['unicode_start']<v['unicode_end']<=s['unicode_end'] for s in ss):raise ValueError('All sixteen whole original paragraphs must be covered')
        paragraphs.append(raw)
    if '<!-- must --> should be synthesized' not in ' '.join(units[3][1].split()) or 'simulated glyphs should be synthesized for all characters' not in units[3][2] or 'user agents must synthesize appropriate subscript and superscript glyphs.' not in units[3][2]:raise ValueError('Inactive must versus active should and OpenType must required together')
    prop=p['source_property_definition_metadata'];rp=span(prop['selector'],'source_raw_property_definition_sha256');fields=[]
    for line in rp.splitlines()[1:-1]:
        key,value=line.strip().split(': ',1);fields.append({'source_field_original':key,'source_value_original':value,'source_line_original':line})
    wpt=span(p['source_WPT_metadata_selector'],'source_raw_WPT_sha256')
    if fields!=prop['fields'] or len(fields)!=8 or prop['source_pre_is_inert_metadata_not_executed_or_independent_sample'] is not True or len(wpt.splitlines()[1:-1])!=9 or not wpt.startswith('\t<wpt>') or not wpt.endswith('</wpt>'):raise ValueError('Whole position property/nine WPT paths required outside training')
    css=p['source_example_CSS_blocks']
    if len(css)!=2:raise ValueError('Both whole original compatibility CSS blocks required')
    for v in css:
        raw=span(v,'source_raw_code_sha256')
        if not raw.startswith('\t\t<pre>') or not raw.endswith('</pre>') or v['source_CSS_is_inert_provenance_not_executed_or_training_prose'] is not True:raise ValueError('Whole inert source CSS example required')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');prefix=p['excluded_original_property_and_WPT_prefix'];gaps=p['excluded_between_segment_source_gaps'];suffix=p['excluded_original_suffix'];gp=span(prefix,'source_raw_gap_sha256');tail=span(suffix,'source_raw_gap_sha256')
    if (prefix['unicode_start'],prefix['unicode_end'])!=(prop['selector']['unicode_start'],ss[0]['unicode_start']) or not re.fullmatch(re.escape(rp)+r'\s*'+re.escape(wpt)+r'\s*',gp) or len(gaps)!=8 or (suffix['unicode_start'],suffix['unicode_end'])!=(ss[-1]['unicode_end'],p['source_envelope']['unicode_end']) or not re.fullmatch(r'\s*</div>',tail):raise ValueError('Exact position property/WPT prefix/all gaps/suffix required')
    risk=p['source_inactive_comments'][1];patterns=[r'\n\n',r'\n\n',r'\n\n',r'\n\n',r'\s*'+re.escape(text[risk['unicode_start']:risk['unicode_end']])+r'\s*',r'\s*<div class="example" id="ex-typical-ua-style">\n',r'\s*'+re.escape(text[css[0]['unicode_start']:css[0]['unicode_end']])+r'\s*',r'\s*'+re.escape(text[css[1]['unicode_start']:css[1]['unicode_end']])+r'\s*']
    for v,left,right,pattern in zip(gaps,ss,ss[1:],patterns):
        if (v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']) or not re.fullmatch(pattern,span(v,'source_raw_gap_sha256')):raise ValueError('Exact inactive-comment/example CSS/whitespace gaps required')
    if any(v['training_prose'] is not False or v['source_CSS_WPT_comments_or_instructions_executed'] is not False for v in [prefix,*gaps,suffix]) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(prefix['unicode_start'],suffix['unicode_end']) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(v['utf8_byte_end']-v['utf8_byte_start'] for v in [prefix,*gaps,suffix]) or len(env.encode())!=p['preflight_not_yet_materialized']['source_envelope_bytes']:raise ValueError('Whole position UTF8 envelope/exclusions must exactly partition')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole position context output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_width_plan_sha256':p['frozen_width_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted position handoff required')
    kid='w3c-fonts4-position-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-position-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector,'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append({'source_occurrence_id':oid,'event_columns':columns,'source_literal_event_rows':[[event[key] for key in columns] for event in events],'inactive_comments_are_not_active_derived_text_or_instructions':True,'source_markup_not_executed':True})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible association of nine labelled original source spans, not a continuous quotation. Keep all16 paragraphs, three definitions, full figures/captions, entire run-wide synthesis and all decoration/compatibility/scaling/metrics/subset/non-cumulative/baseline/usage limits and three complete example explanations. Literal inactive comments remain raw provenance only: omit their contents from active derived text, preserving actual should and final OpenType must together. Strip actual tags inertly, decode references and collapse whitespace; image alt not inserted into prose, no invented visual descriptions. Whole two CSS blocks/property/WPT/exact gaps outside training.','knowledge_kind':'complete_original_at_risk_Fonts_position_run_fallback_all_scope_limits_and_backwards_compatibility_context','source_prose_rewritten':False,'source_markup_CSS_comments_links_images_or_instructions_executed':False,'inactive_comment_content_promoted_to_active_rule_or_derived_text':False,'source_segments_paragraphs_definitions_captions_or_images_are_independent_samples':False,'native_image_visual_grounding_verified':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chain_original':units[0][0]['section_heading_chain_original'],'full_source_selectors_retained_in_accepted_plan':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    members=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[2]['occurrence_id'],'source_position_definition_members':p['source_position_definition_members'],'source_members_are_not_independent_samples_or_votes':True}]
    images=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[index]['occurrence_id'],**v,'source_image_tag_original':text[v['unicode_start']:v['unicode_end']],'source_image_is_reference_only_not_accepted_native_asset':True} for v,index in zip(p['source_reference_only_images'],(1,4))]
    comments=[{'knowledge_sample_id':kid,**v,'source_inactive_comment_original':text[v['unicode_start']:v['unicode_end']]} for v in p['source_inactive_comments']]
    css=[{'knowledge_sample_id':kid,**v,'source_raw_CSS_original':text[v['unicode_start']:v['unicode_end']]} for v in p['source_example_CSS_blocks']]
    pc=list(p['source_complete_paragraph_selectors'][0]);paragraphs=[{'knowledge_sample_id':kid,'paragraph_columns':pc,'source_paragraph_rows_in_original_order':[[v[k] for k in pc] for v in p['source_complete_paragraph_selectors']],'sixteen_whole_paragraphs_are_not_independent_training_samples':True}]
    prop=p['source_property_definition_metadata'];v=prop['selector'];properties=[{'knowledge_sample_id':kid,**prop,'source_raw_property_metadata_original':text[v['unicode_start']:v['unicode_end']],'source_property_metadata_is_independent_training_sample':False}]
    wpt=p['source_WPT_metadata_selector'];wpts=[{'knowledge_sample_id':kid,'source_WPT_metadata_selector':wpt,'source_raw_WPT_metadata_original':text[wpt['unicode_start']:wpt['unicode_end']],'source_WPT_executed_or_promoted_to_training':False}]
    gaps=[{'knowledge_sample_id':kid,**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in [p['excluded_original_property_and_WPT_prefix'],*p['excluded_between_segment_source_gaps'],p['excluded_original_suffix']]]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts position context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising; position synthesis remains At Risk in original frontmatter.\nDerivative changes: nine source spans associated as one inseparable unit, all16 full paragraphs/three value definitions/both figures and captions/all synthesis and scope conditions/three complete example explanations retained. All three source comments stay inactive provenance; inline commented must does not replace active should, final OpenType must remains. Tags removed inertly, references decoded and whitespace collapsed for derived text; image alt not added to prose. Both whole CSS blocks/property/WPT/gaps outside training. No source/image/code/comment execution, native image rights, visual grounding or new human votes inferred. Only standalone repository notice line-end whitespace normalized; exact original notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_prose_and_captions':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    segment_columns=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':segment_columns,'source_segment_rows_in_association_order':[[v[k] for k in segment_columns] for v in segments]}]
    gap_columns=[k for k in gaps[0] if k!='knowledge_sample_id'];compact_gaps=[{'knowledge_sample_id':kid,'gap_columns':gap_columns,'source_gap_rows_in_original_order':[[v[k] for k in gap_columns] for v in gaps]}]
    compact_markup=[{'knowledge_sample_id':kid,'event_columns':columns,'source_occurrence_event_groups_in_original_order':[[v['source_occurrence_id'],v['source_literal_event_rows']] for v in markup],'inactive_comments_are_not_active_derived_text_or_instructions':True,'source_markup_not_executed':True}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'source-position-definition-members.jsonl':members,'reference-only-image-contexts.jsonl':images,'inactive-source-comment-provenance.jsonl':comments,'source-CSS-example-provenance.jsonl':css,'compact-source-paragraph-provenance.jsonl':paragraphs,'source-property-metadata.jsonl':properties,'source-WPT-provenance.jsonl':wpts,'compact-literal-markup-provenance.jsonl':compact_markup,'excluded-source-gap-provenance.jsonl':compact_gaps,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':9,'new_original_source_occurrences':9,'new_original_document_contexts':1,'whole_original_paragraphs_not_samples':16,'whole_original_position_definitions_not_samples':3,'source_explicit_dt_dd_end_tags':6,'reference_only_image_links_not_native_assets':2,'inactive_source_comments_not_instructions':3,'inactive_comment_events_in_literal_training_spans_not_active_text':2,'whole_source_CSS_code_blocks_outside_training':2,'source_property_metadata_fields_not_samples':8,'excluded_complete_WPT_metadata_blocks_not_training':1,'literal_original_markup_and_inactive_comment_events':sum(len(u[3]) for u in units),'compact_markup_groups_not_new_samples':len(markup),'excluded_property_WPT_CSS_comment_wrapper_and_between_segment_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_paragraph_definition_caption_comment_CSS_image_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_at_risk_Fonts_position_run_fallback_scope_limits_compatibility_and_inactive_comment_boundary_context_prepared','position_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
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
