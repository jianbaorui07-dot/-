#!/usr/bin/env python3
"""Independent Python row-stream counters for SAC; no SQL aggregates or native image reads."""
import argparse
import collections
import hashlib
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = {'generations': ['id', 'sid', 'method', 'prompt', 'verified'], 'images': ['id', 'gid', 'idx'],
    'paths': ['iid', 'path'], 'ratings': ['sid', 'iid', 'rating', 'verified'], 'survey': ['id', 'qid', 'rating'], 'upscales': ['iid', 'method']}


def validate(report):
    a = json.loads(report.read_text()); ppath = ROOT / 'intake/discovery/20261031-sac-annotations-source-plan.json'
    p = json.loads(ppath.read_text()); db = ROOT / p['cache'] / p['git_blob_sha']; size = db.stat().st_size
    h = hashlib.sha256(); git = hashlib.sha1(b'blob ' + str(size).encode() + b'\0')
    with db.open('rb') as f:
        while b := f.read(1024 * 1024):
            h.update(b); git.update(b)
    assert size == a['source_bytes'] == p['source_bytes'] == 44748800
    assert h.hexdigest() == a['source_sha256'] == 'da6fe7ca508982daf27b92d316d8dfa1e6b27e934f1b19495c6175d418f579d3'
    assert git.hexdigest() == a['source_git_blob_sha'] == p['git_blob_sha']
    assert hashlib.sha256(ppath.read_bytes()).hexdigest() == a['collection_plan_sha256']
    assert hashlib.sha256((ROOT / 'scripts/audit_sac_annotations.py').read_bytes()).hexdigest() == a['audit_script_sha256']
    con = sqlite3.connect('file:' + str(db.resolve()) + '?mode=ro&immutable=1', uri=True)
    con.enable_load_extension(False); con.execute('PRAGMA trusted_schema=OFF'); con.execute('PRAGMA query_only=ON')
    profiles = collections.defaultdict(list); image_gen = {}; path_ids = collections.Counter(); gen_sid = {}; prompt_values = set()
    rating_pairs = collections.Counter(); pair_scores = collections.defaultdict(set); raw_ratings = collections.Counter()
    rated_images = set(); rating_sids = collections.Counter(); upscale_iids = []; dist = collections.defaultdict(collections.Counter); invalid_ratings = 0
    counts = {}; id_ranges = {}
    kinds = {int: 'integer', float: 'real', str: 'text', bytes: 'blob', type(None): 'null'}
    for table, columns in COLUMNS.items():
        count = 0; rids = []; types = {c: collections.Counter() for c in columns}; nulls = collections.Counter()
        for row in con.execute('SELECT rowid,' + ','.join(columns) + ' FROM ' + table + ' ORDER BY rowid'):
            rid, *values = row; count += 1; rids.append(rid)
            for column, value in zip(columns, values):
                types[column][kinds[type(value)]] += 1; nulls[column] += value is None
            if table == 'generations':
                sid, author, method, prompt, verified = values; gen_sid[sid] = author
                if prompt is not None:
                    prompt_values.add(prompt)
                dist['generations.method'][(kinds[type(method)], method)] += 1; dist['generations.verified'][(kinds[type(verified)], verified)] += 1
            elif table == 'images':
                iid, gid, index = values; assert iid not in image_gen; image_gen[iid] = gid
            elif table == 'paths':
                iid, path = values; path_ids[iid] += 1
            elif table == 'ratings':
                sid, iid, rating, verified = values; rating_pairs[(sid, iid)] += 1; rating_sids[sid] += 1
                if rating is not None:
                    pair_scores[(sid, iid)].add(rating)
                raw_ratings[tuple(values)] += 1; rated_images.add(iid)
                invalid_ratings += not (type(rating) is int and 1 <= rating <= 10)
                dist['ratings.rating'][(kinds[type(rating)], rating)] += 1; dist['ratings.verified'][(kinds[type(verified)], verified)] += 1
            elif table == 'survey':
                sid, qid, rating = values; profiles[sid].append((qid, rating))
            else:
                iid, method = values; upscale_iids.append(iid); dist['upscales.method'][(kinds[type(method)], method)] += 1
        counts[table] = count; id_ranges[table] = [min(rids), max(rids)] if rids else [None, None]
        assert a['table_inventory'][table]['row_count'] == count
        assert a['table_inventory'][table]['sqlite_type_counts'] == {k: dict(v) for k, v in types.items()}
        assert a['table_inventory'][table]['null_counts'] == {c: nulls[c] for c in columns}
    con.close()
    assert a['rowid_ranges'] == id_ranges
    logical = {'generation_rows_without_any_source_survey_group': sum(sid not in profiles for sid in gen_sid.values()),
        'image_rows_without_generation': sum(gid not in gen_sid for gid in image_gen.values()),
        'path_rows_without_image': sum(n for iid, n in path_ids.items() if iid not in image_gen),
        'rating_rows_without_image': sum(n for (_, iid), n in rating_pairs.items() if iid not in image_gen),
        'rating_rows_without_any_source_survey_group': sum(n for sid, n in rating_sids.items() if sid not in profiles),
        'upscale_rows_without_image': sum(iid not in image_gen for iid in upscale_iids),
        'image_rows_without_any_path': len(set(image_gen) - set(path_ids)), 'source_images_with_multiple_path_rows': sum(n > 1 for n in path_ids.values()),
        'rating_rows_outside_integer_one_to_ten': invalid_ratings,
        'same_source_profile_image_groups_with_multiple_rating_rows': sum(n > 1 for n in rating_pairs.values()),
        'same_source_profile_image_groups_with_multiple_distinct_rating_values': sum(len(v) > 1 for v in pair_scores.values()),
        'identical_rating_value_groups_with_multiple_original_rowids': sum(n > 1 for n in raw_ratings.values()),
        'distinct_source_image_ids_with_any_rating': len(rated_images), 'distinct_exact_prompt_values': len(prompt_values)}
    assert a['logical_join_and_duplicate_counts'] == logical
    lengths = collections.Counter(len(v) for v in profiles.values()); eligible = collections.Counter()
    for rows in profiles.values():
        valid = len(rows) == 20 and all(type(q) is int and type(v) is int and 1 <= v <= 10 for q, v in rows) and sorted(q for q, _ in rows) == list(range(20))
        eligible['complete_twenty_question_source_profile' if valid else 'incomplete_or_malformed_source_profile'] += 1
    assert a['source_survey_profile_eligibility'] == dict(eligible) and a['source_survey_group_count_not_certified_individual_users'] == len(profiles)
    assert a['source_survey_group_size_distribution'] == [{'rows_per_group': k, 'source_groups': v} for k, v in sorted(lengths.items())]
    for field, values in dist.items():
        assert {(r['sqlite_type'], r['value_original']): r['source_rows'] for r in a['source_distributions'][field]} == dict(values)
    return {'source_audit_sha256': hashlib.sha256(report.read_bytes()).hexdigest(),
        'source_sha256': h.hexdigest(), 'all_table_counts_types_nulls_rowid_ranges_and_distributions_independently_streamed': True,
        'all_logical_join_missing_duplicate_and_conflicting_observation_counts_independently_verified': True,
        'all_survey_group_lengths_and_complete_question_score_eligibility_independently_verified': True,
        'source_row_counts_checked': counts, 'raw_database_or_native_images_written_to_git': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--source-audit', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); r = validate(args.source_audit)
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(r, indent=2) + '\n'); print(json.dumps(r))
