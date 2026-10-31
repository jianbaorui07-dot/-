#!/usr/bin/env python3
"""Link non-HTML source references to existing prompt/model facts without asset promotion."""
import argparse,hashlib,json
from pathlib import Path
from read_design_creativity_references import IDENTITY,COLUMNS,plan_ranges
sha=lambda d:hashlib.sha256(d).hexdigest()
def encoded(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))

def join(rows,prompts,models):
    ps={r['source_cells']['prompt_id']:r for r in prompts};ms={r['source_cells']['model']:r for r in models}
    if len(ps)!=len(prompts) or len(ms)!=len(models):raise ValueError('Ambiguous existing source identity')
    seen=set();result=[]
    for i,row in enumerate(rows):
        if set(row)!=set(COLUMNS):raise ValueError('Unexpected projection columns')
        key=(row['model'],row['prompt_id'])
        if key in seen:raise ValueError('Duplicate source model/prompt pair')
        seen.add(key)
        if key[0] not in ms or key[1] not in ps:raise ValueError('Unresolved model or prompt')
        m=ms[key[0]];p=ps[key[1]]
        if any(row[k]!=m['source_cells'][k] for k in ['model','label','lab','effort']):raise ValueError('Model fields disagree')
        if any(row[k]!=p['source_cells'][k] for k in ['prompt_id','task','domain','archetype']):raise ValueError('Prompt fields disagree')
        result.append({'sample_id':'design-creativity-reference-'+sha(encoded([IDENTITY,i]).encode())[:24],
                       'source_row':i,'source_cells':row,'source_cells_sha256':sha(encoded(row).encode()),
                       'prompt_sample_id':p['sample_id'],'model_sample_id':m['sample_id'],
                       'origin':'publisher_model_generated_design_reference','html_available_in_verified_corpus':False,
                       'rendering_or_visual_review_performed':False,'human_preference_vote':False,'training_eligible':False})
    return result

def build(cache,metadata,output):
    projection=json.loads((cache/'projection.json').read_text());ranges=json.loads((cache/'ranges.json').read_text())
    if projection['identity']!=IDENTITY or ranges['identity']!=IDENTITY or projection['whole_parquet_sha256_verified']:raise ValueError('Source range identity differs')
    if projection['columns']!=COLUMNS:raise ValueError('Column projection changed')
    columns=projection['column_plan'];html=[c for c in columns if c['name']=='html']
    allowed,selected=plan_ranges(columns,[(0,3),(html[-1]['end']+1,IDENTITY['bytes']-1)])
    if [list(x) for x in allowed]!=projection['allowed_ranges']:raise ValueError('Range plan differs')
    for r in ranges['ranges']:
        data=(cache/r['path']).read_bytes()
        if len(data)!=r['bytes'] or sha(data)!=r['sha256'] or not any(a<=r['start']<=r['end']<=b for a,b in allowed):raise ValueError('Source receipt differs or touches HTML')
    raw=(cache/'reference-rows.jsonl').read_bytes()
    if sha(raw)!=projection['projection_sha256'] or len(raw)!=projection['projection_bytes']:raise ValueError('Projection content differs')
    rows=[json.loads(l) for l in raw.splitlines()]
    old=json.loads((metadata/'manifest.json').read_text())
    for e in old['outputs']:
        d=(metadata/e['path']).read_bytes()
        if sha(d)!=e['sha256'] or len(d)!=e['bytes']:raise ValueError('Prior metadata output differs')
    def load(name):return [json.loads(l) for l in (metadata/name).read_text().splitlines()]
    linked=join(rows,load('prompts.jsonl'),load('models.jsonl'))
    if len(rows)!=projection['rows']:raise ValueError('Source count differs')
    data=''.join(encoded(r)+'\n' for r in linked).encode()
    manifest={'state':'non_html_generated_design_reference_links_prepared','source':IDENTITY,'reader_sha256':sha((Path(__file__).parent/'read_design_creativity_references.py').read_bytes()),
              'builder_sha256':sha(Path(__file__).read_bytes()),'range_reader_sha256':sha((Path(__file__).parent/'read_rapidata_parquet_metadata.py').read_bytes()),
              'source_projection_sha256':sha(raw),'range_receipt_sha256':sha((cache/'ranges.json').read_bytes()),
              'prior_metadata_manifest_sha256':sha((metadata/'manifest.json').read_bytes()),'design_metadata_references':len(linked),
              'unique_model_prompt_pairs':len({(r['source_cells']['model'],r['source_cells']['prompt_id']) for r in linked}),
              'html_column_payload_bytes_read':0,'whole_parquet_sha256_verified':False,'raw_material_counters_advanced':False,
              'outputs':[{'path':'references.jsonl','bytes':len(data),'sha256':sha(data)}],
              'limitations':['Only eight non-HTML source columns were recovered. No page code or rendered asset is present.',
                             'Source design references are model-generated records, not new independent human designs or votes.',
                             'Full Parquet publisher SHA is declared, not verified; local range and projection SHA checks are verified.',
                             'Exact prompt/model joins do not establish visual quality, page correctness or downstream training readiness.']}
    files={'references.jsonl':data,'manifest.json':(json.dumps(manifest,indent=2)+'\n').encode()}
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/p).read_bytes()!=d for p,d in files.items()):raise ValueError('Changed inputs require a new output')
        print(json.dumps({'state':'unchanged','references':len(linked)}));return
    output.mkdir(parents=True)
    for p,d in files.items():(output/p).write_bytes(d)
    print(json.dumps({'references':len(linked),'unique_pairs':manifest['unique_model_prompt_pairs']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--metadata',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.cache,a.metadata,a.output)
