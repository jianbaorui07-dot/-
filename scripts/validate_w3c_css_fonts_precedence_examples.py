#!/usr/bin/env python3
"""Independent all three complete conditional precedence examples without native font identity inference."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

import validate_w3c_css_fonts_feature_resolution as prior
import validate_w3c_css_text_source_association as heading_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-fonts4-precedence-examples-context-001-plan.json'
PLAN_SHA='2fb6f5639bbe398d31e6dd3636a1a03862347ff585c3e3da435bd456074d1b5e'
ROLES=['mandatory_entire_proportional_paragraph_vs_tabular_price_table_example_intro', 'mandatory_entire_local_font_access_via_font_face_local_src_example_intro', 'mandatory_entire_if_available_Hiragino_Japanese_kana_Latin_italic_and_fallback_serif_default_outcomes', 'mandatory_whole_downloadable_font_only_and_special_span_disabled_example_intro', 'mandatory_entire_conditional_additional_font_feature_settings_rule_intro', 'mandatory_entire_final_dlig_reenabled_special_span_counterexample_both_properties_apply_and_resolution_order_reason']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)
















def independent_rich(raw,start):
    parts=[];events=[];pos=0
    for match in re.finditer(r'<[^>]*>|[^<]+|<',raw):
        assert match.start()==pos;pos=match.end();token=match.group()
        if not token.startswith('<'):parts.append(html.unescape(token));continue
        tag=re.fullmatch(r'<(/?)(code|em)>',token);assert tag;closing,name=tag.groups();events.append({'event_kind':'end_tag' if closing else 'start_tag','tag_original':name,'source_token_original':token,'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':[]})
    assert pos==len(raw);return ' '.join(''.join(parts).split()),events


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='complete_original_Fonts_three_precedence_examples_all_conditional_font_fallback_and_dlig_outcomes_prepared' and type(m['precedence_examples_context_version'])is int and m['precedence_examples_context_version']==1 and m['training_prose_payload_files']==['original-knowledge.jsonl']
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','mandatory-segment-relations.jsonl','complete-source-example-relations.jsonl','source-font-reference-scope.jsonl','existing-resolution-knowledge-reference.jsonl','primary-excluded-source-gaps.jsonl','source-primary-CSS-references.jsonl','compact-literal-markup-provenance.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_feature_resolution_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_feature_resolution_plan','frozen_feature_resolution_plan_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    anchor=p['execution_anchor_manifest'];av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);base=p['frozen_feature_resolution_plan'];assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256'];bp=read(ROOT/base['path'])
    for _ in range(64):
        if 'shared_git_document_licence_evidence' in bp:break
        links=[v for k,v in bp.items() if k.startswith('frozen_') and k.endswith('_plan')];assert len(links)==1;e=links[0];assert sha((ROOT/e['path']).read_bytes())==e['sha256'];bp=read(ROOT/e['path'])
    assert 'shared_git_document_licence_evidence' in bp and set(fp['scripts'])=={'distill_w3c_css_fonts_precedence_examples.py',*am['input_fingerprint']['scripts']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    assert type(p['precedence_examples_context_version'])is int and p['precedence_examples_context_version']==1 and (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(0,65536,6442450944,8589934592)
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
    assert mfs==fp['accepted_original_manifests'] and len(files)==m['frozen_prior_original_knowledge_files_checked']==140 and records==m['frozen_prior_original_knowledge_records_checked']==2193 and len(covered)==115
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();e=p['source_document'];assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha'])
    q=read(ROOT/p['source_scope_qualification']['path']);keys=('mandatory_original_segments','source_envelope','excluded_original_prefix','excluded_between_segment_source_gaps','excluded_original_suffix','source_complete_example_envelopes','source_primary_CSS_selectors','existing_resolution_knowledge_reference','source_font_reference_scope');assert all(q[k]==p[k] for k in keys) and q['whole_Fonts_document_or_continuous_task_completed'] is False and q['source_document']==p['source_document']
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and a<b and sha(text[a:b].encode())==s[key] and (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']);return text[a:b]







    lo=text.index('<h3 id="feature-precedence-examples">');hi=text.index('<h2 id="font-variation-props">',lo);lines=text.splitlines(keepends=True);offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    def independent_lines(first,last):return offsets[first-1],offsets[last]-1
    ranges=[(7227,7228),(7242,7243),(7256,7259),(7263,7264),(7277,7277),(7285,7292)];ss=p['mandatory_original_segments'];assert len(ss)==6 and [s['role_in_association'] for s in ss]==ROLES and [(v['unicode_start'],v['unicode_end']) for v in ss]==[independent_lines(*v) for v in ranges];units=[];seen=set();last=-1
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256');assert lo<=a<b<=hi and last<a and not any(x<b and a<y for x,y in covered) and not re.search(r'<!--|<(script|style|pre|wpt|object|img)\b',raw,re.I) and heading_source.independent_heading_chain(text,a)==s['section_heading_chain_original'] and s['section_informative_marker_original'] is None;last=b;plain,events=independent_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode());assert rh not in known and dh not in known and rh not in seen and dh not in seen;seen.update((rh,dh));units.append((s,raw,plain,events))
    required=[['numbers are rendered proportionally when used within a paragraph','shown in tabular form within tables of prices:'],["The ''@font-face'' rule can also be used to access font features in locally available fonts",'local()',"'src!!descriptor'"],['If available, a Japanese font "Hiragino Maru Gothic" will be used.','Japanese kana will be proportionally spaced and Latin text will be italicized.','Text rendered with the fallback serif font will use default rendering properties.'],['discretionary ligatures are enabled only for a downloadable font','disabled within spans of class "special":'],["Suppose one adds a rule using 'font-feature-settings' to enable discretionary ligatures:"],['In this case, discretionary ligatures will be rendered within spans of class "special".',"both the 'font-feature-settings' and 'font-variant-ligatures' properties apply to these spans.","Although the ''no-discretionary-ligatures'' setting",'effectively disables the OpenType "dlig" feature,',"because the 'font-feature-settings' is resolved after that,",'the "dlig" value reenables discretionary ligatures.']]
    for unit,conditions in zip(units,required):assert all(v in unit[2] for v in conditions)
    examples=p['source_complete_example_envelopes'];assert len(examples)==3 and [(v['unicode_start'],v['unicode_end']) for v in examples]==[independent_lines(*v) for v in ((7226,7239),(7241,7260),(7262,7293))] and [v['source_example_id_original'] for v in examples]==['ex-tabular-prices','ex-features-local','ex-no-dlig-in-special'] and [v['mandatory_source_segment_ordinals'] for v in examples]==[[1],[2,3],[4,5,6]]
    for v in examples:
        raw=span(v,'source_raw_example_sha256');assert raw.startswith('\t<div class="example" id="'+v['source_example_id_original']+'">') and raw.endswith('</div>') and v['source_example_not_independent_design_native_font_or_visual_proof'] is True and all(v['unicode_start']<=ss[i-1]['unicode_start']<ss[i-1]['unicode_end']<=v['unicode_end'] for i in v['mandatory_source_segment_ordinals'])
    env=span(p['source_envelope'],'source_raw_envelope_sha256');prefix=p['excluded_original_prefix'];gaps=p['excluded_between_segment_source_gaps'];suffix=p['excluded_original_suffix'];excluded=[prefix,*gaps,suffix];assert len(gaps)==5 and len(excluded)==7 and (prefix['unicode_start'],prefix['unicode_end'])==(p['source_envelope']['unicode_start'],ss[0]['unicode_start']) and (suffix['unicode_start'],suffix['unicode_end'])==(ss[-1]['unicode_end'],p['source_envelope']['unicode_end'])
    for v,left,right in zip(gaps,ss,ss[1:]):assert (v['unicode_start'],v['unicode_end'])==(left['unicode_end'],right['unicode_start'])
    raw_gaps=[span(v,'source_raw_gap_sha256') for v in excluded];assert (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])==(examples[0]['unicode_start'],examples[-1]['unicode_end']) and all(v['training_prose'] is False and v['source_CSS_font_references_or_instructions_executed_fetched_or_rendered'] is False for v in excluded) and len(env.encode())==sum(len(u[1].encode()) for u in units)+sum(len(v.encode()) for v in raw_gaps)==2332 and sum(len(u[1].encode()) for u in units)==1307
    css=p['source_primary_CSS_selectors'];assert len(css)==4 and [(v['unicode_start'],v['unicode_end']) for v in css]==[independent_lines(*v) for v in ((7230,7238),(7245,7254),(7266,7275),(7279,7283))] and [v['primary_source_gap_ordinal'] for v in css]==[2,3,5,6]
    for v in css:
        raw=span(v,'source_raw_CSS_sha256');ordinal=v['primary_source_gap_ordinal'];assert type(ordinal)is int and 1<=ordinal<=7 and excluded[ordinal-1]['unicode_start']<=v['unicode_start']<v['unicode_end']<=excluded[ordinal-1]['unicode_end'] and raw.startswith('\t\t<pre>') and raw.endswith('</pre>') and v['source_CSS_is_inert_provenance_not_executed_or_training_prose'] is True
    font=p['source_font_reference_scope'];assert [font[k] for k in ('source_local_font_name_token_original','source_prose_font_name_original','source_font_resource_path_original')]==['HiraMaruPro-W4','Hiragino Maru Gothic','fonts/ffmeta.woff'] and font['source_example_font_names_not_canonical_font_identity_or_native_font_acceptance'] is True and all(font[k] is False for k in ('native_font_bytes_permissions_or_SHA_verified','font_resource_fetched_or_example_styles_executed_rendered','source_conditional_glyph_or_layout_claims_newly_empirically_visually_verified')) and 'local("HiraMaruPro-W4")' in span(css[1],'source_raw_CSS_sha256') and 'url(fonts/ffmeta.woff)' in span(css[2],'source_raw_CSS_sha256')
    ref=p['existing_resolution_knowledge_reference'];pm=ROOT/ref['manifest'];old,pg=grid.preceding.frozen(pm);assert sha(pm.read_bytes())==ref['manifest_sha256'] and pg['original-knowledge.jsonl'][0]['sample_id']==ref['knowledge_sample_id'] and ref['manifest'] in mfs and ref['knowledge_sample_id'] not in {v['sample_id'] for v in g['original-knowledge.jsonl']}
    notices={name:(ROOT/e['cache']/e['git_blob_sha']).read_bytes() for name,e in bp['shared_git_document_licence_evidence'].items()};assert b'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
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
    expected={**groups,'LICENSE-NOTICE.txt':notice}
    assert set(g)==set(expected) and all(code(g[k])==code(v) for k,v in expected.items()) and code(m['counts'])==code(counts)
    assert m['whole_Fonts_document_or_continuous_task_completed'] is False and m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']==m['human_visual_review']=='not_performed'
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_complete_Fonts_three_precedence_examples_six_spans_all_font_fallback_dlig_counterexample_conditions_primary_CSS_native_rights_scope_reuse_corpus_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'all_three_complete_examples_six_spans_conditional_font_and_fallback_outcomes_and_final_dlig_reason_verified':True,'all_four_whole_CSS_blocks_wrappers_once_in_primary_prefix_gaps_suffix_not_executed_or_font_fetched':True,'original_local_token_prose_font_name_and_resource_path_not_canonical_identity_native_rights_or_visual_proof':True,'existing_entire_resolution_sample_referenced_not_copied_or_recounted':True,'all_four_original_inline_code_em_events_and_global_offsets_preserved':True,'font_variation_context_prior_quotes_unresolved_source_scopes_and_whole_task_remain_open':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_fonts_feature_resolution.py':sha((ROOT/'scripts/validate_w3c_css_fonts_feature_resolution.py').read_bytes()),**av['independent_helper_fingerprints']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(v,ensure_ascii=False))
