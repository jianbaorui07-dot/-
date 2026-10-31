#!/usr/bin/env python3
"""Preserve UICrit source critiques, ratings and RICO-region links without screenshots."""
import argparse
import ast
import collections
import csv
import hashlib
import json
import math
import re
from pathlib import Path
from collect_uicrit_annotations import EXPECTED, PIN, checked

def sha(data): return hashlib.sha256(data).hexdigest()
def encoded(value): return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def literal_list(text):
    if len(text.encode())>262144: raise ValueError('Literal exceeds bound')
    tree=ast.parse(text,mode='eval')
    if sum(1 for _ in ast.walk(tree))>30000: raise ValueError('Literal AST exceeds bound')
    value=ast.literal_eval(tree)
    if not isinstance(value,list) or any(not isinstance(v,str) for v in value): raise ValueError('Expected string list')
    return value

def bbox(text):
    parts=re.findall(r'Bounding Box:\s*(\[[^\]]*\])',text)
    if len(parts)!=1: return None,['missing_or_ambiguous_bbox']
    try:
        value=ast.literal_eval(parts[0])
        if not isinstance(value,list) or len(value)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in value): raise ValueError()
    except (ValueError,SyntaxError,TypeError): return None,['invalid_bbox_literal']
    flags=[]
    if any(v<0 or v>1 for v in value): flags.append('bbox_outside_normalized_canvas')
    if value[0]>value[2] or value[1]>value[3]: flags.append('bbox_inverted')
    return value,flags

RATINGS={'aesthetics_rating':10,'learnability':5,'efficency':5,'usability_rating':10,'design_quality_rating':10}
def transform(row,position):
    comments=literal_list(row['comments']);labels=literal_list(row['comments_source'])
    identity='uicrit-row-'+str(position).zfill(5)
    aligned=len(comments)==len(labels)
    ratings={}
    for key,maximum in RATINGS.items():
        raw=row[key];value=None if raw=='' else int(raw)
        if value is not None and not 1<=value<=maximum: raise ValueError('Rating outside source scale')
        ratings[key]={'raw':raw,'value':value,'scale_min':1,'scale_max':maximum}
    sample={'sample_id':identity,'source_row':position,'rico_id':row['rico_id'],'task_original':row['task'],
            'ratings':ratings,'comments_source_original':labels,'source_label_count':len(labels),'comment_count':len(comments),
            'comment_sources_aligned':aligned,'source_cells_sha256':sha(encoded(row).encode()),
            'screen_reference':'rico:'+row['rico_id'],'annotator_identity_available':False,
            'official_split':None,'media_available':False,'training_eligible':False}
    records=[]
    for i,text in enumerate(comments):
        source=labels[i] if aligned else None
        if source is not None and source not in ('human','llm','both'): raise ValueError('Unknown source label')
        region,flags=bbox(text)
        if not aligned:flags.append('row_source_label_count_mismatch')
        records.append({'sample_id':identity+'-comment-'+str(i).zfill(3),'rating_sample_id':identity,'source_row':position,
                        'comment_index':i,'rico_id':row['rico_id'],'screen_reference':'rico:'+row['rico_id'],
                        'comment_original':text,'comment_sha256':sha(text.encode()),'source_label':source,
                        'human_only_attribution':source=='human','bbox_original_normalized':region,'flags':flags,
                        'official_split':None,'media_available':False,'training_eligible':False})
    return sample,records

def build(cache,output):
    sources=json.loads((cache/'sources.json').read_text())
    if len(sources)!=2 or {s['path'] for s in sources}!=set(EXPECTED):raise ValueError('Source plan differs')
    for s in sources:
        if s['repo']!='google-research-datasets/uicrit' or s['revision']!=PIN or (s['git_blob_sha'],s['bytes'])!=EXPECTED[s['path']]:raise ValueError('Source identity differs')
        checked((cache/s['git_blob_sha']).read_bytes(),s)
    notice=next(s for s in sources if s['path']=='README.md')
    if 'Creative Commons Attribution 4.0 International License' not in (cache/notice['git_blob_sha']).read_text():raise ValueError('Dataset notice differs')
    source=next(s for s in sources if s['path']=='uicrit_public.csv')
    with (cache/source['git_blob_sha']).open(newline='') as f:
        reader=csv.DictReader(f)
        if len(reader.fieldnames)!=len(set(reader.fieldnames)) or set(reader.fieldnames)!=set(RATINGS)|{'rico_id','task','comments_source','comments'}:raise ValueError('CSV schema differs')
        raw=list(reader)
    rows=[];comments=[]
    for i,r in enumerate(raw):
        sample,parts=transform(r,i);rows.append(sample);comments.extend(parts)
    files={}
    for stem,values in [('ratings',rows),('critiques',comments)]:
        chunks=[];current=bytearray()
        for r in values:
            line=(encoded(r)+'\n').encode()
            if len(line)>2*1024**2:raise ValueError('Record exceeds partition bound')
            if len(current)+len(line)>2*1024**2:chunks.append(bytes(current));current.clear()
            current.extend(line)
        if current:chunks.append(bytes(current))
        for i,data in enumerate(chunks):files[f'{stem}-{i:03d}.jsonl']=data
    manifest={'state':'traceable_uicrit_ratings_and_source_knowledge_prepared','source_repo':'google-research-datasets/uicrit',
              'source_revision':PIN,'sources':sources,'builder_sha256':sha(Path(__file__).read_bytes()),
              'rating_rows':len(rows),'unique_rico_screens':len({r['rico_id'] for r in rows}),'source_comment_records':len(comments),
              'source_label_entries':sum(r['source_label_count'] for r in rows),'misaligned_source_rows':sum(not r['comment_sources_aligned'] for r in rows),
              'attributed_comment_labels':dict(collections.Counter(r['source_label'] or 'unresolved_row_alignment' for r in comments)),
              'bbox_flags':dict(collections.Counter(flag for r in comments for flag in r['flags'])),
              'null_rating_cells':sum(v['value'] is None for r in rows for v in r['ratings'].values()),
              'screen_row_multiplicity':dict(collections.Counter(collections.Counter(r['rico_id'] for r in rows).values())),
              'license':'CC-BY-4.0','attribution':'UICrit, Google Research dataset release; UIST 2024, DOI 10.1145/3654777.3676381',
              'raw_material_counters_advanced':False,'screenshots_downloaded':0,'model_training':'not_performed',
              'limitations':['RICO screenshot rights are not re-established; only publisher-released annotations are processed.',
                             'CSV row identity is not a persistent annotator identity; repeated screen rows remain separate observations.',
                             'Misaligned rows preserve all source labels and comments, but no positional source label is assigned.',
                             'Human, Gemini and mixed-source comments remain distinct. Original strings and nulls are retained.',
                             'Coordinates are retained with anomalies flagged, never clipped; no independent visual review.',
                             'No pairwise preferences or universal aesthetic rules are inferred from ordinal scores.'],
              'outputs':[{'path':p,'bytes':len(d),'sha256':sha(d)} for p,d in files.items()]}
    files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/p).read_bytes()!=d for p,d in files.items()):raise ValueError('Changed inputs require new output')
        print(json.dumps({'state':'unchanged','rows':len(rows),'comments':len(comments)}));return
    output.mkdir(parents=True)
    for p,d in files.items():(output/p).write_bytes(d)
    print(json.dumps({k:manifest[k] for k in ['rating_rows','unique_rico_screens','source_comment_records','misaligned_source_rows','attributed_comment_labels','bbox_flags','null_rating_cells']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.cache,a.output)
