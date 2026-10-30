#!/usr/bin/env python3
"""Independently compare every projected vote with its fixed-version source JSON."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CRITERIA = ('style_preference', 'visual_coherence', 'text_image_alignment')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(base, batch, cache):
    manifest = json.loads((batch / 'manifest.json').read_text())
    previous_pairs = collections.defaultdict(set)
    prior_ids, prior_sources = set(), set()
    for previous in sorted(base.glob('batch-*/manifest.json')):
        if previous.parent == batch or previous.parent.name >= batch.name:
            continue
        old = json.loads(previous.read_text())
        for source in old['sources']:
            prior_sources.add((source['repo'], source['revision'], source['path']))
        for criterion in CRITERIA:
            with (previous.parent / (criterion + '.jsonl')).open() as handle:
                for line in handle:
                    row = json.loads(line)
                    prior_ids.add(row['record_id'])
                    previous_pairs[criterion].add(row['pair_id'])
    sources, documents = {}, {}
    for source in manifest['sources']:
        identity = (source['repo'], source['revision'], source['path'])
        require(identity not in prior_sources, 'Repeated source file from a prior batch')
        require(source['source_id'] not in sources, 'Duplicate source ID')
        path = (cache / source['cache_file']).resolve()
        require(path.is_relative_to(cache.resolve()), 'Cache path leaves metadata cache')
        data = path.read_bytes()
        require(len(data) == source['bytes'] and hashlib.sha256(data).hexdigest() == source['sha256'], 'Source byte length/SHA mismatch')
        object_bytes = data
        if source.get('lfs_sha256'):
            require(source['path'].endswith('.json') and hashlib.sha256(data).hexdigest() == source['lfs_sha256'], 'Publisher LFS JSON SHA mismatch')
            object_bytes = ('version https://git-lfs.github.com/spec/v1\n'
                            f"oid sha256:{source['lfs_sha256']}\nsize {len(data)}\n").encode()
        require(hashlib.sha1(b'blob ' + str(len(object_bytes)).encode() + b'\0' + object_bytes).hexdigest() == source['git_blob'], 'Pinned Git blob mismatch')
        sources[source['source_id']] = source
        documents[source['source_id']] = json.loads(data)
    seen_ids, positions = set(), collections.defaultdict(set)
    counts, overlap = collections.Counter(), collections.Counter()
    for criterion in CRITERIA:
        with (batch / (criterion + '.jsonl')).open() as handle:
            for line in handle:
                row = json.loads(line)
                require(row['record_id'] not in seen_ids and row['record_id'] not in prior_ids, 'Duplicate projected record ID')
                seen_ids.add(row['record_id'])
                source_id, index = row['source_file_id'], row['source_row']
                require(source_id in sources and sources[source_id]['criterion'] == criterion == row['criterion'], 'Source criterion mismatch')
                require(isinstance(index, int) and not isinstance(index, bool) and index >= 0, 'Invalid source-row index')
                require(index not in positions[source_id], 'Duplicate source-row projection')
                positions[source_id].add(index)
                original = documents[source_id]['results'][index]
                keys = row['image_keys']
                require(keys == sorted(original['aggregatedResults']), 'Image identity/order mismatch')
                require(dict(zip(keys, row['raw_vote_counts'])) == original['aggregatedResults'], 'Raw aggregate vote mismatch')
                detailed = original['detailedResults']
                require([keys[v] for v in row['vote_choices']] == [v['votedFor'] for v in detailed], 'Detailed vote sequence mismatch')
                details = [v.get('userDetails') for v in detailed]
                require(row['vote_user_scores'] == [v.get('userScore') if isinstance(v, dict) else None for v in details], 'Publisher score mismatch')
                require(row['vote_user_score_present'] == [isinstance(v, dict) and 'userScore' in v for v in details], 'Missing/null score presence mismatch')
                for source_key, output_key in (
                    ('aggregatedResultsRatios', 'publisher_raw_ratios'),
                    ('summedUserScores', 'publisher_weight_sums'),
                    ('summedUserScoresRatios', 'publisher_weight_ratios'),
                ):
                    require((source_key in original) == (output_key in row), 'Missing publisher aggregate was changed')
                    if source_key in original:
                        value = original[source_key]
                        require(row[output_key] == (None if value is None else [value[k] for k in keys]), 'Publisher aggregate value mismatch')
                require(('prompt' in row) == ('prompt' in original), 'Missing prompt was changed')
                if 'prompt' in original:
                    require(row['prompt'] == original['prompt'], 'Prompt value mismatch')
                require(row['media_verified'] is False and row['eligible_for_training'] is False, 'Unavailable media was promoted')
                counts['criterion_relations'] += 1
                counts['votes'] += len(detailed)
                overlap[criterion] += row['pair_id'] in previous_pairs[criterion]
    for source_id, document in documents.items():
        require(positions[source_id] == set(range(len(document['results']))), 'Source row coverage is incomplete')
    require(counts['criterion_relations'] == manifest['summary']['criterion_relations'], 'Relation total mismatch')
    require(counts['votes'] == manifest['summary']['original_vote_observations'], 'Vote total mismatch')
    for output in manifest['outputs']:
        require(Path(output['path']).name == output['path'], 'Output path leaves batch directory')
        data = (batch / output['path']).read_bytes()
        require(len(data) == output['bytes'] and hashlib.sha256(data).hexdigest() == output['sha256'], 'Output hash/length mismatch')
    return {
        'batch': batch.name, 'all_projected_rows_checked_against_source': counts['criterion_relations'],
        'original_vote_observations_checked': counts['votes'],
        'no_duplicate_record_ids_across_batches': True, 'no_duplicate_source_files_across_batches': True,
        'same_criterion_pair_keys_seen_in_previous_batch_row_counts': dict(overlap),
        'all_source_row_positions_covered_exactly_once': True,
        'all_source_and_output_hashes_verified': True,
        'all_optional_publisher_aggregates_values_and_presence_checked': True,
        'media_verified': False, 'training_eligible_relations': 0, 'new_verified_raw_images': 0,
        'source_annotation_files_new': len(sources), 'metadata_bytes_new': sum(s['bytes'] for s in sources.values()),
        'model_training': 'not_performed',
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch', type=Path, required=True)
    parser.add_argument('--metadata-cache', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    result = validate(args.batch.parent, args.batch, args.metadata_cache)
    text = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    args.report.write_text(text)
    print(text)
