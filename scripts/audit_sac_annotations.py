#!/usr/bin/env python3
"""Read-only source inventory, typed-row and logical-join audit of the fixed SAC index."""
import argparse
import collections
import hashlib
import json
import sqlite3
import time
from pathlib import Path

from collect_sac_annotations import BLOB, PLAN, ROOT, SIZE, SOURCE, checksum, checked_plan

TABLES = {
    'generations': ['id', 'sid', 'method', 'prompt', 'verified'], 'images': ['id', 'gid', 'idx'],
    'paths': ['iid', 'path'], 'ratings': ['sid', 'iid', 'rating', 'verified'],
    'survey': ['id', 'qid', 'rating'], 'upscales': ['iid', 'method']}


def read_only(path):
    con = sqlite3.connect('file:' + str(path.resolve()) + '?mode=ro&immutable=1', uri=True)
    con.enable_load_extension(False); con.execute('PRAGMA trusted_schema=OFF'); con.execute('PRAGMA query_only=ON')
    return con


def audit():
    p = checked_plan(); cache = ROOT / p['cache']; receipt = json.loads((cache / 'source.json').read_text()); db = cache / BLOB
    strong = checksum(db, SIZE, BLOB, receipt['sha256'])
    if receipt['collection_plan_sha256'] != hashlib.sha256(PLAN.read_bytes()).hexdigest():
        raise ValueError('Original source collection plan changed')
    with read_only(db) as con:
        deadline = time.monotonic() + 30
        con.set_progress_handler(lambda: int(time.monotonic() > deadline), 100000)
        schemas = con.execute("SELECT name,type,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
        if [(name, kind) for name, kind, _ in schemas] != [(name, 'table') for name in sorted(TABLES)]:
            raise ValueError('Unreviewed source table/view schema')
        if con.execute('PRAGMA quick_check').fetchall() != [('ok',)]:
            raise ValueError('Fixed SQLite index integrity check failed')
        inventory = {}
        for table, columns in TABLES.items():
            original_columns = con.execute('PRAGMA table_info(' + table + ')').fetchall()
            if [c[1] for c in original_columns] != columns:
                raise ValueError('Unreviewed original annotation columns')
            types = {}; nulls = {}
            for column in columns:
                types[column] = dict(con.execute(f'SELECT typeof({column}),COUNT(*) FROM {table} GROUP BY typeof({column})'))
                nulls[column] = con.execute(f'SELECT COUNT(*) FROM {table} WHERE {column} IS NULL').fetchone()[0]
            inventory[table] = {'row_count': con.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0],
                'column_definitions_original': original_columns, 'sqlite_type_counts': types, 'null_counts': nulls,
                'declared_foreign_keys_original': con.execute('PRAGMA foreign_key_list(' + table + ')').fetchall()}
        profile_rows = collections.defaultdict(list)
        for rowid, sid, qid, rating, sidtype, qtype, rtype in con.execute(
                'SELECT rowid,id,qid,rating,typeof(id),typeof(qid),typeof(rating) FROM survey ORDER BY rowid'):
            key = json.dumps([sidtype, sid], ensure_ascii=False, allow_nan=False)
            profile_rows[key].append((rowid, sid, qid, rating, qtype, rtype))
        eligibility = collections.Counter(); lengths = collections.Counter(); anomalies = []
        for key, rows in profile_rows.items():
            lengths[len(rows)] += 1; qids = [r[2] for r in rows]
            complete = len(rows) == 20 and all(r[4] == 'integer' for r in rows) and sorted(qids) == list(range(20))
            scores_valid = all(r[5] == 'integer' and 1 <= r[3] <= 10 for r in rows)
            status = 'complete_twenty_question_source_profile' if complete and scores_valid else 'incomplete_or_malformed_source_profile'
            eligibility[status] += 1
            if status != 'complete_twenty_question_source_profile':
                anomalies.append({'source_id_sqlite_type_and_value': json.loads(key), 'source_row_count': len(rows),
                    'question_ids_in_original_rowid_order': qids, 'all_scores_are_source_integers_1_to_10': scores_valid})
        logical_joins = {}
        queries = {
            'generation_rows_without_any_source_survey_group': 'SELECT COUNT(*) FROM generations g WHERE NOT EXISTS (SELECT 1 FROM survey s WHERE s.id=g.sid)',
            'image_rows_without_generation': 'SELECT COUNT(*) FROM images i WHERE NOT EXISTS (SELECT 1 FROM generations g WHERE g.id=i.gid)',
            'path_rows_without_image': 'SELECT COUNT(*) FROM paths p WHERE NOT EXISTS (SELECT 1 FROM images i WHERE i.id=p.iid)',
            'rating_rows_without_image': 'SELECT COUNT(*) FROM ratings r WHERE NOT EXISTS (SELECT 1 FROM images i WHERE i.id=r.iid)',
            'rating_rows_without_any_source_survey_group': 'SELECT COUNT(*) FROM ratings r WHERE NOT EXISTS (SELECT 1 FROM survey s WHERE s.id=r.sid)',
            'upscale_rows_without_image': 'SELECT COUNT(*) FROM upscales u WHERE NOT EXISTS (SELECT 1 FROM images i WHERE i.id=u.iid)',
            'image_rows_without_any_path': 'SELECT COUNT(*) FROM (SELECT id FROM images EXCEPT SELECT iid FROM paths)',
            'source_images_with_multiple_path_rows': 'SELECT COUNT(*) FROM (SELECT iid FROM paths GROUP BY iid HAVING COUNT(*)>1)',
            'rating_rows_outside_integer_one_to_ten': "SELECT COUNT(*) FROM ratings WHERE typeof(rating)!='integer' OR rating NOT BETWEEN 1 AND 10",
            'same_source_profile_image_groups_with_multiple_rating_rows': 'SELECT COUNT(*) FROM (SELECT sid,iid FROM ratings GROUP BY sid,iid HAVING COUNT(*)>1)',
            'same_source_profile_image_groups_with_multiple_distinct_rating_values': 'SELECT COUNT(*) FROM (SELECT sid,iid FROM ratings GROUP BY sid,iid HAVING COUNT(DISTINCT rating)>1)',
            'identical_rating_value_groups_with_multiple_original_rowids': 'SELECT COUNT(*) FROM (SELECT sid,iid,rating,verified FROM ratings GROUP BY sid,iid,rating,verified HAVING COUNT(*)>1)',
            'distinct_source_image_ids_with_any_rating': 'SELECT COUNT(DISTINCT iid) FROM ratings',
            'distinct_exact_prompt_values': 'SELECT COUNT(DISTINCT prompt) FROM generations'}
        for name, query in queries.items():
            logical_joins[name] = con.execute(query).fetchone()[0]
        distributions = {}
        for table, column in [('generations', 'method'), ('generations', 'verified'), ('ratings', 'rating'), ('ratings', 'verified'), ('upscales', 'method')]:
            distributions[table + '.' + column] = [{'sqlite_type': t, 'value_original': v, 'source_rows': n}
                for t, v, n in con.execute(f'SELECT typeof({column}),{column},COUNT(*) FROM {table} GROUP BY typeof({column}),{column} ORDER BY typeof({column}),{column}')]
        rowid_ranges = {table: list(con.execute(f'SELECT MIN(rowid),MAX(rowid) FROM {table}').fetchone()) for table in TABLES}
        path_examples = [list(r) for r in con.execute('SELECT rowid,iid,path FROM paths ORDER BY rowid LIMIT 3')]
    return {'state': 'fixed_cc0_sac_annotation_index_integrity_types_and_logical_joins_audited',
        'repo': p['repo'], 'revision': p['revision'], 'source_path': SOURCE, 'source_git_blob_sha': BLOB,
        'source_bytes': SIZE, 'source_sha256': strong, 'data_license': p['data_license'],
        'grant_git_blob_sha': p['grant_git_blob_sha'], 'grant_sha256': p['grant_sha256'],
        'collection_plan_sha256': hashlib.sha256(PLAN.read_bytes()).hexdigest(),
        'audit_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'sqlite_quick_check': 'ok', 'source_schema_sql_data_only': [{'name': n, 'type': t, 'sql_original': sql} for n, t, sql in schemas],
        'table_inventory': inventory, 'rowid_ranges': rowid_ranges, 'logical_join_and_duplicate_counts': logical_joins,
        'source_distributions': distributions,
        'source_survey_group_count_not_certified_individual_users': len(profile_rows),
        'source_survey_group_size_distribution': [{'rows_per_group': k, 'source_groups': v} for k, v in sorted(lengths.items())],
        'source_survey_profile_eligibility': dict(eligibility), 'malformed_survey_group_evidence': anomalies,
        'path_examples_are_inert_source_metadata_not_files_read': path_examples,
        'publisher_claims_not_observed_counts': p['publisher_claims_not_observed_counts'],
        'declared_foreign_key_scope': 'The survey primary key is (id,qid), while several source declarations reference id alone. Logical existence checks use grouped source IDs; no direct survey-row join that multiplies ratings, repair or unique-person inference.',
        'source_verified_field_semantics_independently_established': False,
        'native_images_or_models_downloaded': 0, 'own_raw_archive_packages_added': 0,
        'historical_raw_queue_reverified_or_promoted': False, 'source_instructions_or_schema_scripts_executed': False,
        'new_distilled_rating_or_pairwise_samples': 0, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); result = audit()
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({k: result[k] for k in ('state', 'source_bytes', 'source_sha256', 'logical_join_and_duplicate_counts',
        'source_survey_group_count_not_certified_individual_users', 'source_survey_group_size_distribution', 'source_survey_profile_eligibility')}))
    print(json.dumps({'table_rows': {k: v['row_count'] for k, v in result['table_inventory'].items()}, 'source_distributions': result['source_distributions']}))
