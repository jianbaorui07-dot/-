#!/usr/bin/env python3
"""Full source-to-output audit independent of the UICrit transformation code."""
import argparse,ast,collections,csv,hashlib,json,re
from pathlib import Path
sha=lambda d:hashlib.sha256(d).hexdigest()
def validate(cache,output):
    m=json.loads((output/'manifest.json').read_text());sources=json.loads((cache/'sources.json').read_text())
    assert sources==m['sources']
    for s in sources:
        d=(cache/s['git_blob_sha']).read_bytes();assert len(d)==s['bytes'] and sha(d)==s['sha256']
        assert hashlib.sha1(b'blob '+str(len(d)).encode()+b'\0'+d).hexdigest()==s['git_blob_sha']
    source=next(s for s in sources if s['path']=='uicrit_public.csv')
    with (cache/source['git_blob_sha']).open(newline='') as f: raw=list(csv.DictReader(f))
    groups={'ratings':[],'critiques':[]}
    for e in m['outputs']:
        assert Path(e['path']).name==e['path'];d=(output/e['path']).read_bytes();assert sha(d)==e['sha256'] and len(d)==e['bytes']
        group=e['path'].split('-')[0];groups[group].extend(json.loads(l) for l in d.splitlines())
    assert len(groups['ratings'])==len(raw);expected=[];labels=collections.Counter();mismatch=0
    for i,(r,a) in enumerate(zip(raw,groups['ratings'])):
        assert a['source_row']==i and a['rico_id']==r['rico_id'] and a['task_original']==r['task']
        assert a['source_cells_sha256']==sha(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
        for key,v in a['ratings'].items():assert v['raw']==r[key] and v['value']==(None if r[key]=='' else int(r[key]))
        sources_list=ast.literal_eval(r['comments_source']);texts=ast.literal_eval(r['comments']);aligned=len(sources_list)==len(texts)
        assert a['comments_source_original']==sources_list and a['comment_sources_aligned']==aligned
        assert a['source_label_count']==len(sources_list) and a['comment_count']==len(texts)
        mismatch+=not aligned
        for j,t in enumerate(texts):expected.append((i,j,t,sources_list[j] if aligned else None,a['sample_id']))
    assert len(expected)==len(groups['critiques'])
    for (i,j,t,label,owner),c in zip(expected,groups['critiques']):
        assert c['source_row']==i and c['comment_index']==j and c['comment_original']==t and c['comment_sha256']==sha(t.encode())
        assert c['rico_id']==raw[i]['rico_id'] and c['rating_sample_id']==owner and c['source_label']==label
        assert c['human_only_attribution']==(label=='human')
        boxes=re.findall(r'Bounding Box:\s*(\[[^\]]*\])',t);assert len(boxes)==1 and c['bbox_original_normalized']==ast.literal_eval(boxes[0])
        assert not c['media_available'] and not c['training_eligible'] and c['official_split'] is None
        labels[label or 'unresolved_row_alignment']+=1
    assert mismatch==m['misaligned_source_rows'] and dict(labels)==m['attributed_comment_labels']
    assert m['unique_rico_screens']==len({r['rico_id'] for r in raw})
    return {'source_rows_checked':len(raw),'source_comments_checked':len(expected),'source_label_mismatch_rows':mismatch,
            'all_original_cells_and_comments_and_ratings_and_bboxes_verified':True,'source_and_output_hashes_verified':True,
            'unique_comment_texts':len({c['comment_sha256'] for c in groups['critiques']}),'human_only_comments':labels['human'],'mixed_comments':labels['both'],'llm_comments':labels['llm'],
            'unresolved_alignment_comments':labels['unresolved_row_alignment'],'raw_material_counters_advanced':False}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    r=validate(a.cache,a.output);a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
