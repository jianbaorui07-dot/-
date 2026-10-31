#!/usr/bin/env python3
"""Add source-original tasks only for the reviewed held header variants; freeze earlier sets."""
import argparse
import collections
import contextlib
import fcntl
import io
import json
import shutil
from pathlib import Path

from collect_rico_train_metadata import ROOT
from materialize_uicrit_marker_variants import inputs as original_inputs,build as verify_parent
from materialize_uicrit_source_tasks import load,indexed,task,write
from audit_uicrit_attribution import review
from uicrit_reviewed_header_variants import MARKERS,PREFIX,sections
from distill_rico_annotation_metadata import sha

PLAN=ROOT/'intake/discovery/20261031-uicrit-reviewed-header-variants-plan.json'
SCRIPTS=['materialize_uicrit_reviewed_headers.py','uicrit_reviewed_header_variants.py','materialize_uicrit_marker_variants.py',
    'uicrit_literal_marker_variants.py','materialize_uicrit_source_tasks.py','audit_uicrit_attribution.py','prepare_distillation.py']


def inputs():
    p=json.loads(PLAN.read_text())
    if (p['repo'],p['revision'],p['data_license'],p['maximum_new_download_bytes'],p['maximum_comment_utf8_bytes'])!=(
        'google-research-datasets/uicrit','adc92136cdaecf6a5c8bb85af08594dd9271eb00','CC-BY-4.0',0,65536):raise ValueError('Reviewed header identity/grant/offline bounds differ')
    if p['parent_manifest']!='catalog/distilled/uicrit/marker-variants-001/manifest.json' or p['literal_marker_patterns']!=[list(x) for x in MARKERS] or p['reviewed_prefix_pattern']!=PREFIX:raise ValueError('Reviewed header plan differs')
    parent=ROOT/p['parent_manifest']
    if not parent.exists():raise FileNotFoundError('Verified earlier source-candidate parent missing')
    with contextlib.redirect_stdout(io.StringIO()):verify_parent(parent.parent)
    _,old_manifests,old_groups,old_hashes,source_hashes=original_inputs()
    pm,pg=load(parent.parent)
    return p,parent,pm,pg,old_manifests,old_groups,old_hashes,source_hashes


