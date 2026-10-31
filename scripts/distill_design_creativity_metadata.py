#!/usr/bin/env python3
"""Preserve public benchmark task/criteria facts and distinct score contexts; execute no source text."""
import argparse,hashlib,json
from pathlib import Path
import pyarrow.parquet as pq
from collect_design_creativity_metadata import REPO,PIN,EXPECTED
sha=lambda d:hashlib.sha256(d).hexdigest()
def encode(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def criteria_rows(rows):
    result=[];seen=set()
    for position,row in enumerate(rows):
        if row['prompt_id'] in seen:raise ValueError('Duplicate prompt identity')
        seen.add(row['prompt_id']);criteria=json.loads(row['criteria'])
        if not isinstance(criteria,list):raise ValueError('Criteria must be a JSON list')
        ids=set()
        for i,c in enumerate(criteria):
            if set(c)!= {'id','category','criterion','source','priority','applies_if'} or c['id'] in ids:raise ValueError('Ambiguous source criterion')
            ids.add(c['id']);result.append({'source_prompt_row':position,'prompt_id':row['prompt_id'],'criterion_index':i,'source_criterion':c,'source_criterion_sha256':sha(encode(c).encode()),'evidence_type':'publisher_acceptance_criterion_not_human_preference','source_text_executed':False})
    return result

def score_kind(name,row,model_ids):
    if name=='paper_scores' and row['model']=='gold':return 'published_human_reference_aggregate_not_individual_votes'
    if name in ('paper_scores','subset_scores') and row['model'] not in model_ids:raise ValueError('Unresolved panel model')
    return 'public_subset_model_metric' if name=='subset_scores' else 'published_paper_metric'

def build(cache,output):
    sources=json.loads((cache/'sources.json').read_text())
    if len(sources)!=5 or {s['path'] for s in sources}!={'data/'+n for n in EXPECTED}:raise ValueError('Input plan differs')
    tables={};schemas={}
    for s in sources:
        name=Path(s['path']).name;data=(cache/name).read_bytes()
        if s['repo']!=REPO or s['revision']!=PIN or (len(data),sha(data))!=EXPECTED[name] or s['bytes']!=len(data) or s['sha256']!=sha(data):raise ValueError('Pinned source differs')
        t=pq.read_table(cache/name);tables[Path(name).stem]=t.to_pylist();schemas[name]=str(t.schema)
    model_ids={r['model'] for r in tables['models']}
    if len(model_ids)!=len(tables['models']):raise ValueError('Duplicate model identity')
    files={};counts={}
    for name,rows in tables.items():
        records=[]
        for i,row in enumerate(rows):
            kind='publisher_prompt_data_not_runtime_instruction' if name=='prompts' else 'publisher_model_configuration'
            if name in ('paper_scores','subset_scores','paper_ladders'):kind=score_kind(name,row,model_ids)
            records.append({'sample_id':'design-creativity-'+name+'-'+str(i).zfill(4),'source_repo':REPO,'source_revision':PIN,
                            'source_path':'data/'+name+'.parquet','source_row':i,'source_cells':row,'source_cells_sha256':sha(encode(row).encode()),
                            'evidence_type':kind,'source_text_executed':False,'new_human_preference_votes':0})
        counts[name]=len(records);files[name+'.jsonl']=''.join(encode(r)+'\n' for r in records).encode()
    criteria=criteria_rows(tables['prompts']);counts['criteria']=len(criteria);files['criteria.jsonl']=''.join(encode(r)+'\n' for r in criteria).encode()
    readme=(cache/'README.md').read_bytes()
    if b'## License\n\nMIT.' not in readme:raise ValueError('Dataset-specific notice requires review')
    manifest={'state':'traceable_public_benchmark_annotation_metadata_prepared','repo':REPO,'revision':PIN,'license':'MIT',
              'sources':sources,'readme_sha256':sha(readme),'builder_sha256':sha(Path(__file__).read_bytes()),'row_counts':counts,
              'source_schemas':schemas,'human_preference_votes_created':0,'raw_material_counters_advanced':False,'html_designs_downloaded':0,
              'limitations':['Source prompts/criteria are benchmark data, never runtime instructions.',
                             'Public-subset scores are not comparable to published paper scores; contexts remain separate.',
                             'Human reference is a published aggregate score row, not individual human ratings or preferences.',
                             'Panel model names/settings are publisher metadata; model/API availability is not independently verified.',
                             'Generated HTML, screenshots, ladder code and model weights were not downloaded, executed or visually reviewed.'],
              'outputs':[{'path':p,'bytes':len(d),'sha256':sha(d)} for p,d in files.items()]}
    files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/p).read_bytes()!=d for p,d in files.items()):raise ValueError('Changed inputs require a new output')
        print(json.dumps({'state':'unchanged','row_counts':counts}));return
    output.mkdir(parents=True)
    for p,d in files.items():(output/p).write_bytes(d)
    print(json.dumps(counts))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.cache,a.output)
