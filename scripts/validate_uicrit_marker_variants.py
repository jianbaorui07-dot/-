#!/usr/bin/env python3
"""Independently classify all remaining comments and audit every new task against pinned CSV."""
import argparse
import ast
import collections
import csv
import hashlib
import json
import re
from pathlib import Path

from validate_uicrit import validate as validate_annotations
from validate_uicrit_source_tasks import records

ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
KINDS=['source_expected_standard','source_current_design_observation','source_proposed_fix']
LITERALS=['The expected standard is','In the current design','To fix this','Bounding Box:']


def independently_extract(text):
    # ASCII case translation preserves Unicode code-point positions outside labels.
    lowered=text.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'));matches=[]
    for i,literal in enumerate(LITERALS):
        found=[];start=0;word=literal.lower()
        while True:
            n=lowered.find(word,start)
            if n<0:break
            end=n+len(word)
            if i==3 or end==len(text) or not(text[end].isalnum() or text[end]=='_'):found.append((n,end))
            start=n+1
        matches.append(found)
    if any(len(v)!=1 for v in matches):return [],[],'missing_or_multiple_exact_source_markers'
    if [v[0][0] for v in matches]!=sorted(v[0][0] for v in matches):return [],[],'source_marker_order_differs'
    prefix=text[:matches[0][0][0]]
    if prefix.strip(' \t\r\n'):
        lines=prefix.splitlines(keepends=True)
        valid=bool(lines) and lines[0].endswith('\n') and re.fullmatch(r'Comment[ \t]+[0-9]+[ \t]*',lines[0].rstrip('\r\n'),re.I) is not None
        valid=valid and all(not line.strip(' \t\r\n') for line in lines[1:])
        if not valid:return [],[],'unreviewed_source_prefix'
    ss=[]
    for i in range(3):
        a,b=matches[i][0][1],matches[i+1][0][0]
        if a>=b or not text[a:b].strip():return [],[],'empty_original_source_section'
        ss.append({'kind':KINDS[i],'start':a,'end':b,'exact_text_sha256':sha(text[a:b].encode()),
            'utf8_byte_start':len(text[:a].encode()),'utf8_byte_end':len(text[:b].encode())})
    markers=[{'kind':(KINDS+['source_bbox_boundary'])[i],'start':v[0][0],'end':v[0][1],'text_original':text[v[0][0]:v[0][1]]} for i,v in enumerate(matches)]
    return ss,markers,'exact_original_remaining_sections_indexed'


