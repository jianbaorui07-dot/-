#!/usr/bin/env python3
"""Index exact original critique spans after attribution filtering; synthesize no knowledge text."""
import argparse,collections,hashlib,json,re
from pathlib import Path
sha=lambda d:hashlib.sha256(d).hexdigest()
MARKERS=[('source_expected_standard',r'The expected standard is that'),('source_current_design_observation',r'In the current design'),('source_proposed_fix',r'To fix this'),('source_bbox_boundary',r'Bounding Box:')]
def spans(text):
    matches=[list(re.finditer(pattern,text,re.I)) for _,pattern in MARKERS]
    if any(len(m)!=1 for m in matches):return [],'missing_or_ambiguous_exact_source_marker'
    positions=[m[0].start() for m in matches]
    if positions!=sorted(positions):return [],'source_marker_order_differs'
    sections=[]
    for i in range(3):
        start=matches[i][0].end();end=matches[i+1][0].start()
        if start>=end:return [],'empty_or_overlapping_source_section'
        sections.append({'kind':MARKERS[i][0],'start':start,'end':end,'exact_text_sha256':sha(text[start:end].encode())})
    return sections,'exact_original_spans_indexed'

def build(annotations,review,output):
    hashes={}
    for folder in [annotations,review]:
        m=json.loads((folder/'manifest.json').read_text());hashes[str(folder/'manifest.json')]=sha((folder/'manifest.json').read_bytes())
        for e in m['outputs']:
            d=(folder/e['path']).read_bytes()
            if sha(d)!=e['sha256'] or len(d)!=e['bytes']:raise ValueError('Prior artifact checksum differs')
    labels={r['comment_sample_id']:r for r in map(json.loads,(review/'attribution-review.jsonl').read_text().splitlines())}
    records=[]
    for p in sorted(annotations.glob('critiques-*.jsonl')):
        for row in map(json.loads,p.read_text().splitlines()):
            audit=labels[row['sample_id']]
            if audit['comment_sha256']!=row['comment_sha256']:raise ValueError('Attribution overlay content mismatch')
            if not audit['human_only_candidate_after_conflict_filter']:continue
            sections,state=spans(row['comment_original'])
            records.append({'comment_sample_id':row['sample_id'],'comment_sha256':row['comment_sha256'],'rico_id':row['rico_id'],
                            'source_row':row['source_row'],'comment_index':row['comment_index'],'attribution_overlay_state':audit['attribution_review_state'],
                            'authorship_independently_verified':False,'offset_unit':'unicode_code_point','span_state':state,'sections':sections,
                            'new_human_preference_vote':False,'original_text_rewritten':False})
    data=''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in records).encode()
    manifest={'state':'exact_original_critique_section_offset_index_prepared','builder_sha256':sha(Path(__file__).read_bytes()),
              'prior_manifest_sha256':hashes,'existing_comment_candidates_indexed':len(records),'states':dict(collections.Counter(r['span_state'] for r in records)),
              'section_spans':sum(len(r['sections']) for r in records),'new_comments_created':0,'raw_material_counters_advanced':False,
              'limitations':['Only exact, unique, ordered source markers are segmented. Unmatched or ambiguous comments remain in the index without guessed spans.',
                             'Spans reference original text by Unicode offsets and SHA-256; they are not rewritten universal aesthetic rules.',
                             'The attribution overlay is mandatory. Source-human candidates are not independently verified authorship.',
                             'Source proposals remain context-dependent opinions; no visual review, training or new preference votes.'],
              'outputs':[{'path':'section-spans.jsonl','bytes':len(data),'sha256':sha(data)}]}
    files={'section-spans.jsonl':data,'manifest.json':(json.dumps(manifest,indent=2)+'\n').encode()}
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/p).read_bytes()!=d for p,d in files.items()):raise ValueError('Changed inputs require new output')
        print(json.dumps({'state':'unchanged','states':manifest['states']}));return
    output.mkdir(parents=True)
    for p,d in files.items():(output/p).write_bytes(d)
    print(json.dumps({'candidates':len(records),'states':manifest['states'],'spans':manifest['section_spans']}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--annotations',type=Path,required=True);p.add_argument('--review',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.annotations,a.review,a.output)
