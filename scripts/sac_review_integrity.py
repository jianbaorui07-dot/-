"""Source identifier group observations; a grouping never certifies a human or final vote."""
import collections
from distill_rico_annotation_metadata import digest
from sac_annotation_records import DATABASE_SHA256, source_row


def group_evidence(rows, selected_rowids):
    if not rows:
        raise ValueError('An observed source pair requires original rating rows')
    pair = tuple(rows[0][1:3]); previous = 0; counts = collections.Counter(); selected_scores = set()
    membership = []; selected = 0
    for row in rows:
        if len(row) != 5 or any(type(v) is not int for v in row) or tuple(row[1:3]) != pair or row[0] <= previous or not 1 <= row[3] <= 10:
            raise ValueError('Preserve a single exact source pair, source order and typed raw values')
        previous = row[0]; raw = source_row('ratings', row[0], row[1:])
        membership.append([row[0], raw['source_row_content_sha256']]); counts[(row[3], row[4])] += 1
        if row[0] in selected_rowids:
            selected += 1; selected_scores.add(row[3])
    if not selected:
        raise ValueError('Overlay groups must be referenced by an existing review observation')
    scores = {score for score, verified in counts}
    status = 'conflicting_original_scores' if len(scores) > 1 else 'repeated_consistent_original_score' if len(rows) > 1 else 'single_original_observation'
    membership_sha = digest(membership)
    return {'sample_id': 'sac-full-source-pair-integrity-' + digest([DATABASE_SHA256, list(pair), membership_sha])[:24],
        'source_database_sha256': DATABASE_SHA256, 'source_rater_group_id_original': pair[0], 'source_image_id_original': pair[1],
        'exact_grouping_keys': ['ratings.sid', 'ratings.iid'], 'source_group_is_certified_unique_human': False,
        'whole_source_observation_count': len(rows), 'selected_review_observation_count': selected,
        'outside_review_observation_count': len(rows) - selected,
        'whole_source_score_verified_joint_counts_original': [{'rating_original': score, 'verified_original_uninterpreted': verified,
            'source_observation_rows': n} for (score, verified), n in sorted(counts.items())],
        'identical_value_duplicate_groups': sum(n > 1 for n in counts.values()),
        'identical_value_duplicate_extra_observation_rows': sum(n - 1 for n in counts.values()),
        'typed_source_rowid_content_sha_sequence_sha256': membership_sha,
        'membership_hash_definition': 'SHA256 of canonical JSON [[ratings.rowid, original typed-row content SHA256], ...] in increasing original rowid order; rows are distinct observations',
        'whole_source_score_status': status, 'selected_review_alone_misses_score_conflict': len(scores) > 1 and len(selected_scores) <= 1,
        'strict_pairwise_or_single_final_vote_derived': False, 'source_values_or_observation_order_changed': False}
