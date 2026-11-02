#!/usr/bin/env python3
"""Independent source-block/definition/literal-table audit; no producer imports or DOM execution."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_grid_painting_note as prior
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-grid1-self-alignment-sizing-001-plan.json'
PLAN_SHA='c16c0fa86d9352e4d7b2ea751dba8fe09342cd9cf50c0dbe74b3930652900ebb'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def digest(v):return grid.digest(v)


def independent_structure(raw,start):
    blocks=[];pos=0
    for part in re.split(r'(\n{2,})',raw):
        if part and not part.startswith('\n\n'):blocks.append((pos,pos+len(part),part))
        pos+=len(part)
    assert pos==len(raw) and len(blocks)==8
    defs=[];summary_at=raw.index('<div class="note">')
    for i,index in enumerate((1,3,5)):
        lo,_,block=blocks[index];line=block.splitlines()[0];assert line.startswith('\t: ');term=line[len('\t: '):];term_begin=lo+len('\t: ');marker=lo+block.index('\n\t::')+len('\n\t::');end=blocks[(3,5,6)[i]][0] if i<2 else summary_at;fragment=raw[marker:end]
        defs.append({'ordinal_in_source':i+1,'source_term_original':term,'source_term_unicode_start':start+term_begin,'source_term_unicode_end':start+term_begin+len(term),'source_definition_marker_original':'::','source_definition_content_original':fragment,'source_definition_unicode_start':start+marker,'source_definition_unicode_end':start+end,'derived_definition_plain_text':FIRST.independent_plain(fragment)})
    statement_match=re.search(r'<div class="note">(.*?)<table class=data>',raw,re.S);caption_match=re.search(r'<caption>([^<]+)</caption>',raw)
    assert statement_match and caption_match;statement=FIRST.independent_plain(statement_match.group(1));caption=caption_match.group(1)
    # Literal structural delimiters close omitted cells independently of HTMLParser.
    tags=list(re.finditer(r'</?(?:div|table|caption|thead|tbody|tr|th|td)(?:\s[^>]*)?>',raw));rows=[];current=None
    for i,tag in enumerate(tags):
        token=tag.group()
        if token=='<tr>':current=[];rows.append(current)
        elif token in ('<th>','<th scope=row>','<td>'):
            assert current is not None and i+1<len(tags);lo=tag.end();hi=tags[i+1].start();fragment=raw[lo:hi]
            current.append({'source_cell_tag_original':'td' if token=='<td>' else 'th','source_opening_tag_original':token,'source_unicode_start':start+lo,'source_unicode_end':start+hi,'source_content_fragment_original':fragment,'derived_plain_text':FIRST.independent_plain(fragment)})
    assert [len(r) for r in rows]==[3,3,3,3] and not re.search(r'</(?:th|td|tr|thead|tbody)>',raw)
    return FIRST.independent_plain(blocks[0][2]),defs,statement,caption,rows,blocks


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='qualified_complete_original_Grid_self_alignment_sizing_definitions_warning_and_informative_table_prepared' and type(m['sizing_passage_version'])is int and m['sizing_passage_version']==1
    assert set(g)=={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','definition-relations.jsonl','summary-cell-relations.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_painting_note_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    assert set(fp['scripts'])=={'distill_w3c_css_grid_sizing.py','distill_w3c_css_grid_painting_note.py','distill_w3c_css_grid_token_paragraph.py','distill_w3c_css_grid_structured.py','distill_w3c_css_grid_occurrence_reuse.py','distill_w3c_css_grid_original.py','distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    for script,h in fp['scripts'].items():assert Path(script).name==script and sha((ROOT/'scripts'/script).read_bytes())==h
    pp,anchor,scope=[p[k] for k in ('frozen_painting_note_plan','execution_anchor_manifest','source_scope_qualification')]
    for e,key in [(pp,'frozen_painting_note_plan_sha256'),(anchor,'execution_anchor_manifest_sha256'),(scope,'qualified_source_scope_sha256')]:assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[key]
    av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);painting=read(ROOT/pp['path']);token=read(ROOT/painting['frozen_token_paragraph_plan']['path']);structured=read(ROOT/token['frozen_structured_plan']['path']);bp=read(ROOT/structured['frozen_document_plan']['path'])
    assert am['plan']==pp['path'] and am['input_fingerprint']['plan_sha256']==pp['sha256']
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    files=dict(read(ROOT/bp['prior_original_knowledge_scope'])['files']);mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[anchor['path']]=anchor['sha256'];assert fp['accepted_original_manifests']==mfs
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;pm,pg=grid.preceding.frozen(path);e=next(e for e in pm['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];entries=[x for x in read(oldmf)['outputs'] if x['path']==path.name];assert len(entries)==1 and all(entries[0][k]==e[k] for k in ('bytes','sha256'));oldrows=FIRST.checked_jsonl(path,e);records+=len(oldrows)
        for row in oldrows:known.update(sha(s.encode()) for s in FIRST.strings(row))
    assert len(files)==m['frozen_prior_original_knowledge_files_checked']==100 and records==m['frozen_prior_original_knowledge_records_checked']==2131
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();assert len(doc)==328096 and sha(doc)==p['source_document']['sha256'] and hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest()==p['source_document']['git_blob_sha']
    s=p['selected_complete_original_passage'];a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and (a,b)==(44301,45906);raw=text[a:b]
    assert sha(raw.encode())==s['source_raw_passage_sha256'] and text[a-2:a]=='\n\n' and text[b:b+2]=='\n\n'
    assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end']) and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
    heading=list(re.finditer(r'<h3\b[^>]*>.*?</h3>',text[:a],re.S))[-1];assert (heading.start(),heading.end(),heading.group())==(s['section_heading_unicode_start'],s['section_heading_unicode_end'],s['section_heading_original']) and s['section_id_original']=='grid-item-sizing' and s['section_informative_marker_original'] is None
    comments=list(re.finditer(r'<!--.*?-->',text,re.S));assert len(comments)==34 and not any(c.start()<b and a<c.end() for c in comments)
    q=read(ROOT/scope['path']);old=q['previous_scope'];assert sha((ROOT/old['path']).read_bytes())==old['sha256'];oq=read(ROOT/old['path']);qualified=[h for h in oq['remaining_held_source_blocks_not_materialized'] if a<=h['unicode_start']<h['unicode_end']<=b];remaining=[h for h in oq['remaining_held_source_blocks_not_materialized'] if h not in qualified]
    assert q['qualified_seven_original_held_blocks']==qualified and len(qualified)==7 and q['selected_complete_original_passage']==s and q['remaining_held_source_blocks_not_materialized']==remaining and len(remaining)==3 and all(h['in_original_source_HTML_comment'] for h in remaining)
    for h in qualified+remaining:assert sha(text[h['unicode_start']:h['unicode_end']].encode())==h['source_raw_block_sha256']
    lead,defs,statement,caption,rows,blocks=independent_structure(raw,a)
    expected_blocks=[{'unicode_start':a+lo,'unicode_end':a+hi,'source_raw_block_sha256':sha(block.encode()),'source_start_line':text.count('\n',0,a+lo)+1,'source_end_line':text.count('\n',0,a+hi)+1} for lo,hi,block in blocks]
    assert s['source_complete_blocks']==expected_blocks and q['additional_complete_original_summary_lead_block']==expected_blocks[6] and s['source_blank_line_block_count']==8
    assert [d['source_term_original'] for d in defs]==s['original_Bikeshed_definition_terms']==["''align-self/normal''","''align-self/stretch''",'all other values'] and s['original_Bikeshed_definition_markers']==[':','::']
    assert 'Otherwise,' in defs[0]['derived_definition_plain_text'] and 'This can distort the aspect ratio' in defs[1]['derived_definition_plain_text'] and 'if its size is also constrained in the other axis.' in defs[1]['derived_definition_plain_text']
    assert statement==s['original_summary_table_informative_statement']=='The following informative table summarizes the automatic sizing of grid items:' and caption==s['original_summary_caption']=='Summary of automatic sizing behavior of grid items' and s['original_table_cell_end_tags_omitted'] is True
    assert [c['derived_plain_text'] for c in rows[0]]==['Alignment','Non-replaced Element Size','Replaced Element Size']
    derived=' '.join([lead,*[d['source_term_original']+' '+d['derived_definition_plain_text'] for d in defs],statement,caption,*[c['derived_plain_text'] for row in rows for c in row]])
    assert sha(raw.encode()) not in known and sha(derived.encode()) not in known
    kid='w3c-grid-structured-'+digest([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-grid-structured-occurrence-'+digest([kid,s]);cid='w3c-grid-structured-context-'+digest([oid,s['section_id_original']])
    assert g['original-knowledge.jsonl']==[{'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_plain_text':derived,'derived_original_lead_plain_text':lead,'original_definition_terms':[d['source_term_original'] for d in defs],'derived_definitions_in_source_order':[d['derived_definition_plain_text'] for d in defs],'original_summary_informative_statement':statement,'original_summary_caption':caption,'literal_table_rows_in_source_order':[[c['derived_plain_text'] for c in row] for row in rows],'original_table_cell_end_tags_omitted':True,'summary_informative_label_applied_to_whole_section':False,'knowledge_kind':'complete_original_attributed_CRD_layout_sizing_definitions_warning_and_informative_summary','definitions_or_cells_are_independent_training_samples':False,'original_prose_rewritten':False,'source_instructions_executed':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    assert g['source-occurrences.jsonl']==[{'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['source_document']['git_blob_sha'],'source_document_sha256':p['source_document']['sha256'],'source_selector_original':s,'source_passage_bytes_or_whitespace_rewritten':False}]
    assert g['document-contexts.jsonl']==[{'context_id':cid,'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,'document_title_original':bp['document_title_original'],'document_status_original':bp['document_status_original'],'work_status_original':bp['work_status_original'],'section_id_original':s['section_id_original'],'section_heading_original':s['section_heading_original'],'section_informative_marker_original':None,'local_summary_informative_statement_original':statement,'document_editor_lines_original':bp['document_editor_lines_original'],'per_passage_human_authorship_or_formal_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False}]
    definitions=[];cells=[]
    for d in defs:
        lo,hi=d['source_definition_unicode_start'],d['source_definition_unicode_end'];definitions.append({'relation_id':'w3c-grid-definition-'+digest([kid,d['ordinal_in_source'],lo,hi]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,**d,'source_definition_utf8_byte_start':len(text[:lo].encode()),'source_definition_utf8_byte_end':len(text[:hi].encode()),'definition_is_independent_training_sample':False})
    for ri,row in enumerate(rows):
        for ci,cell in enumerate(row):
            lo,hi=cell['source_unicode_start'],cell['source_unicode_end'];cells.append({'relation_id':'w3c-grid-sizing-cell-'+digest([kid,ri,ci,lo,hi]),'knowledge_sample_id':kid,'source_occurrence_id':oid,'original_document_context_id':cid,'row_position_in_source':ri,'column_position_in_source':ci+1,'literal_cell_role':'header' if ri==0 else 'row_header' if ci==0 else 'data','local_summary_informative_statement_original':statement,'original_summary_caption':caption,**cell,'source_utf8_byte_start':len(text[:lo].encode()),'source_utf8_byte_end':len(text[:hi].encode()),'cell_is_independent_training_sample':False})
    assert g['definition-relations.jsonl']==definitions and g['summary-cell-relations.jsonl']==cells
    e=bp['shared_git_document_licence_evidence']['LICENSE.md'];original=(ROOT/e['cache']/e['git_blob_sha']).read_text();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(original.encode())==e['sha256'] and sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original Grid self-alignment sizing definitions, aspect-ratio warning and informative table.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Status: CRD; Work Status: Testing.\nDerivative changes: exact whole eight-block passage selection, inert plain text, literal definition/table-cell/source-context relations. All branches, warnings, colon markers and omitted table end tags retained. The informative label remains local to the summary; no universal rule, approval or authorship inferred. Only standalone repository notice line-end whitespace is normalized; exact original notice remains in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in original.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    assert g['LICENSE-NOTICE.txt']==notice and g['license-context.jsonl']==[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_images_fonts_external_quotes_or_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    counts={'new_unique_complete_original_Grid_source_passages':1,'new_original_source_occurrences':1,'new_original_document_contexts':1,'source_blank_line_blocks':8,'original_term_definition_relations':3,'literal_summary_table_cell_relations':12,'informative_summary_body_data_cells':6,'new_independent_definition_or_cell_samples':0,'source_raw_passage_bytes':len(raw.encode()),'resolved_exact_source_held_blocks':7,'remaining_inactive_commented_source_blocks':3,'exact_prior_raw_or_rendered_passage_matches':0};assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed' and m['human_visual_review']=='not_performed' and sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==65536
    return {'state':'independent_complete_Grid_sizing_all_definition_branches_aspect_ratio_warning_informative_table_source_scope_prior_corpus_and_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'all_prior_Grid_original_occurrence_structured_token_and_note_outputs_independently_audited':True,'normal_otherwise_branch_and_full_stretch_aspect_ratio_warning_preserved':True,'table_informative_label_retained_only_in_actual_local_scope':True,'all_caption_header_row_labels_six_data_values_and_omitted_end_tags_preserved':True,'remaining_three_commented_proposals_verified_inactive_and_unpromoted':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{script:sha((ROOT/'scripts'/script).read_bytes()) for script in ['validate_w3c_css_grid_painting_note.py','validate_w3c_css_grid_token_paragraph.py','validate_w3c_css_grid_structured.py','validate_w3c_css_grid_occurrence_reuse.py','validate_w3c_css_grid_original.py','validate_w3c_css_named_colour.py','validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if a.report.exists():assert a.report.read_bytes()==raw,'Preserve accepted audit bytes'
        else:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
