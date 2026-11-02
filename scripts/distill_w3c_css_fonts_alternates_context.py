#!/usr/bin/env python3
"""Full font-specific alternates rules and semantic warning; literal type syntax remains data."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_numeric_context as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-alternates-context-001-plan.json'
PLAN_SHA='938de94ef74ae319d893012dc82f9563eb2fa812136df968bdb6c197fc96d883'
OUTPUT='catalog/distilled/w3c-css-fonts4/alternates-context-001'
REPEAT='unchanged_after_complete_Fonts_alternates_family_name_index_undefined_computed_vs_glyph_behavior_fallback_range_generic_scope_eight_values_ornament_semantics_literal_types_images_multiline_metadata_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_alternates_context.py',*prior.SCRIPTS]
ROLES=['mandatory_both_full_alternate_glyph_control_and_font_specific_family_index_custom_name_definition_paragraphs','mandatory_entire_undefined_family_or_feature_type_name_computed_value_unchanged_but_glyph_choice_ignored_rule','mandatory_entire_fallback_out_of_range_generic_family_exclusion_and_all_eight_value_definitions_ornament_semantic_warning']
VALUES=['normal','historical-forms','stylistic(<<font-feature-value-name>>)','styleset(<<font-feature-value-name>>#)','character-variant(<<font-feature-value-name>>#)','swash(<<font-feature-value-name>>)','ornaments(<<font-feature-value-name>>)','annotation(<<font-feature-value-name>>)']
IMAGE_ATTRS=[['historical form example','images/hist.png','380','65'],['stylistic alternate example','images/salt.png','300','58'],['styleset example','images/ssnn.png','700','76'],['swash example','images/swsh.png','380','64'],['ornaments example','images/ornm.png','350','45'],['alternate annotation form example','images/nalt.png','350','62']]
LITERALS=['<<font-feature-value-name>>','<<font-feature-index>>']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_original_property_WPT_grammar_prefix','excluded_between_segment_source_gaps','source_alternates_definition_members','source_reference_only_images','source_grammar_productions','source_CSS_example_blocks','source_property_definition_metadata','source_WPT_metadata_selector')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertAlternatesMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'dfn':[[],[('id','font-variant-alternates-normal-value'),('title','normal!!font-variant-alternates')],*[ [('id',name),('title',name)] for name in ('stylistic','styleset','character-variant','swash','ornaments','annotation')]],'dl':[[('dfn-for','font-variant-alternates'),('dfn-type','value')]],'dt':[[]],'dd':[[]],'span':[[('class','tag')]],'div':[[('class','featex')]],'img':[list(zip(('alt','src','width','height'),v)) for v in IMAGE_ATTRS]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert alternates tags/attributes/image references allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('dfn','dl','dd','span','div'):raise ValueError('Only actual alternates endings; implicit dt/void image endings never synthesized')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments outside alternates training spans')
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_rich(raw,start):
    masked=raw;replacements={}
    for i,literal in enumerate(LITERALS):
        token='A'+str(i)+'X'*(len(literal)-2)
        if token in raw:raise ValueError('Alternates literal mask collision')
        replacements[token]=literal;masked=masked.replace(literal,token)
    assert len(masked)==len(raw);parser=InertAlternatesMarkup(raw,start);parser.feed(masked);parser.close();plain=''.join(parser.parts)
    for token,literal in replacements.items():plain=plain.replace(token,literal)
    return ' '.join(plain.split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact whole alternates context plan required')
    p=read(plan_path);base=p['frozen_numeric_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen alternates scope/numeric anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole numeric closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(132,2185) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All132 original files2185 records/actual fixed Fonts source required')
    if type(p['alternates_context_version'])is not int or p['alternates_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded alternates version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_document_or_continuous_task_completed'] is not False:raise ValueError('Whole qualified alternates scope/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=73:raise ValueError('All73 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global alternates offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=3 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All three whole alternates source spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active alternates spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain alternates text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    dl=units[2][1];ds=ss[2]['unicode_start'];dts=list(re.finditer(r'<dt><dfn([^>]*)>([\s\S]*?)</dfn>',dl));members=p['source_alternates_definition_members']
    if len(dts)!=len(members) or len(dts)!=8 or [v.group(2) for v in dts]!=VALUES or dl.count('</dt>')!=0 or dl.count('</dd>')!=8:raise ValueError('All eight complete alternates values/literal type arguments/original endings required')
    for i,(v,entry) in enumerate(zip(dts,members)):
        a,b=ds+v.start(),ds+(dts[i+1].start() if i+1<len(dts) else dl.index('</dl>'))
        if span(entry,'source_raw_member_sha256')!=text[a:b] or (entry['unicode_start'],entry['unicode_end'],entry['ordinal_in_original_list'],entry['source_value_original'],entry['source_dfn_attributes_original'])!=(a,b,i+1,v.group(2),v.group(1)) or entry['source_explicit_dt_end_tag_present'] is not False or entry['source_explicit_dd_end_tag_present'] is not True or entry['source_member_is_independent_training_sample_or_vote'] is not False:raise ValueError('Whole original alternates member/value/attributes/endings required')
    if len(p['source_reference_only_images'])!=6:raise ValueError('All six image references required')
    for i,(v,attrs,member) in enumerate(zip(p['source_reference_only_images'],IMAGE_ATTRS,(2,3,4,6,7,8)),1):
        ri=span(v,'source_raw_image_tag_sha256');expected='<img '+' '.join(k+'="'+value+'"' for k,value in zip(('alt','src','width','height'),attrs))+'>';owner=members[member-1]
        if (v['source_image_ordinal'],v['source_definition_ordinal'])!=(i,member) or [v[k] for k in ('source_alt_original','source_path_original','source_width_attribute_original','source_height_attribute_original')]!=attrs or ri!=expected or not owner['unicode_start']<=v['unicode_start']<v['unicode_end']<=owner['unicode_end'] or v['source_caption_selector'] is not None or any(v[k] is not False for k in ('native_image_bytes_or_SHA_verified','image_fetched_embedded_rendered_or_executed','native_image_permissions_inferred_from_document_grant','source_image_is_new_vote_or_current_visual_grounding')):raise ValueError('Exact six reference images/member associations/null captions without native/visual inference required')
    grammar=p['source_grammar_productions']
    if len(grammar)!=2 or [v['source_production_id_original'] for v in grammar]!=['font-feature-index-value','font-feature-value-name-value']:raise ValueError('Both full source grammar productions required')
    for v in grammar:
        raw=span(v,'source_raw_grammar_sha256')
        if not raw.startswith('\t<pre class="prod"><dfn id="'+v['source_production_id_original']+'">') or not raw.endswith('</pre>') or v['source_grammar_is_inert_metadata_not_executed_or_independent_training_sample'] is not True:raise ValueError('Whole inert original index/name grammar required')
    css=p['source_CSS_example_blocks']
    if len(css)!=2:raise ValueError('Both complete original CSS examples required')
    for v,name in zip(css,('ex-noble-script','ex-effectively-same')):
        raw=span(v,'source_raw_code_sha256')
        if v['source_example_id_original']!=name or not raw.startswith('\t<pre class=example  id="'+name+'">') or not raw.endswith('</pre>') or v['source_CSS_is_inert_provenance_not_executed_or_training_prose'] is not True:raise ValueError('Whole source CSS with literal unquoted class/double spacing required')
    prop=p['source_property_definition_metadata'];rp=span(prop['selector'],'source_raw_property_definition_sha256');fields=[]
    for i,line in enumerate(rp.splitlines()[1:-1],2):
        v=re.match(r'\t([^:\n]+):',line)
        if v:fields.append({'source_field_original':v.group(1),'source_raw_field_lines_original':[line],'source_line_ordinals_within_property_block':[i]})
        else:
            if not fields:raise ValueError('Property continuation without field')
            fields[-1]['source_raw_field_lines_original'].append(line);fields[-1]['source_line_ordinals_within_property_block'].append(i)
    wpt=span(p['source_WPT_metadata_selector'],'source_raw_WPT_sha256')
    if fields!=prop['field_blocks'] or len(fields)!=8 or len(fields[1]['source_raw_field_lines_original'])!=7 or prop['all_multiline_Value_continuations_and_literal_Bikeshed_syntax_retained'] is not True or p['preflight_not_yet_materialized']['source_Value_continuation_lines_in_one_field']!=6 or p['preflight_not_yet_materialized']['source_multiline_Value_field_total_lines']!=7 or len(wpt.splitlines()[1:-1])!=24 or not wpt.startswith('\t<wpt>') or not wpt.endswith('</wpt>'):raise ValueError('Whole eight-field property/seven Value lines-six continuations/24 WPT paths required')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');prefix=p['excluded_original_property_WPT_grammar_prefix'];gaps=p['excluded_between_segment_source_gaps'];prefix_pattern=re.escape(rp)+r'\s*'+re.escape(wpt)+r'\s*'+r'\s*'.join(re.escape(text[v['unicode_start']:v['unicode_end']]) for v in grammar)+r'\s*'
    if (prefix['unicode_start'],prefix['unicode_end'])!=(prop['selector']['unicode_start'],ss[0]['unicode_start']) or not re.fullmatch(prefix_pattern,span(prefix,'source_raw_gap_sha256')) or len(gaps)!=2:raise ValueError('Exact property/WPT/grammar prefix and two CSS gaps required')
    for v,left,right,css_entry in zip(gaps,ss,ss[1:],css):
        if (v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']) or not re.fullmatch(r'\s*'+re.escape(text[css_entry['unicode_start']:css_entry['unicode_end']])+r'\s*',span(v,'source_raw_gap_sha256')):raise ValueError('Exact whole original CSS/whitespace gap required')
    if any(v['training_prose'] is not False or v['source_grammar_CSS_WPT_or_instructions_executed'] is not False for v in [prefix,*gaps]) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(prefix['unicode_start'],ss[-1]['unicode_end']) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(v['utf8_byte_end']-v['utf8_byte_start'] for v in [prefix,*gaps]) or len(env.encode())!=p['preflight_not_yet_materialized']['source_envelope_bytes']:raise ValueError('Whole alternates UTF8 envelope/exclusions must exactly partition')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole alternates output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_numeric_plan_sha256':p['frozen_numeric_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted alternates handoff required')
    kid='w3c-fonts4-alternates-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-alternates-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector,'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One inseparable three-span association, not a continuous quotation. Preserve full font-specific family/index/custom-name definition, undefined-name computed-value-versus-glyph-choice behavior, fallback/out-of-range/generic exclusions and all eight definitions including complete ornament semantic/Unicode/bullet warning. Keep literal Bikeshed type/function/# syntax as text with global offsets unchanged, strip actual tags inertly, decode references and collapse whitespace. All original id/title/span/image attributes traced separately; alt not inserted into prose or invented captions. Whole multiline property/WPT/two grammar/two CSS examples/exact gaps outside training. Source recommendations not new human votes or independently validated universal aesthetic rules. Prior external quote holds unchanged.','knowledge_kind':'complete_original_Fonts_alternates_family_specific_names_indices_undefined_behavior_values_and_ornament_semantics_context','source_prose_rewritten':False,'source_markup_types_functions_grammar_CSS_links_images_or_instructions_executed':False,'source_segments_definitions_images_grammar_or_examples_are_independent_samples':False,'source_ornament_semantic_recommendation_is_new_vote_or_universal_empirical_rule':False,'native_image_visual_grounding_verified':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chain_original':units[0][0]['section_heading_chain_original'],'full_source_selectors_retained_in_accepted_plan':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_named_feature_rule_section_Fonts_document_or_continuous_task_completed':False}]
    mc=list(p['source_alternates_definition_members'][0]);members=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[2]['occurrence_id'],'source_definition_columns':mc,'source_definition_rows_in_original_order':[[v[k] for k in mc] for v in p['source_alternates_definition_members']],'source_members_are_not_independent_samples_or_votes':True}];images=[{'source_occurrence_id':occurrences[2]['occurrence_id'],**v,'source_image_tag_original':text[v['unicode_start']:v['unicode_end']],'source_image_is_reference_only_not_accepted_native_asset':True} for v in p['source_reference_only_images']];ic=list(images[0]);compact_images=[{'knowledge_sample_id':kid,'image_columns':ic,'source_image_rows_in_original_order':[[v[k] for k in ic] for v in images]}]
    grammar=[{'knowledge_sample_id':kid,**v,'source_raw_grammar_original':text[v['unicode_start']:v['unicode_end']]} for v in p['source_grammar_productions']];css=[{'knowledge_sample_id':kid,**v,'source_raw_CSS_original':text[v['unicode_start']:v['unicode_end']]} for v in p['source_CSS_example_blocks']];prop=p['source_property_definition_metadata'];v=prop['selector'];properties=[{'knowledge_sample_id':kid,**prop,'source_raw_property_metadata_original':text[v['unicode_start']:v['unicode_end']],'source_property_metadata_is_independent_training_sample':False}];wpt=p['source_WPT_metadata_selector'];wpts=[{'knowledge_sample_id':kid,'source_WPT_metadata_selector':wpt,'source_raw_WPT_metadata_original':text[wpt['unicode_start']:wpt['unicode_end']],'source_WPT_executed_or_promoted_to_training':False}]
    gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in [p['excluded_original_property_WPT_grammar_prefix'],*p['excluded_between_segment_source_gaps']]];gc=list(gaps[0]);compact_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps]}];sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments]}];compact_markup=[{'knowledge_sample_id':kid,'event_columns':columns,'source_occurrence_event_groups_in_original_order':markup,'literal_type_arguments_and_implicit_dt_explicit_dd_image_endings_retained':True,'source_markup_not_executed':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts alternates property context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: three source spans associated as one inseparable unit with complete family/index/custom-name scope/undefined computed-versus-glyph behavior/fallback/out-of-range/generic exclusions/eight definitions/full ornament semantic warning. Literal types/functions/hash syntax/implicit dt/explicit dd/id/title attributes preserved; tags removed inertly, references decoded and whitespace collapsed. Six image references/member associations/null captions source-only, no native rights/visual grounding/fetching/rendering. Whole eight-field property/seven-line Value (six continuations)/WPT/two grammar/two CSS examples/gaps outside training, never executed. Source recommendations are not new votes or universal empirical rules. Prior external quotation holds and next named feature-value rule section remain open. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_rules_and_definitions':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'source-alternates-definition-members.jsonl':members,'reference-only-image-contexts.jsonl':compact_images,'source-grammar-provenance.jsonl':grammar,'source-CSS-example-provenance.jsonl':css,'source-property-metadata.jsonl':properties,'source-WPT-provenance.jsonl':wpts,'compact-literal-markup-provenance.jsonl':compact_markup,'excluded-source-gap-provenance.jsonl':compact_gaps,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':3,'new_original_source_occurrences':3,'new_original_document_contexts':1,'whole_original_alternates_value_definitions_not_samples':8,'source_explicit_dt_end_tags':0,'source_explicit_dd_end_tags':8,'reference_only_image_links_not_native_assets':6,'source_image_null_caption_selectors_preserved':6,'whole_grammar_productions_outside_training':2,'whole_source_CSS_code_blocks_outside_training':2,'source_property_metadata_fields_not_samples':8,'source_multiline_Value_field_total_lines':7,'source_Value_continuation_lines':6,'excluded_complete_WPT_metadata_blocks_not_training':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'literal_type_syntax_tokens_in_original_spans':sum(raw.count(v) for _,raw,_,_ in units for v in LITERALS),'compact_markup_occurrence_groups_not_new_samples':len(markup),'excluded_property_WPT_grammar_CSS_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_definition_image_grammar_example_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_alternates_name_index_family_scope_eight_values_and_ornament_semantics_context_prepared','alternates_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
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