def build(output):
    p,parent,pm,pg,old_manifests,old_groups,old_hashes,source_hashes=inputs()
    fp={'plan_sha256':sha(PLAN.read_bytes()),'parent_manifest_sha256':sha(parent.read_bytes()),'original_parent_manifests':old_hashes,
        'source_text_sha256':source_hashes,'scripts':{n:sha((ROOT/'scripts'/n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old,_=load(output)
        if old['input_fingerprint']!=fp:raise ValueError('Changed source headers need a new output version')
        if {x.name for x in output.iterdir()}!={'manifest.json'}|{e['path'] for e in old['outputs']}:raise ValueError('Existing header output set differs')
        print(json.dumps({'state':'unchanged_after_source_parent_script_and_output_sha_verification','source_training_candidates':old['source_training_candidates'],'remaining_held':old['remaining_unsegmented_source_candidates']}));return
    comments=indexed(old_groups['annotations']['critiques'],'sample_id');ratings=indexed(old_groups['annotations']['ratings'],'sample_id')
    audits=indexed(old_groups['attribution_overlay']['attribution-review'],'comment_sample_id')
    prior_tasks=old_groups['existing_tasks']['tasks']+pg['tasks'];prior_comments={r['parent_comment_sample_id'] for r in prior_tasks};prior_ids={r['sample_id'] for r in prior_tasks}
    if len(prior_comments)!=len(prior_ids) or len(prior_tasks)!=len(prior_comments):raise ValueError('Prior source tasks overlap')
    held=[r for r in pg['source-variant-registry'] if r['span_state']!='exact_original_remaining_sections_indexed']
    registry=[];tasks=[];hits=[];states=collections.Counter();marker_spellings=[collections.Counter() for _ in range(3)]
    for old in held:
        cid=old['comment_sample_id'];c=comments[cid];a=audits[cid];text=c['comment_original']
        if cid in prior_comments or review(c)!=a or not a['human_only_candidate_after_conflict_filter']:raise ValueError('Previously processed or excluded source comment')
        if sha(text.encode())!=old['comment_sha256'] or any(old[k]!=c[k] for k in ['comment_sha256','rico_id','source_row','comment_index']):raise ValueError('Source header parent identity differs')
        ss,markers,state=sections(text);states[state]+=1
        ss=[dict(s,utf8_byte_start=len(text[:s['start']].encode()),utf8_byte_end=len(text[:s['end']].encode())) for s in ss]
        record={'comment_sample_id':cid,'comment_sha256':c['comment_sha256'],'source_row':c['source_row'],'comment_index':c['comment_index'],
            'rico_id':c['rico_id'],'parent_span_state':old['span_state'],'span_state':state,'sections':ss,'source_marker_spans':markers,
            'attribution_overlay_state':a['attribution_review_state'],'authorship_independently_verified':False,
            'field_role_association':'reviewed_source_header_family','original_text_or_source_labels_rewritten':False,'new_human_preference_vote':False}
        registry.append(record)
        if state!='exact_reviewed_header_variant_sections_indexed':continue
        for i,marker in enumerate(markers[:3]):marker_spellings[i][marker['text_original']]+=1
        t,hh=task(c,ratings[c['rating_sample_id']],a,dict(record,span_state='exact_original_spans_indexed'))
        t.update({'source_marker_adapter':'uicrit_reviewed_header_variants','source_variant_registry_comment_id':cid,
            'source_header_spelling_or_whitespace_rewritten':False})
        if t['sample_id']in prior_ids:raise ValueError('Additional task overlaps prior sample')
        tasks.append(t);hits.extend(hh)
    if len({t['sample_id'] for t in tasks})!=len(tasks) or len({t['parent_comment_sample_id'] for t in tasks})!=len(tasks):raise ValueError('Duplicate source header task')
    if [dict(v) for v in marker_spellings]!=[p['source_evidence'][k] for k in ['observed_standard_marker_spellings','observed_observation_marker_spellings','observed_fix_marker_spellings']]:raise ValueError('Observed source header evidence differs')
    m={'state':'additional_source_original_tasks_from_reviewed_header_families_prepared','source_repo':p['repo'],'source_revision':p['revision'],
        'source_path':'uicrit_public.csv','license':'CC-BY-4.0','license_url':'https://creativecommons.org/licenses/by/4.0/',
        'attribution':old_manifests['annotations']['attribution'],'plan':str(PLAN.relative_to(ROOT)),'parent_manifest':p['parent_manifest'],
        'input_fingerprint':fp,'source_cache':pm['source_cache'],'existing_remaining_source_comments_checked':len(registry),
        'source_training_candidates':len(tasks),'source_section_spans_materialized':len(tasks)*3,
        'prior_training_candidates_unchanged':len(prior_tasks),'cumulative_disjoint_structured_source_candidates':len(prior_tasks)+len(tasks),
        'remaining_unsegmented_source_candidates':len(registry)-len(tasks),'source_variant_states':dict(states),
        'source_marker_spellings_observed':[dict(v) for v in marker_spellings],'literal_topic_hit_records':len(hits),
        'literal_topic_hit_counts':dict(collections.Counter(h['topic'] for h in hits)),'new_source_comments':0,'new_human_preference_votes':0,
        'new_screenshots_archived':0,'new_download_bytes':0,'raw_material_counters_advanced':False,'model_training':'not_performed',
        'limitations':['Only the 207 held parent comments are classified; both earlier task sets and all earlier parsers/outputs remain frozen.',
            'Observed header families include original whitespace, missing-letter spellings, layout/design and fix-it/address-this wording. Raw matched labels and all source section text are retained without source correction.',
            'Field-role association is a structural interpretation from explicit original headers; it is not independent authorship, aesthetic correctness or visual verification.',
            'For icons and other words after the short standard marker remain inside the original source field; applicability text is not dropped.',
            'Repeated/embedded markers, unavailable labels, nonwhitespace prefixes and empty sections remain held without choosing a target or inventing text.',
            'Source-human label candidates still require attribution and missing-image review. No universal rules, new comments/designs/votes, native assets or model training.']}
    if shutil.disk_usage(ROOT).free<6*1024**3+16*1024**2:raise RuntimeError('Cloud disk reserve reached')
    write(output,{'source-variant-registry':registry,'tasks':tasks,'topic-hits':hits},m)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.output)
