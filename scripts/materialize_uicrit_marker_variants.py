#!/usr/bin/env python3
"""Materialize only previously unsegmented original comments with reviewed literal prefixes."""
import argparse
import collections
import fcntl
import hashlib
import json
import shutil
from pathlib import Path

from collect_rico_train_metadata import ROOT,checked
from materialize_uicrit_source_tasks import load,indexed,task,write,encode
from audit_uicrit_attribution import review
from uicrit_literal_marker_variants import MARKERS,PREFIX,sections

PLAN=ROOT/'intake/discovery/20261031-uicrit-remaining-marker-plan.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
SCRIPTS=['materialize_uicrit_marker_variants.py','uicrit_literal_marker_variants.py','materialize_uicrit_source_tasks.py',
    'index_uicrit_source_spans.py','audit_uicrit_attribution.py','prepare_distillation.py']
PARENTS={'annotations':'catalog/distilled/uicrit/annotations-001/manifest.json',
    'attribution_overlay':'catalog/distilled/uicrit/attribution-review-001/manifest.json',
    'original_spans':'catalog/distilled/uicrit/source-spans-001/manifest.json',
    'existing_tasks':'catalog/distilled/uicrit/source-training-candidates-001/manifest.json'}


def inputs():
    p=json.loads(PLAN.read_text())
    if (p['repo'],p['revision'],p['data_license'],p['maximum_new_download_bytes'],p['maximum_comment_utf8_bytes'])!=(
        'google-research-datasets/uicrit','adc92136cdaecf6a5c8bb85af08594dd9271eb00','CC-BY-4.0',0,65536):raise ValueError('Source identity/license/offline bounds differ')
    if p['parent_manifests']!=PARENTS or p['literal_marker_patterns']!=[list(x) for x in MARKERS] or p['reviewed_prefix_pattern']!=PREFIX:raise ValueError('Reviewed parent or literal marker plan differs')
    manifests={};groups={};prior={}
    for name,path in PARENTS.items():
        m,g=load((ROOT/path).parent);manifests[name]=m;groups[name]=g;prior[path]=sha((ROOT/path).read_bytes())
    am=manifests['annotations']
    if (am['source_repo'],am['source_revision'],am['license'])!=(p['repo'],p['revision'],p['data_license']):raise ValueError('Original annotation identity/grant differs')
    if manifests['attribution_overlay']['source_annotation_manifest_sha256']!=prior[PARENTS['annotations']]:raise ValueError('Mandatory attribution overlay source differs')
    for name in ['original_spans','existing_tasks']:
        for path,expected in manifests[name]['prior_manifest_sha256'].items():
            if path not in prior or prior[path]!=expected:raise ValueError('Original parent provenance differs')
    for name,m in manifests.items():
        for script,expected in m.get('script_sha256',{}).items():
            if Path(script).name!=script or sha((ROOT/'scripts'/script).read_bytes())!=expected:raise ValueError('Frozen source task script differs')
    source_hashes={}
    for e in am['sources']:
        raw=(ROOT/p['source_cache']/e['git_blob_sha']).read_bytes();checked(raw,e['git_blob_sha'],e['bytes'])
        if sha(raw)!=e['sha256']:raise ValueError('Original cached source SHA differs')
        if e['path']=='README.md' and b'Creative Commons Attribution 4.0 International License' not in raw:raise ValueError('Explicit data licence differs')
        source_hashes[e['path']]=sha(raw)
    return p,manifests,groups,prior,source_hashes


