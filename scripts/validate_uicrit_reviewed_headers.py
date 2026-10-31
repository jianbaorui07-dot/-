#!/usr/bin/env python3
"""Independent word-sequence/whitespace source audit for the additional held-header tasks."""
import argparse
import ast
import collections
import csv
import hashlib
import json
import re
from pathlib import Path

from validate_uicrit_source_tasks import records
from validate_uicrit_marker_variants import validate as validate_parent

ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
KINDS=['source_expected_standard','source_current_design_observation','source_proposed_fix']
SEQUENCES=[[
    ('the','expected','standard','is'),('the','expected','tandard','is'),('he','expected','standard','is'),('the','standard','is'),('the','expected','standard')],
    [('in','the','current','design'),('in','this','current','design'),('in','the','current','layout'),('in','this','current','layout'),('the','current','design')],
    [('to','fix','this'),('to','fix','it'),('to','address','this')],[('bounding','box')]]


def word_sections(text):
    words=list(re.finditer(r'[A-Za-z]+',text));all_matches=[]
    for kind,variants in enumerate(SEQUENCES):
        found=[];i=0
        while i<len(words):
            chosen=None
            for seq in variants:
                batch=words[i:i+len(seq)]
                if len(batch)!=len(seq) or not batch[0].group().lower().endswith(seq[0]) or tuple(w.group().lower() for w in batch[1:])!=seq[1:]:continue
                if any(not text[a.end():b.start()].isspace() for a,b in zip(batch,batch[1:])):continue
                # Source matcher has no left word-boundary assertion. Retain an
                # embedded leading extra letter as an unreviewed prefix (TThe).
                a,b=batch[0].end()-len(seq[0]),batch[-1].end()
                if kind==3:
                    if text[batch[0].end():batch[1].start()]!=' ' or text[b:b+1]!=':':continue
                    b+=1
                elif b<len(text) and (text[b].isalnum() or text[b]=='_'):continue
                chosen=(a,b,len(seq));break
            if chosen is None:i+=1
            else:found.append(chosen[:2]);i+=chosen[2]
        all_matches.append(found)
    if any(len(v)!=1 for v in all_matches):return [],[],'missing_or_multiple_reviewed_source_markers'
    starts=[v[0][0] for v in all_matches]
    if starts!=sorted(starts):return [],[],'source_marker_order_differs'
    prefix=text[:starts[0]]
    if prefix.strip(' \t\r\n'):
        lines=prefix.splitlines(keepends=True)
        ok=bool(lines) and lines[0].endswith('\n') and re.fullmatch(r'Comment[ \t]+[0-9]+[ \t]*',lines[0].rstrip('\r\n'),re.I)is not None
        if not ok or any(line.strip(' \t\r\n') for line in lines[1:]):return [],[],'unreviewed_source_prefix'
    sections=[]
    for i in range(3):
        a,b=all_matches[i][0][1],all_matches[i+1][0][0]
        if a>=b or not text[a:b].strip():return [],[],'empty_original_source_section'
        sections.append({'kind':KINDS[i],'start':a,'end':b,'exact_text_sha256':sha(text[a:b].encode()),
            'utf8_byte_start':len(text[:a].encode()),'utf8_byte_end':len(text[:b].encode())})
    markers=[{'kind':(KINDS+['source_bbox_boundary'])[i],'start':v[0][0],'end':v[0][1],'text_original':text[v[0][0]:v[0][1]]} for i,v in enumerate(all_matches)]
    return sections,markers,'exact_reviewed_header_variant_sections_indexed'


