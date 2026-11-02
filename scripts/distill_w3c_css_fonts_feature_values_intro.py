#!/usr/bin/env python3
"""Whole named-feature index rationale and conditional two-font example; source inconsistencies traced."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_alternates_context as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-feature-values-intro-context-001-plan.json'
PLAN_SHA='4e84136b705f5bb25b08d17ceb531d6d76ae38b838656bfb0e61350590ba6abb'
OUTPUT='catalog/distilled/w3c-css-fonts4/feature-values-intro-context-001'
REPEAT='unchanged_after_whole_Fonts_named_feature_index_rationale_conditional_two_font_fallback_example_source_spelling_terminology_code_mapping_related_knowledge_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_feature_values_intro.py',*prior.SCRIPTS]
ROLES=['mandatory_all_multiple_glyph_idiosyncratic_index_fallback_risk_and_conditionally_defined_human_friendly_name_rationale_paragraphs','mandatory_whole_both_named_fonts_conditional_common_circled_value_example_intro','mandatory_entire_low_level_index_wrong_font_fallback_counterexample_with_literal_source_terminology_and_font_spelling_variation']
SCOPE_KEYS=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','excluded_original_suffix','source_CSS_example_block','source_original_spelling_and_terminology_context','existing_alternates_knowledge_reference')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]


class InertFeatureRationaleMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        if tag not in ('p','em','code','css','strong') or attrs:raise ValueError('Only original inert feature-rationale inline markup without attributes allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_endtag(self,tag):
        if tag not in ('p','em','code','css','strong'):raise ValueError('Only actual feature-rationale source endings allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Comments excluded from rationale prose')
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')


def parse_rich(raw,start):
    parser=InertFeatureRationaleMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact whole feature-values rationale plan required')
    p=read(plan_path);base=p['frozen_alternates_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen feature-values rationale scope/alternates anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted whole alternates closing anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(133,2186) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All133 original files2186 records/actual fixed Fonts source required')
    if type(p['feature_values_intro_context_version'])is not int or p['feature_values_intro_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded feature rationale version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_rule_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Whole qualified rationale/example scope/open rule required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=76:raise ValueError('All76 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact global rationale source offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=3 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All three complete feature rationale/example spans required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object|img)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique rationale/example spans/exact heading context required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain rationale text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))
    if units[0][1].count('\n\n')!=2 or not units[1][1].startswith('\t\t<p>') or not units[1][1].endswith('</p>'):raise ValueError('All three whole rationale paragraphs/complete example intro required')
    spell=p['source_original_spelling_and_terminology_context']
    if spell['font_name_spellings_as_distinct_original_strings']!=['Otaru Kisa','Otara Kisa','Taisho Gothic'] or spell['source_example_after_code_names_rule_as']!="''@font-feature-values''" or spell['source_inline_low_level_property_literal']!='font-feature-settings: "nalt" 1;' or any(spell[k] is not False for k in ('source_spelling_or_apparent_terminology_mismatch_silently_repaired_or_identity_joined','example_empirically_shaped_or_visual_result_verified')) or not all(v in units[2][1] for v in ('Otaru Kisa','Otara Kisa','Taisho Gothic',"using ''@font-feature-values''",'<css>font-feature-settings: "nalt" 1;</css>')):raise ValueError('Literal source spelling/terminology without repair/fuzzy join or empirical proof required')
    css=p['source_CSS_example_block'];rc=span(css,'source_raw_code_sha256')
    if css['source_example_id_original']!='ex-font-feature-values' or not rc.startswith('\t\t<pre>') or not rc.endswith('</pre>') or css['source_CSS_is_inert_provenance_not_executed_or_training_prose'] is not True:raise ValueError('Whole original inert conditional mapping CSS required')
    mappings=list(re.finditer(r'@font-feature-values ([A-Za-z ]+) \{\n\t\t\t@annotation \{ ([^}]+) \}\n\t\t\}',rc));parsed=[]
    for v in mappings:parsed.append((v.group(1),re.findall(r'([a-z-]+): ([0-9]+);',v.group(2))))
    if parsed!=[('Otaru Kisa',[('circled','1'),('black-boxed','3')]),('Taisho Gothic',[('boxed','1'),('circled','4')])]:raise ValueError('Both full original named-family annotation mappings required')
    ref=p['existing_alternates_knowledge_reference'];pm=ROOT/ref['manifest'];old,pg=original.preceding.context.earlier.original.frozen(pm)
    if sha(pm.read_bytes())!=ref['manifest_sha256'] or pg['original-knowledge.jsonl'][0]['sample_id']!=ref['knowledge_sample_id'] or ref['manifest'] not in mfs:raise ValueError('Exact prior alternates sample reference required without copying')
    env=span(p['source_envelope'],'source_raw_envelope_sha256');gaps=p['excluded_between_segment_source_gaps'];suffix=p['excluded_original_suffix'];patterns=[r'\s*<div class="example" id="ex-font-feature-values">\n',r'\s*'+re.escape(rc)+r'\s*']
    if len(gaps)!=2 or (suffix['unicode_start'],suffix['unicode_end'])!=(ss[-1]['unicode_end'],p['source_envelope']['unicode_end']) or not re.fullmatch(r'\s*</div>',span(suffix,'source_raw_gap_sha256')):raise ValueError('Exact rationale/example gaps/suffix required')
    for v,left,right,pattern in zip(gaps,ss,ss[1:],patterns):
        if (v['unicode_start'],v['unicode_end'])!=(left['unicode_end'],right['unicode_start']) or not re.fullmatch(pattern,span(v,'source_raw_gap_sha256')):raise ValueError('Exact original example wrapper/CSS/whitespace gaps required')
    if any(v['training_prose'] is not False or v['source_CSS_or_instructions_executed'] is not False for v in [*gaps,suffix]) or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(ss[0]['unicode_start'],suffix['unicode_end']) or len(env.encode())!=sum(len(u[1].encode()) for u in units)+sum(v['utf8_byte_end']-v['utf8_byte_start'] for v in [*gaps,suffix]) or len(env.encode())!=p['preflight_not_yet_materialized']['source_envelope_bytes']:raise ValueError('Whole rationale/example UTF8 envelope must exactly partition')
    return p,bp,notices,mfs,files,records,text,units,parsed


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units,parsed=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact feature rationale/example output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_alternates_plan_sha256':p['frozen_alternates_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted feature rationale handoff required')
    kid='w3c-fonts4-feature-rationale-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-feature-rationale-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector,'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible three-span rationale/example association, not a continuous quotation or full named-feature rule. Keep all three multiple-glyph/index-idiosyncrasy/fallback-risk/conditional-friendly-name rationale paragraphs, whole conditional example intro and complete wrong-font counterexample. Source original Otaru/Otara and apparent rule-name-versus-inline-property wording retained without repair, fuzzy joining or inferred visual proof. Strip inline tags inertly (including source css/code), decode references and collapse whitespace; full CSS and exact wrapper/gaps outside training. Source mappings parsed only as inert metadata, not executed or counted as fonts/designs/new samples. Prior alternates knowledge referenced rather than copied; later syntax/range differences and external quotation holds remain open.','knowledge_kind':'complete_original_Fonts_named_feature_index_rationale_conditional_two_font_fallback_and_literal_source_inconsistency_context','source_prose_rewritten':False,'source_markup_inline_CSS_code_links_or_instructions_executed':False,'source_spelling_terminology_repaired_or_font_identity_fuzzy_joined':False,'example_empirically_shaped_rendered_or_visual_outcomes_verified':False,'source_segments_paragraphs_mappings_or_font_names_are_independent_samples_or_assets':False,'prior_alternates_sample_copied_or_recounted':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chain_original':units[0][0]['section_heading_chain_original'],'full_source_selectors_retained_in_accepted_plan':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_named_feature_rule_Fonts_document_or_continuous_task_completed':False}]
    spellings=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[2]['occurrence_id'],**p['source_original_spelling_and_terminology_context'],'font_name_variation_is_not_new_canonical_font_identity_evidence':True}];v=p['source_CSS_example_block'];css=[{'knowledge_sample_id':kid,**v,'source_raw_CSS_original':text[v['unicode_start']:v['unicode_end']]}];mappings=[{'knowledge_sample_id':kid,'source_CSS_example_selector':v,'source_font_family_name_original':family,'source_feature_block_name_original':'annotation','source_declaration_name_original':name,'source_index_integer_token_original':index,'source_mapping_is_inert_example_metadata_not_independent_sample_or_native_font':True} for family,items in parsed for name,index in items]
    refs=[{'knowledge_sample_id':kid,**p['existing_alternates_knowledge_reference'],'reference_not_new_independent_sample_or_design':True}];gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in [*p['excluded_between_segment_source_gaps'],p['excluded_original_suffix']]];gc=list(gaps[0]);compact_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps]}];sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments]}];compact_markup=[{'knowledge_sample_id':kid,'event_columns':columns,'source_occurrence_event_groups_in_original_order':markup,'original_inline_css_and_code_tags_inert_not_executed':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts named-feature index rationale/example context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: three spans associated as one inseparable unit, all rationale conditions/whole example intro/full wrong-font counterexample retained. Source Otaru/Otara spelling and apparent terminology mismatch not repaired or fuzzy joined. Inline css/code tags inertly stripped, references decoded and whitespace collapsed; no shaping/rendering/visual or formal correctness proof inferred. Whole CSS and exact gaps outside training, four lexical source mappings metadata only, not native fonts/designs/samples or executed code. Prior alternates sample referenced, not copied; later syntax/range scope differences and prior external quotation hold remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_rationale_and_example_prose':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'source-original-spelling-terminology-context.jsonl':spellings,'source-CSS-example-provenance.jsonl':css,'source-inert-family-name-index-mappings.jsonl':mappings,'existing-alternates-knowledge-reference.jsonl':refs,'compact-literal-markup-provenance.jsonl':compact_markup,'excluded-source-gap-provenance.jsonl':compact_gaps,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':3,'new_original_source_occurrences':3,'new_original_document_contexts':1,'complete_original_rationale_paragraphs_not_samples':3,'whole_source_CSS_code_blocks_outside_training':1,'inert_source_family_name_index_mapping_relations_not_samples_or_fonts':4,'existing_alternates_knowledge_references_not_new_samples':1,'source_spelling_terminology_contexts_not_repaired':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_occurrence_groups_not_new_samples':len(markup),'excluded_example_wrapper_CSS_gap_and_suffix_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_paragraph_mapping_font_name_example_or_reference_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_named_feature_index_rationale_two_font_fallback_example_and_source_spelling_context_prepared','feature_values_intro_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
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
