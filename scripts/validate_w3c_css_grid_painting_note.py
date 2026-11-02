#!/usr/bin/env python3
"""Independent whole painting-order/raw p.note/hold/context/licence audit."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re

import validate_w3c_css_grid_token_paragraph as prior
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-grid1-painting-note-001-plan.json'
PLAN_SHA='55c50bdad667cc2291106f1475c98a1d514ab1a16ba1cf49b84431a031b1db1b'
NOTE="<p class='note'>"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def digest(v):return grid.digest(v)


class ActualNote(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.starts=[];self.ends=[];self.data=[]
    def handle_starttag(self,tag,attrs):self.starts.append((tag,attrs))
    def handle_endtag(self,tag):self.ends.append(tag)
    def handle_data(self,data):self.data.append(data)
    def handle_comment(self,data):raise AssertionError('Source comment excluded')


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='qualified_complete_original_Grid_painting_order_and_actual_note_passage_prepared' and type(m['painting_note_version'])is int and m['painting_note_version']==1
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','note-member-relations.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_token_paragraph_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    assert set(fp['scripts'])=={'distill_w3c_css_grid_painting_note.py','distill_w3c_css_grid_token_paragraph.py','distill_w3c_css_grid_structured.py','distill_w3c_css_grid_occurrence_reuse.py','distill_w3c_css_grid_original.py','distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    for script,h in fp['scripts'].items():assert Path(script).name==script and sha((ROOT/'scripts'/script).read_bytes())==h
    tp,anchor,scope=[p[k] for k in ('frozen_token_paragraph_plan','execution_anchor_manifest','source_scope_qualification')]
    for e,key in [(tp,'frozen_token_paragraph_plan_sha256'),(anchor,'execution_anchor_manifest_sha256'),(scope,'qualified_source_scope_sha256')]:assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[key]
    av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);tokenplan=read(ROOT/tp['path']);structuredplan=read(ROOT/tokenplan['frozen_structured_plan']['path']);bp=read(ROOT/structuredplan['frozen_document_plan']['path'])
    assert am['plan']==tp['path'] and am['input_fingerprint']['plan_sha256']==tp['sha256']
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    files=dict(read(ROOT/bp['prior_original_knowledge_scope'])['files']);mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[anchor['path']]=anchor['sha256'];assert fp['accepted_original_manifests']==mfs
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=grid.preceding.frozen(path);e=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];entries=[x for x in read(oldmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'));rows=FIRST.checked_jsonl(path,e);records+=len(rows)
        for row in rows:known.update(sha(s.encode()) for s in FIRST.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==99 and records==m['frozen_prior_original_knowledge_records_checked']==2130
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();assert len(doc)==328096 and sha(doc)==p['source_document']['sha256'] and hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==p['source_document']['git_blob_sha']
    s=p['selected_complete_original_passage'];a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and (a,b)==(48391,49176);raw=text[a:b]
    assert sha(raw.encode())==s['source_raw_passage_sha256'] and text[a-2:a]=='\n\n' and text[b:].startswith('\n\n\t<div class="example">')
    assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
    blocks=re.split(r'\n{2,}',raw);assert len(blocks)==s['source_blank_line_block_count']==2
    assert s['original_note_opening_tag']==NOTE and s['original_note_explicit_closing_tag_omitted'] is True and '</p>' not in raw and '<div' not in raw
    heading=list(re.finditer(r'<h3\b[^>]*>.*?</h3>',text[:a],re.S))[-1];assert (heading.start(),heading.end(),heading.group())==(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) and s['section_id_original']=='z-order' and s['section_informative_marker_original'] is None
    comments=list(re.finditer(r'<!--.*?-->',text,re.S));assert len(comments)==34 and not any(c.start()<b and a<c.end() for c in comments)
    q=read(ROOT/scope['path']);old=q['previous_scope'];assert sha((ROOT/old['path']).read_bytes())==old['sha256'];oq=read(ROOT/old['path']);qualified=[h for h in oq['remaining_held_source_blocks_not_materialized'] if a<=h['unicode_start']<h['unicode_end']<=b];remaining=[h for h in oq['remaining_held_source_blocks_not_materialized'] if h not in qualified]
    assert q['qualified_two_original_held_blocks']==qualified and len(qualified)==2 and q['selected_complete_original_passage']==s and q['remaining_held_source_blocks_not_materialized']==remaining and len(remaining)==10
    assert s['main_original_block']==qualified[0] and s['note_original_block']==qualified[1]
    for h in qualified+remaining:assert sha(text[h['unicode_start']:h['unicode_end']].encode())==h['source_raw_block_sha256']
    assert sha(blocks[0].encode())==qualified[0]['source_raw_block_sha256'] and sha(blocks[1].encode())==qualified[1]['source_raw_block_sha256']
    # The producer selects the exact literal opening tag; the audit parses its
    # actual events and verifies no explicit p end tag or further element exists.
    parser=ActualNote();parser.feed(blocks[1]);parser.close();assert parser.starts==[('p',[('class','note')])] and parser.ends==[]
    main=FIRST.independent_plain(blocks[0]);note=' '.join(''.join(parser.data).split());derived=main+' '+note
    assert note=='Note: Descendants that are positioned outside a grid item still participate in any stacking context established by the grid item.'
    assert 'order-modified document order' in main and "'position' is ''static''" in main and sha(raw.encode()) not in known and sha(derived.encode()) not in known
    kid='w3c-grid-structured-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-structured-occurrence-'+digest([kid,s]);cid='w3c-grid-structured-context-'+digest([oid,s['section_id_original']])
    assert g['original-knowledge.jsonl']==[{'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_plain_text':derived,'derived_original_main_paragraph_plain_text':main,'derived_actual_note_plain_text':note,'original_note_opening_tag':NOTE,'original_note_explicit_closing_tag_omitted':True,'knowledge_kind':'complete_original_attributed_CRD_layout_painting_order_with_actual_note','note_is_independent_training_sample':False,'original_prose_rewritten':False,'source_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    assert g['source-occurrences.jsonl']==[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_passage_bytes_or_whitespace_rewritten':False}]
    assert g['document-contexts.jsonl']==[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'document_editor_lines_original':bp['document_editor_lines_original'],'per_passage_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    ns=s['note_original_block'];lo,hi=ns['unicode_start'],ns['unicode_end']
    assert g['note-member-relations.jsonl']==[{'relation_id':'w3c-grid-note-member-'+digest([kid,lo,hi]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'relation_kind':'actual_source_note_member_of_complete_passage','original_note_opening_tag':NOTE,'original_note_explicit_closing_tag_omitted':True,'source_note_block_original':text[lo:hi],'source_note_block_sha256':sha(text[lo:hi].encode()),'source_unicode_start':lo,'source_unicode_end':hi,'source_utf8_byte_start':len(text[:lo].encode()),'source_utf8_byte_end':len(text[:hi].encode()),'derived_actual_note_plain_text':note,'note_is_independent_training_sample':False,'original_source_closing_tag_inserted':False}]
    e=bp['shared_git_document_licence_evidence']['LICENSE.md'];original=(ROOT/e['cache']/e['git_blob_sha']).read_text();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(original.encode())==e['sha256'] and sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original Grid painting-order paragraph and actual descendant-stacking note.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: exact two-block passage selection, inert inline/plain-text rendering and actual note/source-context relation. Original p note markup and omitted explicit end tag retained; no following example, figures or code included, no approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice and g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    counts={'new_unique_complete_original_Grid_source_passages':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'source_blank_line_blocks':2,'actual_original_note_membership_relations':1,'new_independent_note_training_samples':0,'source_raw_passage_bytes':len(raw.encode()),'resolved_exact_source_held_blocks':2,'remaining_held_source_blocks':10,'exact_prior_raw_or_rendered_passage_matches':0};assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed' and sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    return {'state':'independent_complete_original_Grid_painting_order_actual_note_omitted_end_tag_source_scope_prior_corpus_and_full_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'all_prior_Grid_original_occurrence_structured_and_token_outputs_independently_audited':True,'complete_main_and_actual_outside_descendant_note_preserved_together':True,'actual_p_note_omitted_closing_tag_preserved_without_invented_markup':True,'following_example_figures_images_and_code_excluded':True,'remaining_10_original_held_blocks_verified_without_promotion':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in ['validate_w3c_css_grid_token_paragraph.py','validate_w3c_css_grid_structured.py','validate_w3c_css_grid_occurrence_reuse.py','validate_w3c_css_grid_original.py','validate_w3c_css_named_colour.py','validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted audit bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
