#!/usr/bin/env python3
"""Independent literal-type/nested family definitions/classifications/CSS-WPT source audit."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

import validate_w3c_css_fonts_missing_weight as prior
import validate_w3c_css_text_original as text_source
import validate_w3c_css_text_source_association as heading_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-fonts4-family-definition-context-001-plan.json'
PLAN_SHA='6b9c44fd002d5bb6cfd236387a5fd3ce3480acd7b243fb5bad23001ba619132d'
TYPE_PATTERN=r'<<(?:font-family-name|generic-font-family|system-font-family-name)>>'
ROLES=['mandatory_complete_original_conditional_fallback_example_prose','mandatory_original_three_name_types_only_two_usable_font_family_intro','mandatory_whole_original_family_name_member_and_local_or_web_font_note','mandatory_whole_original_generic_family_member_three_classes_robustness_specificity_and_unquoted_keyword_conditions','mandatory_whole_original_system_family_constraints_and_all_six_nested_UI_font_definitions']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)


def independent_rich(raw,start):
    allowed={'dt':[[]],'dd':[[]],'dfn':[[],[['id','font-family-name-value']],[['id','system-font-family-name-value']]],'em':[[]],'dl':[[['dfn-type','value'],['dfn-for','font']]]};parts=[];events=[];pos=0
    for match in re.finditer(TYPE_PATTERN+r'|<[^>]*>|[^<]+|<',raw):
        assert match.start()==pos;pos=match.end();token=match.group()
        if re.fullmatch(TYPE_PATTERN,token):parts.append(token);continue
        if not token.startswith('<'):parts.append(html.unescape(token));continue
        tag=re.fullmatch(r'<(/?)([a-z]+)([^>]*)>',token);assert tag;closing,name,rest=tag.groups();attrs=[]
        if closing:assert name in ('dfn','em','dl') and not rest
        else:
            restpos=0
            for att in re.finditer(r'\s+([\w-]+)=(?:"([^"]*)"|([^\s>]+))',rest):
                assert att.start()==restpos;restpos=att.end();attrs.append([att.group(1),html.unescape(att.group(2) if att.group(2)is not None else att.group(3))])
            assert restpos==len(rest) and name in allowed and attrs in allowed[name]
        events.append({'event_kind':'end_tag' if closing else 'start_tag','tag_original':name,'source_token_original':token,'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':attrs})
    assert pos==len(raw);return ' '.join(''.join(parts).split()),events


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='complete_original_Fonts_family_name_types_generic_classes_system_definitions_literal_grammar_inert_example_and_WPT_quarantine_prepared' and type(m['family_definition_context_version'])is int and m['family_definition_context_version']==1 and m['training_prose_payload_files']==['original-knowledge.jsonl']
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','mandatory-segment-relations.jsonl','literal-type-grammar-context.jsonl','generic-family-classifications.jsonl','system-font-definition-members.jsonl','inert-CSS-example-context.jsonl','compact-literal-markup-provenance.jsonl','excluded-source-gap-provenance.jsonl','related-existing-source-reference.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_missing_weight_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_missing_weight_plan','frozen_missing_weight_plan_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    anchor=p['execution_anchor_manifest'];av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);base=p['frozen_missing_weight_plan'];mp=read(ROOT/base['path']);wp=read(ROOT/mp['frozen_weight_definition_plan']['path']);bp=read(ROOT/wp['frozen_original_increment_plan']['path']);assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256']
    assert set(fp['scripts'])=={'distill_w3c_css_fonts_family_context.py',*am['input_fingerprint']['scripts']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    corpus=read(ROOT/bp['frozen_original_knowledge_scope']['path']);files=dict(corpus['files']);assert len(files)==122 and corpus['original_knowledge_records']==2173;mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[anchor['path']]=anchor['sha256'];covered=[]
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;old,og=grid.preceding.frozen(path);e=next(e for e in old['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];descs=[v for v in read(oldmf)['outputs'] if v['path']==path.name];assert len(descs)==1 and all(descs[0][k]==e[k] for k in ('bytes','sha256'));values=FIRST.checked_jsonl(path,e);records+=len(values)
        for row in values:known.update(sha(v.encode()) for v in FIRST.strings(row))
    assert mfs==fp['accepted_original_manifests'] and len(files)==m['frozen_prior_original_knowledge_files_checked']==125 and records==m['frozen_prior_original_knowledge_records_checked']==2178 and len(covered)==24
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();e=p['source_document'];assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha'])
    q=read(ROOT/p['source_scope_qualification']['path']);keys=('mandatory_original_segments','source_envelope','excluded_leading_original_example_code_prefix','excluded_between_segment_source_gaps','excluded_trailing_original_WPT_and_actual_closures','source_literal_type_grammar_tokens','source_generic_family_classification_members','source_nested_system_font_definition_members','source_inert_CSS_example_metadata','related_existing_family_selection_reference');assert all(q[k]==p[k] for k in keys) and q['whole_document_or_continuous_task_completed'] is False and q['remaining_reviewed_local_cases_held_not_materialized']==[];oq=read(ROOT/mp['source_scope_qualification']['path']);assert q['resolved_original_held_case']==oq['remaining_reviewed_cases_held_not_materialized'][0]
    allblocks={};pos=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):allblocks[pos,pos+len(part)]=part
        pos+=len(part)
    assert pos==len(text);ss=p['mandatory_original_segments'];assert len(ss)==5 and [s['role_in_association'] for s in ss]==ROLES;units=[];seen=set();last=-1
    def span(s,a,b,key):
        assert type(a)is type(b)is int and a<b and sha(text[a:b].encode())==s[key] and (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line'])
    for i,s in enumerate(ss):
        a,b=s['unicode_start'],s['unicode_end'];span(s,a,b,'source_raw_segment_sha256');assert last<a and not any(lo<b and a<hi for lo,hi in covered);last=b;raw=text[a:b];assert not re.search(r'<!--|<(script|style|pre|wpt|img|figure|div)\b',raw,re.I) and heading_source.independent_heading_chain(text,a)==s['section_heading_chain_original'] and s['section_informative_marker_original'] is None
        if i<2:
            plain,events=text_source.independent_unit(raw,a)
            if i==1:assert (a,b) in allblocks
            else:assert any(lo==a and text[b:hi]=='\n\t</div>' for lo,hi in allblocks)
        else:plain,events=independent_rich(raw,a)
        rh,dh=sha(raw.encode()),sha(plain.encode());assert rh not in known and dh not in known and rh not in seen and dh not in seen;seen.update((rh,dh));units.append((s,raw,plain,events))
    assert all(v in units[0][2] for v in ('If Helvetica is available, it will be used when rendering.','If neither Helvetica nor Verdana is present',"generic font-family ''sans-serif'' font will be used.")) and units[1][2]=='There are three types of font family names, two of which may be used with this property:'
    assert all(v in units[2][2] for v in ('<<font-family-name>>','Helvetica or Verdana in the previous example','locally-instaled font','might be a web font.'))
    assert all(v in units[3][2] for v in ('one or more locally-installed fonts','as a fallback','all Unicode characters and will always match','all Unicode characters but may not match','writing-system specific','only apply to a subset of Unicode characters','generic(fangsong)','append a generic font family as a last alternative','more specific generic font family, if applicable','cannot be quoted','otherwise they are interpreted as a <<font-family-name>>'))
    assert all(v in units[4][2] for v in ("may not be used with the ''font-family'' property","can be used with the ''font'' shorthand",'caption','icon','menu','message-box','small-caption','status-bar'))
    # Recover outer source members independently from their unique source tag markers.
    outer=[]
    for pattern in [r'^[\t ]*<dt><dfn id="font-family-name-value">',r'^[\t ]*<dt><<generic-font-family>>',r'^[\t ]*<dt><dfn id="system-font-family-name-value">']:
        found=list(re.finditer(pattern,text,re.M));assert len(found)==1;outer.append(found[0].start())
    assert outer==[ss[i]['unicode_start'] for i in (2,3,4)]
    for i in (2,3):assert text[ss[i]['unicode_end']:ss[i+1]['unicode_start']].isspace() and not text[ss[i]['unicode_end']-1].isspace()
    grammar=p['source_literal_type_grammar_tokens'];observed=[]
    for i,(s,raw,_,events) in enumerate(units,1):
        for token in re.finditer(TYPE_PATTERN,raw):observed.append((i,s['unicode_start']+token.start(),s['unicode_start']+token.end(),token.group()))
        assert not any(re.search(TYPE_PATTERN,e['source_token_original']) for e in events)
    assert len(grammar)==len(observed)==7
    for ordinal,(entry,(i,a,b,token)) in enumerate(zip(grammar,observed),1):span(entry,a,b,'source_raw_type_token_sha256');assert (entry['ordinal_in_original_source'],entry['mandatory_segment_ordinal'],entry['source_literal_type_token_original'])==(ordinal,i,token) and entry['literal_Bikeshed_type_is_not_HTML_or_executed_code'] is True
    classes=p['source_generic_family_classification_members'];raw=units[3][1];a=ss[3]['unicode_start'];found=list(re.finditer(r'^\t{3}([123])\.[\t ]+[^\n]+(?:\n(?!\n)[^\n]+)*',raw,re.M));assert len(found)==len(classes)==3
    for entry,match in zip(classes,found):span(entry,a+match.start(),a+match.end(),'source_raw_classification_member_sha256');assert entry['source_raw_classification_member_original']==match.group() and entry['ordinal_in_original_numbered_classification']==int(match.group(1)) and entry['classification_order_is_not_a_procedure_or_independent_sample'] is True
    ui=p['source_nested_system_font_definition_members'];raw=units[4][1];a=ss[4]['unicode_start'];nested=raw.index('<dl dfn-type=value dfn-for=font>');found=list(re.finditer(r'<dt><dfn>([^<]+)</dfn>\n\t{4}<dd>',raw[nested:]));assert len(found)==len(ui)==6 and [v.group(1) for v in found]==['caption','icon','menu','message-box','small-caption','status-bar'] and raw.endswith('</dl>')
    for i,(entry,match) in enumerate(zip(ui,found),1):
        lo=a+nested+match.start();hi=a+nested+(found[i].start() if i<len(found) else raw[nested:].index('</dl>'));span(entry,lo,hi,'source_raw_definition_sha256');assert entry['source_raw_definition_original']==text[lo:hi] and (entry['ordinal_in_original_system_font_definition_list'],entry['source_value_original'])==(i,match.group(1)) and entry['source_dfn_id_original'] is None and entry['implicit_dt_dd_endings_not_inserted'] is True and entry['source_value_is_not_a_new_native_font_or_human_vote'] is True
    env=p['source_envelope'];ea,eb=env['unicode_start'],env['unicode_end'];span(env,ea,eb,'source_raw_envelope_sha256');prefix=p['excluded_leading_original_example_code_prefix'];tail=p['excluded_trailing_original_WPT_and_actual_closures'];gaps=p['excluded_between_segment_source_gaps'];assert len(gaps)==4
    cssmeta=p['source_inert_CSS_example_metadata'];sel=cssmeta['selector'];ca,cb=sel['unicode_start'],sel['unicode_end'];span(sel,ca,cb,'source_raw_CSS_example_sha256');rawcss=text[ca:cb];assert rawcss==cssmeta['source_raw_pre_example_original'] and re.fullmatch(r'<pre>\s*body \{\s*font-family: Helvetica, Verdana, sans-serif;\s*\}\s*</pre>',rawcss) and cssmeta['source_CSS_is_original_inert_document_data_not_executed_or_new_model_target'] is True
    assert (prefix['unicode_start'],prefix['unicode_end'])==(ea,ss[0]['unicode_start']);span(prefix,ea,ss[0]['unicode_start'],'source_raw_gap_sha256');assert re.fullmatch(r'\s*<div class="example" id="ex-font-list">\s*'+re.escape(rawcss)+r'\s*',text[ea:ss[0]['unicode_start']]) and prefix['training_prose'] is False and prefix['source_CSS_executed_or_rendered'] is False
    assert (tail['unicode_start'],tail['unicode_end'])==(ss[-1]['unicode_end'],eb);span(tail,ss[-1]['unicode_end'],eb,'source_raw_gap_sha256');assert re.fullmatch(r'\s*<wpt>\s*system-fonts-serialization\.tentative\.html\s*</wpt>\s*</dd>\s*</dl>',text[ss[-1]['unicode_end']:eb]) and tail['training_prose'] is False and tail['source_WPT_executed_or_promoted_to_active_knowledge'] is False
    for i,(gap,left,right) in enumerate(zip(gaps,ss,ss[1:])):
        a,b=left['unicode_end'],right['unicode_start'];assert (gap['unicode_start'],gap['unicode_end'])==(a,b);span(gap,a,b,'source_raw_gap_sha256');assert gap['training_prose'] is False and gap['source_code_style_tests_or_instructions_executed'] is False;assert text[a:b].strip()==('</div>' if i==0 else '<dl>' if i==1 else '')
    assert len(text[ea:eb].encode())==sum(len(raw.encode()) for _,raw,_,_ in units)+sum(entry['utf8_byte_end']-entry['utf8_byte_start'] for entry in [prefix,*gaps,tail])==p['preflight_not_yet_materialized']['source_envelope_bytes']
    ref=p['related_existing_family_selection_reference'];rm,rg=grid.preceding.frozen(ROOT/ref['manifest']);assert sha((ROOT/ref['manifest']).read_bytes())==ref['manifest_sha256'] and ref['copied_or_recounted_as_new_knowledge'] is False;matches=[r for r in rg['original-knowledge.jsonl'] if r['sample_id']==ref['original_knowledge_sample_id']];assert len(matches)==1 and 'This property specifies a prioritized list of font family names' in matches[0]['derived_plain_text']
    notices={name:(ROOT/e['cache']/e['git_blob_sha']).read_bytes() for name,e in bp['shared_git_document_licence_evidence'].items()};assert b'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    # Static schemas are projected from independently parsed original source and complete nested context.
    kid='w3c-fonts4-family-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-family-occurrence-'+digest([kid,i,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_bytes_or_whitespace_rewritten':False});segments.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False})
        if events:markup.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'event_columns':columns,'source_literal_event_rows':[[event[key] for key in columns] for event in events],'literal_types_have_not_become_HTML_events':True,'implicit_or_explicit_original_endings_or_DOM_scope_inferred':False,'source_code_style_tests_or_instructions_executed':False})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'derived_plain_text':' '.join('['+s['role_in_association']+'] '+plain for s,_,plain,_ in units),'plaintext_transformation':'One complete source association with five labelled original active spans, not a continuous literal quotation. Seven literal Bikeshed type occurrences protected as text before inert markup parsing with global source positions restored. Character references decoded and whitespace collapsed; original typo, full type/usage restrictions, three generic classifications, fallback/specificity/quoting conditions, six system-font definitions/null IDs and all original endings retained. Whole CSS example and WPT/structural gaps are separately traced inert provenance, not executed, rendered or generated as model targets.','knowledge_kind':'complete_original_family_name_three_types_generic_classes_system_font_definitions_and_inert_fallback_example_context','source_prose_rewritten':False,'literal_Bikeshed_types_interpreted_as_HTML_or_executed_code':False,'source_CSS_or_WPT_executed_or_rendered':False,'source_CSS_example_is_new_synthetic_model_target':False,'source_classification_order_is_a_procedure':False,'source_types_UI_values_or_generic_classes_are_new_native_fonts':False,'original_typo_or_null_definition_ids_normalized':False,'source_segments_types_classes_UI_definitions_or_tokens_are_independent_samples':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'current_system_fonts_or_rendering_verified':False}]
    contexts=[{'knowledge_sample_id':kid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'segment_heading_chains_original':[s['section_heading_chain_original'] for s,_,_,_ in units],'source_envelope_original':p['source_envelope'],'explicit_outer_system_dd_end_tag_is_in_trailing_provenance':True,'original_implicit_and_explicit_endings_preserved_without_DOM_inference':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    grammar=[{'knowledge_sample_id':kid,'source_literal_type_grammar_tokens':p['source_literal_type_grammar_tokens'],'tokens_are_independent_training_samples_or_HTML_elements':False}]
    classifications=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[3]['occurrence_id'],'source_generic_family_classification_members':p['source_generic_family_classification_members'],'classification_is_source_taxonomy_not_a_procedure_or_new_preferences':True}]
    ui=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[4]['occurrence_id'],'source_nested_system_font_definition_members':p['source_nested_system_font_definition_members'],'source_font_shorthand_values_are_not_new_native_font_families':True}]
    css=[{'knowledge_sample_id':kid,**p['source_inert_CSS_example_metadata'],'source_example_is_independent_training_sample_or_new_model_target':False,'source_CSS_or_system_font_selection_executed':False}]
    exclusions=[p['excluded_leading_original_example_code_prefix'],*p['excluded_between_segment_source_gaps'],p['excluded_trailing_original_WPT_and_actual_closures']];gaps=[{'knowledge_sample_id':kid,**gap,'source_raw_gap_original':text[gap['unicode_start']:gap['unicode_end']]} for gap in exclusions]
    ref=p['related_existing_family_selection_reference'];refs=[{'knowledge_sample_id':kid,**ref,'reference_is_independent_new_sample_or_human_vote':False}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts family-name source context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: whole conditional fallback prose, three-name-type/two-usable condition and all three complete outer definitions associated with three generic classes and six system-font definitions. Literal type grammar, original typo/null IDs/order/implicit and explicit endings retained without DOM inference. Complete CSS example, WPT and structural delimiters are inert provenance only, not source execution/rendering or newly generated model targets. Source type/classification/UI values are not newly collected fonts or human preferences. Existing family-selection passage linked without copy/recount. Only standalone repository notice line-end whitespace normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_document_and_embedded_example_text':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':segments,'literal-type-grammar-context.jsonl':grammar,'generic-family-classifications.jsonl':classifications,'system-font-definition-members.jsonl':ui,'inert-CSS-example-context.jsonl':css,'compact-literal-markup-provenance.jsonl':markup,'excluded-source-gap-provenance.jsonl':gaps,'related-existing-source-reference.jsonl':refs,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':5,'new_original_source_occurrences':5,'new_original_document_contexts':1,'source_outer_family_name_types_not_native_fonts':3,'source_generic_classification_members_not_procedural_samples':3,'source_nested_system_font_value_definitions_not_native_fonts':6,'source_literal_type_grammar_occurrences_not_HTML':7,'inert_original_CSS_example_metadata_blocks_not_executed_or_training_targets':1,'excluded_complete_original_WPT_blocks_not_training':1,'existing_family_selection_references_not_new_samples':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_groups_not_new_samples':len(markup),'excluded_prefix_between_and_trailing_source_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_type_class_UI_value_code_WPT_or_reference_samples':0}
    expected={**groups,'LICENSE-NOTICE.txt':notice};assert all(code(g[k])==code(v) for k,v in expected.items()) and code(m['counts'])==code(counts)
    assert m['whole_Fonts_document_or_continuous_task_completed'] is False and m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']==m['human_visual_review']=='not_performed'
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_complete_original_Fonts_family_types_generic_classes_system_values_literal_grammar_CSS_WPT_quarantine_full_corpus_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'three_name_types_only_two_usable_with_font_family_condition_preserved':True,'all_generic_coverage_match_fallback_specificity_and_quote_conditions_mandatory':True,'system_values_restricted_to_font_shorthand_all_six_definitions_null_ids_preserved':True,'seven_literal_types_original_typo_and_all_actual_endings_not_normalized_or_inferred':True,'whole_CSS_and_WPT_outside_sole_training_prose_not_executed':True,'whole_envelope_exact_source_partition_existing_family_passage_not_recounted':True,'reviewed_local_held_empty_not_whole_document_or_task_complete':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_fonts_missing_weight.py':sha((ROOT/'scripts/validate_w3c_css_fonts_missing_weight.py').read_bytes()),**av['independent_helper_fingerprints']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(v,ensure_ascii=False))
