#!/usr/bin/env python3
"""Whole font-width mappings, fallback, alias examples and no-synthesis rule; no execution."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_ligatures_context as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-width-context-001-plan.json'
PLAN_SHA='6e5cd73811944ba4aea69832f6a77b4bf976b5471aaf71f0578bf0eaaa8f7fa2'
OUTPUT='catalog/distilled/w3c-css-fonts4/width-context-001'
REPEAT='unchanged_after_complete_Fonts_width_nine_mappings_directional_variable_fallback_serialization_legacy_alias_examples_no_geometric_stretch_literal_syntax_reference_image_code_gaps_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_width_context.py',*prior.SCRIPTS]
ROLES=['mandatory_full_width_selection_intro_and_all_nine_keyword_percentage_mapping_rows','mandatory_complete_fractional_width_invalid_negative_directional_fallback_variable_range_and_wdth_rules','mandatory_whole_source_discrete_width_matching_example_with_reference_only_figure','mandatory_entire_computed_serialization_as_percentage_regardless_of_author_syntax','mandatory_complete_font_stretch_legacy_name_alias_definition','mandatory_full_legacy_font_stretch_sets_font_width_example_intro','mandatory_full_legacy_font_stretch_sets_font_width_example_consequence','mandatory_full_font_width_sets_legacy_font_stretch_example_intro','mandatory_full_font_width_sets_legacy_font_stretch_example_consequence','mandatory_entire_missing_face_and_missing_variation_axis_no_synthesis_no_geometric_stretch_rule']
MAPPINGS=list(zip(['ultra-condensed','extra-condensed','condensed','semi-condensed','normal','semi-expanded','expanded','extra-expanded','ultra-expanded'],['50%','62.5%','75%','87.5%','100%','112.5%','125%','150%','200%']))
LITERALS=['<<percentage [0,∞]>>','<<percentage>>']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_original_property_and_WPT_prefix','excluded_between_segment_source_gaps','source_width_table','source_reference_only_image','source_example_code_blocks','source_property_definition_metadata','source_WPT_metadata_selectors','source_legacy_alias_heading_selector')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertWidthMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'table':[[('id','widthmappings'),('class','data')]],'thead':[[]],'tr':[[]],'th':[[]],'tbody':[[('dfn-for','font-width'),('dfn-type','value')]],'td':[[]],'dfn':[[],[('value',None),('for','font-width')],[('property',None)]],'a':[[]],'code':[[]],'div':[[('class','example'),('id','ex-font-width-matching')]],'figure':[[]],'figcaption':[[]],'img':[[('alt','width mappings for a family with condensed, normal and expanded faces'),('src','images/universwidths.png'),('width','722'),('height','128')]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert width tags and original quoted/unquoted/boolean attributes allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('table','dfn','a','code','div','figure','figcaption'):raise ValueError('Only actual width endings; implicit table or void-image endings never synthesized')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Inactive comments excluded from width prose')
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Instructions excluded')


def parse_rich(raw,start):
    masked=raw;replacements={}
    for i,literal in enumerate(LITERALS):
        token='W'+str(i)+'X'*(len(literal)-2)
        if token in raw:raise ValueError('Literal width mask collision')
        replacements[token]=literal;masked=masked.replace(literal,token)
    assert len(masked)==len(raw);parser=InertWidthMarkup(raw,start);parser.feed(masked);parser.close();plain=''.join(parser.parts)
    for token,literal in replacements.items():plain=plain.replace(token,literal)
    return ' '.join(plain.split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete width plan required')
    p=read(plan_path);base=p['frozen_ligatures_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen width scope/ligatures anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted complete ligature closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(128,2181) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All128 original files2181 records/actual fixed Fonts source required')
    if type(p['width_context_version'])is not int or p['width_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded width version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Whole qualified width scope/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=36:raise ValueError('All36 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global width source offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=10 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All ten complete width source spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Complete unique active width spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain width context requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    table=p['source_width_table'];rt=span(table['selector'],'source_raw_table_sha256');matches=list(re.finditer(r'<tr><th><dfn>([^<]+)</dfn>\s*<td>([^\n]+)',rt))
    if len(matches)!=len(table['rows']) or len(matches)!=9 or [v.groups() for v in matches]!=MAPPINGS or table['table_header_cells_original']!=['Absolute keyword value','Numeric value'] or table['source_rows_are_not_independent_training_samples_or_human_votes'] is not True:raise ValueError('All nine exact keyword percentage mappings required')
    for i,(v,entry) in enumerate(zip(matches,table['rows']),1):
        if span(entry,'source_raw_row_sha256')!=v.group() or (entry['unicode_start'],entry['unicode_end'],entry['ordinal_in_original_table'],entry['source_keyword_original'],entry['source_percentage_original'])!=(table['selector']['unicode_start']+v.start(),table['selector']['unicode_start']+v.end(),i,*v.groups()):raise ValueError('Exact source table row offsets/decimal strings required')
    image=p['source_reference_only_image'];ri=span(image,'source_raw_image_tag_sha256');expected='<img alt="width mappings for a family with condensed, normal and expanded faces" src="images/universwidths.png" width="722" height="128">'
    if ri!=expected or ri not in units[2][1] or [image[k] for k in ('source_alt_original','source_path_original','source_width_attribute_original','source_height_attribute_original')]!=['width mappings for a family with condensed, normal and expanded faces','images/universwidths.png','722','128'] or any(image[k] is not False for k in ('native_image_bytes_or_SHA_verified','image_fetched_embedded_rendered_or_executed','native_image_permissions_inferred_from_document_grant','source_image_is_new_vote_or_current_visual_grounding')):raise ValueError('Exact reference-only width image attributes required without native/visual inference')
    prop=p['source_property_definition_metadata'];rp=span(prop['selector'],'source_raw_property_definition_sha256');fields=[]
    for line in rp.splitlines()[1:-1]:
        key,value=line.strip().split(': ',1);fields.append({'source_field_original':key,'source_value_original':value,'source_line_original':line})
    wpts=[span(v,'source_raw_WPT_sha256') for v in p['source_WPT_metadata_selectors']]
    if fields!=prop['fields'] or len(fields)!=8 or prop['source_pre_is_inert_metadata_not_executed_or_independent_sample'] is not True or [len(v.splitlines()[1:-1]) for v in wpts]!=[24,25] or any(not v.startswith('\t<wpt>') or not v.endswith('</wpt>') for v in wpts):raise ValueError('Whole source property/two WPT blocks required')
    css=p['source_example_code_blocks']
    if len(css)!=2:raise ValueError('Both whole original alias example CSS blocks required')
    for v,name in zip(css,('font-stretch','font-width')):
        rc=span(v,'source_raw_code_sha256')
        if rc!='\t\t<pre>\n\t\th1 {'+name+': condensed; }\n\t\t</pre>' or v['source_example_CSS_is_inert_provenance_not_executed_or_training_prose'] is not True:raise ValueError('Whole inert alias CSS example required')
    rh=span(p['source_legacy_alias_heading_selector'],'source_raw_heading_sha256')
    if not rh.startswith('\t<h4 id="font-stretch-prop">') or not rh.endswith('</h4>'):raise ValueError('Exact legacy alias heading required')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');prefix=p['excluded_original_property_and_WPT_prefix'];gaps=p['excluded_between_segment_source_gaps'];gp=span(prefix,'source_raw_gap_sha256')
    if (prefix['unicode_start'],prefix['unicode_end'])!=(prop['selector']['unicode_start'],ss[0]['unicode_start']) or not re.fullmatch(re.escape(rp)+r'\s*'+re.escape(wpts[0])+r'\s*',gp) or len(gaps)!=9:raise ValueError('Exact width property/WPT prefix and all nine gaps required')
    patterns=[r'\n\n',r'\n\n',r'\n\n',r'\s*'+re.escape(rh)+r'\s*',r'\s*<div class="example" id="ex-font-stretch-set">\n',r'\s*'+re.escape(text[css[0]['unicode_start']:css[0]['unicode_end']])+r'\n\n',r'\s*</div>\s*<div class="example" id="ex-font-width-set">\n',r'\s*'+re.escape(text[css[1]['unicode_start']:css[1]['unicode_end']])+r'\n\n',r'\s*</div>\s*'+re.escape(wpts[1])+r'\s*']
    for gap,left,right,pattern in zip(gaps,ss,ss[1:],patterns):
        gr=span(gap,'source_raw_gap_sha256')
        if (gap['unicode_start'],gap['unicode_end'])!=(left['unicode_end'],right['unicode_start']) or not re.fullmatch(pattern,gr):raise ValueError('Exact whitespace/heading/example CSS/second WPT gap required')
    if any(v['training_prose'] is not False or v['source_CSS_WPT_or_instructions_executed'] is not False for v in [prefix,*gaps]) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(prefix['unicode_start'],ss[-1]['unicode_end']) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(v['utf8_byte_end']-v['utf8_byte_start'] for v in [prefix,*gaps]) or len(env.encode())!=p['preflight_not_yet_materialized']['source_envelope_bytes']:raise ValueError('Whole width UTF8 envelope/exclusions must exactly partition')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole width context output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_ligatures_plan_sha256':p['frozen_ligatures_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted width handoff required')
    kid='w3c-fonts4-width-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-width-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector,'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append({'source_occurrence_id':oid,'event_columns':columns,'source_literal_event_rows':[[event[key] for key in columns] for event in events],'implicit_table_and_void_image_endings_not_synthesized':True,'source_markup_not_executed':True})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible association with ten labelled original spans in source order; not a continuous literal quotation. Preserve whole nine-row table, font-designer-defined normal, negative invalidity, below-100 versus at-least-100 directional and variable-range fallback/wdth, full original figure, serialization, legacy alias and both complete code-example explanations, whole no-synthesis/geometric-stretch prohibition. Literal Bikeshed percentage syntax/functions kept as text, never tags/commands. Strip actual markup inertly, decode references, collapse whitespace; image alt not inserted into prose, no invented visual grounding. Exact two CSS blocks/WPT/heading/wrappers/gaps remain separately traced outside training.','knowledge_kind':'complete_original_Fonts_width_mapping_directional_variable_fallback_serialization_legacy_alias_and_no_synthesis_context','source_prose_rewritten':False,'source_markup_functions_CSS_links_images_or_instructions_executed':False,'source_segments_rows_examples_or_image_are_independent_training_samples':False,'native_image_visual_grounding_verified':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    hs=p['source_legacy_alias_heading_selector'];contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'qualified_column_zero_heading_chain_original':units[0][0]['section_heading_chain_original'],'actual_additional_indented_alias_heading':{'selector':hs,'source_heading_level':4,'source_heading_original':text[hs['unicode_start']:hs['unicode_end']],'applies_to_source_occurrence_ordinals':[5,6,7,8,9,10]},'full_qualified_selectors_and_original_heading_chains_retained_in_accepted_plan':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    tables=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],**p['source_width_table'],'source_keyword_and_percentage_strings_not_collapsed_or_numeric_coerced':True}]
    v=p['source_reference_only_image'];images=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[2]['occurrence_id'],**v,'source_image_tag_original':text[v['unicode_start']:v['unicode_end']],'source_image_is_reference_only_not_accepted_native_asset':True}]
    css=[{'knowledge_sample_id':kid,**v,'source_raw_CSS_original':text[v['unicode_start']:v['unicode_end']]} for v in p['source_example_code_blocks']]
    prop=p['source_property_definition_metadata'];v=prop['selector'];properties=[{'knowledge_sample_id':kid,**prop,'source_raw_property_metadata_original':text[v['unicode_start']:v['unicode_end']],'source_property_metadata_is_independent_training_sample':False}]
    wpts=[{'knowledge_sample_id':kid,'source_WPT_metadata_selector':v,'source_raw_WPT_metadata_original':text[v['unicode_start']:v['unicode_end']],'source_WPT_executed_or_promoted_to_training':False} for v in p['source_WPT_metadata_selectors']]
    gaps=[{'knowledge_sample_id':kid,**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in [p['excluded_original_property_and_WPT_prefix'],*p['excluded_between_segment_source_gaps']]]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts width context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: ten complete source spans associated as one inseparable width knowledge unit, with all nine mappings/fallback/designer scope/serialization/legacy alias/both example explanations/no-synthesis conditions. Literal syntax, decimal strings, unquoted/boolean attributes and implicit source table endings preserved; original triple apostrophe retained. Inert reference-only source image, no fetching/rendering/execution/native rights or visual grounding. Both CSS/WPT blocks and literal heading/wrapper gaps are separately retained outside training. Source data is not new votes, independent designs or native fonts/images. Only standalone repository notice line-end whitespace normalized; exact original notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_prose_and_table':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':segments,'source-width-mapping-table.jsonl':tables,'reference-only-image-context.jsonl':images,'source-CSS-example-provenance.jsonl':css,'source-property-metadata.jsonl':properties,'source-WPT-provenance.jsonl':wpts,'compact-literal-markup-provenance.jsonl':markup,'excluded-source-gap-provenance.jsonl':gaps,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':10,'new_original_source_occurrences':10,'new_original_document_contexts':1,'whole_original_keyword_percentage_mapping_rows_not_samples':9,'original_explicit_tr_th_td_end_tags':0,'reference_only_image_links_not_native_assets':1,'whole_source_CSS_code_blocks_outside_training':2,'source_property_metadata_fields_not_samples':8,'excluded_complete_WPT_metadata_blocks_not_training':2,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_groups_not_new_samples':len(markup),'excluded_property_WPT_CSS_heading_wrapper_and_between_segment_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_table_row_CSS_example_image_WPT_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_width_mapping_directional_variable_fallback_serialization_legacy_alias_examples_and_no_synthesis_context_prepared','width_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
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
