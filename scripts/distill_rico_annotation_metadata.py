#!/usr/bin/env python3
"""Preserve two licensed RICO-derived validation annotation slices and exact shared-ID links."""
import argparse,collections,csv,hashlib,json,math,re
from pathlib import Path
from collect_rico_annotation_metadata import PLANS,checked

sha=lambda d:hashlib.sha256(d).hexdigest()
def encode(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(v):return sha(encode(v).encode())
def rico_key(value):
    if type(value) not in (str,int) or not re.fullmatch(r'[0-9]+',str(value)):raise ValueError('Unresolved source screen identity')
    return str(value)  # Do not strip or merge leading-zero identities.

def source_rows(source,cache,path):
    plan=PLANS[source];receipts=json.loads((cache/'sources.json').read_text())
    if len(receipts)!=len(plan['files']) or {r['path'] for r in receipts}!=set(plan['files']):raise ValueError('Source plan differs')
    contents={}
    for r in receipts:
        blob,size=plan['files'][r['path']];data=(cache/blob).read_bytes();checked(data,blob,size)
        if (r['repo'],r['revision'],r['git_blob_sha'],r['bytes'],r['sha256'])!=(plan['repo'],plan['revision'],blob,size,sha(data)):raise ValueError('Source receipt differs')
        contents[r['path']]=data
    notice=' '.join(contents['README.md'].decode().split())
    if source=='screen-annotation-valid':
        if 'The dataset is licensed under' not in notice or 'CC BY 4.0' not in notice:raise ValueError('Dataset-specific notice differs')
        with (cache/plan['files'][path][0]).open(newline='') as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=['screen_id','screen_annotation']:raise ValueError('Actual fixed CSV schema differs')
            data=list(reader)
    else:
        if 'RICO Semantics dataset is released under' not in notice or 'CC BY-SA 4.0' not in notice:raise ValueError('Dataset-specific notice differs')
        if b'Attribution-ShareAlike 4.0' not in contents['LICENSE']:raise ValueError('Share-alike notice differs')
        data=json.loads(contents[path])
        if not isinstance(data,list):raise ValueError('Expected source screen list')
    return data,receipts

def screen_annotations(rows):
    result=[];seen=set()
    for i,row in enumerate(rows):
        if set(row)!= {'screen_id','screen_annotation'} or not isinstance(row['screen_annotation'],str):raise ValueError('Source CSV row differs')
        key=rico_key(row['screen_id'])
        if key in seen:raise ValueError('Duplicate source screen row')
        seen.add(key)
        result.append({'sample_id':'screen-annotation-valid-'+digest([PLANS['screen-annotation-valid']['repo'],PLANS['screen-annotation-valid']['revision'],'valid.csv',i,key,digest(row)])[:24],'source_row':i,'source_screen_id_original':row['screen_id'],
                       'rico_id':key,'external_screen_reference':'rico:'+key,'official_source_split':'valid',
                       'screen_annotation_original':row['screen_annotation'],'annotation_sha256':sha(row['screen_annotation'].encode()),
                       'source_cells_sha256':digest(row),'geometry_representation':'Original serialized source text; coordinates are not parsed or renormalized.',
                       'publisher_origin_claim':'Automatically produced labels verified/corrected by human raters.',
                       'independent_authorship_verification':False,'media_available':False,'image_text_training_ready':False,'human_preference_vote':False})
    return result

def semantic_annotations(screens):
    frames=[];elements=[];seen=set();content_seen={}
    for i,screen in enumerate(screens):
        if set(screen)!= {'screen_id','screen_elements'} or not isinstance(screen['screen_elements'],list):raise ValueError('Source JSON screen schema differs')
        key=rico_key(screen['screen_id'])
        if key in seen:raise ValueError('Duplicate source screen identity')
        seen.add(key);ids=[]
        for j,e in enumerate(screen['screen_elements']):
            if set(e)!= {'xmin','ymin','xmax','ymax','label'}:raise ValueError('Source element schema differs')
            bbox=[e[k] for k in ['xmin','ymin','xmax','ymax']];flags=[]
            if any(type(v) not in (int,float) or not math.isfinite(v) for v in bbox):flags.append('bbox_not_finite_numeric')
            else:
                if any(v<0 or v>1 for v in bbox):flags.append('bbox_outside_normalized_canvas')
                if bbox[0]>bbox[2] or bbox[1]>bbox[3]:flags.append('bbox_inverted')
                if bbox[0]==bbox[2] or bbox[1]==bbox[3]:flags.append('bbox_zero_area')
            content=digest(e);sample='rico-semantics-val-element-'+digest([PLANS['rico-semantics-val']['repo'],PLANS['rico-semantics-val']['revision'],'data/semantics/val.json',i,j,key,content])[:24]
            duplicate=content_seen.get((key,content));content_seen.setdefault((key,content),sample);ids.append(sample)
            elements.append({'sample_id':sample,'source_screen_row':i,'source_element_index':j,'rico_id':key,
                             'external_screen_reference':'rico:'+key,'official_source_split':'val','source_element_original':e,
                             'source_element_sha256':content,'bbox_original_normalized_xyxy':bbox,'geometry_flags':flags,
                             'duplicate_of_first_same_screen_content':duplicate,'source_list_position_is_visual_order':False,
                             'publisher_origin_claim':'Publisher describes annotations as human-rater labels/bounding boxes.',
                             'independent_authorship_verification':False,'media_available':False,'image_text_training_ready':False,'human_preference_vote':False})
        frames.append({'sample_id':'rico-semantics-val-screen-'+digest([PLANS['rico-semantics-val']['repo'],PLANS['rico-semantics-val']['revision'],'data/semantics/val.json',i,key,digest(screen)])[:24],'source_screen_row':i,
                       'source_screen_id_original':screen['screen_id'],'rico_id':key,'external_screen_reference':'rico:'+key,
                       'official_source_split':'val','source_screen_sha256':digest(screen),'source_element_sample_ids':ids,
                       'source_element_count':len(ids),'empty_source_annotation_retained':not ids,'media_available':False})
    return frames,elements

def write_batch(folder,groups,manifest):
    files={}
    for name,rows in groups.items():
        chunks=[];chunk=bytearray()
        for row in rows:
            line=(encode(row)+'\n').encode()
            if len(line)>2*1024**2:raise ValueError('Metadata record exceeds partition bound')
            if len(chunk)+len(line)>2*1024**2:chunks.append(bytes(chunk));chunk.clear()
            chunk.extend(line)
        if chunk:chunks.append(bytes(chunk))
        for i,data in enumerate(chunks):files[name+'-'+str(i).zfill(3)+'.jsonl']=data
    manifest={**manifest,'builder_sha256':sha(Path(__file__).read_bytes()),'outputs':[{'path':p,'bytes':len(d),'sha256':sha(d)} for p,d in files.items()]}
    files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    if folder.exists():
        if {p.name for p in folder.iterdir()}!=set(files) or any((folder/p).read_bytes()!=d for p,d in files.items()):raise ValueError('Changed input requires new output')
    else:
        folder.mkdir(parents=True)
        for p,d in files.items():(folder/p).write_bytes(d)
    return sha((folder/'manifest.json').read_bytes())

def build(screen_cache,semantic_cache,uicrit,overlay,output):
    sr,ss=source_rows('screen-annotation-valid',screen_cache,'valid.csv');rs,rsources=source_rows('rico-semantics-val',semantic_cache,'data/semantics/val.json')
    annotations=screen_annotations(sr);screens,elements=semantic_annotations(rs)
    common={'raw_material_counters_advanced':False,'screenshots_downloaded':0,'independent_visual_review':'not_performed','model_training':'not_performed',
            'limitations':['These are annotation records on external RICO screen IDs, not new independent designs, screenshots or human preference votes.',
                           'Original screenshot rights and bytes are not re-established or recovered; only source-declared licensed annotation text is processed.',
                           'Publisher human-verification/origin descriptions are preserved as claims, not independent authorship checks.']}
    sm={'state':'source_serialized_screen_annotations_prepared','source_repo':ss[0]['repo'],'source_revision':ss[0]['revision'],'sources':ss,'license':'CC-BY-4.0',
        'attribution':'ScreenAI: A Vision-Language Model for UI and Infographics Understanding, Baechler et al., 2024, arXiv:2402.04615',
        'official_source_split':'valid','observed_rows':len(annotations),'unique_rico_ids':len({r['rico_id'] for r in annotations}),
        'unique_serialized_label_contents':len({r['annotation_sha256'] for r in annotations}),'publisher_readme_claim':{'validation_screens':2364,'column_names':['image_id','label']},
        'actual_source_columns':['screen_id','screen_annotation'],**common}
    sem={'state':'source_semantic_element_annotations_prepared','source_repo':rsources[0]['repo'],'source_revision':rsources[0]['revision'],'sources':rsources,
         'license':'CC-BY-SA-4.0','license_scope':'This derived source annotation slice retains CC BY-SA 4.0; original screenshots are not relicensed.',
         'attribution':'Sunkara et al., Towards Better Semantic Understanding of Mobile Interfaces, 2022, arXiv:2210.02663',
         'official_source_split':'val','source_screen_rows':len(screens),'source_element_occurrences':len(elements),'empty_source_screens':sum(not r['source_element_count'] for r in screens),
         'unique_screen_element_contents':len({(r['rico_id'],r['source_element_sha256']) for r in elements}),
         'source_label_counts':dict(collections.Counter(r['source_element_original']['label'] for r in elements)),
         'geometry_flag_counts':dict(collections.Counter(f for r in elements for f in r['geometry_flags'])),**common}
    sm_sha=write_batch(output/'screen-annotation-valid',{'annotations':annotations},sm)
    sem_sha=write_batch(output/'rico-semantics-val',{'screens':screens,'elements':elements},sem)
    prior={};rating_rows=[]
    for folder in [uicrit,overlay]:
        m=json.loads((folder/'manifest.json').read_text());prior[str(folder/'manifest.json')]=sha((folder/'manifest.json').read_bytes())
        for e in m['outputs']:
            d=(folder/e['path']).read_bytes()
            if sha(d)!=e['sha256'] or len(d)!=e['bytes']:raise ValueError('Prior UICrit output differs')
            if folder==uicrit and e['path'].startswith('ratings-'):rating_rows.extend(json.loads(l) for l in d.splitlines())
    by_key=collections.defaultdict(lambda:collections.defaultdict(list))
    for r in annotations:by_key[r['rico_id']]['screen_annotation_valid'].append(r['sample_id'])
    for r in screens:by_key[r['rico_id']]['rico_semantics_val'].append(r['sample_id'])
    for r in rating_rows:by_key[r['rico_id']]['uicrit_ratings'].append(r['sample_id'])
    links=[]
    for key,sources in sorted(by_key.items()):
        if len(sources)<2:continue
        links.append({'rico_id':key,'external_screen_reference':'rico:'+key,'source_sample_ids':dict(sources),
                      'official_split_by_source':{k:{'screen_annotation_valid':'valid','rico_semantics_val':'val','uicrit_ratings':None}[k] for k in sources},
                      'association_type':'exact_external_rico_screen_id','source_ratings_split_changed':False,
                      'screenshot_bytes_or_pixels_matched':False,'human_preference_vote':False})
    index={'state':'exact_cross_source_rico_id_relationships_prepared','license':'CC-BY-SA-4.0','source_annotation_licenses':{'Screen Annotation':'CC-BY-4.0','RICO Semantics':'CC-BY-SA-4.0','UICrit':'CC-BY-4.0'},
           'derived_source_manifest_sha256':{'screen-annotation-valid/manifest.json':sm_sha,'rico-semantics-val/manifest.json':sem_sha},'prior_manifest_sha256':prior,
           'related_uicrit_attribution_overlay':str(overlay/'manifest.json'),'shared_rico_id_records':len(links),
           'source_pair_overlap_counts':{a+'__'+b:sum(a in r['source_sample_ids'] and b in r['source_sample_ids'] for r in links) for a,b in [('screen_annotation_valid','rico_semantics_val'),('screen_annotation_valid','uicrit_ratings'),('rico_semantics_val','uicrit_ratings')]},
           'all_three_sources_shared_ids':sum(len(r['source_sample_ids'])==3 for r in links),
           'limitations':['Only exact external screen IDs are joined; no byte/pixel equality or visual review is claimed.',
                          'Each source split is retained independently. Shared RICO IDs must be grouped when avoiding downstream split leakage.',
                          'UICrit source attribution overlay is mandatory for comment-sensitive use; no comment authorship or preference labels are repaired.',
                          'The cross-source index retains share-alike attribution; upstream source artifacts keep their respective licences.'],
           'raw_material_counters_advanced':False,'new_screenshots_archived':0}
    write_batch(output/'shared-id-index',{'links':links},index)
    print(json.dumps({'screen_annotation_rows':len(annotations),'semantic_screen_rows':len(screens),'semantic_elements':len(elements),'empty_semantic_screens_retained':sem['empty_source_screens'],'shared_id_index_records':len(links),'source_pair_overlaps':index['source_pair_overlap_counts'],'all_three':index['all_three_sources_shared_ids']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--screen-cache',type=Path,required=True);p.add_argument('--semantic-cache',type=Path,required=True);p.add_argument('--uicrit',type=Path,required=True);p.add_argument('--overlay',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.screen_cache,a.semantic_cache,a.uicrit,a.overlay,a.output)