def validate(output):
    m,g=records(output);fp=m['input_fingerprint'];plan_path=ROOT/m['plan'];assert sha(plan_path.read_bytes())==fp['plan_sha256'];plan=json.loads(plan_path.read_text())
    parents={};data={}
    for name,path in plan['parent_manifests'].items():
        mf=ROOT/path;assert sha(mf.read_bytes())==fp['parent_manifests'][path];parents[name],data[name]=records(mf.parent)
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    for group,script in [('annotations','distill_uicrit.py'),('attribution_overlay','audit_uicrit_attribution.py'),('original_spans','index_uicrit_source_spans.py'),('existing_tasks','materialize_uicrit_source_tasks.py')]:
        assert parents[group]['builder_sha256']==sha((ROOT/'scripts'/script).read_bytes())
    am=parents['annotations'];cache=ROOT/plan['source_cache'];assert m['source_cache']==plan['source_cache']
    assert validate_annotations(cache,(ROOT/plan['parent_manifests']['annotations']).parent)['all_original_cells_and_comments_and_ratings_and_bboxes_verified']
    assert (m['source_repo'],m['source_revision'],m['license'])==(am['source_repo'],am['source_revision'],am['license'])==('google-research-datasets/uicrit','adc92136cdaecf6a5c8bb85af08594dd9271eb00','CC-BY-4.0')
    for r in am['sources']:
        b=(cache/r['git_blob_sha']).read_bytes();assert sha(b)==r['sha256']==fp['source_text_sha256'][r['path']] and len(b)==r['bytes']
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob_sha']
        if r['path']=='README.md':assert b'Creative Commons Attribution 4.0 International License' in b
    source=next(r for r in am['sources'] if r['path']=='uicrit_public.csv')
    with (cache/source['git_blob_sha']).open(newline='') as f:raw=list(csv.DictReader(f))
    raw_comments={i:ast.literal_eval(row['comments']) for i,row in enumerate(raw)};raw_labels={i:ast.literal_eval(row['comments_source']) for i,row in enumerate(raw)}
    comments={r['sample_id']:r for r in data['annotations']['critiques']};ratings={r['sample_id']:r for r in data['annotations']['ratings']}
    audit={r['comment_sample_id']:r for r in data['attribution_overlay']['attribution-review']};old_spans={r['comment_sample_id']:r for r in data['original_spans']['section-spans']}
    old_tasks=data['existing_tasks']['tasks'];old_comments={r['parent_comment_sample_id'] for r in old_tasks};old_ids={r['sample_id'] for r in old_tasks}
    assert len(old_tasks)==len(old_comments)==len(old_ids)
    assert old_comments=={cid for cid,r in old_spans.items() if r['span_state']=='exact_original_spans_indexed'}
    filtered=set()
    for cid,c in comments.items():
        i,j=c['source_row'],c['comment_index'];texts,labels=raw_comments[i],raw_labels[i];text=texts[j]
        assert text==c['comment_original'] and sha(text.encode())==c['comment_sha256']
        eligible=len(texts)==len(labels) and labels[j]=='human' and not re.match(r'^\s*LLM\s+Comment\b',text,re.I)
        assert audit[cid]['human_only_candidate_after_conflict_filter']==eligible
        if eligible:filtered.add(cid)
    assert set(old_spans)==filtered and filtered-old_comments=={r['comment_sample_id'] for r in g['source-variant-registry']}
    registry={r['comment_sample_id']:r for r in g['source-variant-registry']};assert len(registry)==len(g['source-variant-registry'])
    expected_sections={};states=collections.Counter()
    for cid,r in registry.items():
        c=comments[cid];i,j=c['source_row'],c['comment_index'];text=raw_comments[i][j]
        ss,markers,state=independently_extract(text);states[state]+=1
        assert r=={'comment_sample_id':cid,'comment_sha256':sha(text.encode()),'source_row':i,'comment_index':j,'rico_id':raw[i]['rico_id'],
            'parent_span_state':old_spans[cid]['span_state'],'span_state':state,'sections':ss,'source_marker_spans':markers,
            'attribution_overlay_state':audit[cid]['attribution_review_state'],'authorship_independently_verified':False,
            'original_text_or_source_labels_rewritten':False,'new_human_preference_vote':False}
        assert r['parent_span_state']!='exact_original_spans_indexed'
        if ss:expected_sections[cid]=ss
    tasks=g['tasks'];by_comment={t['parent_comment_sample_id']:t for t in tasks};assert set(by_comment)==set(expected_sections) and len(by_comment)==len(tasks)
    assert len({t['sample_id'] for t in tasks})==len(tasks) and not old_comments&set(by_comment) and not old_ids&{t['sample_id'] for t in tasks}
    tree=ast.parse((ROOT/'scripts/prepare_distillation.py').read_text());rules=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPICS' for t in n.targets))
    expected_hits=[]
    for t in tasks:
        cid=t['parent_comment_sample_id'];c=comments[cid];i,j=c['source_row'],c['comment_index'];row=raw[i];text=raw_comments[i][j];ss=expected_sections[cid];rating=ratings[c['rating_sample_id']]
        assert len(raw_comments[i])==len(raw_labels[i]) and raw_labels[i][j]==t['original_source_label']=='human' and not re.match(r'^\s*LLM\s+Comment\b',text,re.I)
        assert t['parent_comment_sha256']==c['comment_sha256']==sha(text.encode())
        sid='uicrit-source-task-'+sha(encode([cid,sha(text.encode()),ss]).encode())[:24]
        assert t['sample_id']==sid and t['task_type']=='source_proposed_fix_from_source_standard_and_observation'
        assert t['source_row']==i and t['comment_index']==j and t['rico_id']==row['rico_id'] and t['grouping_key']=='rico:'+row['rico_id']
        assert t['rating_sample_id']==rating['sample_id']==c['rating_sample_id']
        assert t['rating_source_cells_sha256']==rating['source_cells_sha256']==sha(encode(row).encode())
        original=[text[s['start']:s['end']] for s in ss]
        assert t['input_source_fields']=={'task_original':row['task'],'source_expected_standard':original[0],'source_current_design_observation':original[1]}
        assert t['target_source_proposed_fix_original']==original[2] and t['source_sections']==ss
        boxes=re.findall(r'Bounding Box:\s*(\[[^\]]*\])',text);assert len(boxes)==1 and t['source_bbox_original_normalized']==ast.literal_eval(boxes[0])==c['bbox_original_normalized']
        assert t['source_comment_flags']==c['flags'] and t['attribution_overlay_state']==audit[cid]['attribution_review_state']
        assert t['official_split'] is None and t['suggested_split'] is None
        assert not any(t[k] for k in ['authorship_independently_verified','visual_context_available','image_conditioned_training_ready','source_proposal_is_universal_rule','new_comment_created','new_human_preference_vote','original_text_rewritten'])
        assert t['readiness']=='source_text_candidate_requires_missing_visual_context_review' and t['source_marker_adapter']=='uicrit_literal_marker_variants' and t['source_variant_registry_comment_id']==cid
        for s in ss:
            for topic,_,pattern in rules:
                for h in re.finditer(pattern,text[s['start']:s['end']],re.I):
                    a,b=s['start']+h.start(),s['start']+h.end()
                    expected_hits.append({'task_sample_id':sid,'comment_sample_id':cid,'comment_sha256':sha(text.encode()),'topic':topic,
                        'source_section_kind':s['kind'],'start':a,'end':b,'offset_unit':'unicode_code_point','exact_match_sha256':sha(text[a:b].encode()),
                        'association_type':'literal_existing_topic_regex_hit','independent_semantic_classification':False})
    hits=g['topic-hits'];assert collections.Counter(map(encode,hits))==collections.Counter(map(encode,expected_hits))
    assert m['existing_remaining_source_comments_checked']==len(registry) and m['source_training_candidates']==len(tasks) and m['source_section_spans_materialized']==3*len(tasks)
    assert m['source_variant_states']==dict(states) and m['remaining_unsegmented_source_candidates']==len(registry)-len(tasks)
    assert m['prior_training_candidates_unchanged']==len(old_tasks) and m['cumulative_disjoint_structured_source_candidates']==len(old_tasks)+len(tasks)
    assert m['literal_topic_hit_records']==len(hits) and m['literal_topic_hit_counts']==dict(collections.Counter(h['topic'] for h in hits))
    assert all(e['bytes']<=2*1024**2 for e in m['outputs'])
    assert m['new_source_comments']==m['new_human_preference_votes']==m['new_screenshots_archived']==m['new_download_bytes']==0 and not m['raw_material_counters_advanced'] and m['model_training']=='not_performed'
    return {'source_remaining_comments_checked':len(registry),'source_variant_states_checked':dict(states),'new_exact_source_training_candidates_checked':len(tasks),
        'source_section_spans_checked':len(tasks)*3,'literal_topic_hit_records_checked':len(hits),'disjoint_old_candidates_checked':len(old_tasks),
        'cumulative_disjoint_structured_candidates':len(old_tasks)+len(tasks),'all_raw_csv_original_text_labels_tasks_ratings_bboxes_and_null_splits_verified':True,
        'all_remaining_rows_independently_classified_with_literal_search_and_prefix_line_validation':True,
        'all_unicode_utf8_sections_marker_spans_task_ids_topic_hits_and_source_parent_script_output_hashes_verified':True,
        'authorship_independently_verified':False,'visual_context_available':False,'new_comments_or_preference_votes':0,
        'network_requests_performed':0,'raw_material_counters_advanced':False,'model_training':'not_performed'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    result=validate(a.output);a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
