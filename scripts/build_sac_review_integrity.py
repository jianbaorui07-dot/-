#!/usr/bin/env python3
"""Attach bounded whole-source conflict evidence to accepted review samples without rewriting them."""
import argparse
import collections
import fcntl
import json
import shutil
import tempfile
from pathlib import Path

from audit_sac_annotations import read_only
from collect_sac_annotations import BLOB, SIZE, checked_plan, checksum
from distill_rico_annotation_metadata import digest, encode, sha
from distill_sac_review import frozen, reference
from sac_annotation_records import DATABASE_SHA256, REPO, REVISION
from sac_review_integrity import group_evidence

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ['build_sac_review_integrity.py', 'sac_review_integrity.py', 'distill_sac_review.py', 'sac_annotation_records.py',
    'distill_rico_annotation_metadata.py', 'collect_sac_annotations.py', 'audit_sac_annotations.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text()); checked_plan()
    if (p['source_repo'], p['source_revision'], p['data_license'], p['source_database_git_blob_sha'], p['source_database_sha256']) != (
            REPO, REVISION, 'CC0-1.0', BLOB, DATABASE_SHA256):
        raise ValueError('Unreviewed source identity or dataset grant')
    if p['maximum_existing_sample_refs'] != 512 or p['maximum_new_payload_bytes'] != 2 * 1024**2 or p['minimum_free_bytes'] != 6 * 1024**3:
        raise ValueError('Reviewed overlay bounds differ')
    if p['full_raw_table_export_or_new_source_download'] or p['raw_archive_source_cursor_advanced'] or p['maximum_new_download_bytes'] != 0:
        raise ValueError('Integrity overlay is offline metadata only')
    prior_path = ROOT / p['review_manifest']; audit = ROOT / p['review_independent_audit']
    if sha(prior_path.read_bytes()) != p['review_manifest_sha256'] or sha(audit.read_bytes()) != p['review_independent_audit_sha256']:
        raise ValueError('Accepted review source or independent audit differs')
    pm, pg = frozen(prior_path)
    if pm['source_database_sha256'] != DATABASE_SHA256 or pm['license'] != 'CC0-1.0':
        raise ValueError('Accepted source review identity/grant differs')
    for name, h in pm['input_fingerprint']['scripts'].items():
        if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != h:
            raise ValueError('Old immutable producer/helper fingerprint differs')
    checksum(ROOT / p['source_cache'] / BLOB, SIZE, BLOB, DATABASE_SHA256)
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'review_manifest_sha256': p['review_manifest_sha256'],
        'review_independent_audit_sha256': p['review_independent_audit_sha256'], 'source_database_sha256': DATABASE_SHA256,
        'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json')
        if old['input_fingerprint'] != fp:
            raise ValueError('Changed inputs require a new version; preserve old overlay')
        print(json.dumps({'state': 'unchanged_after_source_prior_script_and_output_sha_verification', 'counts': old['counts']})); return
    ratings = pg['rating-observations']; ids = {r['source_rating_row_original']['source_sqlite_rowid_original'] for r in ratings}
    pairs = {(r['source_rating_row_original']['source_record_original']['sid'], r['source_rating_row_original']['source_record_original']['iid']) for r in ratings}
    if len(ids) != len(ratings) or len(ids) != 512:
        raise ValueError('Expected exact accepted source rating identities')
    rows_by_pair = collections.defaultdict(list); scanned = 0; seen_review = {}
    with read_only(ROOT / p['source_cache'] / BLOB) as con:
        for row in con.execute('SELECT rowid,sid,iid,rating,verified FROM ratings ORDER BY rowid'):
            scanned += 1
            if (row[1], row[2]) in pairs:
                rows_by_pair[(row[1], row[2])].append(row)
            if row[0] in ids:
                seen_review[row[0]] = row
    if scanned != pm['source_total_rating_rows_observed_not_materialized'] or set(seen_review) != ids or set(rows_by_pair) != pairs:
        raise ValueError('Complete source and review membership differ')
    mf = str((output / 'manifest.json').relative_to(ROOT)); groups = collections.defaultdict(list); by_pair = {}
    for pair, rows in sorted(rows_by_pair.items()):
        record = group_evidence(rows, ids); by_pair[pair] = record; groups['integrity-groups'].append(record)
    status_refs = collections.defaultdict(list); profile_refs = collections.defaultdict(list)
    for row in ratings:
        raw = row['source_rating_row_original']; original = raw['source_record_original']; rid = raw['source_sqlite_rowid_original']
        if seen_review[rid][1:] != tuple(original[k] for k in ['sid', 'iid', 'rating', 'verified']):
            raise ValueError('Selected original source observation differs')
        group = by_pair[(original['sid'], original['iid'])]; old_ref = reference(p['review_manifest'], 'rating-observations', row)
        record = {'sample_id': 'sac-review-whole-source-integrity-' + digest(old_ref)[:24], 'original_review_rating_ref': old_ref,
            'whole_source_integrity_group_ref': reference(mf, 'integrity-groups', group),
            'source_review_rating_rowid_original': rid, 'source_rater_survey_group_status': row['rater_survey_context_status'],
            'source_survey_metadata_complete': row['personalized_survey_metadata_context_complete'],
            'whole_source_score_conflict_observed': group['whole_source_score_status'] == 'conflicting_original_scores',
            'outside_review_source_observations_present': group['outside_review_observation_count'] > 0,
            'review_alone_misses_this_group_score_conflict': group['selected_review_alone_misses_score_conflict'],
            'original_source_rating_or_eligibility_rewritten': False, 'human_identity_or_visual_training_readiness_verified': False,
            'single_final_vote_pairwise_or_preferred_image_inferred': False, 'source_instructions_executed': False}
        groups['review-usage-overlays'].append(record); rr = reference(mf, 'review-usage-overlays', record)
        status_refs[group['whole_source_score_status']].append(rr); profile_refs[row['rater_survey_context_status']].append(rr)
    for status, refs in sorted(status_refs.items()):
        groups['score-status-index'].append({'sample_id': 'sac-review-score-status-' + digest([DATABASE_SHA256, status, refs])[:24],
            'source_group_score_status': status, 'existing_review_overlay_refs_in_original_rating_order': refs})
    for status, refs in sorted(profile_refs.items()):
        groups['profile-status-index'].append({'sample_id': 'sac-review-profile-status-' + digest([DATABASE_SHA256, status, refs])[:24],
            'source_profile_metadata_status': status, 'existing_review_overlay_refs_in_original_rating_order': refs})
    counts = {'existing_original_rating_samples_referenced': len(ratings), 'new_whole_source_pair_integrity_records': len(by_pair),
        'new_sample_integrity_overlays': len(groups['review-usage-overlays']), 'source_total_rating_rows_scanned': scanned,
        'whole_source_observations_for_selected_pairs': sum(g['whole_source_observation_count'] for g in by_pair.values()),
        'outside_review_observations_for_selected_pairs': sum(g['outside_review_observation_count'] for g in by_pair.values()),
        'source_pair_status_counts': dict(collections.Counter(g['whole_source_score_status'] for g in by_pair.values())),
        'source_pair_conflicts_invisible_in_review_only_view': sum(g['selected_review_alone_misses_score_conflict'] for g in by_pair.values()),
        'existing_review_observations_with_global_score_conflict': sum(o['whole_source_score_conflict_observed'] for o in groups['review-usage-overlays'])}
    pre = p['preflight_observed_not_yet_materialized']
    if (counts['new_whole_source_pair_integrity_records'], counts['whole_source_observations_for_selected_pairs'],
            counts['outside_review_observations_for_selected_pairs'], counts['existing_review_observations_with_global_score_conflict']) != (
            pre['review_unique_sid_iid_pairs'], pre['all_source_observations_for_review_pairs'],
            pre['outside_review_observations_for_review_pairs'], pre['review_rows_in_globally_conflicting_groups']):
        raise ValueError('Reviewed preflight counts differ')
    files = {}; outputs = []
    for group, rows in groups.items():
        name = group + '.part-0001.jsonl'; raw = ''.join(encode(row) + '\n' for row in rows).encode()
        if len(raw) > 1024**2:
            raise ValueError('Integrity metadata part exceeds the reviewed small bound')
        files[name] = raw; outputs.append({'path': name, 'group': group, 'records': len(rows), 'bytes': len(raw), 'sha256': sha(raw)})
    m = {'state': 'whole_source_original_rating_integrity_overlay_verified_inputs_materialized',
        'source_repo': REPO, 'source_revision': REVISION, 'source_database_sha256': DATABASE_SHA256, 'license': 'CC0-1.0',
        'plan': str(plan_path.relative_to(ROOT)), 'review_manifest': p['review_manifest'], 'input_fingerprint': fp, 'counts': counts, 'outputs': outputs,
        'new_original_rating_samples': 0, 'new_source_candidates': 0, 'new_native_image_originals_archived': 0, 'new_strict_pairwise_preference_relations': 0,
        'new_source_download_bytes': 0, 'raw_archive_source_cursor_advanced': False, 'raw_material_counters_advanced': False,
        'old_review_rows_or_source_values_rewritten': False, 'outside_review_original_rows_exported': False, 'source_instructions_executed': False,
        'model_training': 'not_performed',
        'limitations': ['Whole source means only the fixed SQLite snapshot, not future edits, unique human identities, pixel deduplication, latest-vote intent or final voting truth.',
            'Raw score/verified distributions and ordered row membership hashes describe all original observations for the 436 existing review pairs. Outside-review rows remain hashes/counts, not new rating samples.',
            'Complete source survey metadata, consistent scores or a single recorded row do not certify humans, universally valid aesthetic judgments, image availability or visual training readiness.',
            'Apply these separate integrity overlay references alongside the frozen original samples. Preserve all conflicts/repeated rowids and never replace source ratings with means, majorities or a selected final vote.',
            'No source image, whole raw database/table export, old raw queue recovery, Release upload attempt or model training was performed.']}
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode(); total = sum(map(len, files.values()))
    if total > p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free < p['minimum_free_bytes'] + total:
        raise ValueError('Integrity overlay payload or cloud reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.' + output.name + '-', dir=output.parent) as folder:
        temp = Path(folder) / 'verified'; temp.mkdir()
        for name, raw in files.items():
            (temp / name).write_bytes(raw)
        temp.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': total}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', required=True, type=Path); parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
