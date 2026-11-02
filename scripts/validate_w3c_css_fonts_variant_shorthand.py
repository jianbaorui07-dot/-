#!/usr/bin/env python3
"""Independent full shorthand reset scope, seven subproperties and all three exceptions audit."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

import validate_w3c_css_fonts_east_asian_context as prior
import validate_w3c_css_text_source_association as heading_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-fonts4-variant-shorthand-context-001-plan.json'
PLAN_SHA='3cfeac6a862576362213f749df42dee6e1379bd352b3455d8720c6e30d62414e'
ROLES=['mandatory_whole_font_variant_shorthand_seven_subproperties_normal_none_and_unspecified_reset_context','mandatory_entire_does_not_reset_language_override_feature_settings_and_variation_settings_exceptions']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)






SUBPROPERTIES=['font-variant-ligatures','font-variant-position','font-variant-caps','font-variant-numeric','font-variant-alternates','font-variant-east-asian','font-variant-emoji']
EXCEPTIONS=['font-language-override','font-feature-settings!!property','font-variation-settings!!property']


def independent_rich(raw,start):
    parts=[];events=[];pos=0
    allowed={'p':[[]],'span':[[('title',v)] for v in ('font-variant!!property','font-feature-settings!!property','font-variation-settings!!property')],'dfn':[[('id','font-variant-'+v+'-value'),('title',v+'!!font-variant'),('dfn-for','font-variant'),('dfn-type','value')] for v in ('normal','none')]}
    for match in re.finditer(r'<[^>]*>|[^<]+|<',raw):
        assert match.start()==pos;pos=match.end();token=match.group()
        if not token.startswith('<'):parts.append(html.unescape(token));continue
        tag=re.fullmatch(r'<(/?)(p|span|dfn)([^>]*)>',token);assert tag;closing,name,attributes=tag.groups();attrs=[]
        if closing:assert not attributes
        else:
            end=0
            for a in re.finditer(r'\s+([a-z-]+)="([^"]*)"',attributes):assert a.start()==end;end=a.end();attrs.append((a.group(1),html.unescape(a.group(2))))
            assert end==len(attributes) and attrs in allowed[name]
        events.append({'event_kind':'end_tag' if closing else 'start_tag','tag_original':name,'source_token_original':token,'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':[list(v) for v in attrs]})
    assert pos==len(raw);return ' '.join(''.join(parts).split()),events


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='complete_original_Fonts_variant_shorthand_all_reset_conditions_and_three_exceptions_prepared' and type(m['variant_shorthand_context_version'])is int and m['variant_shorthand_context_version']==1 and m['training_prose_payload_files']==['original-knowledge.jsonl']
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','mandatory-segment-relations.jsonl','source-subproperty-relations.jsonl','source-value-definition-provenance.jsonl','source-reset-exception-relations.jsonl','source-property-metadata.jsonl','source-WPT-provenance.jsonl','excluded-source-gap-provenance.jsonl','compact-literal-markup-provenance.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_east_asian_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_east_asian_plan','frozen_east_asian_plan_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    anchor=p['execution_anchor_manifest'];av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);base=p['frozen_east_asian_plan'];assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256'];bp=read(ROOT/base['path'])
    for _ in range(16):
        if 'shared_git_document_licence_evidence' in bp:break
        links=[v for k,v in bp.items() if k.startswith('frozen_') and k.endswith('_plan')];assert len(links)==1;e=links[0];assert sha((ROOT/e['path']).read_bytes())==e['sha256'];bp=read(ROOT/e['path'])
    assert 'shared_git_document_licence_evidence' in bp and set(fp['scripts'])=={'distill_w3c_css_fonts_variant_shorthand.py',*am['input_fingerprint']['scripts']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    assert type(p['variant_shorthand_context_version'])is int and p['variant_shorthand_context_version']==1 and (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(0,65536,6442450944,8589934592)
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
    assert mfs==fp['accepted_original_manifests'] and len(files)==m['frozen_prior_original_knowledge_files_checked']==136 and records==m['frozen_prior_original_knowledge_records_checked']==2189 and len(covered)==92
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();e=p['source_document'];assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha'])
    q=read(ROOT/p['source_scope_qualification']['path']);keys=('mandatory_original_segments','source_envelope','excluded_between_segment_source_gaps','source_subproperty_names_in_original_order','source_value_dfns','source_reset_exception_property_tokens_in_original_order','source_property_definition','source_WPT_metadata');assert all(q[k]==p[k] for k in keys) and q['whole_Fonts_document_or_continuous_task_completed'] is False and q['source_document']==p['source_document']
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and a<b and sha(text[a:b].encode())==s[key] and (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']);return text[a:b]



    lo=text.index('<h3 id="font-variant-prop">');hi=text.index('<!-- Big Text: f-f-s',lo);lines=text.splitlines(keepends=True);offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    def independent_lines(first,last):return offsets[first-1],offsets[last]-1
    ss=p['mandatory_original_segments'];assert len(ss)==2 and [s['role_in_association'] for s in ss]==ROLES and [(v['unicode_start'],v['unicode_end']) for v in ss]==[independent_lines(6681,6703),independent_lines(6705,6708)];units=[];seen=set();last=-1
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256');assert lo<=a<b<=hi and last<a and not any(x<b and a<y for x,y in covered) and not re.search(r'<!--|<(script|style|pre|wpt|object|img)\b',raw,re.I) and heading_source.independent_heading_chain(text,a)==s['section_heading_chain_original'] and s['section_informative_marker_original'] is None;last=b;plain,events=independent_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode());assert rh not in known and dh not in known and rh not in seen and dh not in seen;seen.update((rh,dh));units.append((s,raw,plain,events))
    assert re.findall(r"\t\t\* '([^']+)'",units[0][1])==p['source_subproperty_names_in_original_order']==SUBPROPERTIES
    assert all(v in units[0][2] for v in ["is a shorthand for all font-variant subproperties:","normal resets all subproperties of 'font-variant!!property' to their initial value.","none value sets 'font-variant-ligatures' to 'font-variant-ligatures/none' and resets all other font feature properties to their initial value.","Like other shorthands, using 'font-variant' resets unspecified 'font-variant' subproperties to their initial values."])
    assert units[1][2]=="It does not reset the values of 'font-language-override', 'font-feature-settings!!property' or 'font-variation-settings!!property'." and p['source_reset_exception_property_tokens_in_original_order']==EXCEPTIONS
    dfns=p['source_value_dfns'];matches=list(re.finditer(r'<dfn id="font-variant-(normal|none)-value" title="(normal|none)!!font-variant"\n\tdfn-for="font-variant" dfn-type="value">(normal|none)</dfn>',units[0][1]));assert len(matches)==len(dfns)==2
    for match,v,name in zip(matches,dfns,('normal','none')):
        assert match.groups()==(name,name,name) and (v['unicode_start'],v['unicode_end'])==(ss[0]['unicode_start']+match.start(),ss[0]['unicode_start']+match.end()) and span(v,'source_raw_value_dfn_sha256')==match.group() and [v[k] for k in ('source_value_name_original','source_value_id_original','source_title_original')]==[name,'font-variant-'+name+'-value',name+'!!font-variant']
    prop=p['source_property_definition'];rp=span(prop,'source_raw_property_definition_sha256');assert (prop['unicode_start'],prop['unicode_end'])==independent_lines(6660,6669);fields=[]
    for i,line in enumerate(rp.splitlines()):
        match=re.fullmatch(r'\t([^:\t]+):([\s\S]*)',line)
        if match:fields.append({'source_field_name_original':match.group(1),'source_value_after_colon_original':match.group(2),'ordinal_line_in_original_block':i+1})
    assert fields==prop['source_property_fields_in_original_order'] and [v['source_field_name_original'] for v in fields]==['Name','Value','Initial','Applies to','Inherited','Percentages','Computed value','Animation type'] and fields[0]['source_value_after_colon_original']==' font-variant'
    w=p['source_WPT_metadata'];rw=span(w,'source_raw_WPT_sha256');assert (w['unicode_start'],w['unicode_end'])==independent_lines(6671,6679) and [v.strip() for v in rw.splitlines()[1:-1]]==w['source_WPT_paths_in_original_order'] and len(w['source_WPT_paths_in_original_order'])==7
    env=span(p['source_envelope'],'source_raw_envelope_sha256');gaps=p['excluded_between_segment_source_gaps'];assert len(gaps)==1 and (gaps[0]['unicode_start'],gaps[0]['unicode_end'])==(ss[0]['unicode_end'],ss[1]['unicode_start']) and (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])==(ss[0]['unicode_start'],ss[-1]['unicode_end']);gap=span(gaps[0],'source_raw_gap_sha256');assert gaps[0]['training_prose'] is False and gap=='\n\n'
    assert len(env.encode())==sum(len(u[1].encode()) for u in units)+len(gap.encode())==1308 and sum(len(u[1].encode()) for u in units)==1306
    notices={name:(ROOT/e['cache']/e['git_blob_sha']).read_bytes() for name,e in bp['shared_git_document_licence_evidence'].items()};assert b'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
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
    expected={**groups,'LICENSE-NOTICE.txt':notice}
    assert set(g)==set(expected) and all(code(g[k])==code(v) for k,v in expected.items()) and code(m['counts'])==code(counts)
    assert m['whole_Fonts_document_or_continuous_task_completed'] is False and m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']==m['human_visual_review']=='not_performed'
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_complete_Fonts_variant_shorthand_seven_subproperties_normal_none_unspecified_reset_three_exceptions_multiline_dfns_corpus_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'both_entire_paragraphs_all_seven_subproperties_normal_none_unspecified_reset_and_three_exceptions_verified':True,'all_original_multiline_dfn_ids_titles_scope_attributes_span_tokens_and_global_offsets_preserved':True,'whole_property8fields_and_WPT7paths_outside_training_not_executed':True,'source_relations_not_new_samples_fonts_votes_or_browser_behavior_proof':True,'prior_external_quotation_hold_unresolved_feature_syntax_scopes_and_whole_Fonts_continuous_task_remain_open':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_fonts_east_asian_context.py':sha((ROOT/'scripts/validate_w3c_css_fonts_east_asian_context.py').read_bytes()),**av['independent_helper_fingerprints']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(v,ensure_ascii=False))