def build(output):
    p,manifests,groups,prior,source_hashes=inputs()
    fp={'plan_sha256':sha(PLAN.read_bytes()),'parent_manifests':prior,'source_text_sha256':source_hashes,
        'scripts':{n:sha((ROOT/'scripts'/n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old,_=load(output)
        if old['input_fingerprint']!=fp:raise ValueError('Changed marker inputs need a new output version')
        if {x.name for x in output.iterdir()}!={'manifest.json'}|{e['path'] for e in old['outputs']}:raise ValueError('Frozen output file set differs')
        print(json.dumps({'state':'unchanged_after_source_parent_script_and_output_sha_verification','source_training_candidates':old['source_training_candidates'],'remaining_held':old['remaining_unsegmented_source_candidates']}));return
    comments=indexed(groups['annotations']['critiques'],'sample_id');ratings=indexed(groups['annotations']['ratings'],'sample_id')
    audits=indexed(groups['attribution_overlay']['attribution-review'],'comment_sample_id')
    spans=indexed(groups['original_spans']['section-spans'],'comment_sample_id');old_tasks=groups['existing_tasks']['tasks']
    old_comments={r['parent_comment_sample_id'] for r in old_tasks};old_ids={r['sample_id'] for r in old_tasks}
    if len(old_comments)!=len(old_ids) or len(old_comments)!=len(old_tasks):raise ValueError('Repeated old training candidate')
    if old_comments!={k for k,v in spans.items() if v['span_state']=='exact_original_spans_indexed'}:raise ValueError('Prior task/span coverage differs')
    registry=[];tasks=[];hits=[];states=collections.Counter()
    for cid,old in spans.items():
        if cid in old_comments:continue
        c=comments[cid];a=audits[cid];text=c['comment_original']
        if review(c)!=a or not a['human_only_candidate_after_conflict_filter']:raise ValueError('Excluded or changed source attribution')
        if sha(text.encode())!=c['comment_sha256'] or any(old[k]!=c[k] for k in ['comment_sha256','rico_id','source_row','comment_index']):raise ValueError('Original source comment association differs')
        ss,markers,state=sections(text);states[state]+=1
        ss=[dict(s,utf8_byte_start=len(text[:s['start']].encode()),utf8_byte_end=len(text[:s['end']].encode())) for s in ss]
        record={'comment_sample_id':cid,'comment_sha256':c['comment_sha256'],'source_row':c['source_row'],'comment_index':c['comment_index'],
            'rico_id':c['rico_id'],'parent_span_state':old['span_state'],'span_state':state,'sections':ss,'source_marker_spans':markers,
            'attribution_overlay_state':a['attribution_review_state'],'authorship_independently_verified':False,
            'original_text_or_source_labels_rewritten':False,'new_human_preference_vote':False}
        registry.append(record)
        if state!='exact_original_remaining_sections_indexed':continue
        # Existing materializer validates the same original section/label/task/bbox links.
        adapter=dict(record,span_state='exact_original_spans_indexed')
        candidate,matches=task(c,ratings[c['rating_sample_id']],a,adapter)
        candidate.update({'source_marker_adapter':'uicrit_literal_marker_variants','source_variant_registry_comment_id':cid})
        if candidate['sample_id']in old_ids:raise ValueError('New derived task duplicates prior task')
        tasks.append(candidate);hits.extend(matches)
    new_comments={t['parent_comment_sample_id'] for t in tasks}
    if len(new_comments)!=len(tasks) or len({t['sample_id'] for t in tasks})!=len(tasks) or old_comments&new_comments:raise ValueError('Repeated/overlapping derived task')
    filtered={cid for cid,a in audits.items() if a['human_only_candidate_after_conflict_filter']}
    if set(spans)!=filtered or old_comments|{r['comment_sample_id'] for r in registry}!=filtered:raise ValueError('Source candidate coverage differs')
    m={'state':'additional_exact_original_critique_training_candidates_from_literal_prefix_variants_prepared',
        'source_repo':p['repo'],'source_revision':p['revision'],'source_path':'uicrit_public.csv','license':'CC-BY-4.0',
        'license_url':'https://creativecommons.org/licenses/by/4.0/','attribution':manifests['annotations']['attribution'],
        'plan':str(PLAN.relative_to(ROOT)),'input_fingerprint':fp,'source_cache':p['source_cache'],
        'existing_remaining_source_comments_checked':len(registry),'source_training_candidates':len(tasks),'source_section_spans_materialized':len(tasks)*3,
        'prior_training_candidates_unchanged':len(old_tasks),'cumulative_disjoint_structured_source_candidates':len(old_tasks)+len(tasks),
        'remaining_unsegmented_source_candidates':len(registry)-len(tasks),'source_variant_states':dict(states),
        'literal_topic_hit_records':len(hits),'literal_topic_hit_counts':dict(collections.Counter(h['topic'] for h in hits)),
        'new_source_comments':0,'new_human_preference_votes':0,'new_screenshots_archived':0,'new_download_bytes':0,
        'raw_material_counters_advanced':False,'model_training':'not_performed',
        'limitations':['Only the previously unsegmented attribution-filtered source comments are processed; all 3,054 old tasks, old source spans and old markers remain frozen.',
            'Literal prefix extension ends at the original word is. Source to/that/there/comma/spelling/line-break tails remain untouched in original Unicode/UTF-8 sections.',
            'Exactly one of each ordered marker and only the reviewed Comment-number/whitespace prefix are accepted. Typos, multiple markers, other prefixes and empty sections remain held without repair.',
            'Original source-human labels are candidates after conflict filtering, not independently verified authorship. Explicit LLM-prefix conflicts and unaligned labels remain excluded.',
            'Screenshots are unavailable; these source-text training candidates require missing visual-context review and are not image-conditioned training-ready examples.',
            'Original task/rating/bbox/null split associations remain; source proposals are opinions rather than universal aesthetic rules. No new comments, original designs, ratings or individual votes.',
            'The qualified USWDS theme-scope overlay remains eligible; priority shifted to completing available annotation samples after actual source inspection.']}
    if shutil.disk_usage(ROOT).free<6*1024**3+64*1024**2:raise RuntimeError('Cloud disk reserve reached')
    write(output,{'source-variant-registry':registry,'tasks':tasks,'topic-hits':hits},m)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.output)
