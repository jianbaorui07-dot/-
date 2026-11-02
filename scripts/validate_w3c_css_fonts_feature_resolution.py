#!/usr/bin/env python3
"""Independent complete default and thirteen-step resolution algorithm with all source qualifications."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

import validate_w3c_css_fonts_feature_settings_rules as prior
import validate_w3c_css_text_source_association as heading_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-fonts4-feature-resolution-context-001-plan.json'
PLAN_SHA='c9669290f39e4de89081861a9bf5933d8daa1a70dad4c38a284a1a2e7d998317'
ROLES=['mandatory_whole_union_resolution_intro_all_property_descriptor_inputs_and_applied_on_top_of_layout_engine_defaults', 'mandatory_complete_default_features_for_script_writing_mode_all_required_lists_normal_and_explicit_author_override_scope', 'mandatory_entire_Arabic_Mongolian_Devanagari_and_upright_vertical_vert_additional_feature_scope', 'mandatory_whole_ascending_precedence_intro_and_all13_ordered_steps_all_font_matching_clamps_named_instance_conditions_and_source_comments', 'mandatory_both_entire_summary_override_and_duplicate_last_value_no_support_no_fallback_no_synthesis_except_specific_properties_paragraphs']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)














def independent_rich(raw,start):
    parts=[];events=[];pos=0
    allowed={'span':[[('class','tag')],[('id','apply-font-matching-variations')]],'css':[[]],'a':[[('href',v)] for v in ('https://www.microsoft.com/typography/otfntdev/arabicot/features.aspx','https://www.microsoft.com/typography/otfntdev/mongolot/features.htm','https://www.microsoft.com/typography/otfntdev/devanot/features.aspx','#font-style-matching')]}
    for match in re.finditer(r'<!--[\s\S]*?-->|<(?:"[^"]*"|[^>"])*>|[^<]+|<',raw):
        assert match.start()==pos;pos=match.end();token=match.group()
        if token.startswith('<!--'):
            assert token in ("<!-- other CSS props override 'font-variant' but not 'font-feature-settings' -->",'<!-- http://lists.w3.org/Archives/Public/www-style/2013Aug/0110.html -->');events.append({'event_kind':'inactive_comment','tag_original':None,'source_token_original':token,'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':[]});continue
        if not token.startswith('<'):parts.append(html.unescape(token));continue
        tag=re.fullmatch(r'<(/?)(span|css|a)((?:"[^"]*"|[^>"])*?)>',token);assert tag;closing,name,attributes=tag.groups();attrs=[]
        if closing:assert not attributes
        else:
            end=0
            for a in re.finditer(r'\s+([a-z-]+)="([^"]*)"',attributes):assert a.start()==end;end=a.end();attrs.append((a.group(1),html.unescape(a.group(2))))
            assert end==len(attributes) and attrs in allowed[name]
        events.append({'event_kind':'end_tag' if closing else 'start_tag','tag_original':name,'source_token_original':token,'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':[list(v) for v in attrs]})
    assert pos==len(raw);return ' '.join(''.join(parts).split()),events


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='complete_original_Fonts_feature_variation_defaults_all13_precedence_steps_and_resolution_conditions_prepared' and type(m['feature_resolution_context_version'])is int and m['feature_resolution_context_version']==1 and m['training_prose_payload_files']==['original-knowledge.jsonl']
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','mandatory-segment-relations.jsonl','ordered-precedence-step-relations.jsonl','inactive-algorithm-comment-references.jsonl','primary-excluded-source-gaps.jsonl','source-primary-block-reference-index.jsonl','compact-literal-markup-provenance.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_feature_settings_rules_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_feature_settings_rules_plan','frozen_feature_settings_rules_plan_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    anchor=p['execution_anchor_manifest'];av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);base=p['frozen_feature_settings_rules_plan'];assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256'];bp=read(ROOT/base['path'])
    for _ in range(64):
        if 'shared_git_document_licence_evidence' in bp:break
        links=[v for k,v in bp.items() if k.startswith('frozen_') and k.endswith('_plan')];assert len(links)==1;e=links[0];assert sha((ROOT/e['path']).read_bytes())==e['sha256'];bp=read(ROOT/e['path'])
    assert 'shared_git_document_licence_evidence' in bp and set(fp['scripts'])=={'distill_w3c_css_fonts_feature_resolution.py',*am['input_fingerprint']['scripts']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    assert type(p['feature_resolution_context_version'])is int and p['feature_resolution_context_version']==1 and (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(0,65536,6442450944,8589934592)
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
    assert mfs==fp['accepted_original_manifests'] and len(files)==m['frozen_prior_original_knowledge_files_checked']==139 and records==m['frozen_prior_original_knowledge_records_checked']==2192 and len(covered)==110
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();e=p['source_document'];assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha'])
    q=read(ROOT/p['source_scope_qualification']['path']);keys=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','source_ordered_precedence_steps','source_inactive_algorithm_comment_selectors','source_primary_banner_comment_selectors','source_WPT_metadata_selectors');assert all(q[k]==p[k] for k in keys) and q['whole_Fonts_document_or_continuous_task_completed'] is False and q['source_document']==p['source_document']
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and a<b and sha(text[a:b].encode())==s[key] and (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']);return text[a:b]






    lo=text.index('<h2 id="font-feature-variation-resolution">');hi=text.index('<h3 id="feature-precedence-examples">',lo);lines=text.splitlines(keepends=True);offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    def independent_lines(first,last):return offsets[first-1],offsets[last]-1
    ranges=[(7070,7077),(7093,7107),(7116,7122),(7138,7201),(7210,7221)];ss=p['mandatory_original_segments'];assert len(ss)==5 and [s['role_in_association'] for s in ss]==ROLES and [(v['unicode_start'],v['unicode_end']) for v in ss]==[independent_lines(*v) for v in ranges];units=[];seen=set();last=-1
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256');assert lo<=a<b<=hi and last<a and not any(x<b and a<y for x,y in covered) and not re.search(r'<(script|style|pre|wpt|object|img)\b',raw,re.I) and heading_source.independent_heading_chain(text,a)==s['section_heading_chain_original'] and s['section_informative_marker_original'] is None;last=b;plain,events=independent_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode());assert rh not in known and dh not in known and rh not in seen and dh not in seen;seen.update((rh,dh));units.append((s,raw,plain,events))
    required=[['font features and variations can be enabled in a variety of ways','Features defined via CSS properties are applied on top of layout engine default features.'],['user agents must enable the default features','for a given script and writing mode.','Required ligatures, common ligatures and contextual forms must be enabled by default','rlig, liga, clig, calt','locl','ccmp, mark, mkmk','These features must always be enabled, even when','Individual features are only disabled when explicitly overridden by the author'],['Arabic','Mongolian','Devanagari','For upright text within vertical text runs, vertical alternates','vert','must be enabled.'],['ascending order of precedence.','used to construct a combined list of font features that affect a given text run.'],['General property settings override the settings in',"low-level font feature settings override 'font-variant!!property' property settings.",'the last value is used.','When a font lacks support for a given underlying font feature, text is simply rendered as if that font feature was not enabled;','font fallback does not occur','no attempt is made to synthesize the feature except where explicitly defined for specific properties.']]
    for unit,conditions in zip(units,required):assert all(v in unit[2] for v in conditions)
    step_ranges=[(7143,7144),(7146,7162),(7164,7164),(7166,7167),(7169,7175),(7177,7178),(7180,7181),(7183,7183),(7185,7185),(7187,7192),(7194,7196),(7198,7199),(7201,7201)];steps=p['source_ordered_precedence_steps'];assert len(steps)==13 and [(v['unicode_start'],v['unicode_end']) for v in steps]==[independent_lines(*v) for v in step_ranges]
    step_text=[]
    for i,v in enumerate(steps,1):
        raw=span(v,'source_raw_step_sha256');assert type(v['source_step_ordinal'])is int and v['source_step_ordinal']==i and raw.startswith('\t'+str(i)+'. ') and raw in units[3][1] and v['source_step_is_independent_training_sample'] is False;step_text.append(independent_rich(raw,v['unicode_start'])[0])
    requirements=[['Font features enabled by default','features required for a given script.'],["'font-weight!!property'","'font-width!!property'","'font-style!!property'",'closest matching value','at most one value','both "ital" and "slnt" values must not be set together.',"If the selected font is defined in an ''@font-face'' rule",'should be clamped','should be clamped (possibly again)','supported by the font.'],['inherited value of lang/xml:lang'],["If the font is defined via an ''@font-face'' rule","'font-language-override!!descriptor'"],['at least one valid',"'@font-face/font-named-instance'",'with a value other than',"'font-named-instance/none'",'loaded font resource includes a named instance','[[#localized-name-matching]]','all the variation values represented by that named instance','These values are clamped to the values that are supported by the font.'],["'font-variation-settings!!descriptor'"],["'font-feature-settings!!descriptor'"],["'font-language-override!!property'"],["'font-optical-sizing!!property'"],["'font-variant!!property'","'font-kerning!!property'"],["properties other than 'font-variant!!property' or 'font-feature-settings!!property'","non-default value for the 'letter-spacing' property disables optional ligatures."],["'font-variation-settings!!property'",'should be clamped to the values that are supported by the font.'],["'font-feature-settings!!property'"]]
    for raw,conditions in zip(step_text,requirements):assert all(v in raw for v in conditions)
    comments=p['source_inactive_algorithm_comment_selectors'];assert len(comments)==2
    for v in comments:
        raw=span(v,'source_raw_comment_sha256');assert v['source_association_segment_ordinal']==4 and v['inactive_source_comment_not_training_prose_or_instructions'] is True and raw in units[3][1]
    assert 'other CSS props override' not in units[3][2] and '2013Aug/0110.html' not in units[3][2]
    env=span(p['source_envelope'],'source_raw_envelope_sha256');gaps=p['excluded_between_segment_source_gaps'];assert len(gaps)==4
    for v,left,right in zip(gaps,ss,ss[1:]):assert (v['unicode_start'],v['unicode_end'])==(left['unicode_end'],right['unicode_start'])
    raw_gaps=[span(v,'source_raw_gap_sha256') for v in gaps];assert (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])==(ss[0]['unicode_start'],ss[-1]['unicode_end']) and all(v['training_prose'] is False and v['source_WPT_links_or_instructions_executed_or_fetched'] is False for v in gaps) and len(env.encode())==sum(len(u[1].encode()) for u in units)+sum(len(v.encode()) for v in raw_gaps)==8396 and sum(len(u[1].encode()) for u in units)==6229
    wpts=p['source_WPT_metadata_selectors'];banners=p['source_primary_banner_comment_selectors'];assert len(wpts)==len(banners)==2 and [v['primary_source_gap_ordinal'] for v in wpts]==[2,4]
    for v in wpts:
        raw=span(v,'source_raw_WPT_sha256');assert [line.strip() for line in raw.splitlines()[1:-1]]==v['source_WPT_paths_in_original_order'] and len(v['source_WPT_paths_in_original_order'])==4
    for v in banners:assert span(v,'source_raw_comment_sha256').startswith('<!-- Big Text:') and v['inactive_banner_not_training_prose_or_instructions'] is True
    assert [v['primary_source_gap_ordinal'] for v in banners]==[1,3]
    for v in [*wpts,*banners]:
        ordinal=v['primary_source_gap_ordinal'];assert type(ordinal)is int and 1<=ordinal<=4 and gaps[ordinal-1]['unicode_start']<=v['unicode_start']<v['unicode_end']<=gaps[ordinal-1]['unicode_end']
    notices={name:(ROOT/e['cache']/e['git_blob_sha']).read_bytes() for name,e in bp['shared_git_document_licence_evidence'].items()};assert b'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    kid='w3c-fonts4-feature-resolution-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-feature-resolution-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible five-span resolution association: whole union/default-layer intro, complete default and complex-script/upright-vertical scope, all13 ascending precedence steps with all font-selection/at-most-one ital-slnt/clamps/named-instance qualifications and both whole final override/last-value/no-support-no-fallback/no-synthesis-except-defined-properties paragraphs. Preserve source order/modals/raw bytes/links and exact source glyph claims, not simulated browser behavior or formal reconciliation. Strip tags inertly, decode references and collapse whitespace; two algorithm comments raw retained but not active plaintext. Two banners and WPT2blocks8paths stored once in exact primary raw gaps with selector references, never executed/fetched; no external mail/MS link following. Steps/roles/context not independent training samples/native fonts/designs/votes; prior quotation holds and unresolved feature syntax source differences remain.','knowledge_kind':'complete_original_Fonts_feature_variation_union_default_script_vertical_all13_precedence_steps_and_final_resolution_conditions_context','source_prose_rewritten':False,'source_modals_order_clamp_or_named_instance_conditions_repaired_or_omitted':False,'source_inactive_comments_treated_as_active_training_prose_or_instructions':False,'source_WPT_external_links_or_instructions_executed_or_fetched':False,'source_resolution_rules_newly_empirically_visually_or_browser_verified':False,'source_steps_paragraphs_roles_or_refs_are_independent_samples_or_native_assets':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    steps=[{'source_occurrence_id':occurrences[3]['occurrence_id'],**v,'source_raw_content_retained_in_whole_algorithm_knowledge_segment_not_duplicated_here':True} for v in p['source_ordered_precedence_steps']];sc=list(steps[0]);ordered_steps=[{'knowledge_sample_id':kid,'step_columns':sc,'source_step_rows_in_original_order':[[v[k] for k in sc] for v in steps],'all_steps_are_mandatory_parts_of_one_association':True}]
    comments=[{'knowledge_sample_id':kid,**v,'source_raw_content_retained_in_whole_algorithm_knowledge_segment_not_duplicated_here':True} for v in p['source_inactive_algorithm_comment_selectors']]
    gaps=[{**v,'source_raw_gap_original':text[v['unicode_start']:v['unicode_end']]} for v in p['excluded_between_segment_source_gaps']];gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_banner_and_WPT_raw_content_stored_only_here':True}];source_refs=[]
    for group,kind in ((p['source_WPT_metadata_selectors'],'whole_original_WPT_block'),(p['source_primary_banner_comment_selectors'],'inactive_original_banner_comment')):
        for v in group:source_refs.append({'source_reference_kind':kind,**v,'primary_raw_file':'primary-excluded-source-gaps.jsonl','raw_content_duplicated_in_this_reference':False})
    rc=list(dict.fromkeys(k for v in source_refs for k in v));primary_refs=[{'knowledge_sample_id':kid,'reference_columns':rc,'source_reference_rows':[[v.get(k) for k in rc] for v in source_refs],'original_absent_metadata_fields_are_null_not_invented':True}]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];token_columns=columns[:3]+columns[5:];token_dictionary=[];token_ordinals={};event_groups=[]
    for oid,event_rows in markup:
        references=[]
        for row in event_rows:
            token=row[:3]+row[5:];key=code(token)
            if key not in token_ordinals:token_ordinals[key]=len(token_dictionary)+1;token_dictionary.append(token)
            references.append([token_ordinals[key],row[3],row[4]])
        event_groups.append([oid,references])
    compact_markup=[{'knowledge_sample_id':kid,'token_dictionary_columns':token_columns,'source_token_dictionary_in_first_occurrence_order':token_dictionary,'event_reference_columns':['source_token_ordinal','source_unicode_start','source_unicode_end'],'source_occurrence_event_reference_groups_in_original_order':event_groups,'lossless_reconstruction_event_columns':columns,'original_inactive_algorithm_comments_not_active_plaintext_or_instructions':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts feature/variation resolution context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:five complete spans associated as one inseparable unit, all union/default/script/vertical scopes/full13step ascending precedence/font-matching/at-most-one ital-slnt/descriptor and font clamps/all named-instance qualifications/final override-last-value-no-support-no-fallback-no-synthesis-except-properties retained. Exact source modals/order/raw bytes preserved; tags removed inertly, references decoded and whitespace collapsed. Two algorithm comments raw retained but not active plaintext; two banners and WPT2blocks8paths once in primary raw gaps with exact references, never executed/fetched and no source mail/MS link following. Steps are parts of one association, no new native fonts/designs/votes or browser/empirical/formal correctness proof inferred. Prior quote holds/unresolved source scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'ordered-precedence-step-relations.jsonl':ordered_steps,'inactive-algorithm-comment-references.jsonl':comments,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-primary-block-reference-index.jsonl':primary_refs,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':5,'new_original_source_occurrences':5,'new_original_document_contexts':1,'complete_original_precedence_steps_not_independent_samples':13,'inactive_algorithm_comments_not_training_or_instructions':2,'inactive_banner_comments_not_training_or_instructions':2,'source_WPT_blocks_not_tests_executed':2,'source_WPT_paths_not_tests_executed':8,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_occurrence_groups_not_new_samples':len(markup),'primary_excluded_source_gap_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_precedence_step_comment_or_reference_samples':0}
    expected={**groups,'LICENSE-NOTICE.txt':notice}
    assert set(g)==set(expected) and all(code(g[k])==code(v) for k,v in expected.items()) and code(m['counts'])==code(counts)
    assert m['whole_Fonts_document_or_continuous_task_completed'] is False and m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']==m['human_visual_review']=='not_performed'
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_complete_Fonts_union_default_script_vertical_all13_precedence_steps_clamps_named_instance_final_no_fallback_synthesis_conditions_comments_corpus_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'all_five_complete_spans_default_script_vertical_algorithm_and_final_postconditions_verified':True,'all13_whole_ordered_steps_at_most_one_ital_slnt_font_matching_descriptor_font_clamps_named_instance_conditions_preserved':True,'last_value_no_fallback_and_no_synthesis_except_defined_properties_conditions_retained':True,'two_inactive_algorithm_comments_raw_not_active_text_no_external_mail_or_MS_link_following':True,'two_banners_WPT2blocks8paths_once_in_primary_gaps_never_executed':True,'all_original_markup_and_global_offsets_verified_without_HTMLParser':True,'source_modals_order_and_step_relationships_not_new_samples_fonts_votes_or_browser_proof':True,'precedence_examples_prior_quotes_unresolved_source_scopes_and_whole_task_remain_open':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_fonts_feature_settings_rules.py':sha((ROOT/'scripts/validate_w3c_css_fonts_feature_settings_rules.py').read_bytes()),**av['independent_helper_fingerprints']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(v,ensure_ascii=False))
