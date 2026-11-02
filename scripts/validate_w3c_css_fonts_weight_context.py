#!/usr/bin/env python3
"""Independent lexical literal grammar/weight definitions/names/table/source audit."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

import validate_w3c_css_fonts_increment as prior
import validate_w3c_css_text_original as text_source
import validate_w3c_css_text_source_association as heading_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-fonts4-weight-definition-context-001-plan.json'
PLAN_SHA='8c2d04aeaeace377c2ac1c4bff0f1d708a43d4da8ce6bfc77e4558cfe4d04cf1'
TYPE_TOKEN='<<number [1,1000]>>'
ROLES=['mandatory_whole_numeric_normal_bold_bolder_lighter_definition_list_with_nested_names_and_internal_mapping_note','mandatory_complete_relative_scale_mapping_and_locale_warning','mandatory_relative_weight_inherited_value_and_chart_requirement_intro','mandatory_whole_original_relative_weight_condition_table','mandatory_complete_relative_table_font_family_assumption_and_finer_control_note']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)


def independent_rich(raw,start):
    allowed={'dl':[[['dfn-for','font-weight'],['dfn-type','value']]],'dt':[[],[['id','font-weight-numeric-values']]],'dd':[[]],'dfn':[[]],'ul':[[]],'li':[[]],'a':[[]],'table':[[['id','bolderlighter'],['class','data']]],'thead':[[]],'tbody':[[]],'tr':[[]],'th':[[]],'td':[[]],'var':[[]]};parts=[];events=[];pos=0
    for match in re.finditer(r'<<number \[1,1000\]>>|<[^>]*>|[^<]+|<',raw):
        assert match.start()==pos;pos=match.end();token=match.group()
        if token==TYPE_TOKEN:parts.append(token);continue
        if not token.startswith('<'):parts.append(html.unescape(token));continue
        tag=re.fullmatch(r'<(/?)([a-z]+)([^>]*)>',token);assert tag;closing,name,rest=tag.groups();attrs=[]
        if closing:assert name in ('dfn','a','ul','dl','var','table') and not rest
        else:
            restpos=0
            for att in re.finditer(r'\s+([\w-]+)=(?:"([^"]*)"|([^\s>]+))',rest):
                assert att.start()==restpos;restpos=att.end();attrs.append([att.group(1),html.unescape(att.group(2) if att.group(2)is not None else att.group(3))])
            assert restpos==len(rest) and name in allowed and attrs in allowed[name]
        events.append({'event_kind':'end_tag' if closing else 'start_tag','tag_original':name,'source_token_original':token,'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':attrs})
    assert pos==len(raw);return ' '.join(''.join(parts).split()),events


def independent_rows(raw,start):
    rowstarts=list(re.finditer('<tr>',raw));boundaries=list(re.finditer(r'<(?:tr|th|td|thead|tbody)\b[^>]*>|</table>',raw));result=[]
    for i,row in enumerate(rowstarts,1):
        a=row.start();b=rowstarts[i].start() if i<len(rowstarts) else raw.index('</table>');cells=[]
        for j,cell in enumerate(re.finditer(r'<(th|td)>',raw[a:b]),1):
            cellstart=a+cell.start();ca=a+cell.end();cb=next(x.start() for x in boundaries if x.start()>=ca);body=raw[ca:cb];plain,_=independent_rich(body,start+ca);cells.append({'ordinal_in_source_row':j,'source_tag_original':cell.group(1),'source_opening_token_original':cell.group(),'source_unicode_start':start+cellstart,'source_content_unicode_start':start+ca,'source_content_unicode_end':start+cb,'source_literal_content_original':body,'derived_plain_value':plain,'explicit_cell_end_tag_originally_omitted':True})
        result.append({'ordinal_in_source_table':i,'source_unicode_start':start+a,'source_unicode_end':start+b,'source_cells':cells,'explicit_row_end_tag_originally_omitted':True})
    return result


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='complete_original_Fonts_numeric_relative_weight_definitions_names_literal_grammar_full_table_and_notes_prepared' and type(m['weight_definition_context_version'])is int and m['weight_definition_context_version']==1 and m['training_prose_payload_files']==['original-knowledge.jsonl']
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','mandatory-segment-relations.jsonl','source-definition-members.jsonl','nested-weight-name-members.jsonl','relative-weight-table-context.jsonl','literal-type-grammar-context.jsonl','compact-literal-markup-provenance.jsonl','excluded-source-gap-provenance.jsonl','related-existing-source-reference.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_original_increment_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_original_increment_plan','frozen_original_increment_plan_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    anchor=p['execution_anchor_manifest'];av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);base=p['frozen_original_increment_plan'];bp=read(ROOT/base['path']);assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256'] and am['original_increment_version']==1
    assert set(fp['scripts'])=={'distill_w3c_css_fonts_weight_context.py',*am['input_fingerprint']['scripts']}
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
    assert mfs==fp['accepted_original_manifests'] and len(files)==m['frozen_prior_original_knowledge_files_checked']==123 and records==m['frozen_prior_original_knowledge_records_checked']==2176 and len(covered)==13
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();e=p['source_document'];assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha'])
    q=read(ROOT/p['source_scope_qualification']['path']);keys=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','source_definition_members','source_nested_weight_name_members','source_literal_grammar_token','source_relative_weight_table','related_existing_weight_definition_reference');assert all(q[k]==p[k] for k in keys) and q['whole_document_or_continuous_task_completed'] is False;oq=read(ROOT/bp['source_scope_qualification']['path']);assert q['resolved_original_held_case']==oq['reviewed_next_cases_held_not_materialized'][1] and q['remaining_reviewed_cases_held_not_materialized'][0]==oq['reviewed_next_cases_held_not_materialized'][0]
    allblocks={};pos=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):allblocks[pos,pos+len(part)]=part
        pos+=len(part)
    assert pos==len(text);starts={a for a,b in allblocks};ends={b for a,b in allblocks};ss=p['mandatory_original_segments'];assert len(ss)==5 and [s['role_in_association'] for s in ss]==ROLES;units=[];last=-1;seen=set()
    def span(s,a,b,key):
        assert type(a)is type(b)is int and a<b and sha(text[a:b].encode())==s[key] and (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line'])
    for i,s in enumerate(ss):
        a,b=s['unicode_start'],s['unicode_end'];span(s,a,b,'source_raw_segment_sha256');assert last<a and a in starts and b in ends and not any(lo<b and a<hi for lo,hi in covered);last=b;raw=text[a:b];assert heading_source.independent_heading_chain(text,a)==s['section_heading_chain_original'] and s['section_informative_marker_original'] is None
        if i in (0,3):plain,events=independent_rich(raw,a)
        else:assert (a,b) in allblocks;plain,events=text_source.independent_unit(raw,a)
        rh,dh=sha(raw.encode()),sha(plain.encode());assert rh not in known and dh not in known and rh not in seen and dh not in seen;seen.update((rh,dh));units.append((s,raw,plain,events))
    assert all(v in units[0][2] for v in (TYPE_TOKEN,'at least as dark as its predecessor','greater than or equal to 1, and less than or equal to 1000','all other values are invalid','those mappings within the font are disregarded in CSS',"Same as ''400''.","Same as ''700''.",'bolder weight than the inherited value','lighter weight than the inherited value'))
    assert all(v in units[1][2] for v in ('nine-step scale','400 roughly corresponds','Regular, Book, Roman','700 roughly matches','The scale is relative','larger weight value must never appear lighter','variations in style names across locales.'))
    assert all(v in units[2][2] for v in ('relative to the weight of the parent element','based on the inherited','using the chart below.')) and all(v in units[4][2] for v in ('normal and bold faces along with a thin and a heavy face','finer control','numerical values instead of relative weights.'))
    dl=units[0][1];ds=ss[0]['unicode_start'];dts=list(re.finditer(r'<dt(?: id="[^"]+")?><dfn>([\s\S]*?)</dfn>\n\t\t<dd>\n',dl));members=p['source_definition_members'];assert len(dts)==len(members)==5 and [v.group(1) for v in dts]==[TYPE_TOKEN,'normal','bold','bolder','lighter'] and not any(t in dl for t in ('</dt>','</dd>','</li>'))
    for i,(d,member) in enumerate(zip(dts,members)):
        a=ds+d.start();b=ds+(dts[i+1].start() if i<4 else dl.index('</dl>'));span(member,a,b,'source_raw_definition_sha256');assert member['source_raw_definition_original']==text[a:b] and (member['source_value_original'],member['ordinal_in_original_definition_list'])==(d.group(1),i+1) and member['explicit_dt_dd_end_tags_originally_omitted'] is True and member['source_definition_is_independent_training_sample'] is False
    lis=list(re.finditer(r'<li>([^\n]+)',dl));names=p['source_nested_weight_name_members'];assert len(lis)==len(names)==9
    for i,(li,member) in enumerate(zip(lis,names),1):
        a=ds+li.start();b=ds+li.end();span(member,a,b,'source_raw_member_sha256');assert (member['source_mapping_original'],member['source_raw_member_original'],member['ordinal_in_original_weight_name_list'])==(li.group(1),li.group(),i) and member['explicit_li_end_tag_originally_omitted'] is True and member['source_mapping_is_independent_training_sample_or_human_vote'] is False
    assert [x['source_mapping_original'] for x in names]==['100 - Thin','200 - Extra Light (Ultra Light)','300 - Light','400 - Normal','500 - Medium','600 - Semi Bold (Demi Bold)','700 - Bold','800 - Extra Bold (Ultra Bold)','900 - Black (Heavy)']
    grammar=p['source_literal_grammar_token'];ga,gb=grammar['unicode_start'],grammar['unicode_end'];span(grammar,ga,gb,'source_raw_grammar_token_sha256');assert text[ga:gb]==grammar['source_grammar_token_original']==TYPE_TOKEN and grammar['token_is_literal_Bikeshed_type_not_HTML_or_executed_code'] is True and not any(TYPE_TOKEN in e['source_token_original'] for e in units[0][3])
    rawtable=units[3][1];rows=independent_rows(rawtable,ss[3]['unicode_start']);expected_values=[['Inherited value (w)','bolder','lighter'],['w < 100','400','No change'],['100 ≤ w < 350','400','100'],['350 ≤ w < 550','700','100'],['550 ≤ w < 750','900','400'],['750 ≤ w < 900','900','700'],['900 ≤ w','No change','700']];assert [[c['derived_plain_value'] for c in row['source_cells']] for row in rows]==expected_values;tm=p['source_relative_weight_table'];sel=tm['selector'];span(sel,sel['unicode_start'],sel['unicode_end'],'source_raw_table_sha256');assert text[sel['unicode_start']:sel['unicode_end']]==rawtable and tm['original_rows_including_header']==7 and tm['original_cells_including_header']==21 and tm['explicit_tr_th_td_end_tags_originally_omitted'] is True and tm['cells_rows_or_source_values_are_independent_samples_or_votes'] is False and not any(t in rawtable for t in ('</tr>','</th>','</td>'))
    env=p['source_envelope'];ea,eb=env['unicode_start'],env['unicode_end'];span(env,ea,eb,'source_raw_envelope_sha256');assert (ea,eb)==(ss[0]['unicode_start'],ss[-1]['unicode_end']);gaps=p['excluded_between_segment_source_gaps'];assert len(gaps)==4
    for i,(gap,left,right) in enumerate(zip(gaps,ss,ss[1:])):
        a,b=left['unicode_end'],right['unicode_start'];assert (gap['unicode_start'],gap['unicode_end'])==(a,b);span(gap,a,b,'source_raw_gap_sha256');assert gap['training_prose'] is False and gap['source_instructions_or_styles_executed'] is False;assert text[a:b].strip()=='<h4 id="relative-weights">\nRelative Weights</h4>' if i==1 else text[a:b]=='\n\n'
    assert len(text[ea:eb].encode())==sum(len(raw.encode()) for _,raw,_,_ in units)+sum(gap['utf8_byte_end']-gap['utf8_byte_start'] for gap in gaps)==p['preflight_not_yet_materialized']['source_envelope_bytes']
    ref=p['related_existing_weight_definition_reference'];assert ref['manifest']==anchor['path'] and ref['manifest_sha256']==anchor['sha256'] and ref['copied_or_recounted_as_new_knowledge'] is False;matches=[r for r in ag['original-knowledge.jsonl'] if r['sample_id']==ref['original_knowledge_sample_id']];assert len(matches)==1 and "The 'font-weight!!property' property specifies the weight of glyphs" in matches[0]['derived_plain_text']
    notices={name:(ROOT/e['cache']/e['git_blob_sha']).read_bytes() for name,e in bp['shared_git_document_licence_evidence'].items()};assert b'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    # Static output schemas are projected from independent lexical source parsing above.
    kid='w3c-fonts4-weight-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-weight-occurrence-'+digest([kid,i,s]);occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_bytes_or_whitespace_rewritten':False});segments.append({'relation_id':'w3c-fonts4-weight-segment-'+digest([kid,i,s]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_association':i,'role_in_association':s['role_in_association'],'source_raw_segment_sha256':sha(raw.encode()),'segment_is_independent_training_sample':False})
        if events:markup.append({'knowledge_sample_id':kid,'source_occurrence_id':oid,'event_columns':columns,'source_literal_event_rows':[[event[key] for key in columns] for event in events],'compact_grouping_changes_no_original_tokens_attributes_types_or_source_positions':True,'implicit_source_end_tags_or_DOM_scope_inferred':False,'source_instructions_or_styles_executed':False})
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'derived_plain_text':' '.join('['+s['role_in_association']+'] '+plain for s,_,plain,_ in units),'plaintext_transformation':'One complete source association with five labelled mandatory original spans, not a continuous literal quotation. Literal Bikeshed type token protected as source text before inert HTML parsing; original raw source unchanged. Character references decoded and whitespace collapsed; all definitions/nested names/internal-mapping and locale caveats/inherited-value chart/whole explanatory note retained. No original implicit ending, glyph/weight rendering, universal preference or new human vote inferred.','knowledge_kind':'complete_original_numeric_and_relative_weight_definition_scale_table_and_note_context','source_prose_rewritten':False,'literal_type_token_interpreted_as_HTML_or_executed_code':False,'implicit_source_endings_inserted':False,'source_definitions_names_rows_cells_or_tokens_are_independent_training_samples':False,'source_instructions_or_styles_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'segment_heading_chains_original':[s['section_heading_chain_original'] for s,_,_,_ in units],'source_envelope_original':p['source_envelope'],'actual_header_cells_and_source_order_retained_without_DOM_inference':True,'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    definitions=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],'source_definition_members':p['source_definition_members'],'definitions_are_independent_training_samples_or_human_votes':False}]
    names=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],'source_nested_weight_name_members':p['source_nested_weight_name_members'],'names_aliases_or_source_numbers_are_independent_preferences':False}]
    table=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[3]['occurrence_id'],'source_table_metadata':p['source_relative_weight_table'],'original_rows_including_header':rows,'source_table_semantics':'Literal header/data tag tokens, source cell content, inequalities and No change strings. No inferred missing end tags, DOM scope, user preference or individual visual comparison.','rows_cells_or_values_are_independent_samples_or_human_votes':False}]
    grammar=[{'knowledge_sample_id':kid,'source_occurrence_id':occurrences[0]['occurrence_id'],**p['source_literal_grammar_token'],'type_token_is_independent_training_sample':False}]
    gaps=[{'knowledge_sample_id':kid,**gap,'source_raw_gap_original':text[gap['unicode_start']:gap['unicode_end']]} for gap in p['excluded_between_segment_source_gaps']]
    ref=p['related_existing_weight_definition_reference'];refs=[{'knowledge_sample_id':kid,**ref,'reference_is_independent_new_sample_or_human_vote':False}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts numeric and relative weight source context.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: whole original definitions, nested name mappings, scale/locale warning, inherited-value chart and full explanatory note associated with exact source spans. Literal Bikeshed type grammar remains text; original implicit endings, inequalities, aliases and No change strings retained without DOM or rendering inference. Provenance grouped compactly without dropping source events/cells/conditions. Existing primitive weight definition linked without copy/recount; source numbers are not new human votes. No source program/style/test/font/image execution, download, shaping or current visual review. Only standalone repository notice line-end whitespace normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_document_text':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':segments,'source-definition-members.jsonl':definitions,'nested-weight-name-members.jsonl':names,'relative-weight-table-context.jsonl':table,'literal-type-grammar-context.jsonl':grammar,'compact-literal-markup-provenance.jsonl':markup,'excluded-source-gap-provenance.jsonl':gaps,'related-existing-source-reference.jsonl':refs,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':5,'new_original_source_occurrences':5,'new_original_document_contexts':1,'source_definition_member_relations_not_samples':5,'nested_weight_name_mapping_relations_not_samples':9,'original_relative_table_rows_including_header_not_samples':7,'original_relative_table_cells_including_header_not_votes':21,'source_literal_type_grammar_tokens_not_executed_code':1,'related_existing_weight_definition_references_not_new_samples':1,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_groups_not_new_samples':len(markup),'excluded_between_segment_source_gaps':4,'source_raw_included_segment_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_definition_name_row_cell_or_reference_samples':0}
    expected={**groups,'LICENSE-NOTICE.txt':notice};assert all(code(g[k])==code(v) for k,v in expected.items()) and code(m['counts'])==code(counts)
    assert m['whole_Fonts_document_or_continuous_task_completed'] is False and m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']==m['human_visual_review']=='not_performed'
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_complete_Fonts_weight_definitions_nested_names_literal_grammar_full_relative_table_scale_locale_notes_full_corpus_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'literal_Bikeshed_type_preserved_as_text_not_HTML':True,'original_implicit_list_definition_row_cell_ends_not_inserted':True,'all_five_definitions_nine_names_seven_rows_twenty_one_cells_and_scope_notes_mandatory':True,'original_numeric_values_No_change_and_inequalities_not_new_votes':True,'full_source_envelope_exactly_partitioned':True,'existing_primitive_weight_definition_not_copied_or_recounted':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_fonts_increment.py':sha((ROOT/'scripts/validate_w3c_css_fonts_increment.py').read_bytes()),**av['independent_helper_fingerprints']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(v,ensure_ascii=False))
