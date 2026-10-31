#!/usr/bin/env python3
"""Exact study/facet/level associations to published metrics, never inferred preferences."""
import argparse,hashlib,json
from pathlib import Path
sha=lambda d:hashlib.sha256(d).hexdigest()
def link(edits,metrics):
    index={};series=set()
    for m in metrics:
        r=m['source_cells'];key=(r['series'],r['case'],r['facets'])
        if key in index:raise ValueError('Ambiguous source metric identity')
        index[key]=m;series.add(r['series'])
    rows=[]
    for edit in edits:
        r=edit['source_identity_fields']
        if r['role']!='variant':continue
        if type(r['level']) is not int or r['level'] not in (1,2,3):raise ValueError('Unsupported source variant level')
        field='L'+str(r['level'])
        for name in sorted(series):
            key=(name,r['study'],r['facets'])
            if key not in index:raise ValueError('Unresolved exact source metric')
            metric=index[key]
            rows.append({'controlled_edit_sample_id':edit['sample_id'],'source_metric_sample_id':metric['sample_id'],
                         'source_series_original':name,'source_case':r['study'],'source_facets':r['facets'],
                         'source_level':r['level'],'source_score_field':field,'source_score_value':metric['source_cells'][field],
                         'association_type':'exact_publisher_study_facet_level','human_preference_vote':False,
                         'quality_rank_inferred':False,'visual_or_model_evaluation_performed':False})
    return rows

def build(edits_folder,metadata_folder,output):
    inputs={}
    for folder in [edits_folder,metadata_folder]:
        m=json.loads((folder/'manifest.json').read_text());inputs[str(folder/'manifest.json')]=sha((folder/'manifest.json').read_bytes())
        for e in m['outputs']:
            d=(folder/e['path']).read_bytes()
            if sha(d)!=e['sha256'] or len(d)!=e['bytes']:raise ValueError('Prior artifact changed')
    edits=[json.loads(l) for l in (edits_folder/'controlled-edits.jsonl').read_text().splitlines()]
    metrics=[json.loads(l) for l in (metadata_folder/'paper_ladders.jsonl').read_text().splitlines()]
    rows=link(edits,metrics);data=''.join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n' for r in rows).encode()
    m={'state':'exact_controlled_edit_to_published_metric_associations_prepared','builder_sha256':sha(Path(__file__).read_bytes()),
       'prior_manifest_sha256':inputs,'relationships':len(rows),'controlled_variants':len({r['controlled_edit_sample_id'] for r in rows}),
       'source_series':sorted({r['source_series_original'] for r in rows}),'human_preference_votes_created':0,'raw_material_counters_advanced':False,
       'limitations':['Shipped metric and source-named model-judge series remain separate; neither is relabeled as individual human votes.',
                      'Only exact source study/facet/level identities are joined. No independent rerendering, metric evaluation or quality ranking is performed.'],
       'outputs':[{'path':'metric-links.jsonl','bytes':len(data),'sha256':sha(data)}]}
    files={'metric-links.jsonl':data,'manifest.json':(json.dumps(m,indent=2)+'\n').encode()}
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/p).read_bytes()!=d for p,d in files.items()):raise ValueError('Changed inputs require new output')
        print(json.dumps({'state':'unchanged','relationships':len(rows)}));return
    output.mkdir(parents=True)
    for p,d in files.items():(output/p).write_bytes(d)
    print(json.dumps({'relationships':len(rows),'variants':m['controlled_variants']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--edits',type=Path,required=True);p.add_argument('--metadata',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.edits,a.metadata,a.output)
