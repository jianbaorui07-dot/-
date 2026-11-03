#!/usr/bin/env python3
"""Complete five-value palette definition and background note with every fallback and interpolation qualifier."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_color_intro as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261103-w3c-css-fonts4-palette-values-context-001-plan.json'
PLAN_SHA='220fe42fedd1032deaed621cf5250bb5d7619e6d8cfd9329706c10d57984a0e4'
OUTPUT='catalog/distilled/w3c-css-fonts4/palette-values-context-001'
REPEAT='unchanged_after_whole_five_palette_values_all_normal_light_dark_identifier_recursive_mix_background_conditions_odd_quotes_property_continuation_WPT_colour_reuse_corpus_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_palette_values.py',*prior.SCRIPTS]
ROLES=['mandatory_whole_palette_mix_function_definition_intro', 'mandatory_whole_five_value_palette_DL_normal_color_scheme_foreground_examples_light_dark_metadata_fallback_identifier_dashed_ident_recursive_one_or_more_mix_matching_indices_color_mix_percentages', 'mandatory_whole_light_dark_names_describe_background_not_palette_colors_note']
SCOPE_KEYS=('mandatory_original_segments', 'source_envelope', 'source_complete_value_DL', 'source_property_definition', 'source_grammar_metadata', 'source_WPT_blocks', 'source_inline_examples', 'source_literal_type_tokens', 'existing_color_original_manifest_references', 'existing_palette_rationale_reference', 'source_raw_odd_quote_scope')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]





LITERALS=['<<color-mix()>>','<<dashed-ident>>','<<palette-identifier>>','<<palette-mix()>>']

class InertPaletteValueMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        allowed={**{name:[[]] for name in ('dt','dd','code','strong','i')},'dfn':[[],[('type',None)]],'dl':[[('dfn-for','font-palette'),('dfn-type','value')]],'div':[[('class','example'),('id',name)] for name in ('ex-FFFF-means-color','ex-normal-is-index-0')]}
        if tag not in allowed or attrs not in allowed[tag]:raise ValueError('Only exact original inert palette DL/definition/example tags and attributes allowed')
        a=self.pos();b=a+len(self.get_starttag_text());self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[list(v) for v in attrs]})
    def handle_endtag(self,tag):
        if tag not in ('dfn','dl','div','code','strong','i'):raise ValueError('Only actual original palette ends; implicit dt/dd ends never repaired')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('No comments in active palette-value prose')
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')

def parse_rich(raw,start):
    masked=raw;mapping=[]
    for i,literal in enumerate(LITERALS):
        token='T'+str(i)+'_'+'X'*(len(literal)-3)
        if token in raw:raise ValueError('Literal type mask collision')
        masked=masked.replace(literal,token);mapping.append((token,literal))
    if re.search(r'<<[^<>]+>>',masked):raise ValueError('Only exact original literal palette types allowed')
    assert len(masked)==len(raw);parser=InertPaletteValueMarkup(raw,start);parser.feed(masked);parser.close();plain=''.join(parser.parts)
    for token,literal in mapping:plain=plain.replace(token,literal)
    return ' '.join(plain.split()),parser.events

def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete palette-values context plan required')
    p=read(plan_path);base=p['frozen_color_font_intro_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen original source scope/anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted complete color-font rationale anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(143,2196) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All143 original files2196 records/actual fixed Fonts source required')
    if type(p['palette_values_context_version'])is not int or p['palette_values_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded palette version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified palette scope/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=130:raise ValueError('All130 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact original global offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=3 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All three complete palette function/DL/background-note segments required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object|img)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique palette spans/exact heading contexts required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain source text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))









    if p['source_literal_type_tokens']!=LITERALS:raise ValueError('All four exact original literal palette types required')
    required=[['With the palette-mix() function defined as follows:'],["If the 'color-scheme' property is set to a value other than ''color-scheme/normal''',",'user-agents should select the first light or dark palette as appropriate.','Otherwise, user-agents display the color font with the default palette or default glyph colorisation.',"should take the computed value of the 'color' property into consideration",'color index 0xFFFF should be rendered according the',"usually means rendering the font with the palette in the font at index 0.",'on a light (close to white) background.','on a dark (close to black) background.','the first available palette in the font file marked this way.','If the font file format does not account for this metadata, or no palette in the font is marked this way,',"If no applicable ''@font-palette-values'' rule is present,",'<<palette-identifier>> is parsed as a <<dashed-ident>>.','be a reference to an existing palette already present in the font,','be a modification of an existing palette already present in the font,','or be an entirely new palette.','one or more palette values,','or by another <<palette-mix()>> value.','for each palette color index, between the matching color indices','recursively resolving <<palette-mix()>> functions if needed.','the rules of the <<color-mix()>> function.','Percentages are normalized according to [[css-color-5#color-mix-percent-norm]].'],["The names ''font-palette/light''' and ''font-palette/dark'' describe the background the color palette is usable on, not the colors in the color palette themselves."]]
    if any(any(v not in u[2] for v in expected) for u,expected in zip(units,required)):raise ValueError('Full normal/light/dark/identifier/one-or-more recursive-mix/background conditions and original odd quotes required')
    dl=p['source_complete_value_DL'];raw=span(dl,'source_raw_DL_sha256');members=dl['source_members_in_original_order']
    if raw!=units[1][1] or len(members)!=5 or [v['source_value_label_original'] for v in members]!=['normal','light','dark','<<palette-identifier>>','<<palette-mix()>>'] or type(dl['source_explicit_dt_dd_end_tag_count'])is not int or dl['source_explicit_dt_dd_end_tag_count']!=0 or dl['source_implicit_end_tags_repaired'] is not False:raise ValueError('Whole exact5member DL/implicit ends required')
    for i,v in enumerate(members,1):
        token=span(v,'source_raw_member_sha256')
        if type(v['source_member_ordinal'])is not int or v['source_member_ordinal']!=i or v['member_not_independent_training_sample'] is not True or not token.startswith('\t\t<dt>') or not dl['unicode_start']<=v['unicode_start']<v['unicode_end']<=dl['unicode_end']:raise ValueError('Exact complete ordered DL member source ranges required')
    env=span(p['source_envelope'],'source_raw_envelope_sha256')
    if len(env.encode())!=5523 or sum(len(u[1].encode()) for u in units)!=3418:raise ValueError('Exact3418 selected bytes/5523 envelope required')
    prop=p['source_property_definition'];rp=span(prop,'source_raw_property_definition_sha256');fields=[];cont=[]
    for i,line in enumerate(rp.splitlines(),1):
        match=re.fullmatch(r'\t([^:\t]+):([\s\S]*)',line)
        if match:fields.append({'source_field_name_original':match.group(1),'source_value_after_colon_original':match.group(2),'ordinal_line_in_original_block':i})
        elif line.startswith('\t\t'):cont.append({'ordinal_line_in_original_block':i,'source_line_original':line})
    if fields!=prop['source_property_fields_in_original_order'] or len(fields)!=8 or cont!=prop['source_unkeyed_continuation_lines_original'] or len(cont)!=1 or 'must be simplified to a single keyword or identifier if resulting palette is equivalent.' not in cont[0]['source_line_original']:raise ValueError('Whole property8fields/computed equivalence continuation required outside training')
    grammar=p['source_grammar_metadata'];rg=span(grammar,'source_raw_grammar_sha256')
    if '<l><<palette-mix()>></l>' not in rg or len(p['source_WPT_blocks'])!=2:raise ValueError('Whole inert grammar and both WPT blocks required')
    for v,count in zip(p['source_WPT_blocks'],[52,3]):
        rw=span(v,'source_raw_WPT_sha256')
        if [s.strip() for s in rw.splitlines()[1:-1]]!=v['source_WPT_paths_in_original_order'] or len(v['source_WPT_paths_in_original_order'])!=count:raise ValueError('All55 original WPT paths outside training/not executed required')
    examples=p['source_inline_examples']
    if len(examples)!=2 or [v['source_inline_example_id_original'] for v in examples]!=['ex-FFFF-means-color','ex-normal-is-index-0']:raise ValueError('Both complete inline normal-value examples required')
    for v in examples:
        token=span(v,'source_raw_example_sha256')
        if token not in raw or v['mandatory_source_segment_ordinal']!=2 or type(v['mandatory_source_segment_ordinal'])is not int or v['example_not_independent_font_native_asset_or_browser_proof'] is not True:raise ValueError('Whole inline examples linked only to normal-value context required')
    refs=p['existing_color_original_manifest_references'];ref=p['existing_palette_rationale_reference']
    if len(refs)!=6 or {v['manifest'] for v in refs}!={name for name in mfs if name.startswith('catalog/distilled/w3c-css-color4/')}:raise ValueError('Six old Color4 manifest references required')
    for v in refs:
        cm,cg=original.preceding.context.earlier.original.frozen(ROOT/v['manifest'])
        if sha((ROOT/v['manifest']).read_bytes())!=v['manifest_sha256'] or v['manifest_sha256']!=mfs[v['manifest']] or v['existing_original_knowledge_records']!=len(cg['original-knowledge.jsonl']) or type(v['existing_original_knowledge_records'])is not int or v['reference_not_new_sample_colour_palette_font_or_native_asset'] is not True:raise ValueError('Existing colour samples referenced not copied/recounted')
    om,og=original.preceding.context.earlier.original.frozen(ROOT/ref['manifest'])
    if ref['manifest'] not in mfs or sha((ROOT/ref['manifest']).read_bytes())!=ref['manifest_sha256'] or ref['knowledge_sample_id']!=og['original-knowledge.jsonl'][0]['sample_id'] or ref['existing_eight_segment_rationale_referenced_not_copied_or_recounted'] is not True:raise ValueError('Old complete palette design rationale reference required without regeneration')
    odd=p['source_raw_odd_quote_scope']
    if [odd[k] for k in ('source_color_scheme_normal_token_original','source_background_note_light_token_original')]!=["''color-scheme/normal'''","''font-palette/light'''"] or odd['source_odd_quotes_repaired_or_formal_CSS_browser_behavior_verified'] is not False:raise ValueError('Both original extra apostrophe tokens must remain unresolved without repair')
    return p,bp,notices,mfs,files,records,text,units

def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact complete palette-values output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_color_font_intro_plan_sha256':p['frozen_color_font_intro_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted palette-values handoff required')
    kid='w3c-fonts4-palette-values-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-palette-values-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible three-span original palette function-intro/full five-value DL/background-names note association. Preserve all conditional color-scheme/normal/default/foreground-color/COLR0xFFFF/usuallyCPALindex0 clauses and complete inline examples; light/dark first marked applicable-background metadata and no-format/no-mark fallback; identifier absent-rule fallback/dashed-ident/reference-modify-new note; one-or-more recursively resolved palette-mix/matching color indices/CSSColor4/color-mix/percentage-normalization references. Source extra apostrophes in normal/color-scheme and light/background tokens, implicit dt/dd ends, literals/order/raw bytes stay exact; no repair or current formal/browser behavior inference. Protect literal type tokens at original offsets; strip actual tags inertly/decode references/collapse derived whitespace. Eight property fields plus full computed-equivalence continuation, grammar and both WPT52+3path blocks raw once in four primary gaps outside training/not executed. Six old Color4 manifests and old eight-span palette rationale referenced only, not copied/regenerated/recounted. No native font/image/palette/RGB/vote/visual/model evidence inferred; prior quotes/unresolved scopes remain.','knowledge_kind':'complete_original_Fonts_five_palette_values_all_fallback_interpolation_conditions_and_background_name_note_context','source_prose_rewritten':False,'source_odd_apostrophes_implicit_tags_one_or_more_or_fallback_qualifiers_repaired':False,'source_WPT_grammar_comments_or_instructions_executed_fetched_or_rendered':False,'source_color_interpolation_or_palette_behavior_newly_empirically_visually_or_browser_verified':False,'source_DL_members_inline_examples_keywords_or_references_are_independent_samples_or_native_assets':False,'old_colour_or_palette_rationale_copied_regenerated_or_recounted':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    dl=[{'knowledge_sample_id':kid,**p['source_complete_value_DL'],'source_DL_raw_contents_kept_once_in_original_knowledge_not_duplicated_here':True}];examples=[{'knowledge_sample_id':kid,**v,'source_raw_example_kept_once_in_full_DL_not_duplicated_here':True} for v in p['source_inline_examples']];odd=[{'knowledge_sample_id':kid,**p['source_raw_odd_quote_scope']}];refs=[{'knowledge_sample_id':kid,**v} for v in p['existing_color_original_manifest_references']];rationale=[{'knowledge_sample_id':kid,**p['existing_palette_rationale_reference'],'reference_not_new_original_sample_or_native_asset':True}]
    boundaries=[p['source_envelope']['unicode_start'],*[s['unicode_end'] for s in p['mandatory_original_segments']]];ends=[*[s['unicode_start'] for s in p['mandatory_original_segments']],p['source_envelope']['unicode_end']];gaps=[]
    for i,(a,b) in enumerate(zip(boundaries,ends),1):
        raw=text[a:b];gaps.append({'primary_source_gap_ordinal':i,'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(text[:a].encode()),'utf8_byte_end':len(text[:b].encode()),'source_raw_gap_original':raw,'source_raw_gap_sha256':sha(raw.encode()),'training_prose':False,'source_grammar_WPT_and_instructions_executed_fetched_or_rendered':False})
    gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_property_continuation_grammar_and_WPT_raw_once_here':True}]
    def gap_ordinal(v):return next(g['primary_source_gap_ordinal'] for g in gaps if g['unicode_start']<=v['unicode_start']<v['unicode_end']<=g['unicode_end'])
    prop=[{'knowledge_sample_id':kid,**p['source_property_definition'],'primary_source_gap_ordinal':gap_ordinal(p['source_property_definition']),'source_raw_definition_and_continuation_only_in_primary_gap':True,'source_property_fields_not_training_prose':True}];grammar=[{'knowledge_sample_id':kid,**p['source_grammar_metadata'],'primary_source_gap_ordinal':gap_ordinal(p['source_grammar_metadata']),'source_raw_grammar_only_in_primary_gap_not_training_or_executed':True}];wpts=[{'knowledge_sample_id':kid,**v,'primary_source_gap_ordinal':gap_ordinal(v),'raw_content_duplicated_in_this_reference':False,'source_WPT_paths_are_provenance_not_tests_executed':True} for v in p['source_WPT_blocks']]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];token_columns=columns[:3]+columns[5:];dictionary=[];ordinals={};event_groups=[]
    for oid,event_rows in markup:
        references=[]
        for row in event_rows:
            token=row[:3]+row[5:];key=code(token)
            if key not in ordinals:ordinals[key]=len(dictionary)+1;dictionary.append(token)
            references.append([ordinals[key],row[3],row[4]])
        event_groups.append([oid,references])
    compact_markup=[{'knowledge_sample_id':kid,'token_dictionary_columns':token_columns,'source_token_dictionary_in_first_occurrence_order':dictionary,'event_reference_columns':['source_token_ordinal','source_unicode_start','source_unicode_end'],'source_occurrence_event_reference_groups_in_original_order':event_groups,'lossless_reconstruction_event_columns':columns,'literal_types_boolean_attributes_implicit_dt_dd_and_extra_apostrophes_not_repaired':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts five palette values and background note.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:three complete spans form one unit; full5value DL/all normal-color-scheme-default-foreground examples/first marked background palette and absent metadata fallback/identifier fallback-dashed-name-reference-modify-new/one-or-more recursive matching-index interpolation/color-mix/percentage references/background names note retained. Source extra apostrophes/implicitdt-dd/literals/raw bytes preserved without repair or formal browser proof; tags stripped inertly/references decoded/derived whitespace collapsed. Eight property fields/full computed-equivalence continuation/grammar/bothWPT55paths raw once in primary gaps outside training/not executed. Six Color4 manifests and one old full palette rationale referenced only, not regenerated/copied/recounted. No new RGB/palette/native fonts/images/votes/visual/model proof. Prior quote holds/unresolved scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'complete-source-DL-reference.jsonl':dl,'complete-source-inline-example-references.jsonl':examples,'source-odd-quote-scope.jsonl':odd,'existing-Color4-manifest-references.jsonl':refs,'existing-palette-rationale-reference.jsonl':rationale,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-property-reference.jsonl':prop,'source-grammar-reference.jsonl':grammar,'source-WPT-references.jsonl':wpts,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':3,'new_original_source_occurrences':3,'new_original_document_contexts':1,'whole_source_palette_DL_members_not_samples':5,'complete_source_inline_examples_not_samples':2,'existing_Color4_manifest_references_not_new_samples':6,'existing_palette_rationale_sample_references_not_new_samples':1,'source_property_fields_outside_training':8,'source_computed_value_continuation_lines_outside_training':1,'source_grammar_blocks_outside_training':1,'source_WPT_paths_not_tests_executed':55,'literal_original_markup_events':sum(len(u[3]) for u in units),'literal_type_syntax_tokens_in_original_body':sum(raw.count(v) for _,raw,_,_ in units for v in LITERALS),'primary_excluded_source_prefix_gap_and_suffix_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_DL_member_example_palette_RGB_font_or_reuse_samples':0}
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_five_palette_values_all_conditions_and_background_note_prepared','palette_values_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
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
