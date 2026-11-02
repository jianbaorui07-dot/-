#!/usr/bin/env python3
"""Independent CSS Text bytes/status/complete-unit/lexical-markup/prior-corpus/NOTICE audit."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

import validate_w3c_css_grid_ordered as prior
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
FIRST_PLAN='intake/discovery/20261102-w3c-css-text3-typography-original-001-plan.json'
FIRST_SHA='c87355562bfbb37c1557d83c5b4604941f925da66de33bf993ec91bc6a08a154'
ALLOWED={'p','div','strong','a','dfn','cite','code','span','em','b','i','abbr'}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def digest(v):return grid.digest(v)
def output_name(n):return f'catalog/distilled/w3c-css-text3/original-{n:03}'


def independent_unit(raw,start):
    events=[];text_parts=[];previous=0
    for match in re.finditer(r'<(/?)([A-Za-z][\w:-]*)([^>]*)>',raw):
        tag=match.group(2).lower();assert tag in ALLOWED;end=bool(match.group(1));attrs=[]
        if not end:
            for attribute in re.finditer(r'''([^\s=/>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?''',match.group(3)):
                name=attribute.group(1).lower();value=next((v for v in attribute.groups()[1:] if v is not None),None);assert not name.startswith('on') and name!='style';attrs.append([name,html.unescape(value) if value is not None else None])
            if tag in ('p','div'):assert attrs in ([['class','advisement']],[['class','note']],[['class','example']])
        else:assert not match.group(3).strip()
        text_parts.append(raw[previous:match.start()]);previous=match.end()
        events.append({'event_kind':'end_tag' if end else 'start_tag','tag_original':tag,'source_token_original':match.group(),'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':attrs})
    text_parts.append(raw[previous:]);text=''.join(text_parts);assert '<!--' not in text and not re.search(r'<[A-Za-z!/]',text)
    return ' '.join(html.unescape(text).split()),events


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified
    if str(mf) in verified:return verified[str(mf)]
    m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];ppath=ROOT/m['plan'];p=read(ppath);n=m['typography_original_version']
    assert type(n)is int and 1<=n<=8 and p['typography_original_version']==n and sha(ppath.read_bytes())==fp['plan_sha256'];assert sha((ROOT/FIRST_PLAN).read_bytes())==FIRST_SHA;first=read(ROOT/FIRST_PLAN)
    if n==1:assert fp['plan_sha256']==FIRST_SHA
    for key in ('repo','revision','document_path','document_title_original','document_status_original','work_status_original','document_editor_lines_original','data_license','cache','source_document','shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice','frozen_Grid_ordered_plan','maximum_source_document_bytes','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes'):assert type(p[key])==type(first[key]) and p[key]==first[key]
    assert m['state']=='qualified_complete_original_CSS_Text_typography_units_actual_ED_context_and_literal_markup_prepared'
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','source-block-relations.jsonl','literal-markup-relations.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','fixed_CSS_Text_document_sha256','shared_document_grant_plan_sha256','frozen_Grid_ordered_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    scripts={'distill_w3c_css_text_original.py','distill_w3c_css_grid_ordered.py','distill_w3c_css_grid_sizing.py','distill_w3c_css_grid_painting_note.py','distill_w3c_css_grid_token_paragraph.py','distill_w3c_css_grid_structured.py','distill_w3c_css_grid_occurrence_reuse.py','distill_w3c_css_grid_original.py','distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    assert set(fp['scripts'])==scripts
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    base,scope,anchor=[p[k] for k in ('frozen_Grid_ordered_plan','source_scope_qualification','execution_anchor_manifest')]
    for e,key in [(base,'frozen_Grid_ordered_plan_sha256'),(scope,'qualified_source_scope_sha256'),(anchor,'execution_anchor_manifest_sha256')]:assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[key]
    bm_path=ROOT/first['execution_anchor_manifest']['path'];bm,bg=grid.preceding.frozen(bm_path)
    if 'Text_prior_Grid_ordered_source' not in verified:verified['Text_prior_Grid_ordered_source']=prior.validate(bm_path.parent,verified)
    assert sha(bm_path.read_bytes())==first['execution_anchor_manifest']['sha256'] and bm['plan']==base['path'] and bm['input_fingerprint']['plan_sha256']==base['sha256']
    ordered=read(ROOT/base['path']);sizing=read(ROOT/ordered['frozen_sizing_passage_plan']['path']);painting=read(ROOT/sizing['frozen_painting_note_plan']['path']);token=read(ROOT/painting['frozen_token_paragraph_plan']['path']);structured=read(ROOT/token['frozen_structured_plan']['path']);bp=read(ROOT/structured['frozen_document_plan']['path'])
    for key in ('shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice','data_license'):assert p[key]==bp[key]
    shared=ROOT/p['shared_original_document_grant_plan'];assert sha(shared.read_bytes())==p['shared_original_document_grant_plan_sha256']==fp['shared_document_grant_plan_sha256'];notices={}
    for name,e in p['shared_git_document_licence_evidence'].items():
        raw=(ROOT/e['cache']/e['git_blob_sha']).read_bytes();assert len(raw)==e['bytes'] and sha(raw)==e['sha256'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==e['git_blob_sha'];notices[name]=raw.decode()
    assert 'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    assert (p['repo'],p['revision'],p['document_path'],p['document_title_original'],p['document_status_original'],p['work_status_original'])==('w3c/csswg-drafts','fc3afa7b2f8ae4efe724da7f88f42b00499ce94c','css-text-3/Overview.bs','CSS Text Module Level 3','ED','Testing')
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])
    doc=(ROOT/p['cache']/p['source_document']['git_blob_sha']).read_bytes();e=p['source_document'];assert len(doc)==e['bytes']==317103 and sha(doc)==e['sha256']==fp['fixed_CSS_Text_document_sha256'] and hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==e['git_blob_sha'];text=doc.decode()
    assert 'Title: CSS Text Module Level 3\n' in text and 'Status: ED\n' in text and 'Work Status: Testing\n' in text and [line for line in text.splitlines() if line.startswith('Editor:')]==p['document_editor_lines_original']
    previous=[output_name(v)+'/manifest.json' for v in range(1,n)];assert p.get('previous_typography_original_manifests',[])==previous and anchor['path']==(previous[-1] if previous else first['execution_anchor_manifest']['path'])
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==m['plan'] and parent['next_work']['plan_sha256']==fp['plan_sha256']
    files=dict(read(ROOT/bp['prior_original_knowledge_scope'])['files']);mfs=dict(bm['input_fingerprint']['accepted_original_manifests']);mfs[str(bm_path.relative_to(ROOT))]=sha(bm_path.read_bytes())
    for name in previous:validate((ROOT/name).parent,verified);mfs[name]=sha((ROOT/name).read_bytes())
    assert fp['accepted_original_manifests']==mfs
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=grid.preceding.frozen(path);entry=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/entry['path'])]={'bytes':entry['bytes'],'sha256':entry['sha256'],'source_manifest':name,'source_manifest_sha256':h}
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];entries=[x for x in read(oldmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'));oldrows=FIRST.checked_jsonl(path,e);records+=len(oldrows)
        for row in oldrows:known.update(sha(s.encode()) for s in FIRST.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==102+n and records==m['frozen_prior_original_knowledge_records_checked']==2134+sum(read(ROOT/name)['counts']['new_unique_original_typography_units'] for name in previous)
    q=read(ROOT/scope['path']);ss=p['selected_complete_original_units'];assert q['selected_complete_original_units']==ss and q['source_document']==p['source_document'] and 1<=len(ss)<=16
    allblocks={};pos=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):allblocks[pos,pos+len(part)]=part
        pos+=len(part)
    assert pos==len(text);starts={a for a,b in allblocks};ends={b for a,b in allblocks};comments=list(re.finditer(r'<!--.*?-->',text,re.S));forbidden=list(re.finditer(r'<(style|script|pre|wpt|figure)\b[^>]*>.*?</\1>',text,re.I|re.S))
    expected_k=[];expected_o=[];expected_c=[];expected_b=[];expected_markup=[];seen=set();last=-1;unit_info=[]
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and last<a<b and a in starts and b in ends;last=b;raw=text[a:b];assert len(raw.encode())<=32768 and sha(raw.encode())==s['source_raw_unit_sha256']
        selected_blocks=[(lo,hi,body) for (lo,hi),body in allblocks.items() if a<=lo<hi<=b];assert len(selected_blocks)==s['source_blank_line_blocks'];assert s['unit_kind'] in ('complete_original_paragraph','complete_original_typography_language_passage')
        if s['unit_kind']=='complete_original_paragraph':assert len(selected_blocks)==1
        assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
        heading=list(re.finditer(r'<h[23]\b[^>]*>.*?</h[23]>',text[:a],re.S))[-1];assert (heading.start(),heading.end(),heading.group())==(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) and re.search(r'\bid=[\'\"]'+re.escape(s['section_id_original'])+r'[\'\"]',heading.group()) and s['section_informative_marker_original'] is None
        assert not any(c.start()<b and a<c.end() for c in comments+forbidden)
        derived,events=independent_unit(raw,a);h=sha(raw.encode());assert h not in known and sha(derived.encode()) not in known and h not in seen;seen.add(h);unit_info.append((s,raw))
        kid='w3c-text3-original-'+digest([p['repo'],p['revision'],p['document_path'],h]);oid='w3c-text3-occurrence-'+digest([kid,s]);cid='w3c-text3-context-'+digest([oid,s['section_id_original']])
        expected_k.append({'sample_id':kid,'source_raw_unit_original':raw,'source_raw_unit_sha256':h,'derived_plain_text':derived,'plaintext_transformation':'Reviewed literal inline/context tags removed with inert HTMLParser events; character references decoded and whitespace collapsed. Raw source is primary. No tree/paragraph closure/advisement scope, external targets, authorship or approval inferred.','knowledge_kind':s['unit_kind'],'original_prose_rewritten':False,'source_markup_or_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False,'source_blocks_or_examples_are_independent_training_samples':False})
        expected_o.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_unit_bytes_or_whitespace_rewritten':False})
        expected_c.append({'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':p['document_title_original'],'document_status_original':p['document_status_original'],'work_status_original':p['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':p['document_editor_lines_original'],'literal_tag_events_do_not_infer_paragraph_closure_or_advisement_scope':True,'per_unit_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
        for index,(lo,hi,body) in enumerate(selected_blocks,1):expected_b.append({'relation_id':'w3c-text3-source-block-'+digest([kid,index,lo,hi]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'ordinal_in_source_unit':index,'source_raw_block_original':body,'source_raw_block_sha256':sha(body.encode()),'source_unicode_start':lo,'source_unicode_end':hi,'source_utf8_byte_start':len(text[:lo].encode()),'source_utf8_byte_end':len(text[:hi].encode()),'source_block_is_independent_training_sample':False})
        for index,event in enumerate(events,1):
            lo,hi=event['source_unicode_start'],event['source_unicode_end'];expected_markup.append({'relation_id':'w3c-text3-markup-'+digest([kid,index,lo,hi]),'knowledge_sample_id':kid,'source_occurrence_id':oid,**event,'source_utf8_byte_start':len(text[:lo].encode()),'source_utf8_byte_end':len(text[:hi].encode()),'source_markup_interpreted_or_executed':False})
    assert g['original-knowledge.jsonl']==expected_k and g['source-occurrences.jsonl']==expected_o and g['document-contexts.jsonl']==expected_c and g['source-block-relations.jsonl']==expected_b and g['literal-markup-relations.jsonl']==expected_markup
    original_notice=notices['LICENSE.md'];official=(ROOT/p['full_notice']['cache']).read_text();assert sha(official.encode())==p['full_notice']['sha256']
    notice=('Unchanged complete original CSS Text typography units.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Text Module Level 3; Status: ED; Work Status: Testing.\nDerivative changes: complete original unit selection, inert tag/plain-text rendering and literal block/markup/context-source relations. All raw bytes, notes, examples and omitted source end tags retained. No DOM/stylesheet/code execution, paragraph closure/advisement-scope or approval/authorship inference. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice and g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':p['legal_grant_source'],'full_original_NOTICE_sha256':p['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_actual_new_Text_document':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    counts={'new_unique_original_typography_units':len(ss),'simple_original_paragraphs':sum(s['unit_kind']=='complete_original_paragraph' for s in ss),'complete_original_language_typography_passages':sum(s['unit_kind']=='complete_original_typography_language_passage' for s in ss),'new_original_source_occurrences':len(expected_o),'new_original_document_contexts':len(expected_c),'literal_original_source_block_relations':len(expected_b),'literal_original_markup_event_relations':len(expected_markup),'source_raw_unit_bytes':sum(len(raw.encode()) for _,raw in unit_info),'new_independent_block_or_example_samples':0,'exact_prior_raw_or_rendered_unit_matches':0};assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for key in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[key])is int and m[key]==0
    assert m['source_document_candidate_previously_qualified_not_new_again'] is True and m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed' and sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    report={'state':'independent_fixed_CSS_Text_ED_typography_units_complete_context_literal_markup_prior_versions_corpus_document_grant_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'actual_Text_ED_Testing_metadata_verified_without_Grid_CRD_inheritance':True,'explicit_all_documents_grant_applied_to_actual_fixed_Text_source':True,'raw_unit_block_UTF8_line_citation_literal_tag_and_null_attribute_provenance_verified':True,'forbidden_style_script_pre_WPT_figure_ranges_checked':len(forbidden),'paragraph_closure_advisement_scope_external_targets_or_approval_not_inferred':True,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'earlier_typography_versions_independently_audited':n-1,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in ['validate_w3c_css_grid_ordered.py','validate_w3c_css_grid_sizing.py','validate_w3c_css_grid_painting_note.py','validate_w3c_css_grid_token_paragraph.py','validate_w3c_css_grid_structured.py','validate_w3c_css_grid_occurrence_reuse.py','validate_w3c_css_grid_original.py','validate_w3c_css_named_colour.py','validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}
    verified[str(mf)]=report;return report


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted audit bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