def validate(output):
    m,g=records(output);fp=m['input_fingerprint'];pp=ROOT/m['plan'];assert sha(pp.read_bytes())==fp['plan_sha256'];p=json.loads(pp.read_text())
    parent_path=ROOT/m['parent_manifest'];assert sha(parent_path.read_bytes())==fp['parent_manifest_sha256'];pm,pg=records(parent_path.parent)
    assert validate_parent(parent_path.parent)['all_raw_csv_original_text_labels_tasks_ratings_bboxes_and_null_splits_verified']
    parents={};data={}
    for path,h in fp['original_parent_manifests'].items():
        assert sha((ROOT/path).read_bytes())==h;parents[path],data[path]=records((ROOT/path).parent)
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    old_plan=json.loads((ROOT/'intake/discovery/20261031-uicrit-remaining-marker-plan.json').read_text());paths=old_plan['parent_manifests']
    annotations=data[paths['annotations']];am=parents[paths['annotations']];cache=ROOT/m['source_cache']
    for r in am['sources']:
        b=(cache/r['git_blob_sha']).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']==fp['source_text_sha256'][r['path']]
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob_sha']
    source=next(r for r in am['sources'] if r['path']=='uicrit_public.csv')
    with (cache/source['git_blob_sha']).open(newline='') as f:raw=list(csv.DictReader(f))
    texts={i:ast.literal_eval(row['comments']) for i,row in enumerate(raw)};labels={i:ast.literal_eval(row['comments_source']) for i,row in enumerate(raw)}
    comments={c['sample_id']:c for c in annotations['critiques']};ratings={r['sample_id']:r for r in annotations['ratings']};audits={r['comment_sample_id']:r for r in data[paths['attribution_overlay']]['attribution-review']}
    prior_tasks=data[paths['existing_tasks']]['tasks']+pg['tasks'];prior_comments={t['parent_comment_sample_id'] for t in prior_tasks};prior_ids={t['sample_id'] for t in prior_tasks}
    held={r['comment_sample_id']:r for r in pg['source-variant-registry'] if r['span_state']!='exact_original_remaining_sections_indexed'}
    registry={r['comment_sample_id']:r for r in g['source-variant-registry']};assert len(registry)==len(g['source-variant-registry']) and set(registry)==set(held)
    expected={};states=collections.Counter();spellings=[collections.Counter() for _ in range(3)]
    for cid,r in registry.items():
        c=comments[cid];i,j=c['source_row'],c['comment_index'];text=texts[i][j]
        assert text==c['comment_original'] and sha(text.encode())==c['comment_sha256'] and cid not in prior_comments
        assert len(texts[i])==len(labels[i]) and labels[i][j]=='human' and not re.match(r'^\s*LLM\s+Comment\b',text,re.I)
        assert audits[cid]['human_only_candidate_after_conflict_filter']
        ss,markers,state=word_sections(text);states[state]+=1
        assert r=={'comment_sample_id':cid,'comment_sha256':c['comment_sha256'],'source_row':i,'comment_index':j,'rico_id':raw[i]['rico_id'],
            'parent_span_state':held[cid]['span_state'],'span_state':state,'sections':ss,'source_marker_spans':markers,
            'attribution_overlay_state':audits[cid]['attribution_review_state'],'authorship_independently_verified':False,
            'field_role_association':'reviewed_source_header_family','original_text_or_source_labels_rewritten':False,'new_human_preference_vote':False}
        if ss:
            expected[cid]=ss
            for n,marker in enumerate(markers[:3]):spellings[n][marker['text_original']]+=1
    assert m['source_marker_spellings_observed']==[dict(s) for s in spellings]==[p['source_evidence'][k] for k in ['observed_standard_marker_spellings','observed_observation_marker_spellings','observed_fix_marker_spellings']]
    tasks=g['tasks'];assert {t['parent_comment_sample_id'] for t in tasks}==set(expected) and len(tasks)==len(expected)
    assert len({t['sample_id'] for t in tasks})==len(tasks) and not prior_ids&{t['sample_id'] for t in tasks} and not prior_comments&set(expected)
    tree=ast.parse((ROOT/'scripts/prepare_distillation.py').read_text());rules=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPICS' for t in n.targets));expected_hits=[]
    for t in tasks:
        cid=t['parent_comment_sample_id'];c=comments[cid];i,j=c['source_row'],c['comment_index'];row=raw[i];text=texts[i][j];ss=expected[cid];rating=ratings[c['rating_sample_id']]
        sid='uicrit-source-task-'+sha(encode([cid,sha(text.encode()),ss]).encode())[:24]
        assert t['sample_id']==sid and t['parent_comment_sha256']==sha(text.encode()) and t['source_row']==i and t['comment_index']==j
        assert t['task_type']=='source_proposed_fix_from_source_standard_and_observation' and t['rico_id']==row['rico_id'] and t['grouping_key']=='rico:'+row['rico_id']
        assert t['rating_sample_id']==rating['sample_id']==c['rating_sample_id'] and t['rating_source_cells_sha256']==rating['source_cells_sha256']==sha(encode(row).encode())
        extracted=[text[s['start']:s['end']] for s in ss]
        assert t['input_source_fields']=={'task_original':row['task'],'source_expected_standard':extracted[0],'source_current_design_observation':extracted[1]}
        assert t['target_source_proposed_fix_original']==extracted[2] and t['source_sections']==ss and t['source_comment_flags']==c['flags']
        boxes=re.findall(r'Bounding Box:\s*(\[[^\]]*\])',text);assert len(boxes)==1 and t['source_bbox_original_normalized']==ast.literal_eval(boxes[0])==c['bbox_original_normalized']
        assert t['original_source_label']=='human' and t['attribution_overlay_state']==audits[cid]['attribution_review_state']
        assert t['official_split'] is None and t['suggested_split'] is None and t['readiness']=='source_text_candidate_requires_missing_visual_context_review'
        assert not any(t[k] for k in ['authorship_independently_verified','visual_context_available','image_conditioned_training_ready','source_proposal_is_universal_rule','new_comment_created','new_human_preference_vote','original_text_rewritten','source_header_spelling_or_whitespace_rewritten'])
        assert t['source_marker_adapter']=='uicrit_reviewed_header_variants' and t['source_variant_registry_comment_id']==cid
        for s in ss:
            for topic,_,pattern in rules:
                for hit in re.finditer(pattern,text[s['start']:s['end']],re.I):
                    a,b=s['start']+hit.start(),s['start']+hit.end();expected_hits.append({'task_sample_id':sid,'comment_sample_id':cid,'comment_sha256':sha(text.encode()),
                        'topic':topic,'source_section_kind':s['kind'],'start':a,'end':b,'offset_unit':'unicode_code_point','exact_match_sha256':sha(text[a:b].encode()),
                        'association_type':'literal_existing_topic_regex_hit','independent_semantic_classification':False})
    hits=g['topic-hits'];assert collections.Counter(map(encode,hits))==collections.Counter(map(encode,expected_hits))
    assert m['source_training_candidates']==len(tasks) and m['existing_remaining_source_comments_checked']==len(registry) and m['source_section_spans_materialized']==3*len(tasks)
    assert m['prior_training_candidates_unchanged']==len(prior_tasks) and m['cumulative_disjoint_structured_source_candidates']==len(prior_tasks)+len(tasks)
    assert m['remaining_unsegmented_source_candidates']==len(registry)-len(tasks) and m['source_variant_states']==dict(states)
    assert m['literal_topic_hit_records']==len(hits) and m['literal_topic_hit_counts']==dict(collections.Counter(h['topic'] for h in hits))
    assert (m['source_repo'],m['source_revision'],m['license'],m['attribution'])==(pm['source_repo'],pm['source_revision'],pm['license'],pm['attribution'])
    assert m['new_source_comments']==m['new_human_preference_votes']==m['new_screenshots_archived']==m['new_download_bytes']==0 and not m['raw_material_counters_advanced'] and m['model_training']=='not_performed'
    assert all(e['bytes']<=2*1024**2 for e in m['outputs'])
    return {'source_held_comments_checked':len(registry),'source_variant_states_checked':dict(states),'new_source_training_candidates_checked':len(tasks),
        'source_sections_checked':len(tasks)*3,'literal_topic_hit_records_checked':len(hits),'frozen_prior_tasks_checked':len(prior_tasks),
        'cumulative_disjoint_structured_source_candidates':len(prior_tasks)+len(tasks),'all_original_header_spellings_and_source_scope_words_preserved':True,
        'independent_word_sequence_and_whitespace_parser_agrees_for_every_held_row':True,
        'all_raw_csv_text_label_task_rating_bbox_null_split_ids_spans_and_hashes_verified':True,
        'authorship_independently_verified':False,'visual_context_available':False,'new_comments_or_preference_votes':0,'network_requests_performed':0,
        'raw_material_counters_advanced':False,'model_training':'not_performed'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    result=validate(a.output);a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
