#!/usr/bin/env python3
"""Create traceable poster layout reference samples from original evaluation labels."""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
from inspect_scipostlayout_zip import ROOT
from read_rapidata_parquet_metadata import atomic_json


def encoded(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(data):return hashlib.sha256(data).hexdigest()


def project(document,source,member):
    split=Path(member['path']).stem
    categories={c['id']:c for c in document['categories']}
    images={i['id']:i for i in document['images']}
    if len(categories)!=len(document['categories']) or len(images)!=len(document['images']):raise ValueError('Duplicate source image/category IDs')
    grouped=collections.defaultdict(list);annotation_ids=set()
    for index,annotation in enumerate(document['annotations']):
        aid=annotation['id'];image=images[annotation['image_id']];category=categories[annotation['category_id']]
        if aid in annotation_ids:raise ValueError('Duplicate source annotation ID')
        annotation_ids.add(aid);bbox=annotation['bbox'];width,height=image['width'],image['height']
        if width<=0 or height<=0 or len(bbox)!=4 or any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in bbox):
            raise ValueError('Invalid source layout geometry')
        x,y,w,h=bbox;flags=[]
        if w<=0 or h<=0:flags.append('nonpositive_region_extent')
        if x<0 or y<0 or x+w>width+0.01 or y+h>height+0.01:flags.append('region_outside_declared_canvas')
        grouped[image['id']].append({'source_annotation_id':aid,'source_annotation_index':index,
            'source_annotation_sha256':sha(encoded(annotation).encode()),'category_id':category['id'],'category_name':category['name'],
            'bbox_xywh':bbox,'normalized_bbox_xywh':[x/width,y/height,w/width,h/height],'review_flags':flags})
    samples=[]
    for index,image in enumerate(document['images']):
        reference={'repo':source['repo'],'revision':source['revision'],'archive_path':source['path'],'member_path':member['path'],
                   'member_sha256':member['sha256'],'image_index':index,'image_id':image['id']}
        samples.append({'record_id':'scipostlayout-'+sha(encoded(reference).encode())[:24],
            'kind':'publisher_layout_annotation_reference','source_reference':reference,'source_split':split,
            'source_image_sha256':sha(encoded(image).encode()),'source_file_name':image['file_name'],
            'source_canvas':{'width':image['width'],'height':image['height']},'source_image_license_value':image.get('license'),
            'source_image_license_field_present':'license' in image,'regions':grouped[image['id']],
            'category_counts':dict(sorted(collections.Counter(r['category_name'] for r in grouped[image['id']]).items())),
            'media_verified':False,'eligible_for_training':False,'split_policy':'Retain official dev/test evaluation membership; no reassignment to training.',
            'annotation_data_license':'CC-BY-4.0','image_license_id_resolution':'Not established from these JSON members; source value is retained.'})
    return samples


