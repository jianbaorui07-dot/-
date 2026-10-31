#!/usr/bin/env python3
"""Independent full-source audit of RICO-derived annotations and exact shared-ID relationships."""
import argparse,collections,csv,hashlib,json
from pathlib import Path
sha=lambda d:hashlib.sha256(d).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def read_sources(cache):
    sources=json.loads((cache/'sources.json').read_text());contents={}
    for s in sources:
        d=(cache/s['git_blob_sha']).read_bytes()
        assert len(d)==s['bytes'] and sha(d)==s['sha256'] and hashlib.sha1(b'blob '+str(len(d)).encode()+b'\0'+d).hexdigest()==s['git_blob_sha']
        contents[s['path']]=d
    return sources,contents

def records(folder):
    m=json.loads((folder/'manifest.json').read_text());groups=collections.defaultdict(list)
    for e in m['outputs']:
        assert Path(e['path']).name==e['path'];d=(folder/e['path']).read_bytes()
        assert sha(d)==e['sha256'] and len(d)==e['bytes']
        groups[e['path'].rsplit('-',1)[0]].extend(json.loads(l) for l in d.splitlines())
    return m,groups

def validate(screen_cache,semantic_cache,uicrit,overlay,output):
    ss,sc=read_sources(screen_cache);rs,rc=read_sources(semantic_cache)
    with (screen_cache/next(s['git_blob_sha'] for s in ss if s['path']=='valid.csv')).open(newline='') as f:raw_screen=list(csv.DictReader(f))
    raw_semantic=json.loads(rc['data/semantics/val.json'])
    sm,sg=records(output/'screen-annotation-valid');rm,rg=records(output/'rico-semantics-val');im,ig=records(output/'shared-id-index')
    assert ss==sm['sources'] and rs==rm['sources'] and sm['license']=='CC-BY-4.0' and rm['license']=='CC-BY-SA-4.0'
    assert sm['observed_rows']==len(raw_screen)==len(sg['annotations'])
    assert len({r['sample_id'] for r in sg['annotations']})==len(raw_screen)
    for i,(a,b) in enumerate(zip(raw_screen,sg['annotations'])):
        assert b['source_row']==i and b['source_screen_id_original']==a['screen_id'] and b['rico_id']==a['screen_id']
        assert b['screen_annotation_original']==a['screen_annotation'] and b['annotation_sha256']==sha(a['screen_annotation'].encode())
        assert b['source_cells_sha256']==sha(canonical(a)) and b['official_source_split']=='valid'
        assert not b['media_available'] and not b['independent_authorship_verification'] and not b['human_preference_vote']
    assert len(raw_semantic)==len(rg['screens'])==rm['source_screen_rows']
    element_map={}
    for r in rg['elements']:
        k=(r['source_screen_row'],r['source_element_index']);assert k not in element_map;element_map[k]=r
    expected_element_positions=set()
    for i,(a,b) in enumerate(zip(raw_semantic,rg['screens'])):
        assert b['source_screen_row']==i and b['source_screen_id_original']==a['screen_id'] and b['rico_id']==str(a['screen_id'])
        assert b['source_screen_sha256']==sha(canonical(a)) and b['source_element_count']==len(a['screen_elements'])
        assert b['empty_source_annotation_retained']==(len(a['screen_elements'])==0) and b['official_source_split']=='val'
        expected_ids=[]
        for j,e in enumerate(a['screen_elements']):
            expected_element_positions.add((i,j));r=element_map[(i,j)];expected_ids.append(r['sample_id'])
            assert r['source_element_original']==e and r['source_element_sha256']==sha(canonical(e))
            assert r['bbox_original_normalized_xyxy']==[e[k] for k in ['xmin','ymin','xmax','ymax']]
            assert r['rico_id']==str(a['screen_id']) and r['official_source_split']=='val' and not r['source_list_position_is_visual_order']
            assert not r['media_available'] and not r['human_preference_vote'] and not r['independent_authorship_verification']
        assert b['source_element_sample_ids']==expected_ids
    assert expected_element_positions==set(element_map) and rm['source_element_occurrences']==len(element_map)
    um,ug=records(uicrit);am,ag=records(overlay)
    for path,expected in im['prior_manifest_sha256'].items():assert sha(Path(path).read_bytes())==expected
    for relative,expected in im['derived_source_manifest_sha256'].items():assert sha((output/relative).read_bytes())==expected
    membership=collections.defaultdict(lambda:collections.defaultdict(list))
    for r in sg['annotations']:membership[r['rico_id']]['screen_annotation_valid'].append(r['sample_id'])
    for r in rg['screens']:membership[r['rico_id']]['rico_semantics_val'].append(r['sample_id'])
    for r in ug['ratings']:membership[r['rico_id']]['uicrit_ratings'].append(r['sample_id'])
    expected_ids={k for k,v in membership.items() if len(v)>1};links=ig['links']
    assert {r['rico_id'] for r in links}==expected_ids and len(links)==len(expected_ids)==im['shared_rico_id_records']
    for r in links:
        assert r['source_sample_ids']==dict(membership[r['rico_id']])
        for name,split in r['official_split_by_source'].items():assert split=={'screen_annotation_valid':'valid','rico_semantics_val':'val','uicrit_ratings':None}[name]
        assert not r['source_ratings_split_changed'] and not r['screenshot_bytes_or_pixels_matched'] and not r['human_preference_vote']
    return {'screen_annotation_source_rows_checked':len(raw_screen),'semantic_source_screens_checked':len(raw_semantic),
            'semantic_source_elements_checked':len(element_map),'empty_semantic_source_screens_retained':sum(not r['screen_elements'] for r in raw_semantic),
            'exact_shared_id_records_checked':len(links),'all_original_source_fields_coordinates_and_empty_records_verified':True,
            'all_source_and_output_and_prior_manifest_hashes_verified':True,'official_source_splits_retained':True,
            'screenshot_or_pixel_identity_verified':False,'raw_material_counters_advanced':False}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--screen-cache',type=Path,required=True);p.add_argument('--semantic-cache',type=Path,required=True);p.add_argument('--uicrit',type=Path,required=True);p.add_argument('--overlay',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    r=validate(a.screen_cache,a.semantic_cache,a.uicrit,a.overlay,a.output);a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
