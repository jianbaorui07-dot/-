#!/usr/bin/env python3
"""Independent fixed Grid document/raw-paragraph/entity/provenance and notice audit."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_named_colour as preceding

ROOT=Path(__file__).resolve().parents[1]
FIRST_PLAN='intake/discovery/20261102-w3c-css-grid1-original-001-plan.json'
FIRST_SHA='94baa67b6b9e044a26240f3ad72e264603e2bac9d6a15006ec07ebb287c433a8'


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes(),object_pairs_hook=preceding.prior_context.earlier.first.unique)
def digest(value):return preceding.digest(value)[:24]


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified
    if str(mf) in verified:return verified[str(mf)]
    m,g=preceding.frozen(mf);fp=m['input_fingerprint'];n=m['original_version']
    assert type(n)is int and 1<=n<=8
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','topic-index.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert m['state']=='fixed_licensed_original_CSS_Grid_paragraphs_and_complete_document_notices_prepared'
    ppath=ROOT/m['plan'];assert sha(ppath.read_bytes())==fp['plan_sha256'];p=read(ppath)
    assert p.get('original_version',1)==n
    baseline=ROOT/FIRST_PLAN;assert sha(baseline.read_bytes())==FIRST_SHA;bp=read(baseline)
    if n==1:assert fp['plan_sha256']==FIRST_SHA
    assert set(fp)=={'plan_sha256','fixed_Grid_document_sha256','shared_document_grant_plan_sha256','prior_original_knowledge_scope_sha256','accepted_additional_original_knowledge_manifests','execution_anchor_manifest_sha256','scripts'}
    assert set(fp['scripts'])=={'distill_w3c_css_grid_original.py','distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    for key in ('repo','revision','document_path','document_title_original','document_status_original','work_status_original','data_license','cache','source_document',
                'shared_original_document_grant_plan','shared_original_document_grant_plan_sha256','shared_git_document_licence_evidence','legal_grant_source','full_notice',
                'document_editor_lines_original','prior_original_knowledge_scope','prior_original_knowledge_scope_sha256','accepted_CSS_original_knowledge_manifests',
                'execution_anchor_manifest','execution_anchor_manifest_sha256','maximum_source_document_bytes','maximum_new_download_bytes','maximum_new_payload_bytes','minimum_free_bytes','pending_archive_limit_bytes'):
        assert type(p[key])==type(bp[key]) and p[key]==bp[key]
    assert (p['repo'],p['revision'],p['document_path'],p['document_title_original'],p['document_status_original'],p['work_status_original'])==('w3c/csswg-drafts','fc3afa7b2f8ae4efe724da7f88f42b00499ce94c','css-grid-1/Overview.bs','CSS Grid Layout Module Level 1','CRD','Testing')
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])
    assert (p['maximum_new_download_bytes'],p['maximum_source_document_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(0,524288,262144,6442450944,8589934592)
    if 'preceding_named_colour_source' not in verified:verified['preceding_named_colour_source']=preceding.validate((ROOT/p['execution_anchor_manifest']).parent)
    assert sha((ROOT/p['execution_anchor_manifest']).read_bytes())==p['execution_anchor_manifest_sha256']==fp['execution_anchor_manifest_sha256']
    shared=ROOT/p['shared_original_document_grant_plan'];assert sha(shared.read_bytes())==p['shared_original_document_grant_plan_sha256']==fp['shared_document_grant_plan_sha256']
    shared_plan=read(shared);notices={}
    assert set(p['shared_git_document_licence_evidence'])=={'LICENSE.md','README.markdown'}
    for name,e in p['shared_git_document_licence_evidence'].items():
        raw=(ROOT/e['cache']/e['git_blob_sha']).read_bytes()
        assert len(raw)==e['bytes'] and sha(raw)==e['sha256']
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==e['git_blob_sha']
        assert {k:e[k] for k in ('git_blob_sha','bytes','sha256')}==shared_plan['files'][name];notices[name]=raw.decode()
    assert 'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    assert p['legal_grant_source']==shared_plan['legal_grant_source'] and p['full_notice']==shared_plan['full_notice']
    doc=(ROOT/p['cache']/p['source_document']['git_blob_sha']).read_bytes();e=p['source_document']
    assert len(doc)==e['bytes']==328096 and sha(doc)==e['sha256']==fp['fixed_Grid_document_sha256']
    assert hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==e['git_blob_sha'];text=doc.decode()
    assert 'Title: CSS Grid Layout Module Level 1\n' in text and 'Status: CRD\n' in text and 'Work Status: Testing\n' in text
    assert p['document_editor_lines_original']==[line for line in text.splitlines() if re.match(r'^(?:Former editor|Editor):',line)]
    original_scope=ROOT/p['prior_original_knowledge_scope'];assert sha(original_scope.read_bytes())==p['prior_original_knowledge_scope_sha256']==fp['prior_original_knowledge_scope_sha256']
    files=dict(read(original_scope)['files']);previous=[f'catalog/distilled/w3c-css-grid1/original-{v:03}/manifest.json' for v in range(1,n)]
    assert p.get('previous_Grid_original_manifests',[])==previous
    assert set(fp['accepted_additional_original_knowledge_manifests'])==set(p['accepted_CSS_original_knowledge_manifests'])|set(previous)
    for name in list(p['accepted_CSS_original_knowledge_manifests'])+previous:
        path=ROOT/name;pm,pg=preceding.frozen(path);mh=sha(path.read_bytes());assert mh==fp['accepted_additional_original_knowledge_manifests'][name]
        if name in previous:validate(path.parent,verified)
        else:assert mh==p['accepted_CSS_original_knowledge_manifests'][name]
        for script,h in pm['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==h
        assert sha((ROOT/pm['plan']).read_bytes())==pm['input_fingerprint']['plan_sha256']
        e=next(x for x in pm['outputs'] if x['path']=='original-knowledge.jsonl');file=str(path.parent.relative_to(ROOT)/e['path']);files[file]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':mh}
    known=set();record_count=0
    for name,e in files.items():
        path=ROOT/name;pmf=ROOT/e['source_manifest'];assert path.parent==pmf.parent and sha(pmf.read_bytes())==e['source_manifest_sha256']
        entries=[x for x in read(pmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'))
        rows=preceding.prior_context.earlier.first.checked_jsonl(path,e);record_count+=len(rows)
        for row in rows:known.update(sha(s.encode()) for s in preceding.prior_context.earlier.first.strings(row))
    assert (len(files),record_count)==(m['frozen_prior_original_knowledge_files_checked'],m['frozen_prior_original_knowledge_records_checked'])
    if n==1:assert (len(files),record_count)==(90,2069)
    if n==1:parent=ROOT/'catalog/iteration-20261102-w3c-css-named-colour-metadata-001.json'
    else:parent=ROOT/('catalog/iteration-'+Path(read(ROOT/previous[-1])['plan']).name[:8]+f'-w3c-css-grid1-original-{n-1:03}.json')
    parent_record=read(parent);assert parent_record['next_work']['plan']==m['plan'] and parent_record['next_work']['plan_sha256']==fp['plan_sha256']
    # Split independently, retaining delimiters to audit the exact blank-line boundaries.
    blocks={};position=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):blocks[position,position+len(part)]=part
        position+=len(part)
    assert position==len(text)
    ss=p['selected_complete_original_paragraphs'];assert type(p['maximum_selected_original_paragraphs'])is int and 1<=len(ss)==p['maximum_selected_original_paragraphs']<=16
    expected_k=[];expected_o=[];expected_c=[];expected_t=[];previous_end=-1;new_hashes=set();raw_bytes=0
    patterns=[('two-dimensional-sizing-and-alignment',r'\b(?:2-dimensional|two-dimensional|alignment|sizing|columns|rows)\b'),('responsive-space-and-orientation',r'\b(?:space|orientation|device|adapt|responsive)\w*'),('source-order-semantics-and-navigation',r'\b(?:source order|source ordering|semantic|speech|navigation|accessibility)\b'),('grid-and-flex-layout-comparison',r'\b(?:Grid Layout|grid layout|Grid|Flexbox|Flexible Box Layout)\b')]
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and previous_end<a<b;previous_end=b
        raw=blocks[a,b];h=sha(raw.encode());plain=preceding.prior_context.earlier.first.independent_plain(raw)
        assert h==s['source_raw_block_sha256'] and h not in new_hashes and h not in known and sha(plain.encode()) not in known
        assert len(raw.encode())<=8192;raw_bytes+=len(raw.encode());new_hashes.add(h)
        assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end'])
        assert (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
        assert ' '.join(raw.split()).startswith(s['minimal_start_evidence'])
        section=s['section_id_original'];boundary=p['source_section_boundaries_original'][section];begin=text.index(boundary['start']);end=text.index(boundary['end'],begin+len(boundary['start']))
        assert re.match(r'<h[234] id=["\']'+re.escape(section)+r'["\']',boundary['start']) and begin<a<b<end
        marker=s['section_informative_marker_original']
        if marker is not None:assert marker=='This section is not normative.' and '<em>'+marker+'</em>' in text[begin:a]
        else:assert 'This section is not normative.' not in text[begin:a]
        kid='w3c-grid-original-'+digest([p['repo'],p['revision'],p['document_path'],h]);oid='w3c-grid-occurrence-'+digest([kid,s])
        expected_k.append({'sample_id':kid,'source_raw_block_original':raw,'source_raw_block_sha256':h,'derived_plain_text':plain,'plaintext_transformation':'Reviewed inert inline tags removed, HTML character references decoded, whitespace collapsed. Exact raw original is primary; source links and reference tokens are not followed or given invented targets.','knowledge_kind':'original_attributed_CRD_layout_document_paragraph','original_prose_rewritten':False,'universal_aesthetic_rule':False,'independent_scientific_or_human_visual_validation':False,'human_preference_vote':False,'source_instructions_executed':False})
        expected_o.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_block_bytes_or_whitespace_rewritten':False})
        expected_c.append({'context_id':'w3c-grid-context-'+digest([oid,section]),'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':p['document_title_original'],'document_status_original':p['document_status_original'],'work_status_original':p['work_status_original'],'section_id_original':section,'section_informative_marker_original':marker,'document_editor_lines_original':p['document_editor_lines_original'],'per_paragraph_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
        for label,pattern in patterns:
            hits=[{'unicode_start':m.start(),'unicode_end':m.end(),'exact_match_original':m.group()} for m in re.finditer(pattern,plain,re.I)]
            if hits:expected_t.append({'sample_id':kid,'topic':label,'literal_pattern':pattern,'derived_text_literal_matches':hits,'classification_is_independently_verified_semantics':False})
    assert g['original-knowledge.jsonl']==expected_k and g['source-occurrences.jsonl']==expected_o and g['document-contexts.jsonl']==expected_c and g['topic-index.jsonl']==expected_t
    official=(ROOT/p['full_notice']['cache']).read_text();assert sha(official.encode())==p['full_notice']['sha256']
    notice=('Unchanged complete original paragraphs from '+p['document_title_original']+' (original Status: '+p['document_status_original']+').\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nDerivative changes: complete paragraph selection, deterministic inert plain-text rendering, provenance/context/literal-topic indices. Original paragraph bytes and source entities are unchanged; no publication date, per-paragraph authorship or approval inferred. Only standalone repo notice line-end whitespace is normalized; exact original notice is retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in notices['LICENSE.md'].splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice
    assert g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':notices['LICENSE.md'],'shared_repository_notice_git_blob_sha':p['shared_git_document_licence_evidence']['LICENSE.md']['git_blob_sha'],'official_legal_source':p['legal_grant_source'],'full_original_NOTICE_sha256':p['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    counts={'new_unique_original_Grid_knowledge_samples':len(ss),'new_original_source_occurrences':len(ss),'new_original_document_contexts':len(ss),'literal_topic_entries':len(expected_t),'original_raw_paragraph_bytes':raw_bytes,'original_informative_occurrences':sum(s['section_informative_marker_original'] is not None for s in ss),'exact_prior_raw_or_rendered_text_matches':0,'new_human_preference_votes_or_native_assets':0}
    assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for key in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[key])is int and m[key]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed'
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    report={'state':'independent_fixed_Grid_original_paragraphs_entities_CRD_inherited_context_prior_corpus_and_full_notice_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'complete_fixed_Git_document_shared_explicit_document_grant_and_source_status_verified':True,'raw_original_entities_whitespace_blocks_UTF8_lines_and_inherited_informative_markers_verified':True,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':record_count,'accepted_Grid_prior_versions_independently_audited':n-1,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in ['validate_w3c_css_named_colour.py','validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}
    verified[str(mf)]=report;return report


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True,type=Path);parser.add_argument('--report',type=Path);args=parser.parse_args();v=validate(args.output)
    if args.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if args.report.exists():assert args.report.read_bytes()==raw,'Preserve accepted audit report bytes'
        else:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
