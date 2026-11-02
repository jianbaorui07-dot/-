#!/usr/bin/env python3
"""All three complete precedence examples with conditional font/fallback and dlig outcomes."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_feature_resolution as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-precedence-examples-context-001-plan.json'
PLAN_SHA='2fb6f5639bbe398d31e6dd3636a1a03862347ff585c3e3da435bd456074d1b5e'
OUTPUT='catalog/distilled/w3c-css-fonts4/precedence-examples-context-001'
REPEAT='unchanged_after_all_three_precedence_examples_six_whole_spans_conditional_local_font_fallback_dlig_counterexample_primary_CSS_font_rights_resolution_reuse_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_precedence_examples.py',*prior.SCRIPTS]
ROLES=['mandatory_entire_proportional_paragraph_vs_tabular_price_table_example_intro', 'mandatory_entire_local_font_access_via_font_face_local_src_example_intro', 'mandatory_entire_if_available_Hiragino_Japanese_kana_Latin_italic_and_fallback_serif_default_outcomes', 'mandatory_whole_downloadable_font_only_and_special_span_disabled_example_intro', 'mandatory_entire_conditional_additional_font_feature_settings_rule_intro', 'mandatory_entire_final_dlig_reenabled_special_span_counterexample_both_properties_apply_and_resolution_order_reason']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_original_prefix','excluded_between_segment_source_gaps','excluded_original_suffix','source_complete_example_envelopes','source_primary_CSS_selectors','existing_resolution_knowledge_reference','source_font_reference_scope')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]





class InertPrecedenceExampleMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        if tag not in ('code','em') or attrs:raise ValueError('Only original inert local-code/em emphasis tags without attributes allowed')
        a=self.pos();b=a+len(self.get_starttag_text());self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_endtag(self,tag):
        if tag not in ('code','em'):raise ValueError('Only actual original precedence example endings allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('CSS comments outside active example prose')
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_rich(raw,start):
    parser=InertPrecedenceExampleMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete precedence examples context plan required')
    p=read(plan_path);base=p['frozen_feature_resolution_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen feature syntax scope/rationale anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole feature syntax closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(140,2193) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All140 original files2193 records/actual fixed Fonts source required')
    if type(p['precedence_examples_context_version'])is not int or p['precedence_examples_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded syntax version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified syntax scope/exact literal types/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=115:raise ValueError('All115 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global feature syntax offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=6 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All six complete precedence example spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object|img)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active syntax spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain syntax text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))






    required=[['numbers are rendered proportionally when used within a paragraph','shown in tabular form within tables of prices:'],['font features in locally available fonts','local()','src!!descriptor'],['If available, a Japanese font "Hiragino Maru Gothic" will be used.','Japanese kana will be proportionally spaced and Latin text will be italicized.','Text rendered with the fallback serif font will use default rendering properties.'],['enabled only for a downloadable font','disabled within spans of class "special":'],["Suppose one adds a rule using 'font-feature-settings' to enable discretionary ligatures:"],['discretionary ligatures will be rendered within spans of class "special".','both the','properties apply to these spans.','effectively disables the OpenType "dlig" feature,',"because the 'font-feature-settings' is resolved after that,",'the "dlig" value reenables discretionary ligatures.']]
    if any(any(v not in unit[2] for v in required_values) for unit,required_values in zip(units,required)):raise ValueError('All six complete example conditions/font-fallback outcomes/dlig counterexample and reason required together')
    examples=p['source_complete_example_envelopes']
    if len(examples)!=3 or [v['source_example_id_original'] for v in examples]!=['ex-tabular-prices','ex-features-local','ex-no-dlig-in-special'] or [v['mandatory_source_segment_ordinals'] for v in examples]!=[[1],[2,3],[4,5,6]]:raise ValueError('All three complete original example contexts and six-span membership required')
    for v in examples:
        raw=span(v,'source_raw_example_sha256')
        if not raw.startswith('\t<div class="example" id="'+v['source_example_id_original']+'">') or not raw.endswith('</div>') or v['source_example_not_independent_design_native_font_or_visual_proof'] is not True or any(not v['unicode_start']<=ss[i-1]['unicode_start']<ss[i-1]['unicode_end']<=v['unicode_end'] for i in v['mandatory_source_segment_ordinals']):raise ValueError('Whole original source examples/conditions must remain linked without native design counting')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');prefix=p['excluded_original_prefix'];gaps=p['excluded_between_segment_source_gaps'];suffix=p['excluded_original_suffix'];excluded=[prefix,*gaps,suffix]
    if len(gaps)!=5 or any((v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']) for v,left,right in zip(gaps,ss,ss[1:])) or (prefix['unicode_start'],prefix['unicode_end'])!=(p['source_envelope']['unicode_start'],ss[0]['unicode_start']) or (suffix['unicode_start'],suffix['unicode_end'])!=(ss[-1]['unicode_end'],p['source_envelope']['unicode_end']):raise ValueError('Complete example envelopes/prefix/all five gaps/suffix required')
    raw_gaps=[span(v,'source_raw_gap_sha256') for v in excluded]
    if (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(examples[0]['unicode_start'],examples[-1]['unicode_end']) or any(v['training_prose'] is not False or v['source_CSS_font_references_or_instructions_executed_fetched_or_rendered'] is not False for v in excluded) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(len(v.encode()) for v in raw_gaps) or len(env.encode())!=2332 or sum(len(u[1].encode()) for u in units)!=1307:raise ValueError('Exact1307 raw2332 envelope/full four-CSS wrapper partition required')
    css=p['source_primary_CSS_selectors']
    if len(css)!=4 or [v['primary_source_gap_ordinal'] for v in css]!=[2,3,5,6]:raise ValueError('All four exact inert CSS selectors required')
    for v in css:
        raw=span(v,'source_raw_CSS_sha256');ordinal=v['primary_source_gap_ordinal']
        if type(ordinal)is not int or not 1<=ordinal<=7 or not excluded[ordinal-1]['unicode_start']<=v['unicode_start']<v['unicode_end']<=excluded[ordinal-1]['unicode_end'] or not raw.startswith('\t\t<pre>') or not raw.endswith('</pre>') or v['source_CSS_is_inert_provenance_not_executed_or_training_prose'] is not True:raise ValueError('Each entire CSS block stored once in exact primary gap not executed required')
    font=p['source_font_reference_scope']
    if [font[k] for k in ('source_local_font_name_token_original','source_prose_font_name_original','source_font_resource_path_original')]!=['HiraMaruPro-W4','Hiragino Maru Gothic','fonts/ffmeta.woff'] or font['source_example_font_names_not_canonical_font_identity_or_native_font_acceptance'] is not True or any(font[k] is not False for k in ('native_font_bytes_permissions_or_SHA_verified','font_resource_fetched_or_example_styles_executed_rendered','source_conditional_glyph_or_layout_claims_newly_empirically_visually_verified')) or 'local("HiraMaruPro-W4")' not in span(css[1],'source_raw_CSS_sha256') or 'url(fonts/ffmeta.woff)' not in span(css[2],'source_raw_CSS_sha256'):raise ValueError('Only exact source-example font strings/resources without native identity/rights/visual proof allowed')
    ref=p['existing_resolution_knowledge_reference'];pm=ROOT/ref['manifest'];old,pg=original.preceding.context.earlier.original.frozen(pm)
    if sha(pm.read_bytes())!=ref['manifest_sha256'] or pg['original-knowledge.jsonl'][0]['sample_id']!=ref['knowledge_sample_id'] or ref['manifest'] not in mfs:raise ValueError('Exact existing full resolution sample reference required without copying/recounting')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole precedence examples output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_feature_resolution_plan_sha256':p['frozen_feature_resolution_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted precedence examples handoff required')
    kid='w3c-fonts4-precedence-examples-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-precedence-examples-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible six-span association across all three original precedence examples, preserving paragraph-vs-price-table, local()-font access and entire if-available/kana/Latin-italic/fallback-serif-default outcomes, downloadable-font-only/special-disabled/additional-rule conditional and full final dlig reenabling counterexample with both-properties/order reason. Strip original code/em inline tags inertly, decode references and collapse whitespace; exact raw source strings/modals/conditions remain. All four CSS blocks/example wrappers stored once in exact primary prefix/gaps/suffix with selector references, never executed/rendered or font resources fetched. Original HiraMaruPro-W4/Hiragino prose/resource path are example strings, not canonical font identities, accepted native fonts, permission or current visual/layout proof. Prior full resolution sample referenced not copied/recounted; examples are not independent designs or human votes. Prior quotation holds and unresolved source scopes remain.','knowledge_kind':'complete_original_Fonts_three_feature_precedence_examples_all_conditional_font_fallback_and_dlig_counterexample_outcomes_context','source_prose_rewritten':False,'source_font_names_conditions_or_outcomes_repaired_fuzzy_joined_or_silently_generalized':False,'source_CSS_font_resources_or_instructions_executed_fetched_or_rendered':False,'source_glyph_or_layout_claims_newly_empirically_visually_or_browser_verified':False,'source_examples_segments_font_strings_or_refs_are_independent_samples_or_native_assets':False,'prior_resolution_sample_copied_or_recounted':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    examples=[{'knowledge_sample_id':kid,**v,'source_raw_contents_retained_in_segments_and_primary_gaps_not_duplicated_here':True} for v in p['source_complete_example_envelopes']];font_scope=[{'knowledge_sample_id':kid,**p['source_font_reference_scope'],'source_font_strings_are_not_new_native_font_acceptances':True}];refs=[{'knowledge_sample_id':kid,**p['existing_resolution_knowledge_reference'],'reference_not_new_original_sample_or_native_asset':True}]
    excluded=[p['excluded_original_prefix'],*p['excluded_between_segment_source_gaps'],p['excluded_original_suffix']];gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in excluded];gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_four_CSS_raw_content_stored_only_here':True}];css=[{'knowledge_sample_id':kid,**v,'primary_raw_file':'primary-excluded-source-gaps.jsonl','raw_content_duplicated_in_this_reference':False} for v in p['source_primary_CSS_selectors']]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];compact_markup=[{'knowledge_sample_id':kid,'event_columns':columns,'source_occurrence_event_groups_in_original_order':markup,'source_inline_code_and_emphasis_inert_not_executed':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts three precedence-example context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:six complete spans across all three original examples associated as one inseparable unit; entire proportional/tabular/local-font-access/if-available Japanese-kana-Latin-italic-fallback-serif-default/downloadable-only-special-disabled/additional-rule/full final dlig counterexample and reason retained. Source raw strings/conditions/modals preserved; code/em inline tags stripped inertly, references decoded and whitespace collapsed. Four whole CSS blocks/wrappers once in primary prefix/gaps/suffix with exact selectors, not executed/rendered and no font resource fetch. Source font tokens/prose names/resource paths not canonical font identity/native bytes/rights or visual proof; prior resolution sample referenced not copied/recounted. Prior quote holds/unresolved source scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'complete-source-example-relations.jsonl':examples,'source-font-reference-scope.jsonl':font_scope,'existing-resolution-knowledge-reference.jsonl':refs,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-primary-CSS-references.jsonl':css,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':6,'new_original_source_occurrences':6,'new_original_document_contexts':1,'complete_original_source_examples_not_designs':3,'whole_source_CSS_blocks_outside_training':4,'existing_resolution_knowledge_references_not_new_samples':1,'source_local_font_or_resource_references_not_native_assets':3,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_occurrence_groups_not_new_samples':len(markup),'primary_excluded_source_prefix_gap_and_suffix_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_example_font_string_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_three_precedence_examples_all_conditional_font_fallback_and_dlig_outcomes_prepared','precedence_examples_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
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
