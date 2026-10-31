#!/usr/bin/env python3
"""Independent SQL whole-population counts and typed membership audit of the SAC overlay."""
import argparse
import collections
import fcntl
import hashlib
import json
import sqlite3
import time
from pathlib import Path

from validate_sac_review import BLOB, DATABASE_SHA, REPO, REVISION, canonical, digest, original_row, same, sha

ROOT = Path(__file__).resolve().parents[1]


def frozen(path):
    m = json.loads(path.read_text()); groups = collections.defaultdict(list); names = set()
    for e in m['outputs']:
        assert Path(e['path']).name == e['path'] and e['path'] not in names; names.add(e['path'])
        raw = (path.parent / e['path']).read_bytes(); assert len(raw) == e['bytes'] and sha(raw) == e['sha256']
        if e['path'].endswith('.jsonl'):
            rows = [json.loads(line) for line in raw.splitlines()]; assert len(rows) == e['records']; groups[e['group']].extend(rows)
    assert {p.name for p in path.parent.iterdir()} == names | {'manifest.json'}
    return m, groups


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, groups = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; pp = ROOT / m['plan']; p = json.loads(pp.read_text()); assert sha(pp.read_bytes()) == fp['plan_sha256']
    assert (m['source_repo'], m['source_revision'], m['source_database_sha256'], m['license']) == (REPO, REVISION, DATABASE_SHA, 'CC0-1.0')
    assert sum(x.stat().st_size for x in output.iterdir()) <= p['maximum_new_payload_bytes'] == 2 * 1024**2
    assert all(e['bytes'] <= 1024**2 for e in m['outputs'])
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    assert m['review_manifest'] == p['review_manifest']
    old_path = ROOT / p['review_manifest']; old_sha = sha(old_path.read_bytes())
    assert old_sha == p['review_manifest_sha256'] == fp['review_manifest_sha256']
    pm, pg = frozen(old_path); assert pm['license'] == 'CC0-1.0' and pm['source_database_sha256'] == DATABASE_SHA
    for name, h in pm['input_fingerprint']['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    audit = (ROOT / p['review_independent_audit']).read_bytes()
    assert sha(audit) == fp['review_independent_audit_sha256'] == p['review_independent_audit_sha256']
    assert json.loads(audit)['manifest_sha256'] == old_sha
    db = ROOT / p['source_cache'] / BLOB; assert db.stat().st_size == 44748800
    with db.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == fp['source_database_sha256'] == DATABASE_SHA
    assert p['source_database_sha256'] == DATABASE_SHA and p['source_database_git_blob_sha'] == BLOB
    ratings = pg['rating-observations']; ids = {r['source_rating_row_original']['source_sqlite_rowid_original'] for r in ratings}; assert len(ids) == len(ratings) == 512
    by_pair = collections.defaultdict(list)
    for r in ratings:
        raw = r['source_rating_row_original']['source_record_original']; by_pair[(raw['sid'], raw['iid'])].append(r)
    con = sqlite3.connect(db.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
    con.enable_load_extension(False); con.execute('PRAGMA query_only=ON'); con.execute('PRAGMA trusted_schema=OFF')
    deadline = time.monotonic() + 30; con.set_progress_handler(lambda: int(time.monotonic() > deadline), 100000)
    assert con.execute('SELECT COUNT(*) FROM ratings').fetchone()[0] == 176939
    sql_counts = {tuple(r[:2]): r[2:] for r in con.execute('SELECT sid,iid,COUNT(*),COUNT(DISTINCT rating) FROM ratings GROUP BY sid,iid') if tuple(r[:2]) in by_pair}
    sql_joint = collections.defaultdict(dict)
    for sid, iid, score, verified, n in con.execute('SELECT sid,iid,rating,verified,COUNT(*) FROM ratings GROUP BY sid,iid,rating,verified ORDER BY sid,iid,rating,verified'):
        if (sid, iid) in by_pair:
            sql_joint[(sid, iid)][(score, verified)] = n
    membership = collections.defaultdict(list); source_selected = {}
    for row in con.execute('SELECT rowid,sid,iid,rating,verified FROM ratings ORDER BY rowid'):
        if (row[1], row[2]) in by_pair:
            source = original_row('ratings', row); membership[(row[1], row[2])].append([row[0], source['source_row_content_sha256']])
            if row[0] in ids:
                source_selected[row[0]] = source
    con.close(); assert set(membership) == set(sql_counts) == set(sql_joint) == set(by_pair)
    group_records = groups['integrity-groups']; assert len(group_records) == len(by_pair) == 436
    group_map = {(r['source_rater_group_id_original'], r['source_image_id_original']): r for r in group_records}
    assert set(group_map) == set(by_pair)
    assert list(group_map) == sorted(group_map)
    for pair, r in group_map.items():
        count, distinct = sql_counts[pair]; joint = sql_joint[pair]; source_rows = membership[pair]; assert len(source_rows) == count
        selected = by_pair[pair]; selected_scores = {x['source_rating_row_original']['source_record_original']['rating'] for x in selected}
        sequence_sha = digest(source_rows)
        assert r['sample_id'] == 'sac-full-source-pair-integrity-' + digest([DATABASE_SHA, list(pair), sequence_sha])[:24]
        assert r['source_database_sha256'] == DATABASE_SHA and r['exact_grouping_keys'] == ['ratings.sid', 'ratings.iid']
        assert r['whole_source_observation_count'] == count and r['selected_review_observation_count'] == len(selected)
        assert r['outside_review_observation_count'] == count - len(selected)
        same(r['whole_source_score_verified_joint_counts_original'], [{'rating_original': score, 'verified_original_uninterpreted': verified,
            'source_observation_rows': n} for (score, verified), n in joint.items()])
        assert r['identical_value_duplicate_groups'] == sum(n > 1 for n in joint.values())
        assert r['identical_value_duplicate_extra_observation_rows'] == count - len(joint)
        assert r['typed_source_rowid_content_sha_sequence_sha256'] == sequence_sha
        status = 'conflicting_original_scores' if distinct > 1 else 'repeated_consistent_original_score' if count > 1 else 'single_original_observation'
        assert r['whole_source_score_status'] == status
        assert r['selected_review_alone_misses_score_conflict'] is (distinct > 1 and len(selected_scores) <= 1)
        assert all(r[k] is False for k in ('source_group_is_certified_unique_human', 'strict_pairwise_or_single_final_vote_derived', 'source_values_or_observation_order_changed'))
    def ref(manifest, group, row):
        return {'source_manifest': manifest, 'group': group, 'sample_id': row['sample_id'], 'record_sha256': digest(row)}
    assert len(groups['review-usage-overlays']) == len(ratings)
    expected_status_refs = collections.defaultdict(list); expected_profile_refs = collections.defaultdict(list)
    for row, old in zip(groups['review-usage-overlays'], ratings):
        original = old['source_rating_row_original']; rid = original['source_sqlite_rowid_original']; same(source_selected[rid], original)
        raw = original['source_record_original']; pair = (raw['sid'], raw['iid']); gr = group_map[pair]; old_ref = ref(p['review_manifest'], 'rating-observations', old)
        same(row['original_review_rating_ref'], old_ref); same(row['whole_source_integrity_group_ref'], ref(mf, 'integrity-groups', gr))
        assert row['sample_id'] == 'sac-review-whole-source-integrity-' + digest(old_ref)[:24] and row['source_review_rating_rowid_original'] == rid
        assert row['source_rater_survey_group_status'] == old['rater_survey_context_status']
        assert row['source_survey_metadata_complete'] is old['personalized_survey_metadata_context_complete']
        assert row['whole_source_score_conflict_observed'] is (sql_counts[pair][1] > 1)
        assert row['outside_review_source_observations_present'] is (sql_counts[pair][0] > len(by_pair[pair]))
        assert row['review_alone_misses_this_group_score_conflict'] is gr['selected_review_alone_misses_score_conflict']
        assert all(row[k] is False for k in ('original_source_rating_or_eligibility_rewritten', 'human_identity_or_visual_training_readiness_verified',
            'single_final_vote_pairwise_or_preferred_image_inferred', 'source_instructions_executed'))
        rr = ref(mf, 'review-usage-overlays', row); expected_status_refs[gr['whole_source_score_status']].append(rr)
        expected_profile_refs[old['rater_survey_context_status']].append(rr)
    same(groups['score-status-index'], [{'sample_id': 'sac-review-score-status-' + digest([DATABASE_SHA, status, refs])[:24],
        'source_group_score_status': status, 'existing_review_overlay_refs_in_original_rating_order': refs} for status, refs in sorted(expected_status_refs.items())])
    same(groups['profile-status-index'], [{'sample_id': 'sac-review-profile-status-' + digest([DATABASE_SHA, status, refs])[:24],
        'source_profile_metadata_status': status, 'existing_review_overlay_refs_in_original_rating_order': refs} for status, refs in sorted(expected_profile_refs.items())])
    assert set(groups) == {'integrity-groups', 'review-usage-overlays', 'score-status-index', 'profile-status-index'}
    expected = {'existing_original_rating_samples_referenced': 512, 'new_whole_source_pair_integrity_records': len(by_pair),
        'new_sample_integrity_overlays': 512, 'source_total_rating_rows_scanned': 176939,
        'whole_source_observations_for_selected_pairs': sum(r[0] for r in sql_counts.values()),
        'outside_review_observations_for_selected_pairs': sum(r[0] for r in sql_counts.values()) - 512,
        'source_pair_status_counts': dict(collections.Counter(r['whole_source_score_status'] for r in group_records)),
        'source_pair_conflicts_invisible_in_review_only_view': sum(r['selected_review_alone_misses_score_conflict'] for r in group_records),
        'existing_review_observations_with_global_score_conflict': sum(sql_counts[pair][1] > 1 for pair, rs in by_pair.items() for _ in rs)}
    same(m['counts'], expected)
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_original_rating_samples', 'new_source_candidates', 'new_native_image_originals_archived',
        'new_strict_pairwise_preference_relations', 'new_source_download_bytes'))
    assert all(m[k] is False for k in ('raw_archive_source_cursor_advanced', 'raw_material_counters_advanced', 'old_review_rows_or_source_values_rewritten',
        'outside_review_original_rows_exported', 'source_instructions_executed'))
    assert m['model_training'] == 'not_performed'
    return {'state': 'independent_whole_source_sql_counts_and_all_typed_membership_refs_overlays_verified',
        'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts': expected,
        'all_436_whole_source_pair_groups_and_512_frozen_observations_verified': True,
        'all_ordered_rowid_typed_content_hashes_and_joint_score_verified_distributions_verified': True,
        'all_outside_review_conflicts_and_source_profile_flags_preserved': True,
        'old_review_unchanged_by_manifest_script_and_part_sha': True,
        'all_classification_refs_source_identity_license_plan_and_output_sha_verified': True,
        'outside_review_raw_rows_exported': False, 'source_network_calls': 0, 'new_source_ratings_or_images': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); parser.add_argument('--audit-output', type=Path)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output)
        if args.audit_output:
            raw = (json.dumps(result, indent=2) + '\n').encode()
            if args.audit_output.exists():
                assert args.audit_output.read_bytes() == raw, 'Preserve a different existing independent audit'
            else:
                args.audit_output.write_bytes(raw)
        print(json.dumps(result))
