#!/usr/bin/env python3
"""Extract source edit instructions while retaining embedded reference documents only as hashes."""
import argparse,collections,hashlib,json,re
from pathlib import Path
from read_design_creativity_controlled_edits import IDENTITY,COLUMNS
sha=lambda d:hashlib.sha256(d).hexdigest()
def encoded(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def separate_reference(spec):
    if not spec:return {'instruction_prefix_original':'','instruction_prefix_sha256':sha(b''),'omitted_reference_section_sha256':None,'omitted_reference_section_bytes':0}
    matches=list(re.finditer(r'(?m)^## (?:Reference design|The document to change)[^\n]*\n',spec))
    if len(matches)!=1:raise ValueError('Embedded reference boundary requires review')
    boundary=matches[0].start();prefix=spec[:boundary];suffix=spec[boundary:]
    if not re.search(r'(?im)^```html\s*\n\s*<!doctype html>',suffix):raise ValueError('Expected fenced reference document')
    if re.search(r'(?im)^\s*(?:<!doctype html|<html(?:\s|>))',prefix) or len(prefix.encode())>16384:raise ValueError('Prefix contains full document or exceeds instruction bound')
    return {'instruction_prefix_original':prefix,'instruction_prefix_sha256':sha(prefix.encode()),
            'omitted_reference_section_sha256':sha(suffix.encode()),'omitted_reference_section_bytes':len(suffix.encode())}

def transform(rows):
    seen=set();contexts=collections.defaultdict(list)
    for i,row in enumerate(rows):
        key=(row['study'],row['variant'])
        if set(row)!=set(COLUMNS) or key in seen:raise ValueError('Unexpected or duplicate study/variant identity')
        seen.add(key)
        if row['role'] in ('anchor','seed'):contexts[row['study']].append(i)
    records=[]
    for i,row in enumerate(rows):
        identity={k:v for k,v in row.items() if k!='spec'};split=separate_reference(row['spec'])
        records.append({'sample_id':'design-creativity-controlled-'+sha(encoded([IDENTITY,i]).encode())[:24],
                        'source_row':i,'source_identity_fields':identity,'source_spec_sha256':sha(row['spec'].encode()),
                        'source_spec_bytes':len(row['spec'].encode()),'source_row_sha256':sha(encoded(row).encode()),**split,
                        'same_study_context_source_rows':contexts[row['study']],
                        'context_relation_scope':'Shared study only; source/target native-asset identity is not inferred.',
                        'source_origin':'publisher_controlled_design_edit_specification','source_instructions_executed':False,
                        'human_preference_vote':False,'native_design_promoted':False,'rendering_or_visual_review_performed':False})
    return records

def build(cache,output):
    projection=json.loads((cache/'projection.json').read_text());receipts=json.loads((cache/'ranges.json').read_text())
    if projection['identity']!=IDENTITY or receipts['identity']!=IDENTITY or projection['columns']!=COLUMNS:raise ValueError('Source projection differs')
    html=[(c['start'],c['end']) for c in projection['column_plan'] if c['name']=='html']
    for r in receipts['ranges']:
        d=(cache/r['path']).read_bytes()
        if sha(d)!=r['sha256'] or len(d)!=r['bytes'] or any(r['start']<=b and a<=r['end'] for a,b in html):raise ValueError('Source receipt differs or overlaps HTML column')
    raw=(cache/'controlled-edit-rows.jsonl').read_bytes()
    if sha(raw)!=projection['projection_sha256'] or len(raw)!=projection['projection_bytes']:raise ValueError('Projection hash differs')
    rows=[json.loads(l) for l in raw.splitlines()];records=transform(rows)
    if len(rows)!=projection['rows']:raise ValueError('Source row count differs')
    data=''.join(encoded(r)+'\n' for r in records).encode()
    manifest={'state':'traceable_controlled_edit_instruction_prefixes_prepared','source':IDENTITY,'builder_sha256':sha(Path(__file__).read_bytes()),
              'reader_sha256':sha((Path(__file__).parent/'read_design_creativity_controlled_edits.py').read_bytes()),
              'source_projection_sha256':sha(raw),'range_receipts_sha256':sha((cache/'ranges.json').read_bytes()),
              'rows':len(records),'studies':len({r['study'] for r in rows}),'roles':dict(collections.Counter(r['role'] for r in rows)),
              'instruction_prefixes':sum(bool(r['instruction_prefix_original']) for r in records),
              'unique_omitted_reference_sections':len({r['omitted_reference_section_sha256'] for r in records if r['omitted_reference_section_sha256']}),
              'omitted_reference_section_occurrence_bytes':sum(r['omitted_reference_section_bytes'] for r in records),
              'cached_range_bytes':sum(r['bytes'] for r in receipts['ranges']),'html_column_payload_bytes_read':0,
              'spec_contains_embedded_reference_code':True,'reference_documents_written_to_git':False,'whole_parquet_sha256_verified':False,
              'raw_material_counters_advanced':False,'human_preference_votes_created':0,'license':'MIT',
              'outputs':[{'path':'controlled-edits.jsonl','bytes':len(data),'sha256':sha(data)}],
              'limitations':['The source spec annotation contains embedded reference page code; only the exact pre-reference instruction prefix is archived.',
                             'Full spec text remains in cloud cache with source/omitted-section hashes. No source instructions or embedded code are executed.',
                             'Roles, facets and levels are source controlled-edit identities, not human quality ratings or preference order.',
                             'Only shared-study context relations are linked; native design identity and visual quality are not verified.',
                             'HTML column payload is excluded; full-file SHA is not verified. No raw asset promotion.']}
    files={'controlled-edits.jsonl':data,'manifest.json':(json.dumps(manifest,indent=2)+'\n').encode()}
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/p).read_bytes()!=d for p,d in files.items()):raise ValueError('Changed inputs require new output')
        print(json.dumps({'state':'unchanged','rows':len(records)}));return
    output.mkdir(parents=True)
    for p,d in files.items():(output/p).write_bytes(d)
    print(json.dumps({k:manifest[k] for k in ['rows','studies','roles','instruction_prefixes','unique_omitted_reference_sections','cached_range_bytes']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.cache,a.output)
