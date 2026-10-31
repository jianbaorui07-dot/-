#!/usr/bin/env python3
"""Independent SQLite row-stream, exact context-join and review artifact audit; offline."""
import argparse
import ast
import collections
import fcntl
import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = 'JD-P/simulacra-aesthetic-captions'
REVISION = '5b78f9eee45698ba8629fbaa461952952433553d'
DATABASE_SHA = 'da6fe7ca508982daf27b92d316d8dfa1e6b27e934f1b19495c6175d418f579d3'
BLOB = '8bc7c03cb88b28601d2f4f256ef4babed1c0b3a8'
COLUMNS = {'generations': ('id', 'sid', 'method', 'prompt', 'verified'), 'images': ('id', 'gid', 'idx'),
    'paths': ('iid', 'path'), 'ratings': ('sid', 'iid', 'rating', 'verified'),
    'survey': ('id', 'qid', 'rating'), 'upscales': ('iid', 'method')}
COMPLETE = 'complete_twenty_question_source_profile'
MALFORMED = 'incomplete_or_malformed_source_profile'
MISSING = 'missing_source_survey_group'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return sha(canonical(value).encode())


def same(actual, expected):
    # Canonical JSON comparison distinguishes bool/int and preserves empty/null values.
    assert canonical(actual) == canonical(expected), 'Typed original value or structure differs'


def original_row(table, row):
    rid, *values = row
    assert type(rid) is int and rid >= 0 and len(values) == len(COLUMNS[table])
    types = {None: 'null', int: 'integer', float: 'real', str: 'text'}
    kinds = {key: types[None if value is None else type(value)] for key, value in zip(COLUMNS[table], values)}
    original = dict(zip(COLUMNS[table], values))
    row_sha = digest([[key, kinds[key], value] for key, value in zip(COLUMNS[table], values)])
    return {'source_row_id': 'sac-original-row-' + digest([REPO, REVISION, DATABASE_SHA, table, rid, row_sha])[:24],
        'source_table': table, 'source_sqlite_rowid_original': rid, 'source_record_original': original,
        'source_storage_types': kinds, 'source_row_content_sha256': row_sha,
        'source_locator': {'database_sha256': DATABASE_SHA, 'table': table, 'sqlite_rowid': rid},
        'source_values_coerced_or_repaired': False}


def profile_status(rows):
    if not rows:
        return MISSING
    questions = [r[2] for r in rows]
    valid = len(rows) == 20 and all(type(q) is int for q in questions) and sorted(questions) == list(range(20))
    return COMPLETE if valid and all(type(r[3]) is int and 1 <= r[3] <= 10 for r in rows) else MALFORMED


