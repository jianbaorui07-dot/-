#!/usr/bin/env python3
"""Reconcile official metadata rows with JSON annotations without importing media."""
import argparse
import ast
import collections
import hashlib
import json
import math
import re
import shutil
import tempfile
from pathlib import Path, PurePosixPath

from distill_pamela import encoded

ROOT = Path(__file__).resolve().parents[1]
CRITERIA = {'Rapidata/human-style-preferences-images':'style_preference',
            'Rapidata/human-coherence-preferences-images':'visual_coherence',
            'Rapidata/human-alignment-preferences-images':'text_image_alignment'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def image_key(model, path):
    if not isinstance(model, str) or not isinstance(path, str):
        raise ValueError('Missing publisher image/model reference')
    parts = PurePosixPath(path).parts
    if len(parts) != 2 or parts[0] != model or parts[1] in ('.','..') or path != model+'/'+parts[1]:
        raise ValueError('Source model/path association is not explicit')
    return model+'_'+parts[1]


def details(row):
    value = json.loads(row['detailed_results'])
    if not isinstance(value, dict):
        raise ValueError('Unrecognized original detailed-vote structure')
    if isinstance(value.get('votes'), str):
        literal = value['votes']
        if len(literal.encode()) > 1024**2:
            raise ValueError('Serialized vote list exceeds metadata bound')
        tree = ast.parse(literal, mode='eval')
        if sum(1 for _ in ast.walk(tree)) > 50000:
            raise ValueError('Serialized vote list exceeds structural bound')
        value['votes'] = ast.literal_eval(tree)
    if not isinstance(value.get('votes'), list) or any(not isinstance(v, dict) for v in value['votes']):
        raise ValueError('Unrecognized original detailed-vote structure')
    return value


def alias_evidence(rows):
    candidates, unique = {}, collections.Counter()
    for row in rows:
        logical = [image_key(row['model'+str(i)], row['image'+str(i)+'_path']) for i in (1,2)]
        for vote in details(row)['votes']:
            value = vote.get('votedFor')
            if value in logical:
                continue
            if not isinstance(value, str) or len(PurePosixPath(value).parts) != 2:
                raise ValueError('Unsupported original vote image reference')
            prefix, filename = PurePosixPath(value).parts
            exact = {row['model'+str(i)] for i in (1,2) if row['image'+str(i)+'_path']==value}
            possible = exact or {row['model'+str(i)] for i in (1,2)
                                 if PurePosixPath(row['image'+str(i)+'_path']).name == filename}
            if not possible:
                raise ValueError('Original vote filename does not identify either row image')
            candidates[prefix] = candidates[prefix] & possible if prefix in candidates else possible
            unique[prefix] += len(possible) == 1
    return {prefix:{'candidate_models':sorted(values), 'resolved_model':next(iter(values)) if len(values)==1 else None,
                    'unique_in_row_filename_match_vote_occurrences':unique[prefix],
                    'basis':'Intersection of publisher row model/filename constraints across the selected source file; not an image-content match.'}
            for prefix,values in sorted(candidates.items())}


def project(rows, identity, criterion, prior):
    aliases = alias_evidence(rows)
    output, seen = [], set()
    stats = collections.Counter()
    for index, row in enumerate(rows):
        source_keys = [image_key(row['model'+str(i)], row['image'+str(i)+'_path']) for i in (1,2)]
        if source_keys[0] == source_keys[1]:
            raise ValueError('Both source image references identify the same logical input')
        keys = sorted(source_keys)
        source_counts = [row['votes_image'+str(i)] for i in (1,2)]
        if any(isinstance(n,bool) or not isinstance(n,int) or n<0 for n in source_counts):
            raise ValueError('Invalid original aggregate vote count')
        counts = [source_counts[source_keys.index(key)] for key in keys]
        document = details(row)
        choices, scores, presence, original_choices = [], [], [], []
        flags = []
        for vote in document['votes']:
            value = vote['votedFor']
            if value in keys:
                target = value
            else:
                prefix, filename = PurePosixPath(value).parts
                model = aliases[prefix]['resolved_model']
                target = model+'_'+filename if model is not None else None
            choice = keys.index(target) if target in keys else None
            if choice is None:
                flags.append('unresolved_source_vote_alias')
            choices.append(choice); original_choices.append(value)
            user = vote.get('userDetails')
            has_score = isinstance(user,dict) and 'userScore' in user
            score = user['userScore'] if has_score else None
            if score is not None and (isinstance(score,bool) or not isinstance(score,(int,float)) or not math.isfinite(score)):
                raise ValueError('Invalid publisher userScore')
            scores.append(score); presence.append(has_score)
        if len(document['votes']) != sum(counts):
            flags.append('detailed_vote_total_differs_from_aggregate')
        if None not in choices and [choices.count(0),choices.count(1)] != counts:
            flags.append('detailed_vote_choices_differ_from_aggregate')
        pair = tuple(keys)
        previous = prior.get(pair)
        overlap = ('existing_json_annotation' if previous and previous.get('source_format')=='json' else
                   'existing_official_annotation' if previous else
                   'earlier_official_metadata_row' if pair in seen else 'new_logical_pair_for_criterion')
        reference = {'repo':identity['repo'],'revision':identity['revision'],'path':identity['path'],
                     'source_row':index,'publisher_lfs_sha256':identity['publisher_lfs_sha256']}
        record = {
            'record_id':'rapidata-parquet-'+digest(encoded(reference).encode())[:24],
            'criterion':criterion,'source_split':'train','source_reference':reference,
            'source_models':[row['model1'],row['model2']],
            'source_image_paths':[row['image1_path'],row['image2_path']],
            'image_keys':keys,'image_key_rule':'Declared model directory plus filename, joined with underscore to match the raw JSON namespace; logical reference only.',
            'source_prompt':row['prompt'],'source_aggregate_vote_counts':source_counts,'raw_vote_counts':counts,
            'raw_count_winner_indices':[i for i,n in enumerate(counts) if n==max(counts)],
            'original_vote_image_references':original_choices,'vote_choices':choices,
            'vote_user_scores':scores,'vote_user_score_present':presence,
            'source_detailed_results_sha256':digest(row['detailed_results'].encode()),
            'publisher_detail_fields_present':sorted(document),
            'logical_pair_relationship':overlap,'prior_annotation_record_id':previous['record_id'] if previous else None,
            'prior_json_record_id':previous['record_id'] if previous and previous.get('source_format')=='json' else None,
            'prior_annotation_aggregate_counts_equal':previous['raw_vote_counts']==counts if previous else None,
            'prior_json_aggregate_counts_equal':previous['raw_vote_counts']==counts if previous and previous.get('source_format')=='json' else None,
            'review_flags':sorted(set(flags)),
            'media_verified':False,'eligible_for_training':False,'whole_source_file_sha256_verified':False,
            'downstream_split_assignment':'not_performed',
        }
        if 'metadata' in document:
            record['publisher_detail_metadata'] = document['metadata']
        output.append(record); seen.add(pair)
        stats['source_rows'] += 1; stats['original_vote_observations'] += len(choices)
        stats[overlap] += 1; stats['held_for_source_review_rows'] += bool(flags)
        if overlap == 'new_logical_pair_for_criterion' and not flags:
            stats['new_verified_annotation_relations'] += 1
            stats['new_annotation_vote_observations'] += len(choices)
    return output,aliases,dict(stats)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():
        previous=json.loads((args.output/'manifest.json').read_text())
        fingerprints={'builder_sha256':Path(__file__),
            'reader_sha256':ROOT/'scripts/read_rapidata_parquet_metadata.py',
            'range_helper_sha256':ROOT/'scripts/recover_lunara_metadata.py',
            'encoding_helper_sha256':ROOT/'scripts/distill_pamela.py'}
        if any(previous.get(key)!=digest(path.read_bytes()) for key,path in fingerprints.items()):
            raise ValueError('Builder/helper changed; use a new output directory')
        for name,expected in previous['prior_annotation_manifest_sha256'].items():
            if digest((ROOT/name).read_bytes())!=expected:raise ValueError('A referenced prior annotation manifest changed')
        for source in previous['sources']:
            identity=source['identity'];data=(args.cache/identity['publisher_lfs_sha256']/'non-image-rows.jsonl').read_bytes()
            if digest(data)!=previous['inputs'][identity['repo']+':'+identity['path']]:
                raise ValueError('A referenced metadata input changed')
        for output in previous['outputs']:
            if Path(output['path']).name!=output['path']:raise ValueError('Output path leaves the build directory')
            data=(args.output/output['path']).read_bytes()
            if len(data)!=output['bytes'] or digest(data)!=output['sha256']:raise ValueError('Existing output checksum mismatch')
        print(json.dumps({'state':'unchanged','summary':previous['summary']}));return
    prior={criterion:{} for criterion in CRITERIA.values()}
    prior_manifests={}
    processed={}
    for path in sorted((ROOT/'catalog/distilled/rapidata').glob('batch-*/manifest.json')):
        prior_manifest=json.loads(path.read_text())
        prior_manifests[str(path.relative_to(ROOT))]=digest(path.read_bytes())
        for criterion in prior:
            data=(path.parent/(criterion+'.jsonl')).read_bytes()
            expected=next(o for o in prior_manifest['outputs'] if o['path']==criterion+'.jsonl')
            if len(data)!=expected['bytes'] or digest(data)!=expected['sha256']:
                raise ValueError('Prior JSON annotation checksum mismatch')
            for line in data.splitlines():
                row=json.loads(line);key=tuple(row['image_keys'])
                if key in prior[criterion]:raise ValueError('Ambiguous prior JSON pair identity')
                prior[criterion][key]={'record_id':row['record_id'],'raw_vote_counts':row['raw_vote_counts'],'source_format':'json'}
    for path in sorted((ROOT/'catalog/distilled/rapidata').glob('parquet-batch-*/manifest.json')):
        if path.parent.resolve()==args.output.resolve() or path.parent.name>=args.output.name:continue
        old=json.loads(path.read_text());prior_manifests[str(path.relative_to(ROOT))]=digest(path.read_bytes())
        for source in old['sources']:
            i=source['identity'];processed[(i['repo'],i['revision'],i['path'])]=source['projection_receipt']['decoded_projection_sha256']
        for criterion in prior:
            data=(path.parent/(criterion+'.jsonl')).read_bytes()
            expected=next(o for o in old['outputs'] if o['path']==criterion+'.jsonl')
            if len(data)!=expected['bytes'] or digest(data)!=expected['sha256']:raise ValueError('Prior official annotation checksum mismatch')
            for line in data.splitlines():
                row=json.loads(line);key=tuple(row['image_keys'])
                if key not in prior[criterion]:
                    prior[criterion][key]={'record_id':row['record_id'],'raw_vote_counts':row['raw_vote_counts'],'source_format':'parquet'}
    rows_by_criterion={criterion:[] for criterion in prior}
    sources,inputs=[],{}
    evidence=json.loads((ROOT/'intake/discovery/20261026-rapidata-evidence.json').read_text())
    pins={source['canonical_repo']:source for source in evidence['sources']}
    # Per-file alias constraints are resolved independently; never borrow prompts or aliases across criteria.
    for path in sorted(args.cache.glob('*/projection.json')):
        receipt=json.loads(path.read_text());identity=receipt['identity'];criterion=CRITERIA[identity['repo']]
        pinned=pins[identity['repo']]
        original=next((f for f in pinned['files'] if f['rfilename']==identity['path']),None)
        if (pinned['revision']!=identity['revision'] or original is None
                or original['size']!=identity['bytes']
                or original.get('lfs',{}).get('sha256')!=identity['publisher_lfs_sha256']
                or receipt['source_split']!='train'):
            raise ValueError('Cached official source differs from the fixed qualification evidence')
        source_identity=(identity['repo'],identity['revision'],identity['path'])
        if source_identity in processed:
            if processed[source_identity]!=receipt['decoded_projection_sha256']:
                raise ValueError('Previously processed source projection changed')
            continue
        data=(path.parent/'non-image-rows.jsonl').read_bytes()
        if digest(data)!=receipt['decoded_projection_sha256'] or len(data)!=receipt['decoded_projection_bytes']:
            raise ValueError('Decoded metadata cache checksum mismatch')
        if receipt['image_payload_ranges_read']!=0 or receipt['whole_parquet_sha256_verified'] is not False:
            raise ValueError('Unexpected source-material verification scope')
        ranges=json.loads((path.parent/'ranges.json').read_text())
        if ranges['identity']!=identity or ranges['whole_file_sha256_verified'] is not False:
            raise ValueError('Range receipt identity differs from the decoded projection')
        for entry in ranges['ranges']:
            if re.fullmatch(r'[0-9]+-[0-9]+\.bin',entry['path']) is None:
                raise ValueError('Range filename leaves the source cache')
            block=(path.parent/entry['path']).read_bytes()
            if len(block)!=entry['bytes'] or digest(block)!=entry['sha256']:
                raise ValueError('Recorded metadata range checksum mismatch')
        rows=[json.loads(line) for line in data.splitlines()]
        if len(rows)!=receipt['rows']:raise ValueError('Decoded row count mismatch')
        projected,aliases,stats=project(rows,identity,criterion,prior[criterion])
        for row in projected:
            key=tuple(row['image_keys'])
            if key not in prior[criterion]:
                prior[criterion][key]={'record_id':row['record_id'],'raw_vote_counts':row['raw_vote_counts'],'source_format':'parquet'}
        rows_by_criterion[criterion].extend(projected)
        inputs[identity['repo']+':'+identity['path']]=digest(data)
        stable_receipt={key:value for key,value in receipt.items() if key!='range_bytes_downloaded_this_run'}
        sources.append({'identity':identity,'criterion':criterion,'projection_receipt':stable_receipt,
                        'range_receipts':ranges,
                        'source_alias_evidence':aliases,'summary':stats})
    if not sources:raise ValueError('No completed official metadata projections')
    files={name+'.jsonl':''.join(encoded(row)+'\n' for row in rows).encode() for name,rows in rows_by_criterion.items()}
    license_spec=json.loads((ROOT/'intake/discovery/20261026-rapidata-annotation-batch-001.json').read_text())['license_text']
    license_data=(ROOT/'catalog/distilled/rapidata/batch-001/CDLA-Permissive-2.0.txt').read_bytes()
    if digest(license_data)!=license_spec['sha256']:raise ValueError('Original CDLA license checksum mismatch')
    files['CDLA-Permissive-2.0.txt']=license_data
    if any(len(data)>16*1024**2 for data in files.values()):raise ValueError('Output requires bounded partitioning')
    totals=collections.Counter()
    for source in sources:totals.update(source['summary'])
    manifest={'state':'official_annotation_metadata_reconciled_media_unavailable','inputs':inputs,
              'data_license':'CDLA-Permissive-2.0',
              'prior_annotation_manifest_sha256':prior_manifests,
              'reader_sha256':digest((ROOT/'scripts/read_rapidata_parquet_metadata.py').read_bytes()),
              'range_helper_sha256':digest((ROOT/'scripts/recover_lunara_metadata.py').read_bytes()),
              'encoding_helper_sha256':digest((ROOT/'scripts/distill_pamela.py').read_bytes()),
              'builder_sha256':digest(Path(__file__).read_bytes()),'sources':sources,'summary':dict(totals),
              'outputs':[{'path':name,'bytes':len(data),'sha256':digest(data)} for name,data in files.items()],
              'raw_material_counters_advanced':False,'new_verified_raw_images':0,'training_eligible_relations':0,
              'model_training':'not_performed','human_visual_review':'not_performed',
              'limitations':['Partial fixed-revision metadata columns, not full Parquet-file SHA verification or image acquisition.',
                  'Recovered same-workspace cache ranges without old checksum receipts are explicitly identified in provenance.',
                  'Model/filename aliases are source-row constraints; logical keys do not establish image-content identity.',
                  'Official train membership is retained; no downstream split or training eligibility is assigned.',
                  'Original vote strings, userScore presence/nulls and publisher metadata are retained separately; no new aesthetic score is invented.']}
    files['manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
    if args.output.exists():
        if {p.name for p in args.output.iterdir()}!=set(files) or any((args.output/name).read_bytes()!=data for name,data in files.items()):
            raise ValueError('Changed output requires a new build directory')
        print(json.dumps({'state':'unchanged','summary':dict(totals)}));return
    if shutil.disk_usage(ROOT).free<6*1024**3+sum(map(len,files.values())):raise RuntimeError('Cloud disk reserve reached')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.rapidata-parquet-',dir=args.output.parent) as directory:
        stage=Path(directory)/'verified';stage.mkdir()
        for name,data in files.items():(stage/name).write_bytes(data)
        stage.rename(args.output)
    print(json.dumps({'state':manifest['state'],'summary':dict(totals)}))


if __name__=='__main__':
    main()
