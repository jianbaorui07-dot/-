#!/usr/bin/env python3
"""Complete low-level feature advice, whole replacement table and Scientific Inferiors exception."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_variant_shorthand as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-feature-settings-advice-context-001-plan.json'
PLAN_SHA='7c0781f172428e0af948eb9dd196fe7a39ef9dea66e1e5d2ebb96d4de0ef641b'
OUTPUT='catalog/distilled/w3c-css-fonts4/feature-settings-advice-context-001'
REPEAT='unchanged_after_complete_low_level_feature_advice_both_reasons_whole36row_table108cells30empty_notes_Scientific_Inferiors_exception_source_implicit_tags_image_primary_CSS_prior_refs_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_feature_settings_advice.py',*prior.SCRIPTS]
ROLES=['mandatory_whole_low_level_use_case_rationale_and_entire_advisement_both_reasons_all_three_headers_and_all36_replacement_rows_with_notes','mandatory_entire_scientific_inferiors_no_font_variant_value_readability_claim_and_low_level_use_case_exception_intro','mandatory_whole_original_scientific_inferiors_source_only_image_figure_and_figcaption']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','excluded_original_suffix','source_complete_replacement_table','source_reference_only_image','source_primary_CSS_selector','source_property_definition','source_WPT_metadata','existing_property_knowledge_references')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]




class InertFeatureAdviceMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def position(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={**{name:[[]] for name in ('p','em','ol','li','thead','tr','th','tbody','td','code','figure','figcaption')},'div':[[('class','advisement')]],'span':[[('title','font-feature-settings!!property')]],'table':[[('id','ffs-replacements'),('class','data')]],'img':[[('alt','scientific inferior numbers in a chemical formula'),('src','images/scientific-inferiors.png'),('width','775'),('height','210')]]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert feature advice source tags/attributes/reference images allowed')
        a=self.position();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('p','em','ol','div','span','table','code','figure','figcaption'):raise ValueError('Only actual original explicit feature advice endings allowed; dt/img endings never synthesized')
        a=self.position();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments outside active feature advice prose')
    def handle_decl(self,data):raise ValueError('No active feature advice declarations')
    def handle_pi(self,data):raise ValueError('No processing instructions')


def parse_rich(raw,start):
    parser=InertFeatureAdviceMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete feature advice context plan required')
    p=read(plan_path);base=p['frozen_variant_shorthand_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen feature syntax scope/rationale anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole feature syntax closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(137,2190) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All137 original files2190 records/actual fixed Fonts source required')
    if type(p['feature_settings_advice_context_version'])is not int or p['feature_settings_advice_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded syntax version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified syntax scope/exact literal types/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=94:raise ValueError('All94 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global feature syntax offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=3 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All three complete feature advice spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active syntax spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain syntax text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))



    if any(v not in units[0][2] for v in ('not widely used but are needed for a particular use case.','Authors should not use','the higher-level replacement properties, because:','The higher-level properties cascade individually.','Some higher-level properties can be synthesized for fonts that do not support the font feature.')) or 'there is no font-variant value to control Scientific Inferiors' not in units[1][2] or 'Readability is enhanced by using them, so they must be enabled using font-feature-settings:' not in units[1][2]:raise ValueError('Whole low-level rationale/both advice reasons/Scientific Inferiors exception source claim required together')
    table=p['source_complete_replacement_table'];rt=span(table,'source_raw_table_sha256');rows=table['source_replacement_rows_in_original_order'];headers=table['source_headers_in_original_order']
    if rt not in units[0][1] or table['source_table_id_original']!='ffs-replacements' or len(headers)!=3 or len(rows)!=36 or table['source_explicit_tr_th_td_end_tag_count']!=0 or type(table['source_explicit_tr_th_td_end_tag_count'])is not int or table['source_implicit_end_tags_repaired'] is not False:raise ValueError('Full36-row replacement table/3headers/actual implicit ends required')
    for v in headers:
        raw=span(v,'source_raw_header_cell_sha256')
        if not raw.startswith('<th>') or raw[4:]!=v['source_header_token_original']:raise ValueError('Whole original header source tokens required')
    for i,v in enumerate(rows,1):
        raw=span(v,'source_raw_table_row_sha256');cells=raw.split('<td>')[1:];replacement=re.fullmatch(r"'([^']+)': ''([^']+)''",cells[1]) if len(cells)==3 else None
        if type(v['source_row_ordinal'])is not int or v['source_row_ordinal']!=i or v['source_cell_count']!=3 or type(v['source_cell_count'])is not int or not replacement or re.findall(r'<code>([^<]+)</code>',cells[0])!=v['source_feature_tag_tokens_in_original_order'] or [replacement.group(1),replacement.group(2)]!=[v['source_replacement_property_token_original'],v['source_replacement_value_token_original']] or cells[2]!=v['source_notes_cell_original'] or type(v['source_explicit_empty_note_cell'])is not bool or v['source_explicit_empty_note_cell']!=(cells[2]==''):raise ValueError('Every whole row/three original cells/features/replacement/empty-string notes required without null coercion')
    if sum(v['source_explicit_empty_note_cell'] for v in rows)!=30 or "depending on the 'writing-mode'" not in rows[0]['source_notes_cell_original']:raise ValueError('All30 explicit empty note cells and writing-mode kerning condition required')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');gaps=p['excluded_between_segment_source_gaps'];suffix=p['excluded_original_suffix']
    if len(gaps)!=2 or any((v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']) for v,left,right in zip(gaps,ss,ss[1:])) or (suffix['unicode_start'],suffix['unicode_end'])!=(ss[-1]['unicode_end'],p['source_envelope']['unicode_end']):raise ValueError('Complete advice envelope/two primary gaps/exact suffix required')
    raw_gaps=[span(v,'source_raw_gap_sha256') for v in [*gaps,suffix]]
    if (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(ss[0]['unicode_start'],suffix['unicode_end']) or any(v['training_prose'] is not False or v['source_CSS_or_instructions_executed'] is not False for v in [*gaps,suffix]) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(len(v.encode()) for v in raw_gaps) or len(env.encode())!=6855 or sum(len(u[1].encode()) for u in units)!=6726:raise ValueError('Exact6726 raw6855 envelope/whole code wrapper partition required')
    css=p['source_primary_CSS_selector'];rc=span(css,'source_raw_CSS_sha256')
    if css['primary_source_gap_ordinal']!=2 or type(css['primary_source_gap_ordinal'])is not int or not gaps[1]['unicode_start']<=css['unicode_start']<css['unicode_end']<=gaps[1]['unicode_end'] or not rc.startswith('\t\t<pre>') or not rc.endswith('</pre>') or "font-feature-settings: 'sinf'" not in rc or css['source_CSS_is_inert_provenance_not_executed_or_training_prose'] is not True:raise ValueError('Complete original Scientific Inferiors CSS stored once as inert primary gap required')
    im=p['source_reference_only_image'];ri=span(im,'source_raw_image_tag_sha256');cap=span(im['source_caption_selector'],'source_raw_caption_sha256')
    if ri!='<img alt="scientific inferior numbers in a chemical formula" src="images/scientific-inferiors.png" width="775" height="210">' or ri not in units[2][1] or cap!='<figcaption>Scientific inferiors improve readability of chemical formulae</figcaption>' or cap not in units[2][1] or [im[k] for k in ('source_alt_original','source_path_original','source_width_attribute_original','source_height_attribute_original')]!=['scientific inferior numbers in a chemical formula','images/scientific-inferiors.png','775','210'] or any(im[k] is not False for k in ('native_image_bytes_or_SHA_verified','image_fetched_embedded_rendered_or_executed','native_image_permissions_inferred_from_document_grant','source_readability_or_chemical_glyph_claims_newly_visually_or_empirically_verified')):raise ValueError('Original figure/caption remains source-only without native rights/readability/visual proof')
    prop=p['source_property_definition'];rp=span(prop,'source_raw_property_definition_sha256');fields=[]
    for i,line in enumerate(rp.splitlines()):
        match=re.fullmatch(r'\t([^:\t]+):([\s\S]*)',line)
        if match:fields.append({'source_field_name_original':match.group(1),'source_value_after_colon_original':match.group(2),'ordinal_line_in_original_block':i+1})
    if fields!=prop['source_property_fields_in_original_order'] or len(fields)!=8 or fields[0]['source_value_after_colon_original']!=' font-feature-settings':raise ValueError('Exact whole feature property8fields outside training required')
    w=p['source_WPT_metadata'];rw=span(w,'source_raw_WPT_sha256')
    if [s.strip() for s in rw.splitlines()[1:-1]]!=w['source_WPT_paths_in_original_order'] or len(w['source_WPT_paths_in_original_order'])!=7 or not prop['unicode_end']<w['unicode_start']<w['unicode_end']<ss[0]['unicode_start']:raise ValueError('Whole7path source WPT block outside training not executed required')
    refs=p['existing_property_knowledge_references']
    if len(refs)!=7 or len({v['source_replacement_property_token_original'] for v in refs})!=7:raise ValueError('All seven already accepted property context references required')
    for v in refs:
        pm=ROOT/v['manifest'];old,pg=original.preceding.context.earlier.original.frozen(pm)
        if sha(pm.read_bytes())!=v['manifest_sha256'] or pg['original-knowledge.jsonl'][0]['sample_id']!=v['knowledge_sample_id'] or v['manifest'] not in mfs or v['existing_context_referenced_not_copied_or_recounted'] is not True:raise ValueError('Exact existing property sample reference without copying/recounting required')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole feature advice output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_variant_shorthand_plan_sha256':p['frozen_variant_shorthand_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted feature advice handoff required')
    kid='w3c-fonts4-feature-advice-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-feature-advice-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector,'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible three-span feature advice/use-case association: entire rationale/full higher-level advisement/both reasons/all3headers36rows108cells/all notes plus whole Scientific Inferiors no-font-variant-value exception and original figure/caption. Strip actual markup inertly, decode references and collapse whitespace; original unclosed p/implicit table tags/order/empty note cells/source tokens untouched, no DOM repair. Table rows indexed by exact source selectors and lexical replacement tokens; no independent row/feature/design/font samples. Seven existing property samples referenced not copied/recounted. Complete CSS once in primary gaps/property8fields/WPT7paths outside training not executed. Image/readability/chemical-glyph claims source-only without native rights/current visual/empirical proof. Later normative property rules/prior external quote holds/unresolved syntax source scopes remain open.','knowledge_kind':'complete_original_Fonts_low_level_feature_advice_full_replacement_table_and_Scientific_Inferiors_use_case_exception_context','source_prose_rewritten':False,'source_unclosed_p_implicit_table_ends_order_or_explicit_empty_notes_repaired_or_coerced':False,'source_markup_CSS_WPT_or_instructions_executed':False,'source_readability_chemical_glyph_or_visual_claims_newly_verified':False,'source_rows_features_notes_examples_or_refs_are_independent_samples_or_native_assets':False,'prior_property_samples_copied_or_recounted':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_property_Fonts_document_or_continuous_task_completed':False}]
    table=p['source_complete_replacement_table'];tc=list(table['source_replacement_rows_in_original_order'][0]);table_context=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],**{k:v for k,v in table.items() if k!='source_replacement_rows_in_original_order'},'source_row_columns':tc,'source_replacement_rows_in_original_order':[[v[k] for k in tc] for v in table['source_replacement_rows_in_original_order']],'complete_table_raw_content_is_in_whole_knowledge_context_not_duplicated_here':True,'rows_cells_empty_notes_or_features_not_new_independent_samples':True}]
    im=p['source_reference_only_image'];images=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[2]['occurrence_id'],**im,'source_image_tag_original':text[im['unicode_start']:im['unicode_end']],'source_image_is_reference_only_not_accepted_native_asset':True}];cap=im['source_caption_selector'];captions=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[2]['occurrence_id'],'source_caption_selector':cap,'source_caption_original':text[cap['unicode_start']:cap['unicode_end']],'source_caption_is_independent_sample_new_vote_or_current_visual_review':False}];refs=[{'knowledge_sample_id':kid,**v,'reference_not_new_independent_sample_or_design':True} for v in p['existing_property_knowledge_references']]
    prop=p['source_property_definition'];property_metadata=[{'knowledge_sample_id':kid,**prop,'source_raw_property_definition_original':text[prop['unicode_start']:prop['unicode_end']],'property_syntax_metadata_not_original_training_prose':True}];w=p['source_WPT_metadata'];wpt=[{'knowledge_sample_id':kid,**w,'source_raw_WPT_original':text[w['unicode_start']:w['unicode_end']],'source_WPT_paths_are_provenance_not_tests_executed':True}]
    gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in [*p['excluded_between_segment_source_gaps'],p['excluded_original_suffix']]];gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_CSS_raw_content_stored_only_here':True}];css=[{'knowledge_sample_id':kid,**p['source_primary_CSS_selector'],'primary_raw_file':'primary-excluded-source-gaps.jsonl','raw_content_duplicated_in_this_reference':False}]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments]}];token_columns=columns[:3]+columns[5:];token_dictionary=[];token_ordinals={};event_groups=[]
    for oid,event_rows in markup:
        references=[]
        for row in event_rows:
            token=row[:3]+row[5:];key=code(token)
            if key not in token_ordinals:token_ordinals[key]=len(token_dictionary)+1;token_dictionary.append(token)
            references.append([token_ordinals[key],row[3],row[4]])
        event_groups.append([oid,references])
    compact_markup=[{'knowledge_sample_id':kid,'token_dictionary_columns':token_columns,'source_token_dictionary_in_first_occurrence_order':token_dictionary,'event_reference_columns':['source_token_ordinal','source_unicode_start','source_unicode_end'],'source_occurrence_event_reference_groups_in_original_order':event_groups,'lossless_reconstruction_event_columns':columns,'original_unclosed_intro_p_implicit_table_and_li_ends_not_repaired':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts feature advice/table/use-case context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:three full spans associated as one inseparable unit, entire low-level rationale/advisement/both reasons/all3headers36rows108cells/30explicit-empty-not-null note cells/all notes/whole Scientific Inferiors exception/source figure and caption retained. Original unclosed p/implicit table ends/order/tokens preserved; tags stripped inertly, references decoded and whitespace collapsed without DOM repair. Seven exact prior property samples referenced not copied. Whole CSS stored once in exact primary gaps/property8fields/WPT7paths outside training, no execution. Image/readability/chemical-glyph claims source-only, no native rights/current visual/empirical proof inferred. Later normative rules/prior quotation holds/unresolved source scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'complete-source-table-replacement-relations.jsonl':table_context,'reference-only-image-context.jsonl':images,'source-caption-relation.jsonl':captions,'existing-property-knowledge-references.jsonl':refs,'source-property-metadata.jsonl':property_metadata,'source-WPT-provenance.jsonl':wpt,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-primary-CSS-reference.jsonl':css,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':3,'new_original_source_occurrences':3,'new_original_document_contexts':1,'complete_original_replacement_table_headers':3,'complete_original_replacement_table_rows':36,'complete_original_replacement_table_cells':108,'explicit_empty_source_note_cells_not_null':30,'existing_property_knowledge_references_not_new_samples':7,'reference_only_image_links_not_native_assets':1,'complete_original_source_figure_captions_not_votes':1,'whole_source_CSS_blocks_outside_training':1,'source_property_definition_fields_not_training':8,'source_WPT_paths_not_tests_executed':7,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_occurrence_groups_not_new_samples':len(markup),'primary_excluded_source_gap_and_suffix_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_table_row_feature_image_caption_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_feature_advice_full_replacement_table_and_use_case_exception_prepared','feature_settings_advice_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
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
