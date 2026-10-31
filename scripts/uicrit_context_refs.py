"""Conservative exact-ID associations, without identity normalization or split promotion."""
import collections
import re


def exact_rico_id(value):
    if type(value) is not str or re.fullmatch(r'[0-9]+', value) is None:
        raise ValueError('Expected an original exact ASCII RICO ID string')
    return value


def check_candidate(row):
    exact_rico_id(row['rico_id'])
    if row['official_split'] is not None or row['suggested_split'] is not None or row['original_source_label'] != 'human':
        raise ValueError('Original conservative task label/split boundaries differ')
    if any(row[k] for k in ('authorship_independently_verified', 'visual_context_available',
                           'image_conditioned_training_ready', 'new_human_preference_vote', 'new_comment_created')):
        raise ValueError('Context association cannot promote candidate readiness or attribution')


def exact_pairs(tasks, contexts):
    by_id = collections.defaultdict(list); seen = set()
    for row in contexts:
        exact_rico_id(row['rico_id']); key = row['context_reference_id']
        if key in seen or row['official_source_split'] not in ('train', 'valid', 'val', 'test'):
            raise ValueError('Duplicate context identity or unknown original source split')
        seen.add(key); by_id[row['rico_id']].append(row)
    seen_tasks = set(); pairs = []
    for row in tasks:
        check_candidate(row)
        if row['sample_id'] in seen_tasks:
            raise ValueError('Duplicate source-task identity')
        seen_tasks.add(row['sample_id'])
        pairs.extend((row, context) for context in by_id.get(row['rico_id'], []))
    return pairs