def validate(output,cache):
    manifest=json.loads((output/'manifest.json').read_text());total=regions=flagged=0;all_ids=set();split_names={}
    for entry in manifest['outputs']:
        data=(output/entry['path']).read_bytes()
        if sha(data)!=entry['sha256'] or len(data)!=entry['bytes']:raise ValueError('Derived output checksum mismatch')
        if not entry['path'].endswith('.jsonl'):continue
        split=Path(entry['path']).stem;original=(cache/(split+'.json')).read_bytes()
        member=next(m for m in manifest['source_members'] if m['path'].endswith('/'+split+'.json'))
        if sha(original)!=member['sha256']:raise ValueError('Original member hash mismatch')
        source=json.loads(original);categories={c['id']:c for c in source['categories']};records=[json.loads(l) for l in data.splitlines()]
        if len(records)!=len(source['images']):raise ValueError('Missing or extra images')
        seen=set();split_names[split]=set()
        for index,(record,image) in enumerate(zip(records,source['images'])):
            ref=record['source_reference'];expected={'repo':manifest['source']['repo'],'revision':manifest['source']['revision'],
                'archive_path':manifest['source']['path'],'member_path':member['path'],'member_sha256':member['sha256'],'image_index':index,'image_id':image['id']}
            if ref!=expected or record['record_id']!='scipostlayout-'+sha(encoded(expected).encode())[:24]:raise ValueError('Source identity changed')
            if record['record_id'] in all_ids:raise ValueError('Duplicate record ID')
            all_ids.add(record['record_id']);split_names[split].add(image['file_name'])
            if record['source_canvas']!={'width':image['width'],'height':image['height']} or record['source_file_name']!=image['file_name'] or record['source_image_sha256']!=sha(encoded(image).encode()):raise ValueError('Source image metadata changed')
            if record['source_image_license_value']!=image.get('license') or record['source_image_license_field_present']!=('license' in image):raise ValueError('License value/presence changed')
            if record['source_split']!=split or record['media_verified'] or record['eligible_for_training']:raise ValueError('Split/media status changed')
            counts=collections.Counter()
            for region in record['regions']:
                position=region['source_annotation_index'];a=source['annotations'][position];bbox=a['bbox'];width,height=image['width'],image['height']
                if position in seen or a['image_id']!=image['id'] or region['source_annotation_id']!=a['id'] or region['source_annotation_sha256']!=sha(encoded(a).encode()):raise ValueError('Region association changed')
                seen.add(position);c=categories[a['category_id']]
                if region['category_id']!=c['id'] or region['category_name']!=c['name'] or region['bbox_xywh']!=bbox:raise ValueError('Source category or geometry changed')
                if region['normalized_bbox_xywh']!=[bbox[0]/width,bbox[1]/height,bbox[2]/width,bbox[3]/height]:raise ValueError('Normalized geometry changed')
                flags=[]
                if bbox[2]<=0 or bbox[3]<=0:flags.append('nonpositive_region_extent')
                if bbox[0]<0 or bbox[1]<0 or bbox[0]+bbox[2]>width+0.01 or bbox[1]+bbox[3]>height+0.01:flags.append('region_outside_declared_canvas')
                if region['review_flags']!=flags:raise ValueError('Source geometry flags changed')
                counts[c['name']]+=1;regions+=1;flagged+=bool(flags)
            if record['category_counts']!=dict(counts):raise ValueError('Category index counts changed')
            total+=1
        if seen!=set(range(len(source['annotations']))):raise ValueError('Missing/extra original annotations')
    overlap=len(split_names.get('dev',set())&split_names.get('test',set()))
    return {'poster_annotation_samples_checked':total,'source_regions_checked':regions,'flagged_source_regions':flagged,
            'dev_test_shared_file_names':overlap,'image_payloads_verified':0,'training_eligible_samples':0,'raw_material_counters_advanced':False}


def build(cache,output):
    receipt=json.loads((cache/'annotations.json').read_text());fingerprint=sha(Path(__file__).read_bytes())
    if output.exists():
        manifest=json.loads((output/'manifest.json').read_text())
        if manifest['builder_sha256']!=fingerprint:raise ValueError('Changed builder requires separate output')
        report=validate(output,cache);print(json.dumps({'state':'unchanged','validation':report}));return
    files={};counts={};taxonomy=None
    for member in receipt['members']:
        original=(cache/member['local_path']).read_bytes()
        if sha(original)!=member['sha256']:raise ValueError('Original annotation checksum mismatch')
        document=json.loads(original)
        if taxonomy is not None and taxonomy!=document['categories']:raise ValueError('Split taxonomy differs')
        taxonomy=document['categories'];split=Path(member['path']).stem
        rows=project(document,receipt['source'],member)
        files[split+'.jsonl']=''.join(encoded(r)+'\n' for r in rows).encode()
        counts[split]={'poster_annotation_samples':len(rows),'original_regions':len(document['annotations'])}
    files['taxonomy.json']=(json.dumps(taxonomy,indent=2)+'\n').encode()
    manifest={'state':'traceable_evaluation_layout_references_media_unavailable','source':receipt['source'],'source_members':receipt['members'],
        'builder_sha256':fingerprint,'annotation_data_license':'CC-BY-4.0','attribution':'Shohei Tanaka, Hao Wang, Yoshitaka Ushiku. SciPostLayout, 2024. https://arxiv.org/abs/2407.19787',
        'changes':'Normalized xywh geometry and per-poster category counts derived from publisher annotations. Original source IDs, geometry and split retained; segmentation and other original fields remain recoverable by member and canonical annotation hashes.',
        'split_counts':counts,'image_payloads_acquired':0,'whole_archive_sha256_verified':False,'training_eligible_samples':0,'raw_material_counters_advanced':False,
        'outputs':[{'path':name,'bytes':len(data),'sha256':sha(data)} for name,data in files.items()]}
    output.mkdir(parents=True)
    for name,data in files.items():(output/name).write_bytes(data)
    atomic_json(output/'manifest.json',manifest)
    result=validate(output,cache);atomic_json(output/'validation.json',result)
    print(json.dumps({'state':manifest['state'],'validation':result}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--cache',type=Path,default=ROOT/'.collection-work/metadata-cache/scipostlayout-annotations')
    parser.add_argument('--output',type=Path,default=ROOT/'catalog/distilled/scipostlayout/eval-layouts-001');args=parser.parse_args()
    build(args.cache,args.output)