def validate(output):
    output = output.resolve(); manifest_path = output / 'manifest.json'; m = json.loads(manifest_path.read_text())
    mf = str(manifest_path.relative_to(ROOT)); fp = m['input_fingerprint']; groups = collections.defaultdict(list)
    assert (m['source_repo'], m['source_revision'], m['source_database_sha256'], m['source_database_git_blob_sha'], m['license']) == (
        REPO, REVISION, DATABASE_SHA, BLOB, 'CC0-1.0')
    names = set()
    for e in m['outputs']:
        assert Path(e['path']).name == e['path'] and e['path'] not in names
        names.add(e['path']); raw = (output / e['path']).read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256']
        if e['path'].endswith('.jsonl'):
            assert len(raw) <= 1024**2 and raw.endswith(b'\n')
            rows = [json.loads(line) for line in raw.splitlines()]; assert len(rows) == e['records']
            groups[e['group']].extend(rows)
        else:
            assert e['path'] == 'SOURCE_LICENSE.md' and e['group'] == 'legal-text' and e['records'] is None
    assert {p.name for p in output.iterdir()} == names | {'manifest.json'}
    assert sum(p.stat().st_size for p in output.iterdir()) <= 8 * 1024**2
    pp = ROOT / m['plan']; assert sha(pp.read_bytes()) == fp['plan_sha256']; plan = json.loads(pp.read_text())
    assert plan['prior_manifests'] == fp['prior_manifests'] == {}, 'This independent validator audits the first pinned review slice'
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    for path, h in [('source_audit', 'source_audit_sha256'), ('source_independent_audit', 'source_independent_audit_sha256'),
                    ('source_already_qualified', 'source_qualification_sha256'), ('selection_script', 'selection_script_sha256')]:
        assert sha((ROOT / plan[path]).read_bytes()) == plan[h]
    same(fp['source_audit_sha256'], plan['source_audit_sha256']); same(fp['source_qualification_sha256'], plan['source_qualification_sha256'])
    source_plan = json.loads((ROOT / plan['source_collection_plan']).read_text())
    assert (source_plan['repo'], source_plan['revision'], source_plan['data_license']) == (REPO, REVISION, 'CC0-1.0')
    notice = (ROOT / source_plan['grant_cache'] / source_plan['grant_git_blob_sha']).read_bytes()
    assert sha(notice) == source_plan['grant_sha256'] and len(notice) == source_plan['grant_bytes']
    assert hashlib.sha1(b'blob ' + str(len(notice)).encode() + b'\0' + notice).hexdigest() == source_plan['grant_git_blob_sha']
    assert b'each user agreed to release all of their work with the bot: prompts, outputs,' in notice
    assert b'ratings, completely public domain under the [CC0 1.0 Universal Public Domain Dedication]' in notice
    legal = (output / 'SOURCE_LICENSE.md').read_bytes()
    assert sha(legal) == fp['legal_text_sha256'] == sha((ROOT / 'catalog/distilled/cooperhewitt/poster-metadata-001/SOURCE_LICENSE.md').read_bytes())
    assert b'CC0' in legal
    db = ROOT / plan['cache'] / BLOB
    assert db.stat().st_size == m['source_database_bytes'] == plan['source_bytes'] == 44748800
    strong = hashlib.sha256(); git = hashlib.sha1(b'blob 44748800\0')
    with db.open('rb') as f:
        while raw := f.read(1024**2):
            strong.update(raw); git.update(raw)
    assert strong.hexdigest() == plan['source_database_sha256'] == fp['source_database_sha256'] == DATABASE_SHA
    assert git.hexdigest() == BLOB
    con = sqlite3.connect(db.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
    con.enable_load_extension(False); con.execute('PRAGMA trusted_schema=OFF'); con.execute('PRAGMA query_only=ON')
    deadline = time.monotonic() + 30; con.set_progress_handler(lambda: int(time.monotonic() > deadline), 100000)
    profiles = collections.defaultdict(list)
    for row in con.execute('SELECT rowid,id,qid,rating FROM survey ORDER BY rowid'):
        profiles[row[1]].append(row)
    states = {sid: profile_status(rows) for sid, rows in profiles.items()}
    generations = {row[1]: row for row in con.execute('SELECT rowid,id,sid,method,prompt,verified FROM generations ORDER BY rowid')}
    images = {row[1]: row for row in con.execute('SELECT rowid,id,gid,idx FROM images ORDER BY rowid')}
    candidates = []; buckets = collections.defaultdict(list); categories = {}; natural = collections.Counter(); selected_ratings = []
    requested = set(plan['selected_original_rating_rowids'])
    for row in con.execute('SELECT rowid,sid,iid,rating,verified FROM ratings ORDER BY rowid'):
        rid, sid, iid, rating, verified = row; method = generations[images[iid][2]][3]
        category = {'generations.method_original': method, 'ratings.rating_original': rating,
            'ratings.verified_original_uninterpreted': verified, 'rater_survey_group_status': states.get(sid, MISSING)}
        key = canonical([[k, 'text' if type(v) is str else 'integer', v] for k, v in category.items()])
        categories[key] = category; natural[key] += 1; candidates.append((rid, key))
        if len(buckets[key]) < 4:
            buckets[key].append(rid)
        if rid in requested:
            selected_ratings.append(row)
    assert len(candidates) == 176939 and plan['maximum_sample_rows'] == 512 and plan['per_stratum'] == 4
    chosen = set(rid for bucket in buckets.values() for rid in bucket); assert len(chosen) <= 512
    for rid, _ in candidates:
        if len(chosen) >= 512:
            break
        chosen.add(rid)
    same(sorted(chosen), plan['selected_original_rating_rowids']); assert len(chosen) == len(requested) == 512
    assert sha(json.dumps(sorted(chosen), separators=(',', ':')).encode()) == plan['selection_sha256']
    selected_categories = collections.Counter(key for rid, key in candidates if rid in chosen)
    same([{'source_category_original': categories[k], 'natural_source_rating_rows': natural[k], 'selected_review_rows': selected_categories[k]}
          for k in sorted(categories)], plan['selection_source_strata'])
    image_ids = {r[2] for r in selected_ratings}; generation_ids = {images[i][2] for i in image_ids}
    survey_ids = {r[1] for r in selected_ratings} | {generations[gid][2] for gid in generation_ids}
    paths = collections.defaultdict(list)
    for row in con.execute('SELECT rowid,iid,path FROM paths ORDER BY rowid'):
        if row[1] in image_ids:
            paths[row[1]].append(row)
    upscales = [r for r in con.execute('SELECT rowid,iid,method FROM upscales ORDER BY rowid') if r[1] in image_ids]
    con.close()
    registry = {}
    for group, rows in groups.items():
        for row in rows:
            key = (group, row['sample_id']); assert key not in registry
            registry[key] = row
    def ref(group, row):
        return {'source_manifest': mf, 'group': group, 'sample_id': row['sample_id'], 'record_sha256': digest(row)}
    def resolve(reference, group):
        assert reference['group'] == group
        row = registry[(group, reference['sample_id'])]; same(reference, ref(group, row)); return row
    profile_by_sid = {r['source_survey_group_id_original']: r for r in groups['survey-contexts']}
    assert set(profile_by_sid) == survey_ids & profiles.keys() and len(profile_by_sid) == len(groups['survey-contexts'])
    for sid, r in profile_by_sid.items():
        rows = [original_row('survey', row) for row in profiles[sid]]
        same(r['source_survey_rows_original'], rows); assert r['source_group_status'] == states[sid]
        assert r['sample_id'] == 'sac-source-survey-context-' + digest([DATABASE_SHA, sid, [x['source_row_id'] for x in rows]])[:24]
        assert r['complete_twenty_question_metadata_context'] is (states[sid] == COMPLETE)
        assert all(r[k] is False for k in ('certified_unique_human_identity', 'sensitive_personal_attributes_inferred', 'source_rows_trimmed_filled_or_repaired'))
    def check_profile(reference, sid):
        if sid not in profiles:
            assert reference is None
        else:
            same(resolve(reference, 'survey-contexts'), profile_by_sid[sid])
    prompt_by_text = {r['decoded_source_prompt_original']: r for r in groups['original-prompts']}
    assert len(prompt_by_text) == len(groups['original-prompts'])
    assert set(prompt_by_text) == {generations[gid][4] for gid in generation_ids if generations[gid][4] is not None}
    for text, r in prompt_by_text.items():
        assert r['sample_id'] == 'sac-original-prompt-' + digest([DATABASE_SHA, sha(text.encode())])[:24]
        assert r['exact_decoded_text_sha256'] == sha(text.encode())
        assert all(r[k] is False for k in ('original_text_rewritten', 'source_prompt_instructions_executed', 'source_statement_is_independently_verified_aesthetic_knowledge'))
    gen_by_id = {r['source_generation_fields_original_except_prompt']['id']: r for r in groups['generation-contexts']}
    assert set(gen_by_id) == generation_ids and len(gen_by_id) == len(groups['generation-contexts']) and 0 in gen_by_id
    for gid, r in gen_by_id.items():
        row = generations[gid]; original = original_row('generations', row); sid = row[2]
        assert r['sample_id'] == 'sac-generation-context-' + original['source_row_id'].removeprefix('sac-original-row-')
        same(r['source_generation_fields_original_except_prompt'], {k: v for k, v in original['source_record_original'].items() if k != 'prompt'})
        same(r['source_row_locator'], original['source_locator']); same(r['source_storage_types'], original['source_storage_types'])
        assert r['source_row_content_sha256'] == original['source_row_content_sha256'] and r['source_prompt_null_value_original'] is None
        if row[4] is None:
            assert r['original_prompt_ref'] is None
        else:
            same(resolve(r['original_prompt_ref'], 'original-prompts'), prompt_by_text[row[4]])
        check_profile(r['generation_author_survey_context_ref'], sid)
        assert r['generation_author_survey_context_status'] == states.get(sid, MISSING) and r['generation_method_namespace'] == 'generations.method'
        assert all(r[k] is False for k in ('source_verified_flag_semantics_inferred', 'author_human_identity_independently_certified', 'source_instructions_executed'))
    image_by_id = {r['source_image_row_original']['source_record_original']['id']: r for r in groups['image-references']}
    assert set(image_by_id) == image_ids and len(image_by_id) == len(groups['image-references'])
    for iid, r in image_by_id.items():
        raw = original_row('images', images[iid]); pr = [original_row('paths', row) for row in paths[iid]]
        same(r['source_image_row_original'], raw); same(r['source_path_rows_original'], pr); assert pr
        assert r['sample_id'] == 'sac-image-reference-' + digest([raw['source_row_id'], [p['source_row_id'] for p in pr]])[:24]
        same(resolve(r['generation_context_ref'], 'generation-contexts'), gen_by_id[images[iid][2]])
        assert r['image_paths_are_inert_metadata'] is True
        assert all(r[k] is False for k in ('native_image_bytes_available', 'native_image_sha_or_pixels_verified', 'independent_design_identity_inferred'))
    ratings = groups['rating-observations']; assert len(ratings) == len(selected_ratings) == 512
    for r, source in zip(ratings, selected_ratings):
        rid, sid, iid, score, verified = source; gid = images[iid][2]; generation = generations[gid]
        raw = original_row('ratings', source); same(r['source_rating_row_original'], raw); assert r['sample_id'] == raw['source_row_id']
        same(resolve(r['image_reference'], 'image-references'), image_by_id[iid])
        same(resolve(r['generation_context_ref'], 'generation-contexts'), gen_by_id[gid]); check_profile(r['rater_survey_context_ref'], sid)
        assert r['rater_survey_context_status'] == states.get(sid, MISSING)
        assert r['generation_method_original'] == generation[3] and r['rater_and_generation_author_are_separate_source_roles'] is True
        assert r['source_score_is_integer_one_to_ten'] is (type(score) is int and 1 <= score <= 10)
        assert r['prompt_context_is_nonempty_original_text'] is (type(generation[4]) is str and generation[4] != '')
        assert r['personalized_survey_metadata_context_complete'] is (states.get(sid, MISSING) == COMPLETE)
        assert r['official_train_test_split_original'] is None
        assert all(r[k] is False for k in ('source_verified_flag_semantics_inferred', 'source_human_identity_independently_verified',
            'strict_pairwise_preference_derived', 'native_image_bytes_available_or_visual_training_ready',
            'source_values_replaced_with_latest_mean_or_majority', 'source_prompt_or_rating_instructions_executed'))
    assert len(groups['upscale-associations']) == len(upscales)
    for r, source in zip(groups['upscale-associations'], upscales):
        raw = original_row('upscales', source); same(r['source_upscale_row_original'], raw); assert r['sample_id'] == raw['source_row_id']
        same(resolve(r['image_reference'], 'image-references'), image_by_id[source[1]]); assert r['method_namespace'] == 'upscales.method'
        assert all(r[k] is False for k in ('chooser_identity_recorded_in_source_table', 'native_upscaled_output_bytes_available', 'converted_to_additional_rating_or_pairwise_preference'))
    definitions = [ast.literal_eval(n.value) for n in ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text()).body
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets)]
    assert len(definitions) == 1; expected_topics = []
    for prompt in groups['original-prompts']:
        for topic, label, pattern in definitions[0]:
            matches = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()}
                for h in re.finditer(pattern, prompt['decoded_source_prompt_original'], re.I)]
            if matches:
                expected_topics.append({'sample_id': 'sac-literal-topic-' + digest([prompt['sample_id'], topic, matches])[:24],
                    'original_prompt_ref': ref('original-prompts', prompt), 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_decoded_source_matches': matches, 'classification_is_independently_verified_semantics': False})
    same(groups['topic-index'], expected_topics)
    counts = {'selected_original_rating_rows': len(selected_ratings), 'new_original_rating_observation_samples': len(ratings),
        'new_distinct_exact_prompt_text_samples': len(prompt_by_text), 'new_source_generation_contexts': len(gen_by_id),
        'new_source_image_metadata_references': len(image_by_id), 'new_source_survey_group_contexts': len(profile_by_sid),
        'new_separate_source_upscale_associations': len(upscales), 'new_literal_prompt_topic_hits': len(expected_topics),
        'review_rater_survey_status_counts': dict(collections.Counter(states.get(r[1], MISSING) for r in selected_ratings)),
        'review_original_score_counts': dict(collections.Counter(str(r[3]) for r in selected_ratings))}
    same(m['counts'], counts); assert set(groups) == {'survey-contexts', 'original-prompts', 'generation-contexts', 'image-references', 'rating-observations', 'upscale-associations', 'topic-index'}
    assert m['source_total_rating_rows_observed_not_materialized'] == len(candidates) and m['review_source_strata'] == len(categories) == 100
    assert all(m[k] is False for k in ('review_is_random_or_population_representative', 'full_raw_database_or_table_mirror_in_git',
        'raw_archive_source_cursor_advanced', 'raw_material_counters_advanced', 'source_instructions_executed'))
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_source_candidates', 'new_native_image_originals_archived',
        'new_independent_designs', 'new_strict_pairwise_preference_relations', 'new_source_download_bytes'))
    assert m['model_training'] == 'not_performed'
    pair_scores = collections.defaultdict(set); pair_counts = collections.Counter()
    for _, sid, iid, score, verified in selected_ratings:
        pair_counts[(sid, iid)] += 1; pair_scores[(sid, iid)].add(score)
    return {'state': 'independent_full_source_selection_and_all_review_rows_contexts_join_types_hashes_verified',
        'manifest': mf, 'manifest_sha256': sha(manifest_path.read_bytes()), 'counts': counts,
        'full_source_rating_rows_streamed_for_selection': len(candidates), 'selection_source_strata': len(categories),
        'generation_zero_preserved': True, 'all_exact_image_path_and_generation_id_joins_verified': True,
        'rater_and_author_survey_roles_independently_verified': True, 'malformed_contexts_intact_missing_contexts_explicit': True,
        'duplicate_sid_iid_groups_in_review': sum(n > 1 for n in pair_counts.values()),
        'conflicting_score_sid_iid_groups_in_review': sum(len(scores) > 1 for scores in pair_scores.values()),
        'all_original_rating_rowids_and_uninterpreted_verified_flags_preserved': True,
        'all_prompt_originals_typed_source_records_and_record_refs_verified': True,
        'all_license_plan_script_source_part_sha_and_literal_topics_verified': True,
        'images_read_or_archive_cursors_promoted': False, 'source_network_calls': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--audit-output', type=Path); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output)
        if args.audit_output:
            raw = (json.dumps(result, indent=2) + '\n').encode()
            if args.audit_output.exists():
                assert args.audit_output.read_bytes() == raw, 'Preserve a different existing audit'
            else:
                args.audit_output.write_bytes(raw)
        print(json.dumps(result))
