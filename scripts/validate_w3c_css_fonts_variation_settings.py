#!/usr/bin/env python3
"""Independent complete original variation-settings body and unresolved original animation property wording."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

import validate_w3c_css_fonts_precedence_examples as prior
import validate_w3c_css_text_source_association as heading_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-fonts4-variation-settings-context-001-plan.json'
PLAN_SHA='c9989e045babe3666874a9a13ca2fa2db49ef55724c1d103aa3294e53042bcde'
ROLES=['mandatory_whole_variation_settings_body_all_advice_four_axis_rows_selection_scope_normal_tag_syntax_unsupported_others_preserved_supported_clamp_fractional_negative_slnt_direction_map_sort_future_and_entire_animation_with_original_property_wording']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)
















LITERALS=['<<opentype-tag>>']


def independent_rich(raw,start):
    parts=[];events=[];pos=0
    allowed={**{name:[[]] for name in ('em','ol','li','thead','tr','th','tbody','td','code')},'div':[[('class','advisement')]],'span':[[('title','font-variation-settings!!property')]],'table':[[('id','fvs-replacements'),('class','data')]],'a':[[('href','https://www.microsoft.com/typography/otspec/fvar.htm')]],'p':[[('id','fvs-sorted')]]}
    for match in re.finditer(r'<<[^<>]+>>|<(?:"[^"]*"|[^>"])*>|[^<]+|<',raw):
        assert match.start()==pos;pos=match.end();token=match.group()
        if token.startswith('<<'):assert token in LITERALS;parts.append(token);continue
        if not token.startswith('<'):parts.append(html.unescape(token));continue
        tag=re.fullmatch(r'<(/?)(em|ol|li|thead|tr|th|tbody|td|code|div|span|table|a|p)((?:"[^"]*"|[^>"])*?)>',token);assert tag;closing,name,attributes=tag.groups();attrs=[]
        if closing:assert not attributes and name in ('em','ol','div','span','table','a','p','code')
        else:
            end=0
            for a in re.finditer(r'\s+([a-z-]+)="([^"]*)"',attributes):assert a.start()==end;end=a.end();attrs.append((a.group(1),html.unescape(a.group(2))))
            assert end==len(attributes) and attrs in allowed[name]
        events.append({'event_kind':'end_tag' if closing else 'start_tag','tag_original':name,'source_token_original':token,'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':[list(v) for v in attrs]})
    assert pos==len(raw);return ' '.join(''.join(parts).split()),events


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='complete_original_Fonts_entire_variation_settings_body_axis_rules_and_animation_wording_prepared' and type(m['variation_settings_context_version'])is int and m['variation_settings_context_version']==1 and m['training_prose_payload_files']==['original-knowledge.jsonl']
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','mandatory-segment-relations.jsonl','complete-source-axis-replacement-relations.jsonl','source-animation-property-wording-context.jsonl','existing-high-level-knowledge-references.jsonl','accepted-optical-reuse-evidence.jsonl','source-property-metadata.jsonl','source-WPT-provenance.jsonl','compact-literal-markup-provenance.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_precedence_examples_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_precedence_examples_plan','frozen_precedence_examples_plan_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    anchor=p['execution_anchor_manifest'];av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);base=p['frozen_precedence_examples_plan'];assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256'];bp=read(ROOT/base['path'])
    for _ in range(64):
        if 'shared_git_document_licence_evidence' in bp:break
        links=[v for k,v in bp.items() if k.startswith('frozen_') and k.endswith('_plan')];assert len(links)==1;e=links[0];assert sha((ROOT/e['path']).read_bytes())==e['sha256'];bp=read(ROOT/e['path'])
    assert 'shared_git_document_licence_evidence' in bp and set(fp['scripts'])=={'distill_w3c_css_fonts_variation_settings.py',*am['input_fingerprint']['scripts']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    assert type(p['variation_settings_context_version'])is int and p['variation_settings_context_version']==1 and (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(0,65536,6442450944,8589934592)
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
    assert mfs==fp['accepted_original_manifests'] and len(files)==m['frozen_prior_original_knowledge_files_checked']==141 and records==m['frozen_prior_original_knowledge_records_checked']==2194 and len(covered)==121
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();e=p['source_document'];assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha'])
    q=read(ROOT/p['source_scope_qualification']['path']);keys=('mandatory_original_segments','source_envelope','source_complete_axis_replacement_table','source_property_definition','source_WPT_metadata','source_literal_type_tokens','source_animation_property_wording_context','existing_high_level_context_references','already_accepted_variation_intro_optical_reuse_evidence');assert all(q[k]==p[k] for k in keys) and q['whole_Fonts_document_or_continuous_task_completed'] is False and q['source_document']==p['source_document'] and p['source_literal_type_tokens']==LITERALS
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and a<b and sha(text[a:b].encode())==s[key] and (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']);return text[a:b]








    lo=text.index('<h3 id="font-variation-settings-def">');hi=text.index('<h2 id="color-font-support">',lo);lines=text.splitlines(keepends=True);offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    def independent_lines(first,last):return offsets[first-1],offsets[last]-1
    ss=p['mandatory_original_segments'];assert len(ss)==1 and [s['role_in_association'] for s in ss]==ROLES and (ss[0]['unicode_start'],ss[0]['unicode_end'])==independent_lines(7440,7536);units=[]
    s=ss[0];a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256');assert lo<=a<b<=hi and not any(x<b and a<y for x,y in covered) and not re.search(r'<!--|<(script|style|pre|wpt|object|img)\b',raw,re.I) and heading_source.independent_heading_chain(text,a)==s['section_heading_chain_original'] and s['section_informative_marker_original'] is None;plain,events=independent_rich(raw,a);assert sha(raw.encode()) not in known and sha(plain.encode()) not in known;units.append((s,raw,plain,events));assert span(p['source_envelope'],'source_raw_envelope_sha256')==raw and len(raw.encode())==5254
    required=['over OpenType or TrueType font variations.','not widely used but are needed for a particular use case.','Authors should not use','The higher-level properties cascade individually.','Some higher-level properties can be synthesized for fonts that do not support the font variation.','does not affect font selection where a fallback font is to be used, where using font properties for the same axis would have an effect on font selection.',"it is preferable to use 'font-weight!!property': 700 rather than 'font-variation-settings': ","A value of ''font-variation-settings/normal'' means that no change in glyph shape, matching, or positioning occurs due to this property.",'<<opentype-tag>> is a case-sensitive OpenType or TrueType variation axis name.','four ASCII characters.','Axis name strings longer or shorter than four characters, or containing characters outside the U+20–7E codepoint range are invalid.','not limited to explicitly registered OpenType / TrueType variation axes.','If a given axis is not supported by a font, its value setting is ignored and therefore has no effect;','a user agent must not attempt to synthesize fallback behavior based on these axis tags.',"Other axis values within the same CSS 'font-variation-settings' statement are not ignored.",'If a variation axis is supported by a font but its set value is greater or less than the predefined font range, it will be clamped to the closest value supported by the font.','Values are allowed to be fractional or negative.','with a positive angle meaning a counter-clockwise slant, the opposite direction to CSS.','the value associated with the last appearance supersedes any previous value for that axis.','This deduplication is observable by accessing the computed value of this property.','sorted in ascending order by [=code unit=].','might be added in the future.','Where possible,','should attempt to follow the pattern of registered variation axes.','Two declarations of font-feature-settings can be animated between if they are "like".','"Like" declarations are ones where the same set of properties appear (in any order).','Because successive duplicate properties are applied instead of prior duplicate properties,','two declarations can be "like" even if they have differing number of properties.','If two declarations are "like" then animation occurs pairwise between corresponding values in the declarations.','Otherwise, animation is not possible.','the "from" values of the animation are swapped to the "to" values at an unspecified time during the animation.'];assert all(v in plain for v in required)
    table=p['source_complete_axis_replacement_table'];rt=span(table,'source_raw_table_sha256');ta=text.index('<table id="fvs-replacements" class="data">',a,b);tb=text.index('</table>',ta,b)+8;assert (table['unicode_start'],table['unicode_end'])==(ta,tb) and rt in raw and table['source_table_id_original']=='fvs-replacements' and type(table['source_explicit_tr_th_td_end_tag_count'])is int and table['source_explicit_tr_th_td_end_tag_count']==sum(rt.count('</'+tag+'>') for tag in ('tr','th','td'))==0 and table['source_implicit_end_tags_repaired'] is False
    headers=table['source_headers_in_original_order'];assert len(headers)==3
    for v,line in zip(headers,(7457,7458,7459)):
        ca,cb=independent_lines(line,line);ca=text.index('<th>',ca,cb);assert (v['unicode_start'],v['unicode_end'])==(ca,cb) and span(v,'source_raw_header_cell_sha256')==text[ca:cb] and v['source_header_token_original']==text[ca+4:cb]
    table_rows=table['source_replacement_rows_in_original_order'];assert len(table_rows)==4 and rt.count('<td>')==12 and rt.count('<tr>')==5
    for i,(v,line) in enumerate(zip(table_rows,range(7461,7465)),1):
        row=span(v,'source_raw_table_row_sha256');assert (v['unicode_start'],v['unicode_end'])==independent_lines(line,line);parts=row.split('<td>');assert len(parts)==4 and parts[0].lstrip('\t')=='<tr>';cells=parts[1:];assert type(v['source_row_ordinal'])is int and v['source_row_ordinal']==i and type(v['source_cell_count'])is int and v['source_cell_count']==3 and v['source_axis_tag_tokens_in_original_order']==re.findall(r'<code>([^<]+)</code>',cells[0]) and re.fullmatch(r"'[^']+'",cells[1]) and v['source_replacement_property_token_original']==cells[1][1:-1] and type(v['source_notes_cell_original'])is str and v['source_notes_cell_original']==cells[2] and type(v['source_explicit_empty_note_cell'])is bool and v['source_explicit_empty_note_cell']==(cells[2]=='')
    assert [v['source_axis_tag_tokens_in_original_order'] for v in table_rows]==[['wght'],['wdth'],['slnt','ital'],['opsz']] and not any(v['source_explicit_empty_note_cell'] for v in table_rows) and 'depending on its value.' in table_rows[2]['source_notes_cell_original'] and all('if one is present.' in table_rows[i]['source_notes_cell_original'] for i in (0,1,3))
    mismatch=p['source_animation_property_wording_context'];animation=span(mismatch['source_animation_selector'],'source_raw_animation_sha256');assert animation in raw and animation.startswith('\tAnimating font-variation-settings is possible') and animation.endswith('at an unspecified time during the animation.') and 'Two declarations of font-feature-settings can be animated' in animation and [mismatch[k] for k in ('section_property_original','animation_sentence_property_original')]==['font-variation-settings','font-feature-settings'] and mismatch['source_apparent_animation_property_name_mismatch_repaired_or_formal_animation_behavior_verified'] is False
    prop=p['source_property_definition'];rp=span(prop,'source_raw_property_definition_sha256');assert (prop['unicode_start'],prop['unicode_end'])==independent_lines(7419,7428);fields=[]
    for i,line in enumerate(rp.splitlines()):
        match=re.fullmatch(r'\t([^:\t]+):([\s\S]*)',line)
        if match:fields.append({'source_field_name_original':match.group(1),'source_value_after_colon_original':match.group(2),'ordinal_line_in_original_block':i+1})
    assert fields==prop['source_property_fields_in_original_order'] and [v['source_field_name_original'] for v in fields]==['Name','Value','Initial','Applies to','Inherited','Percentages','Computed value','Animation type'] and fields[0]['source_value_after_colon_original']==' font-variation-settings'
    w=p['source_WPT_metadata'];rw=span(w,'source_raw_WPT_sha256');assert (w['unicode_start'],w['unicode_end'])==independent_lines(7430,7438) and [v.strip() for v in rw.splitlines()[1:-1]]==w['source_WPT_paths_in_original_order'] and len(w['source_WPT_paths_in_original_order'])==7
    refs=p['existing_high_level_context_references'];assert len(refs)==3 and [v['source_replacement_property_token_original'] for v in refs]==['font-weight!!property','font-width!!property','font-optical-sizing!!property']
    for v in refs:
        pm=ROOT/v['manifest'];om,og=grid.preceding.frozen(pm);assert v['manifest'] in mfs and sha(pm.read_bytes())==v['manifest_sha256'] and og['original-knowledge.jsonl'][0]['sample_id']==v['knowledge_sample_id'] and v['existing_context_referenced_not_copied_or_recounted'] is True and v['knowledge_sample_id'] not in {e['sample_id'] for e in g['original-knowledge.jsonl']}
    reuse=p['already_accepted_variation_intro_optical_reuse_evidence'];assert len(reuse)==2 and sum(len(v['source_ranges_already_accepted_original']) for v in reuse)==5
    for v in reuse:
        pm=ROOT/v['manifest'];om,og=grid.preceding.frozen(pm);old_ranges=[e['source_selector_original'] for e in og['source-occurrences.jsonl'] if 7295<=e['source_selector_original']['source_start_line']<=7415];assert v['manifest'] in mfs and sha(pm.read_bytes())==v['manifest_sha256'] and v['source_ranges_already_accepted_original']==old_ranges and v['scripts_and_outputs_verified_unchanged_no_build_or_new_sample_count'] is True
        for name,h in om['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/name).read_bytes())==h
    notices={name:(ROOT/e['cache']/e['git_blob_sha']).read_bytes() for name,e in bp['shared_git_document_licence_evidence'].items()};assert b'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    kid='w3c-fonts4-variation-settings-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-variation-settings-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible whole original variation-settings body with all rationale/advice/table/selection/normal/tag syntax/unsupported-axis-ignore-only-it-and-preserve-others/no-synthesis/supported-range-clamp/fractional-negative/slnt-direction/map-last-wins-computed-observable/sort/future/like-unlike-animation conditions. Preserve source font-feature-settings wording in the variation animation paragraph as apparent original property-name mismatch, without correction or formal/browser inference. Protect literal type at unchanged offsets, strip actual tags inertly, decode references and collapse whitespace; implicit table/li endings/order/raw source unchanged. Entire property8fields/WPT7paths outside training/not executed. Three higher-level samples referenced not copied; five old terminology/optical ranges and script/output fingerprints verified only, not regenerated/recounted. No native fonts/images/visual/preference/model evidence inferred; prior quote holds/unresolved source scopes remain.','knowledge_kind':'complete_original_Fonts_entire_variation_settings_axis_rules_and_literal_animation_property_wording_context','source_prose_rewritten':False,'source_conditions_fractional_negative_numbers_slnt_direction_or_implicit_tags_repaired':False,'source_animation_property_wording_mismatch_repaired_or_formal_behavior_verified':False,'source_markup_WPT_external_links_or_instructions_executed_fetched_or_rendered':False,'source_rules_or_animation_newly_empirically_visually_or_browser_verified':False,'source_table_rows_axes_or_references_are_independent_samples_or_native_assets':False,'old_optical_content_regenerated_copied_or_recounted':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    table=p['source_complete_axis_replacement_table'];tc=list(table['source_replacement_rows_in_original_order'][0]);table_context=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],**{k:v for k,v in table.items() if k!='source_replacement_rows_in_original_order'},'source_row_columns':tc,'source_replacement_rows_in_original_order':[[v[k] for k in tc] for v in table['source_replacement_rows_in_original_order']],'complete_table_raw_content_is_in_whole_knowledge_context_not_duplicated_here':True,'rows_cells_axes_or_features_not_new_independent_samples':True}];mismatch=[{'knowledge_sample_id':kid,**p['source_animation_property_wording_context'],'source_animation_raw_retained_in_whole_knowledge_body_not_duplicated_here':True}];refs=[{'knowledge_sample_id':kid,**v,'reference_not_new_original_sample_or_native_asset':True} for v in p['existing_high_level_context_references']];reuse=[{'knowledge_sample_id':kid,**v,'reference_not_new_original_sample_or_native_asset':True} for v in p['already_accepted_variation_intro_optical_reuse_evidence']]
    prop=p['source_property_definition'];property_metadata=[{'knowledge_sample_id':kid,**prop,'source_raw_property_definition_original':text[prop['unicode_start']:prop['unicode_end']],'property_syntax_metadata_not_original_training_prose':True}];w=p['source_WPT_metadata'];wpt=[{'knowledge_sample_id':kid,**w,'source_raw_WPT_original':text[w['unicode_start']:w['unicode_end']],'source_WPT_paths_are_provenance_not_tests_executed':True}]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];token_columns=columns[:3]+columns[5:];token_dictionary=[];token_ordinals={};event_groups=[]
    for oid,event_rows in markup:
        references=[]
        for row in event_rows:
            token=row[:3]+row[5:];key=code(token)
            if key not in token_ordinals:token_ordinals[key]=len(token_dictionary)+1;token_dictionary.append(token)
            references.append([token_ordinals[key],row[3],row[4]])
        event_groups.append([oid,references])
    compact_markup=[{'knowledge_sample_id':kid,'token_dictionary_columns':token_columns,'source_token_dictionary_in_first_occurrence_order':token_dictionary,'event_reference_columns':['source_token_ordinal','source_unicode_start','source_unicode_end'],'source_occurrence_event_reference_groups_in_original_order':event_groups,'lossless_reconstruction_event_columns':columns,'literal_type_and_implicit_table_li_endings_not_repaired':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged entire original CSS Fonts variation-settings body.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:whole original body retained as one inseparable unit, entire rationale/both advice reasons/all3headers4rows12cells/font-selection distinction/normal/tag/unsupported-axis-only-ignore-others-preserved/no-synthesis/supported-clamp/fractional-negative/slnt-opposite-CSS/map-sort/future/like-unlike-animation clauses preserved. Literal original font-feature-settings animation wording under variation-settings section remains unresolved source data without correction or formal/browser verification. Literal type/implicit tags/source order/raw bytes preserved; tags stripped inertly, references decoded and whitespace collapsed. Whole property8fields/WPT7paths outside training, not executed/fetched. Three old high-level samples referenced and five old terminology/optical ranges/script/output fingerprints verified only, not regenerated/copied/recounted; no new native assets/votes/model/visual proof. Prior quotation holds/unresolved scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'complete-source-axis-replacement-relations.jsonl':table_context,'source-animation-property-wording-context.jsonl':mismatch,'existing-high-level-knowledge-references.jsonl':refs,'accepted-optical-reuse-evidence.jsonl':reuse,'source-property-metadata.jsonl':property_metadata,'source-WPT-provenance.jsonl':wpt,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'complete_original_axis_replacement_table_headers':3,'complete_original_axis_replacement_table_rows':4,'complete_original_axis_replacement_table_cells':12,'existing_high_level_knowledge_references_not_new_samples':3,'already_accepted_optical_source_ranges_verified_not_regenerated':5,'source_apparent_animation_property_wording_contexts_not_repaired':1,'source_property_definition_fields_not_training':8,'source_WPT_paths_not_tests_executed':7,'literal_original_markup_events':sum(len(u[3]) for u in units),'literal_type_syntax_tokens_in_original_body':sum(raw.count(v) for _,raw,_,_ in units for v in LITERALS),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_axis_table_row_animation_or_reuse_samples':0}
    expected={**groups,'LICENSE-NOTICE.txt':notice}
    assert set(g)==set(expected) and all(code(g[k])==code(v) for k,v in expected.items()) and code(m['counts'])==code(counts)
    assert m['whole_Fonts_document_or_continuous_task_completed'] is False and m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']==m['human_visual_review']=='not_performed'
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_complete_Fonts_entire_variation_settings_all_axis_table_selection_clamp_fractional_negative_direction_map_sort_animation_wording_old_optical_reuse_corpus_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'entire_whole_body_all_axis_rules_four_rows_twelve_cells_and_all_animation_conditions_verified':True,'unsupported_axis_only_ignored_others_preserved_no_synthesis_supported_clamp_fractional_negative_and_opposite_slnt_direction_kept':True,'original_animation_feature_settings_wording_under_variation_section_not_repaired_or_formally_verified':True,'three_high_level_samples_referenced_and_five_old_optical_ranges_script_output_SHA_verified_only_not_regenerated':True,'original_literal_type_implicit_table_li_ends_all_markup_and_global_offsets_verified_without_HTMLParser':True,'whole_property8fields_WPT7paths_outside_training_not_executed_no_native_or_visual_inference':True,'color_font_next_scope_prior_quotes_unresolved_source_scopes_and_whole_task_remain_open':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_fonts_precedence_examples.py':sha((ROOT/'scripts/validate_w3c_css_fonts_precedence_examples.py').read_bytes()),**av['independent_helper_fingerprints']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(v,ensure_ascii=False))
