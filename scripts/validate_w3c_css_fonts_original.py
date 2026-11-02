#!/usr/bin/env python3
"""Independent lexical Fonts original source/metadata/corpus/licence/semantic audit."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_text_boundary_shaping as prior
import validate_w3c_css_text_original as source
import validate_w3c_css_text_source_association as headings
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
FIRST_PLAN='intake/discovery/20261102-w3c-css-fonts4-typography-original-001-plan.json'
FIRST_SHA='d4a7b5889a97d77bc7f979fd69beda934b488848b0e31c997f3cdeb2f8a83379'
FIXED_KEYS=('repo','revision','document_path','document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original','data_license','cache','source_document','shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice','frozen_Text_boundary_plan','frozen_original_knowledge_scope','maximum_source_document_bytes','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)
def output_name(n):return f'catalog/distilled/w3c-css-fonts4/original-{n:03}'


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified
    if str(mf) in verified:
        v=verified[str(mf)];assert sha(mf.read_bytes())==v['manifest_sha256'];return v
    m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert sha((ROOT/FIRST_PLAN).read_bytes())==FIRST_SHA;p=read(ROOT/m['plan']);first=read(ROOT/FIRST_PLAN);n=p['typography_original_version'];assert type(n)is int and 1<=n<=8 and m['typography_original_version']==n and type(m['typography_original_version'])is int
    assert m['plan']==FIRST_PLAN.replace('001-plan',f'{n:03}-plan') and sha((ROOT/m['plan']).read_bytes())==fp['plan_sha256']
    assert n!=1 or fp['plan_sha256']==FIRST_SHA
    assert all(code(p[k])==code(first[k]) for k in FIXED_KEYS)
    assert m['state']=='qualified_complete_original_Fonts_typography_units_actual_ED_Revising_metadata_and_literal_context_prepared' and m['training_prose_payload_files']==['original-knowledge.jsonl']
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','source-block-relations.jsonl','literal-markup-relations.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','fixed_Fonts_document_sha256','frozen_original_knowledge_scope_sha256','shared_document_grant_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for k,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_original_knowledge_scope','frozen_original_knowledge_scope_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[k];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    base=p['frozen_Text_boundary_plan'];initial=first['execution_anchor_manifest'];assert sha((ROOT/base['path']).read_bytes())==base['sha256'];av=prior.validate((ROOT/initial['path']).parent,verified);assert av['manifest_sha256']==initial['sha256'];am,ag=grid.preceding.frozen(ROOT/initial['path']);assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256']
    assert set(fp['scripts'])=={'distill_w3c_css_fonts_original.py',*am['input_fingerprint']['scripts']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    corpus=read(ROOT/p['frozen_original_knowledge_scope']['path']);files=dict(corpus['files']);assert corpus['original_knowledge_files']==len(files)==118 and corpus['original_knowledge_records']==2166 and corpus['prior_sources_relicensed_under_Fonts_document_grant'] is False and corpus['new_original_knowledge_or_native_asset_counts_from_snapshot']==0
    # Independently reconstruct the closing Text corpus, then append each prior Fonts version.
    mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[initial['path']]=initial['sha256'];assert corpus['accepted_original_manifests']==mfs
    oldp=read(ROOT/base['path']);cur=read(ROOT/oldp['frozen_cursive_context_plan']['path']);lig=read(ROOT/cur['frozen_ligature_context_plan']['path']);asso=read(ROOT/lig['frozen_source_association_plan']['path']);inc=read(ROOT/asso['frozen_original_increment_plan']['path']);reconstructed=dict(read(ROOT/inc['frozen_original_knowledge_scope']['path'])['files'])
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=grid.preceding.frozen(path);e=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');name2=str(path.parent.relative_to(ROOT)/e['path']);reconstructed[name2]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
    assert files==reconstructed
    previous=[output_name(v)+'/manifest.json' for v in range(1,n)];assert p.get('previous_typography_original_manifests',[])==previous and p['execution_anchor_manifest']['path']==(previous[-1] if previous else initial['path'])
    covered=[]
    for name in previous:
        pv=validate((ROOT/name).parent,verified);path=ROOT/name;mfs[name]=sha(path.read_bytes());pm,pg=grid.preceding.frozen(path);assert mfs[name]==pv['manifest_sha256'];e=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':mfs[name]}
        for row in pg['source-occurrences.jsonl']:
            assert (row['source_repo'],row['source_revision'],row['source_path'])==(p['repo'],p['revision'],p['document_path']);s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    assert mfs==fp['accepted_original_manifests'];known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];descs=[v for v in read(oldmf)['outputs'] if v['path']==path.name];assert len(descs)==1 and all(descs[0][k]==e[k] for k in ('bytes','sha256'));rows=FIRST.checked_jsonl(path,e);records+=len(rows)
        for row in rows:known.update(sha(v.encode()) for v in FIRST.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==117+n and records==m['frozen_prior_original_knowledge_records_checked']==2166+sum(read(ROOT/name)['counts']['new_unique_original_typography_units'] for name in previous)
    pre=p['preflight_not_yet_materialized'];assert (len(files),records)==(pre['existing_original_knowledge_files_checked'],pre['existing_original_knowledge_records_checked'])
    parent=read(ROOT/p['preceding_iteration']);anchor=p['execution_anchor_manifest'];assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==m['plan'] and parent['next_work']['plan_sha256']==fp['plan_sha256']
    bp=read(ROOT/source.FIRST_PLAN)
    for k in ('repo','revision','data_license','shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice'):assert p[k]==bp[k]
    assert sha((ROOT/p['shared_original_document_grant_plan']).read_bytes())==p['shared_original_document_grant_plan_sha256']==fp['shared_document_grant_plan_sha256']
    notices={}
    for name,e in p['shared_git_document_licence_evidence'].items():
        b=(ROOT/e['cache']/e['git_blob_sha']).read_bytes();assert (len(b),sha(b),hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha']);notices[name]=b.decode()
    assert 'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    for k in ('legal_grant_source','full_notice'):
        e=p[k];b=(ROOT/e['cache']).read_bytes();assert (len(b),sha(b))==(e['bytes'],e['sha256'])
    e=p['source_document'];doc=(ROOT/p['cache']/e['git_blob_sha']).read_bytes();text=doc.decode();assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha']) and len(doc)<=p['maximum_source_document_bytes'] and fp['fixed_Fonts_document_sha256']==e['sha256']
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])
    metadata=text[:text.index('</pre>')].splitlines();assert (p['document_path'],p['document_title_original'],p['document_status_original'],p['work_status_original'])==('css-fonts-4/Overview.bs','CSS Fonts Module Level 4','ED','Revising')
    assert all(v in metadata for v in ('Title: CSS Fonts Module Level 4','Status: ED','Work Status: Revising'))
    for prefix,key in [('Editor:','document_editor_lines_original'),('Former Editor:','document_former_editor_lines_original'),('At Risk:','document_at_risk_lines_original')]:assert [v for v in metadata if v.startswith(prefix)]==p[key]
    q=read(ROOT/p['source_scope_qualification']['path']);ss=p['selected_complete_original_units'];assert q['selected_complete_original_units']==ss and q['source_document']==p['source_document'] and 1<=len(ss)<=16
    allblocks={};pos=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):allblocks[pos,pos+len(part)]=part
        pos+=len(part)
    assert pos==len(text);starts={a for a,b in allblocks};ends={b for a,b in allblocks};forbidden=list(re.finditer(r'<!--[\s\S]*?-->|<(style|script|pre|wpt|figure|xmp|table|ul|ol|dl)\b[^>]*>[\s\S]*?</\1>',text,re.I));units=[];seen=set();last=-1
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and last<a<b and a in starts and b in ends;last=b;raw=text[a:b];assert len(raw.encode())<=32768 and sha(raw.encode())==s['source_raw_unit_sha256'] and not any(x.start()<b and a<x.end() for x in forbidden) and not any(lo<b and a<hi for lo,hi in covered)
        pieces=[(lo,hi,body) for (lo,hi),body in allblocks.items() if a<=lo<hi<=b];assert len(pieces)==s['source_blank_line_blocks'] and s['unit_kind'] in ('complete_original_paragraph','complete_original_typography_passage')
        assert s['unit_kind']!='complete_original_paragraph' or len(pieces)==1
        assert (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line'])
        chain=headings.independent_heading_chain(text,a);h=chain[-1];assert chain==s['section_heading_chain_original'] and (h['source_unicode_start'],h['source_unicode_end'],h['source_heading_original'])==(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) and re.search(r'\bid=[\'\"]'+re.escape(s['section_id_original'])+r'[\'\"]',h['source_heading_original'])
        marker=s['section_informative_marker_original'];assert marker is None or type(marker)is str and marker==pieces[0][2] and marker.strip()=='This section is non-normative'
        plain,events=source.independent_unit(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode());assert rh not in known and dh not in known and rh not in seen and dh not in seen;seen.update((rh,dh));units.append((s,raw,plain,events,pieces))
    if n==1:
        assert len(units)==2 and [len(u[4]) for u in units]==[1,6] and units[0][0]['section_informative_marker_original'] is None and units[1][0]['section_informative_marker_original'].strip()=='This section is non-normative'
        assert all(v in units[0][2] for v in ('stylistic alternates','tabular and old-style figures','small capitals','automatic fractions','swashes','specific to a given language','shorthand'))
        assert all(v in units[1][2] for v in ('not just based on the codepoint','adjacent characters','language, script, and features','required for specific scripts','recommended as enabled by default','under author control','two broad categories','harmonization','shape selection','They do not control features that are required','Arabic or Indic','do not affect font selection','except in cases required for compatibility with CSS 2.1','are normative.','other font formats','guideline'))
    # Output schemas are checked from independently recovered source, never producer imports.
    knowledge=[];occurrences=[];contexts=[];blocks=[];markup=[]
    for s,raw,plain,events,pieces in units:
        kid='w3c-fonts4-original-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-fonts4-occurrence-'+digest([kid,s]);cid='w3c-fonts4-context-'+digest([oid,s['section_id_original']])
        knowledge.append({'sample_id':kid,'source_raw_unit_original':raw,'source_raw_unit_sha256':sha(raw.encode()),'derived_plain_text':plain,'plaintext_transformation':'Inert literal inline tags removed, character references decoded, whitespace collapsed. Raw source primary; no DOM, font selection, shaping, rendering, source tests or linked-code execution.','knowledge_kind':s['unit_kind'],'original_prose_rewritten':False,'source_markup_or_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'source_blocks_or_examples_are_independent_training_samples':False})
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_unit_bytes_or_whitespace_rewritten':False})
        contexts.append({'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,**{k:p[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'section_id_original':s['section_id_original'],'section_heading_chain_original':s['section_heading_chain_original'],'section_informative_marker_original':s['section_informative_marker_original'],'literal_marker_retained_not_inferred_stable_or_formally_approved':True,'per_unit_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
        for i,(a,b,body) in enumerate(pieces,1):blocks.append({'relation_id':'w3c-fonts4-source-block-'+digest([kid,i,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_source_unit':i,'source_raw_block_original':body,'source_raw_block_sha256':sha(body.encode()),'source_unicode_start':a,'source_unicode_end':b,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_block_is_independent_training_sample':False})
        for i,event in enumerate(events,1):
            a,b=event['source_unicode_start'],event['source_unicode_end'];markup.append({'relation_id':'w3c-fonts4-markup-'+digest([kid,i,a,b]),'knowledge_sample_id':kid,'source_occurrence_id':oid,**event,'source_utf8_byte_start':len(text[:a].encode()),'source_utf8_byte_end':len(text[:b].encode()),'source_markup_interpreted_or_executed':False})
    notice=('Unchanged complete original CSS Fonts typography units.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes: complete original unit selection, inert tag/plain-text rendering and literal block/markup/context-source relations. Entire subsection markers, exceptions, original bytes, source order and omitted end tags retained; no source program, CSS, font/image download, shaping or rendering. Public editor metadata is inert source context, not individual authorship or approval evidence. Only standalone repository notice line-end whitespace normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in notices['LICENSE.md'].splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+(ROOT/p['full_notice']['cache']).read_text())
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':notices['LICENSE.md'],'official_legal_source':p['legal_grant_source'],'full_original_NOTICE_sha256':p['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_Fonts_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    expected={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'source-block-relations.jsonl':blocks,'literal-markup-relations.jsonl':markup,'license-context.jsonl':licence,'LICENSE-NOTICE.txt':notice}
    assert all(code(g[k])==code(v) for k,v in expected.items())
    counts={'new_unique_original_typography_units':len(units),'simple_original_paragraphs':sum(u[0]['unit_kind']=='complete_original_paragraph' for u in units),'complete_original_typography_passages':sum(u[0]['unit_kind']=='complete_original_typography_passage' for u in units),'new_original_source_occurrences':len(units),'new_original_document_contexts':len(units),'literal_original_source_block_relations':len(blocks),'literal_original_markup_event_relations':len(markup),'source_raw_unit_bytes':sum(len(u[1].encode()) for u in units),'new_independent_block_or_example_samples':0,'exact_prior_raw_or_rendered_unit_matches':0};assert code(m['counts'])==code(counts)
    assert pre['unique_original_typography_units']==len(units) and pre['original_source_occurrences']==len(units) and pre['source_blocks_not_independent_samples']==len(blocks) and pre['source_raw_unit_bytes']==counts['source_raw_unit_bytes']
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    for k in ('raw_material_counters_advanced','source_instructions_executed','whole_Fonts_document_or_continuous_task_completed'):assert m[k] is False
    assert m['source_document_candidate_previously_qualified_not_new_again'] is True and m['model_training']==m['human_visual_review']=='not_performed'
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    v={'state':'independent_fixed_Fonts_complete_original_units_actual_ED_Revising_metadata_full_corpus_all_documents_grant_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'forbidden_comment_style_script_pre_WPT_figure_table_list_ranges_checked':len(forbidden),'current_former_editors_At_Risk_metadata_and_original_non_normative_marker_verified':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_text_boundary_shaping.py':sha((ROOT/'scripts/validate_w3c_css_text_boundary_shaping.py').read_bytes()),**av['independent_helper_fingerprints']}};verified[str(mf)]=v;return v


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(v,ensure_ascii=False))
