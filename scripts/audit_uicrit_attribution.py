#!/usr/bin/env python3
"""Conservative attribution overlay; preserve original labels and expose text-prefix conflicts."""
import argparse,collections,hashlib,json,re
from pathlib import Path
sha=lambda d:hashlib.sha256(d).hexdigest()
def review(row):
    text=row['comment_original'];prefix='llm' if re.match(r'^\s*LLM\s+Comment\b',text,re.I) else None
    source=row['source_label'];conflict=source=='human' and prefix=='llm'
    if source is None:state='unresolved_source_list_alignment'
    elif conflict:state='human_source_label_conflicts_with_llm_text_prefix'
    elif source=='human':state='human_source_label_without_explicit_prefix_conflict'
    elif source=='both':state='mixed_source_label'
    elif source=='llm':state='llm_source_label'
    else:raise ValueError('Unknown source label')
    return {'comment_sample_id':row['sample_id'],'source_row':row['source_row'],'comment_index':row['comment_index'],
            'comment_sha256':row['comment_sha256'],'original_source_label':source,'text_prefix_claim':prefix,
            'attribution_review_state':state,'source_label_changed':False,'resolved_authorship_established':False,
            'human_only_candidate_after_conflict_filter':state=='human_source_label_without_explicit_prefix_conflict',
            'scope':'Source-derived candidate filter only, not independent authorship verification or training execution.'}

def build(annotations,output):
    m=json.loads((annotations/'manifest.json').read_text());rows=[]
    for e in m['outputs']:
        data=(annotations/e['path']).read_bytes()
        if sha(data)!=e['sha256'] or len(data)!=e['bytes']:raise ValueError('Prior annotation output changed')
        if e['path'].startswith('critiques-'):rows.extend(json.loads(l) for l in data.splitlines())
    reviewed=[review(r) for r in rows]
    if len({r['comment_sample_id'] for r in reviewed})!=len(reviewed):raise ValueError('Duplicate comment identity')
    data=''.join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n' for r in reviewed).encode()
    manifest={'state':'conservative_source_attribution_conflict_overlay_prepared','source_annotation_manifest':str(annotations/'manifest.json'),
              'source_annotation_manifest_sha256':sha((annotations/'manifest.json').read_bytes()),'builder_sha256':sha(Path(__file__).read_bytes()),
              'existing_comments_reviewed':len(reviewed),'review_states':dict(collections.Counter(r['attribution_review_state'] for r in reviewed)),
              'human_only_candidates_after_filter':sum(r['human_only_candidate_after_conflict_filter'] for r in reviewed),
              'new_comments_created':0,'original_labels_changed':0,'raw_material_counters_advanced':False,
              'limitations':['LLM Comment is a claim in source text, not conclusive authorship evidence. Conflicting human labels remain unchanged and are excluded from a conservative human-only candidate set.',
                             'The overlay must accompany the earlier annotation manifest for attribution-sensitive use; earlier human-label counts are not verified-human counts.',
                             'No publisher correction mapping is available. Mixed/LLM/unaligned labels are preserved; no positional repair is attempted.',
                             'Candidates are source-derived and not individually verified human authorship; screenshots/training/visual review remain unavailable.'],
              'outputs':[{'path':'attribution-review.jsonl','bytes':len(data),'sha256':sha(data)}]}
    files={'attribution-review.jsonl':data,'manifest.json':(json.dumps(manifest,indent=2)+'\n').encode()}
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/p).read_bytes()!=d for p,d in files.items()):raise ValueError('Changed inputs require a new output')
        print(json.dumps({'state':'unchanged','reviewed':len(reviewed)}));return
    output.mkdir(parents=True)
    for p,d in files.items():(output/p).write_bytes(d)
    print(json.dumps({'reviewed':len(reviewed),'states':manifest['review_states']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--annotations',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.annotations,a.output)
