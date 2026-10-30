#!/usr/bin/env python3
"""Link verified poster annotations to publisher provenance without promoting rights."""
import collections
import hashlib
import json
from pathlib import Path
from inspect_scipostlayout_zip import ROOT
from read_rapidata_parquet_metadata import atomic_json


def sha(data):return hashlib.sha256(data).hexdigest()
def encode(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))


def associate(sample,posters,papers,refs):
    stem=Path(sample['source_file_name']).stem
    if not stem.isdecimal() or str(int(stem))!=stem:raise ValueError('Noncanonical poster filename identity')
    idx=int(stem)
    if idx not in posters:raise ValueError('No unique exact poster metadata ID')
    metadata=posters[idx];paper=papers.get(idx)
    if paper and any(paper[k]!=metadata[k] for k in ('idx','url','title','license')):
        raise ValueError('Paper linkage contradicts poster provenance')
    return {'layout_record_id':sample['record_id'],'source_split':sample['source_split'],
        'source_poster_idx':idx,'source_file_name':sample['source_file_name'],
        'identity_basis':'Exact canonical decimal PNG filename stem equals unique publisher poster idx; not a content hash match.',
        'publisher_poster_url':metadata['url'],'publisher_poster_title':metadata['title'],
        'publisher_poster_license_declaration':metadata['license'],
        'poster_metadata_reference':dict(refs['poster'],source_row=refs['poster_positions'][idx],source_row_sha256=sha(encode(metadata).encode())),
        'paper_link':({'publisher_paper_url':paper['paper_url'],'publisher_paper_file_name':paper['paper_file_name'],
                       'source_reference':dict(refs['paper'],source_row=refs['paper_positions'][idx],source_row_sha256=sha(encode(paper).encode())),
                       'paper_license_established':False} if paper else None),
        'publisher_declarations_independently_verified_at_origin':False,
        'coco_numeric_license_id_resolved':False,'media_verified':False,'eligible_for_training':False}


def build():
    cache=ROOT/'.collection-work/metadata-cache/scipostlayout-provenance';receipt=json.loads((cache/'annotations.json').read_text())
    blobs={};inputs={}
    for member in receipt['members']:
        data=(cache/member['local_path']).read_bytes()
        if sha(data)!=member['sha256']:raise ValueError('Source provenance checksum mismatch')
        blobs[member['local_path']]=data;inputs[member['path']]=sha(data)
    poster_rows=[json.loads(l) for l in blobs['meta.json'].splitlines() if l.strip()]
    posters={r['idx']:r for r in poster_rows}
    if len(posters)!=len(poster_rows):raise ValueError('Duplicate publisher poster ID')
    files={};counts={};ids=set();layout_manifest=ROOT/'catalog/distilled/scipostlayout/eval-layouts-001/manifest.json'
    layout=json.loads(layout_manifest.read_text());inputs[str(layout_manifest.relative_to(ROOT))]=sha(layout_manifest.read_bytes())
    for split in ('dev','test'):
        paper_name=f'meta_license_ok_with_paper_{split}.json';paper_rows=json.loads(blobs[paper_name]);papers={r['idx']:r for r in paper_rows}
        if len(papers)!=len(paper_rows):raise ValueError('Duplicate paper/poster identity')
        data=(layout_manifest.parent/(split+'.jsonl')).read_bytes();expected=next(e for e in layout['outputs'] if e['path']==split+'.jsonl')
        if len(data)!=expected['bytes'] or sha(data)!=expected['sha256']:raise ValueError('Layout artifact checksum mismatch')
        samples=[json.loads(l) for l in data.splitlines()]
        source=receipt['source'];poster_member=next(m for m in receipt['members'] if m['local_path']=='meta.json');paper_member=next(m for m in receipt['members'] if m['local_path']==paper_name)
        refs={'poster':dict(source,member_path=poster_member['path'],member_sha256=poster_member['sha256']),
              'paper':dict(source,member_path=paper_member['path'],member_sha256=paper_member['sha256']),
              'poster_positions':{r['idx']:i for i,r in enumerate(poster_rows)},'paper_positions':{r['idx']:i for i,r in enumerate(paper_rows)}}
        linked=[associate(s,posters,papers,refs) for s in samples]
        for row,sample in zip(linked,samples):
            idx=int(Path(sample['source_file_name']).stem);original=poster_rows[row['poster_metadata_reference']['source_row']]
            if original['idx']!=idx or original['url']!=row['publisher_poster_url'] or original['license']!=row['publisher_poster_license_declaration']:raise ValueError('Independent provenance association check failed')
            if row['layout_record_id'] in ids or row['source_split']!=split or row['eligible_for_training']:raise ValueError('Duplicate or promoted layout record')
            ids.add(row['layout_record_id'])
            if row['paper_link']:
                p=paper_rows[row['paper_link']['source_reference']['source_row']]
                if p['idx']!=idx or row['paper_link']['publisher_paper_url']!=p['paper_url'] or row['paper_link']['paper_license_established']:raise ValueError('Paper association changed')
        matched={r['source_poster_idx'] for r in linked if r['paper_link']}
        if matched!=set(papers):raise ValueError('Unmatched published paper/poster relationship')
        files[split+'.jsonl']=''.join(encode(r)+'\n' for r in linked).encode()
        counts[split]={'layout_records_linked':len(linked),'paper_relations':len(matched),'publisher_poster_license_declarations':dict(collections.Counter(r['publisher_poster_license_declaration'] for r in linked))}
    files['source-coverage.json']=(json.dumps({'verified_metadata_rows':len(poster_rows),'unique_metadata_ids':len(posters),
        'publisher_poster_license_declarations':dict(collections.Counter(r['license'] for r in poster_rows)),
        'verified_images':0,'new_independent_designs_acquired':0},indent=2)+'\n').encode()
    manifest={'state':'publisher_provenance_declarations_linked_not_origin_verified','builder_sha256':sha(Path(__file__).read_bytes()),'inputs':inputs,
              'source':receipt['source'],'source_members':receipt['members'],'split_counts':counts,'layout_records_linked':len(ids),
              'metadata_license':'CC-BY-4.0','attribution':layout['attribution'],'raw_material_counters_advanced':False,'training_eligible_samples':0,
              'limitations':['Poster license strings are publisher metadata declarations, not independent origin checks.','Paper link does not establish paper rights.','COCO license=0 has no license table here; provenance declaration does not resolve that numeric mapping.'],
              'outputs':[{'path':name,'bytes':len(data),'sha256':sha(data)} for name,data in files.items()]}
    files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode();output=ROOT/'catalog/distilled/scipostlayout/provenance-001'
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/name).read_bytes()!=data for name,data in files.items()):raise ValueError('Changed provenance artifact requires separate output')
        print(json.dumps({'state':'unchanged','split_counts':counts}));return
    output.mkdir(parents=True)
    for name,data in files.items():(output/name).write_bytes(data)
    print(json.dumps({'state':manifest['state'],'split_counts':counts}))


if __name__=='__main__':build()
