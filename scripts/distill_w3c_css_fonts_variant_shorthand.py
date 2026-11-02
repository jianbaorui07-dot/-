#!/usr/bin/env python3
"""Complete font-variant shorthand resets, seven subproperties and all three exceptions together."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_east_asian_context as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-variant-shorthand-context-001-plan.json'
PLAN_SHA='3cfeac6a862576362213f749df42dee6e1379bd352b3455d8720c6e30d62414e'
OUTPUT='catalog/distilled/w3c-css-fonts4/variant-shorthand-context-001'
REPEAT='unchanged_after_complete_variant_shorthand_seven_subproperties_normal_none_unspecified_reset_all_three_exceptions_multiline_dfns_property_WPT_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_variant_shorthand.py',*prior.SCRIPTS]
ROLES=['mandatory_whole_font_variant_shorthand_seven_subproperties_normal_none_and_unspecified_reset_context','mandatory_entire_does_not_reset_language_override_feature_settings_and_variation_settings_exceptions']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','source_subproperty_names_in_original_order','source_value_dfns','source_reset_exception_property_tokens_in_original_order','source_property_definition','source_WPT_metadata')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]



SUBPROPERTIES=['font-variant-ligatures','font-variant-position','font-variant-caps','font-variant-numeric','font-variant-alternates','font-variant-east-asian','font-variant-emoji']
EXCEPTIONS=['font-language-override','font-feature-settings!!property','font-variation-settings!!property']

class InertVariantShorthandMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def position(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={'p':[[]],'span':[[('title',v)] for v in ('font-variant!!property','font-feature-settings!!property','font-variation-settings!!property')],'dfn':[[('id','font-variant-'+value+'-value'),('title',value+'!!font-variant'),('dfn-for','font-variant'),('dfn-type','value')] for value in ('normal','none')]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact inert variant shorthand source tags/attributes/reference images allowed')
        a=self.position();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('p','dfn','span'):raise ValueError('Only actual original explicit variant shorthand endings allowed; dt/img endings never synthesized')
        a=self.position();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments outside active variant shorthand prose')
    def handle_decl(self,data):raise ValueError('No active variant shorthand declarations')
    def handle_pi(self,data):raise ValueError('No processing instructions')


def parse_rich(raw,start):
    parser=InertVariantShorthandMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete variant shorthand context plan required')
    p=read(plan_path);base=p['frozen_east_asian_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen feature syntax scope/rationale anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole feature syntax closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(136,2189) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All136 original files2189 records/actual fixed Fonts source required')
    if type(p['variant_shorthand_context_version'])is not int or p['variant_shorthand_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded syntax version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified syntax scope/exact literal types/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=92:raise ValueError('All92 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global feature syntax offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=2 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('Both complete variant shorthand spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique active syntax spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain syntax text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))


    if p['source_subproperty_names_in_original_order']!=SUBPROPERTIES or re.findall(r"\t\t\* '([^']+)'",units[0][1])!=SUBPROPERTIES or p['source_reset_exception_property_tokens_in_original_order']!=EXCEPTIONS:raise ValueError('Complete seven subproperty names and all three exception tokens required')
    expected_normal="normal resets all subproperties of 'font-variant!!property' to their initial value."
    expected_none="none value sets 'font-variant-ligatures' to 'font-variant-ligatures/none' and resets all other font feature properties to their initial value."
    expected_unspecified="Like other shorthands, using 'font-variant' resets unspecified 'font-variant' subproperties to their initial values."
    expected_exceptions="It does not reset the values of 'font-language-override', 'font-feature-settings!!property' or 'font-variation-settings!!property'."
    if any(v not in units[0][2] for v in (expected_normal,expected_none,expected_unspecified)) or units[1][2]!=expected_exceptions:raise ValueError('All full normal/none/unspecified reset and does-not-reset exception conditions required together')
    values=p['source_value_dfns']
    if len(values)!=2 or [v['source_value_name_original'] for v in values]!=['normal','none']:raise ValueError('Both exact value dfns required')
    for v,name in zip(values,('normal','none')):
        raw=span(v,'source_raw_value_dfn_sha256');expected='<dfn id="font-variant-'+name+'-value" title="'+name+'!!font-variant"\n\tdfn-for="font-variant" dfn-type="value">'+name+'</dfn>'
        if raw!=expected or raw not in units[0][1] or (v['source_value_id_original'],v['source_title_original'])!=('font-variant-'+name+'-value',name+'!!font-variant'):raise ValueError('Whole original multiline value dfns/id/title/scope attributes required')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');gaps=p['excluded_between_segment_source_gaps']
    if len(gaps)!=1 or (gaps[0]['unicode_start'],gaps[0]['unicode_end'])!=(ss[0]['unicode_end'],ss[1]['unicode_start']) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(ss[0]['unicode_start'],ss[-1]['unicode_end']):raise ValueError('Complete variant shorthand envelope/one exact whitespace gap required')
    gap=span(gaps[0],'source_raw_gap_sha256')
    if len(env.encode())!=sum(len(u[1].encode()) for u in units)+len(gap.encode()) or len(env.encode())!=1308 or sum(len(u[1].encode()) for u in units)!=1306 or not gap.isspace() or gaps[0]['training_prose'] is not False:raise ValueError('Exact1306 raw1308 envelope/whitespace partition required')
    prop=p['source_property_definition'];rp=span(prop,'source_raw_property_definition_sha256');fields=[]
    for i,line in enumerate(rp.splitlines()):
        match=re.fullmatch(r'\t([^:\t]+):([\s\S]*)',line)
        if match:fields.append({'source_field_name_original':match.group(1),'source_value_after_colon_original':match.group(2),'ordinal_line_in_original_block':i+1})
    if fields!=prop['source_property_fields_in_original_order'] or len(fields)!=8 or fields[0]['source_value_after_colon_original']!=' font-variant':raise ValueError('Exact whole shorthand property header/8 original fields required outside training')
    w=p['source_WPT_metadata'];rw=span(w,'source_raw_WPT_sha256')
    if [s.strip() for s in rw.splitlines()[1:-1]]!=w['source_WPT_paths_in_original_order'] or len(w['source_WPT_paths_in_original_order'])!=7 or not prop['unicode_end']<w['unicode_start']<w['unicode_end']<ss[0]['unicode_start']:raise ValueError('Whole7-path WPT source block not executed required')
    return p,bp,notices,mfs,files,records,text,units


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact whole variant shorthand output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_east_asian_plan_sha256':p['frozen_east_asian_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted variant shorthand handoff required')
    kid='w3c-fonts4-variant-shorthand-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-variant-shorthand-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector,'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible two-paragraph shorthand association: full seven-item subproperty list, normal/all-initial reset, none/ligatures-none-and-other-initial reset, unspecified-subproperty reset and all three does-not-reset exceptions together. Preserve original raw bytes/multiline dfns/ids/titles/ordered list/span property tokens; strip actual tags inertly, decode references and collapse whitespace. Whole property definition and WPT outside training, not executed. Names/values/exceptions/relationships not independent samples or fonts/designs; no browser behavior, native, vote or model proof. Prior quotation holds and unresolved feature syntax scopes remain.','knowledge_kind':'complete_original_Fonts_variant_shorthand_all_reset_scopes_and_three_exceptions_context','source_prose_rewritten':False,'source_multiline_dfns_list_order_tokens_or_conditions_repaired':False,'source_markup_property_WPT_or_instructions_executed':False,'source_reset_rules_empirically_or_browser_verified':False,'source_segments_subproperties_values_or_exceptions_are_independent_samples_or_native_fonts':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    subproperties=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],'ordinal_in_source_list':i,'source_subproperty_name_original':v,'source_name_is_not_independent_sample_or_native_font':True} for i,v in enumerate(p['source_subproperty_names_in_original_order'],1)];values=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],**v,'source_value_is_not_independent_sample_or_native_font':True} for v in p['source_value_dfns']];exceptions=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[1]['occurrence_id'],'ordinal_in_source_exception_list':i,'source_exception_property_token_original':v,'source_explicitly_says_not_reset':True,'source_exception_is_not_independent_sample_or_browser_behavior_proof':True} for i,v in enumerate(p['source_reset_exception_property_tokens_in_original_order'],1)]
    prop=p['source_property_definition'];property_metadata=[{'knowledge_sample_id':kid,**prop,'source_raw_property_definition_original':text[prop['unicode_start']:prop['unicode_end']],'property_syntax_metadata_not_original_training_prose':True}];w=p['source_WPT_metadata'];wpt=[{'knowledge_sample_id':kid,**w,'source_raw_WPT_original':text[w['unicode_start']:w['unicode_end']],'source_WPT_paths_are_provenance_not_tests_executed':True}];gaps=[{'knowledge_sample_id':kid,**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in p['excluded_between_segment_source_gaps']]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments]}];compact_markup=[{'knowledge_sample_id':kid,'event_columns':columns,'source_occurrence_event_groups_in_original_order':markup,'original_multiline_attributes_and_source_tokens_inert_not_repaired':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts font-variant shorthand reset/exception context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:two complete paragraphs associated as one inseparable unit, all seven subproperties/normal reset/none ligatures-none-other-initial/unspecified reset and all three does-not-reset exceptions retained together. Original multiline dfns/ids/titles/span tokens/list order/raw bytes preserved; tags stripped inertly, references decoded and whitespace collapsed. Whole property8fields/WPT7paths outside training, not executed; relations are source provenance, no independent samples/fonts/designs/votes or browser/empirical behavior proof inferred. Prior external quotation hold and unresolved named-feature source scope differences remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'source-subproperty-relations.jsonl':subproperties,'source-value-definition-provenance.jsonl':values,'source-reset-exception-relations.jsonl':exceptions,'source-property-metadata.jsonl':property_metadata,'source-WPT-provenance.jsonl':wpt,'excluded-source-gap-provenance.jsonl':gaps,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':2,'new_original_source_occurrences':2,'new_original_document_contexts':1,'source_subproperty_names_not_independent_samples':7,'source_normal_none_value_dfns_not_independent_samples':2,'source_reset_exception_property_tokens':3,'source_property_definition_fields_not_training':8,'source_WPT_paths_not_tests_executed':7,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_occurrence_groups_not_new_samples':len(markup),'excluded_source_whitespace_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_subproperty_value_exception_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_variant_shorthand_all_reset_conditions_and_three_exceptions_prepared','variant_shorthand_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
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
