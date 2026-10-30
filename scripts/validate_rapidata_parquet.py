#!/usr/bin/env python3
"""Independently audit official annotation supplements against cached source rows."""
import argparse
import ast
import collections
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
CRITERIA = ('style_preference','visual_coherence','text_image_alignment')


def require(condition, message):
    if not condition:raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def original_document(row):
    document=json.loads(row['detailed_results'])
    require(isinstance(document,dict),'Invalid source detail object')
    votes=document.get('votes')
    if isinstance(votes,str):
        require(len(votes.encode())<=1024**2,'Source literal exceeds byte bound')
        tree=ast.parse(votes,mode='eval')
        require(sum(1 for _ in ast.walk(tree))<=50000,'Source literal exceeds node bound')
        votes=ast.literal_eval(tree)
    require(isinstance(votes,list) and all(isinstance(v,dict) for v in votes),'Invalid source vote sequence')
    return document,votes


def validate(batch, cache):
    manifest=json.loads((batch/'manifest.json').read_text())
    plan=json.loads((ROOT/'catalog/source-expansion-20261026.json').read_text())
    criteria_by_repo={s['repo']:s['criterion'] for s in plan['priority_sources'] if s.get('criterion') in CRITERIA}
    prior={c:{} for c in CRITERIA}
    for name,digest in manifest['prior_annotation_manifest_sha256'].items():
        path=(ROOT/name).resolve();require(path.is_relative_to(ROOT),'Prior manifest path leaves repository')
        data=path.read_bytes();require(sha(data)==digest,'Prior manifest checksum mismatch')
        old=json.loads(data)
        for criterion in CRITERIA:
            content=(path.parent/(criterion+'.jsonl')).read_bytes()
            entry=next(o for o in old['outputs'] if o['path']==criterion+'.jsonl')
            require(len(content)==entry['bytes'] and sha(content)==entry['sha256'],'Prior annotation checksum mismatch')
            for line in content.splitlines():
                row=json.loads(line);prior[criterion].setdefault(tuple(row['image_keys']),
                    {'record_id':row['record_id'],'raw_vote_counts':row['raw_vote_counts']})
    source_rows,aliases,expected_positions,source_hashes={},{},{},{}
    for source in manifest['sources']:
        identity=source['identity'];key=(identity['repo'],identity['revision'],identity['path'])
        digest=identity['publisher_lfs_sha256'];require(re.fullmatch('[0-9a-f]{64}',digest) is not None,'Invalid source cache identity')
        directory=cache/digest;data=(directory/'non-image-rows.jsonl').read_bytes()
        require(sha(data)==manifest['inputs'][identity['repo']+':'+identity['path']],'Decoded source checksum mismatch')
        rows=[json.loads(line) for line in data.splitlines()]
        require(len(rows)==source['projection_receipt']['rows'],'Source row total mismatch')
        source_rows[key]=rows;expected_positions[key]=set(range(len(rows)))
        source_hashes[key]=digest
        confirmations=collections.defaultdict(set)
        for row in rows:
            paths=[row['image1_path'],row['image2_path']];models=[row['model1'],row['model2']]
            for vote in original_document(row)[1]:
                parts=PurePosixPath(vote['votedFor']).parts
                if len(parts)!=2:continue
                prefix,filename=parts
                exact=[i for i,p in enumerate(paths) if p==vote['votedFor']]
                matches=exact or [i for i,p in enumerate(paths) if PurePosixPath(p).name==filename]
                if len(matches)==1:confirmations[prefix].add(models[matches[0]])
        for alias,evidence in source['source_alias_evidence'].items():
            resolved=evidence['resolved_model']
            if resolved is not None:
                require(confirmations[alias]=={resolved},'Alias lacks independent unique row/model evidence')
        aliases[key]={prefix:next(iter(models)) for prefix,models in confirmations.items() if len(models)==1}
        require(source['projection_receipt']['image_payload_ranges_read']==0,'Image byte columns were included')
        require(source['projection_receipt']['whole_parquet_sha256_verified'] is False,'Unexpected whole-file verification claim')
        for entry in source['range_receipts']['ranges']:
            require(re.fullmatch(r'[0-9]+-[0-9]+\.bin',entry['path']) is not None,'Invalid range cache filename')
            block=(directory/entry['path']).read_bytes()
            require(len(block)==entry['bytes'] and sha(block)==entry['sha256'],'Range receipt checksum mismatch')
    positions=collections.defaultdict(set);ids=set();pairs={c:set() for c in CRITERIA}
    totals=collections.Counter();relationships=collections.Counter()
    for output in manifest['outputs']:
        require(Path(output['path']).name==output['path'],'Output path leaves batch')
        data=(batch/output['path']).read_bytes()
        require(len(data)==output['bytes'] and sha(data)==output['sha256'],'Output checksum mismatch')
        if output['path'].removesuffix('.jsonl') not in CRITERIA:continue
        for line in data.splitlines():
            record=json.loads(line);ref=record['source_reference'];key=(ref['repo'],ref['revision'],ref['path']);index=ref['source_row']
            require(record['criterion']==output['path'].removesuffix('.jsonl')==criteria_by_repo[ref['repo']],'Source criterion was changed')
            require(ref['publisher_lfs_sha256']==source_hashes[key],'Source publisher hash reference was changed')
            require(isinstance(index,int) and not isinstance(index,bool) and index>=0,'Invalid source row index')
            require(index not in positions[key] and record['record_id'] not in ids,'Duplicate source position or record ID')
            positions[key].add(index);ids.add(record['record_id'])
            original=source_rows[key][index];document,votes=original_document(original)
            require(record['source_detailed_results_sha256']==sha(original['detailed_results'].encode()),'Source detailed-field hash reference changed')
            paths=[original['image1_path'],original['image2_path']];models=[original['model1'],original['model2']]
            logical=[]
            for model,path in zip(models,paths):
                parts=PurePosixPath(path).parts
                require(len(parts)==2 and path==model+'/'+parts[1],'Declared source model/path mismatch')
                logical.append(model+'_'+parts[1])
            keys=sorted(logical);source_counts=[original['votes_image1'],original['votes_image2']]
            require(record['image_keys']==keys and record['source_image_paths']==paths and record['source_models']==models,'Source image references changed')
            require(record['source_aggregate_vote_counts']==source_counts,'Source aggregate counts changed')
            require(record['raw_vote_counts']==[source_counts[logical.index(k)] for k in keys],'Canonical aggregate order changed')
            require(record['source_prompt']==original['prompt'],'Original prompt/null changed')
            require(record['original_vote_image_references']==[v['votedFor'] for v in votes],'Original vote strings changed')
            details=[v.get('userDetails') for v in votes]
            require(record['vote_user_scores']==[v.get('userScore') if isinstance(v,dict) else None for v in details],'Original score/null changed')
            require(record['vote_user_score_present']==[isinstance(v,dict) and 'userScore' in v for v in details],'Original missing-score state changed')
            expected_choices=[]
            for vote in votes:
                value=vote['votedFor']
                if value in keys:target=value
                elif value in paths:target=logical[paths.index(value)]
                else:
                    prefix,filename=PurePosixPath(value).parts;model=aliases[key].get(prefix)
                    target=model+'_'+filename if model else None
                expected_choices.append(keys.index(target) if target in keys else None)
            require(record['vote_choices']==expected_choices,'Vote target differs from independent model/filename evidence')
            require(record['publisher_detail_fields_present']==sorted(document),'Source detail field presence changed')
            require(('publisher_detail_metadata' in record)==('metadata' in document),'Source metadata missing/null state changed')
            if 'metadata' in document:require(record['publisher_detail_metadata']==document['metadata'],'Publisher metadata changed')
            criterion=record['criterion'];pair=tuple(keys)
            if pair in prior[criterion]:
                require(record['logical_pair_relationship'] in ('existing_json_annotation','existing_official_annotation'),'Previously known pair counted as new')
                previous=prior[criterion][pair]
                require(record['prior_annotation_record_id']==previous['record_id'],'Prior annotation identity changed')
                require(record['prior_annotation_aggregate_counts_equal']==(previous['raw_vote_counts']==record['raw_vote_counts']),'Prior count comparison changed')
            elif pair in pairs[criterion]:require(record['logical_pair_relationship']=='earlier_official_metadata_row','Repeated in-batch pair counted as new')
            else:require(record['logical_pair_relationship']=='new_logical_pair_for_criterion','New pair relationship mismatch')
            pairs[criterion].add(pair);relationships[record['logical_pair_relationship']]+=1
            require(record['media_verified'] is False and record['eligible_for_training'] is False and record['source_split']=='train','Media or split was promoted')
            totals['source_rows']+=1;totals['original_vote_observations']+=len(votes)
            if not record['review_flags'] and record['logical_pair_relationship']=='new_logical_pair_for_criterion':
                require([expected_choices.count(i) for i in (0,1)]==record['raw_vote_counts'],'Unflagged detailed votes disagree with counts')
                totals['new_verified_annotation_relations']+=1;totals['new_annotation_vote_observations']+=len(votes)
    require(dict(positions)==expected_positions,'Source positions were omitted or added')
    for name,count in totals.items():require(manifest['summary'][name]==count,'Batch summary differs from original rows')
    return {'batch':batch.name,'source_rows_checked':totals['source_rows'],
        'original_vote_observations_checked':totals['original_vote_observations'],
        'new_criterion_relations_checked':totals['new_verified_annotation_relations'],
        'new_annotation_vote_observations_checked':totals['new_annotation_vote_observations'],
        'logical_pair_relationship_counts':dict(relationships),'all_source_rows_covered_exactly_once':True,
        'all_record_ids_unique':True,'all_source_prompts_counts_original_vote_strings_scores_presence_and_publisher_metadata_equal':True,
        'each_vote_target_checked_using_independent_alias_evidence':True,
        'all_saved_range_projection_prior_annotation_and_output_checksums_verified':True,
        'whole_parquet_sha256_verified':False,'image_payload_ranges_read':0,'training_eligible_relations':0,
        'raw_material_counters_advanced':False,'model_training':'not_performed'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch',type=Path,required=True);parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
    result=validate(args.batch,args.cache);args.report.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
