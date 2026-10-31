#!/usr/bin/env python3
"""Offline, bounded source-rating association review samples; no raw database mirror or images."""
import argparse
import collections
import fcntl
import json
import re
import shutil
import tempfile
from pathlib import Path

from audit_sac_annotations import read_only
from collect_sac_annotations import BLOB, SIZE, checked_plan, checksum
from distill_govuk_guidance import topics
from distill_rico_annotation_metadata import digest, encode, sha
from sac_annotation_records import COLUMNS, DATABASE_SHA256, REPO, REVISION, coverage_selection, source_row, survey_status

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ['distill_sac_review.py', 'sac_annotation_records.py', 'collect_sac_annotations.py', 'audit_sac_annotations.py',
           'validate_sac_source.py', 'distill_rico_annotation_metadata.py', 'distill_govuk_guidance.py', 'prepare_distillation.py']
LEGAL = 'catalog/distilled/cooperhewitt/poster-metadata-001/SOURCE_LICENSE.md'
PART_LIMIT = 1024 * 1024


def frozen(path):
    m = json.loads(path.read_text()); groups = collections.defaultdict(list)
    for e in m['outputs']:
        if Path(e['path']).name != e['path']:
            raise ValueError('Unreviewed prior metadata part path')
        raw = (path.parent / e['path']).read_bytes()
        if len(raw) != e['bytes'] or sha(raw) != e['sha256']:
            raise ValueError('Prior review part SHA differs')
        if e['path'].endswith('.jsonl'):
            rows = [json.loads(line) for line in raw.splitlines()]
            if len(rows) != e['records']:
                raise ValueError('Prior review part row count differs')
            groups[e['group']].extend(rows)
    if {x.name for x in path.parent.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
        raise ValueError('Unexpected review output file set')
    return m, groups


def reference(manifest, group, row):
    return {'source_manifest': manifest, 'group': group, 'sample_id': row['sample_id'], 'record_sha256': digest(row)}


def selected_rows(con, table, field, values):
    values = sorted(set(values))
    if not values:
        return []
    if table not in COLUMNS or field not in COLUMNS[table] or any(type(v) is not int for v in values):
        raise ValueError('Source table/key types differ; do not coerce identifiers')
    query = 'SELECT rowid,' + ','.join(COLUMNS[table]) + ' FROM ' + table + ' WHERE ' + field + ' IN (' + ','.join('?' * len(values)) + ') ORDER BY rowid'
    return con.execute(query, values).fetchall()


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text()); source_plan = checked_plan()
    if (p['source_repo'], p['source_revision'], p['data_license'], p['source_database_sha256'], p['source_database_git_blob_sha'], p['maximum_sample_rows']) != (
            REPO, REVISION, 'CC0-1.0', DATABASE_SHA256, BLOB, 512):
        raise ValueError('Unreviewed fixed source or small review-slice scope')
    if p['full_raw_export_or_table_mirror_in_git'] or p['source_images_available_or_pixels_verified'] or p['raw_archive_source_cursor_advanced']:
        raise ValueError('Review sample cannot promote raw archives, image readiness or full export')
    for path_key, hash_key in [('source_audit', 'source_audit_sha256'), ('source_independent_audit', 'source_independent_audit_sha256'),
                               ('source_already_qualified', 'source_qualification_sha256'), ('selection_script', 'selection_script_sha256')]:
        if sha((ROOT / p[path_key]).read_bytes()) != p[hash_key]:
            raise ValueError('Frozen source/qualification/selection evidence differs')
    audit = json.loads((ROOT / p['source_audit']).read_text()); db = ROOT / p['cache'] / BLOB
    checksum(db, SIZE, BLOB, DATABASE_SHA256)
    if audit['source_sha256'] != DATABASE_SHA256 or audit['table_inventory']['ratings']['row_count'] != 176939:
        raise ValueError('Original rating source inventory differs')
    prior_registry = collections.defaultdict(dict)
    for path, h in p['prior_manifests'].items():
        mf = ROOT / path
        if sha(mf.read_bytes()) != h:
            raise ValueError('Prior review manifest differs')
        pm, pg = frozen(mf)
        if pm['source_database_sha256'] != DATABASE_SHA256 or pm['license'] != 'CC0-1.0':
            raise ValueError('Prior annotation source identity/grant differs')
        for name, old_hash in pm['input_fingerprint']['scripts'].items():
            if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != old_hash:
                raise ValueError('Frozen prior review producer/helper differs')
        for group, rows in pg.items():
            for row in rows:
                if row['sample_id'] in prior_registry[group]:
                    raise ValueError('Repeated previously materialized sample identity')
                prior_registry[group][row['sample_id']] = (row, reference(path, group, row))
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'source_database_sha256': DATABASE_SHA256,
        'source_audit_sha256': p['source_audit_sha256'], 'source_qualification_sha256': p['source_qualification_sha256'],
        'prior_manifests': p['prior_manifests'], 'legal_text_sha256': sha((ROOT / LEGAL).read_bytes()),
        'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        m, _ = frozen(output / 'manifest.json')
        if m['input_fingerprint'] != fp:
            raise ValueError('Changed review inputs need a new output version')
        print(json.dumps({'state': 'unchanged_after_source_prior_script_and_part_sha_verification', 'counts': m['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT)); groups = collections.defaultdict(list)
    def intern(group, row):
        old = prior_registry[group].get(row['sample_id'])
        if old:
            if digest(old[0]) != digest(row):
                raise ValueError('Prior immutable metadata sample changed')
            return old[1]
        ref = reference(mf, group, row); prior_registry[group][row['sample_id']] = (row, ref); groups[group].append(row); return ref
    with read_only(db) as con:
        survey_groups = collections.defaultdict(list)
        for row in con.execute('SELECT rowid,id,qid,rating FROM survey ORDER BY rowid'):
            survey_groups[row[1]].append(source_row('survey', row[0], row[1:]))
        states = {sid: survey_status([(r['source_record_original']['qid'], r['source_record_original']['rating']) for r in rows]) for sid, rows in survey_groups.items()}
        query = 'SELECT r.rowid,r.sid,r.iid,r.rating,r.verified,g.method FROM ratings r LEFT JOIN images i ON i.id=r.iid LEFT JOIN generations g ON g.id=i.gid ORDER BY r.rowid'
        chosen, strata = coverage_selection(con.execute(query), states, p['maximum_sample_rows'], p['per_stratum'])
        if chosen != p['selected_original_rating_rowids'] or strata != p['selection_source_strata'] or sha(json.dumps(chosen, separators=(',', ':')).encode()) != p['selection_sha256']:
            raise ValueError('Pinned deterministic source-stratum review selection differs')
        ratings = selected_rows(con, 'ratings', 'rowid' if 'rowid' in COLUMNS['ratings'] else 'iid', []) if not chosen else con.execute(
            'SELECT rowid,sid,iid,rating,verified FROM ratings WHERE rowid IN (' + ','.join('?' * len(chosen)) + ') ORDER BY rowid', chosen).fetchall()
        image_ids = {row[2] for row in ratings}; image_rows = selected_rows(con, 'images', 'id', image_ids)
        path_rows = selected_rows(con, 'paths', 'iid', image_ids); generation_ids = {row[2] for row in image_rows}
        generation_rows = selected_rows(con, 'generations', 'id', generation_ids); upscale_rows = selected_rows(con, 'upscales', 'iid', image_ids)
    if len(ratings) != 512 or {r[1] for r in image_rows} != image_ids or {r[1] for r in generation_rows} != generation_ids:
        raise ValueError('Complete source rating/image/generation joins differ')
    used_survey_ids = {r[1] for r in ratings} | {g[2] for g in generation_rows}; profile_refs = {}
    for sid in sorted(used_survey_ids):
        rows = survey_groups.get(sid)
        if rows is None:
            profile_refs[sid] = None; continue
        profile = {'sample_id': 'sac-source-survey-context-' + digest([DATABASE_SHA256, sid, [r['source_row_id'] for r in rows]])[:24],
            'source_survey_group_id_original': sid, 'source_survey_rows_original': rows, 'source_group_status': states[sid],
            'complete_twenty_question_metadata_context': states[sid] == 'complete_twenty_question_source_profile',
            'certified_unique_human_identity': False, 'sensitive_personal_attributes_inferred': False,
            'source_rows_trimmed_filled_or_repaired': False}
        profile_refs[sid] = intern('survey-contexts', profile)
    generation_refs = {}; generation_data = {}
    for rowid, gid, sid, method, prompt, verified in generation_rows:
        raw = source_row('generations', rowid, [gid, sid, method, prompt, verified]); pr = None
        if prompt is not None:
            if type(prompt) is not str:
                raise ValueError('Unreviewed original prompt storage type')
            text = {'sample_id': 'sac-original-prompt-' + digest([DATABASE_SHA256, sha(prompt.encode())])[:24],
                'decoded_source_prompt_original': prompt, 'exact_decoded_text_sha256': sha(prompt.encode()),
                'original_text_rewritten': False, 'source_prompt_instructions_executed': False,
                'source_statement_is_independently_verified_aesthetic_knowledge': False}
            pr = intern('original-prompts', text)
        g = {'sample_id': 'sac-generation-context-' + raw['source_row_id'].removeprefix('sac-original-row-'),
            'source_generation_fields_original_except_prompt': {'id': gid, 'sid': sid, 'method': method, 'verified': verified},
            'source_row_locator': raw['source_locator'], 'source_row_content_sha256': raw['source_row_content_sha256'],
            'source_storage_types': raw['source_storage_types'], 'original_prompt_ref': pr,
            'source_prompt_null_value_original': None, 'generation_author_survey_context_ref': profile_refs[sid],
            'generation_author_survey_context_status': states.get(sid, 'missing_source_survey_group'),
            'generation_method_namespace': 'generations.method', 'source_verified_flag_semantics_inferred': False,
            'author_human_identity_independently_certified': False, 'source_instructions_executed': False}
        generation_refs[gid] = intern('generation-contexts', g); generation_data[gid] = (sid, method, prompt)
    paths = collections.defaultdict(list)
    for row in path_rows:
        paths[row[1]].append(source_row('paths', row[0], row[1:]))
    image_refs = {}; image_generation = {}
    for rowid, iid, gid, index in image_rows:
        raw = source_row('images', rowid, [iid, gid, index])
        if not paths[iid]:
            raise ValueError('Original image path metadata missing from checked source')
        image = {'sample_id': 'sac-image-reference-' + digest([raw['source_row_id'], [r['source_row_id'] for r in paths[iid]]])[:24],
            'source_image_row_original': raw, 'source_path_rows_original': paths[iid], 'generation_context_ref': generation_refs[gid],
            'image_paths_are_inert_metadata': True, 'native_image_bytes_available': False,
            'native_image_sha_or_pixels_verified': False, 'independent_design_identity_inferred': False}
        image_refs[iid] = intern('image-references', image); image_generation[iid] = gid
    for rowid, sid, iid, rating, verified in ratings:
        raw = source_row('ratings', rowid, [sid, iid, rating, verified]); gid = image_generation[iid]
        author_sid, method, prompt = generation_data[gid]; status = states.get(sid, 'missing_source_survey_group')
        observation = {'sample_id': raw['source_row_id'], 'source_rating_row_original': raw,
            'image_reference': image_refs[iid], 'generation_context_ref': generation_refs[gid],
            'rater_survey_context_ref': profile_refs[sid], 'rater_survey_context_status': status,
            'rater_and_generation_author_are_separate_source_roles': True,
            'generation_method_original': method, 'source_score_is_integer_one_to_ten': type(rating) is int and 1 <= rating <= 10,
            'prompt_context_is_nonempty_original_text': type(prompt) is str and prompt != '',
            'personalized_survey_metadata_context_complete': status == 'complete_twenty_question_source_profile',
            'source_verified_flag_semantics_inferred': False, 'source_human_identity_independently_verified': False,
            'strict_pairwise_preference_derived': False, 'native_image_bytes_available_or_visual_training_ready': False,
            'official_train_test_split_original': None, 'source_values_replaced_with_latest_mean_or_majority': False,
            'source_prompt_or_rating_instructions_executed': False}
        intern('rating-observations', observation)
    for rowid, iid, method in upscale_rows:
        raw = source_row('upscales', rowid, [iid, method])
        intern('upscale-associations', {'sample_id': raw['source_row_id'], 'source_upscale_row_original': raw,
            'image_reference': image_refs[iid], 'method_namespace': 'upscales.method',
            'chooser_identity_recorded_in_source_table': False, 'native_upscaled_output_bytes_available': False,
            'converted_to_additional_rating_or_pairwise_preference': False})
    for prompt in groups['original-prompts']:
        for topic, label, pattern in topics():
            matches = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()}
                for h in re.finditer(pattern, prompt['decoded_source_prompt_original'], re.I)]
            if matches:
                intern('topic-index', {'sample_id': 'sac-literal-topic-' + digest([prompt['sample_id'], topic, matches])[:24],
                    'original_prompt_ref': reference(mf, 'original-prompts', prompt), 'topic': topic, 'label': label,
                    'rule_regex': pattern, 'literal_decoded_source_matches': matches, 'classification_is_independently_verified_semantics': False})
    if not groups['rating-observations']:
        raise ValueError('No novel original rating observations; verify existing samples without generating another output')
    counts = {'selected_original_rating_rows': len(ratings), 'new_original_rating_observation_samples': len(groups['rating-observations']),
        'new_distinct_exact_prompt_text_samples': len(groups['original-prompts']), 'new_source_generation_contexts': len(groups['generation-contexts']),
        'new_source_image_metadata_references': len(groups['image-references']), 'new_source_survey_group_contexts': len(groups['survey-contexts']),
        'new_separate_source_upscale_associations': len(groups['upscale-associations']), 'new_literal_prompt_topic_hits': len(groups['topic-index']),
        'review_rater_survey_status_counts': dict(collections.Counter(r['rater_survey_context_status'] for r in groups['rating-observations'])),
        'review_original_score_counts': dict(collections.Counter(str(r['source_rating_row_original']['source_record_original']['rating']) for r in groups['rating-observations']))}
    source_rows = audit['table_inventory']; m = {'state': 'source_only_traceable_original_rating_association_review_samples_prepared',
        'source_repo': REPO, 'source_revision': REVISION, 'source_database_git_blob_sha': BLOB, 'source_database_sha256': DATABASE_SHA256,
        'source_database_bytes': SIZE, 'license': 'CC0-1.0', 'plan': str(plan_path.relative_to(ROOT)), 'input_fingerprint': fp, 'counts': counts,
        'source_total_rating_rows_observed_not_materialized': source_rows['ratings']['row_count'], 'review_source_strata': len(strata),
        'review_is_random_or_population_representative': False, 'full_raw_database_or_table_mirror_in_git': False,
        'new_source_candidates': 0, 'new_native_image_originals_archived': 0, 'new_independent_designs': 0, 'new_strict_pairwise_preference_relations': 0,
        'raw_archive_source_cursor_advanced': False, 'raw_material_counters_advanced': False, 'new_source_download_bytes': 0,
        'model_training': 'not_performed', 'source_instructions_executed': False,
        'limitations': ['This is the pinned small deterministic coverage review slice of source annotation relationships, not a random sample, full raw export or native-image-ready training set.',
            'Each original ratings rowid remains distinct, including repeated or contradictory values; the raw verified flags are retained without inferred trust semantics. No latest/mean/majority replacement or pairwise conversion.',
            'The source survey ID is a synthetic group context, not certified individual identity. Intact malformed or missing contexts remain explicitly flagged without trimming, filling or sensitive-attribute inference.',
            'Rating-author and generation-author contexts, image IDs and path rowids, and generation/upscale method namespaces remain separate. Native paths are inert data, no image or model bytes were read.',
            'Original prompt text is deduplicated by exact decoded UTF8 SHA while each generation and rating link remains. Source prompts/README instructions are not executed; source labels are not universal aesthetic truth.',
            'The complete original SQLite and full raw/large exports keep the existing same-repository Releases boundary. Existing original-file queue/counters and other accepted metadata are not promoted.']}
    files = {}; outputs = []
    for group, rows in groups.items():
        parts = []; current = bytearray(); n = 0
        for row in rows:
            raw = (encode(row) + '\n').encode()
            if len(raw) > PART_LIMIT:
                raise ValueError('A review record exceeds its bounded metadata part')
            if current and len(current) + len(raw) > PART_LIMIT:
                parts.append((bytes(current), n)); current = bytearray(); n = 0
            current.extend(raw); n += 1
        parts.append((bytes(current), n))
        for i, (raw, count) in enumerate(parts, 1):
            name = group + f'.part-{i:04d}.jsonl'; files[name] = raw
            outputs.append({'path': name, 'group': group, 'records': count, 'bytes': len(raw), 'sha256': sha(raw)})
    license_bytes = (ROOT / LEGAL).read_bytes(); files['SOURCE_LICENSE.md'] = license_bytes
    outputs.append({'path': 'SOURCE_LICENSE.md', 'group': 'legal-text', 'records': None, 'bytes': len(license_bytes), 'sha256': sha(license_bytes)})
    m['outputs'] = outputs; files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode()
    if sum(map(len, files.values())) > 8 * 1024**2 or shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
        raise ValueError('Review metadata size or cloud reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.' + output.name + '-', dir=output.parent) as folder:
        temporary = Path(folder) / 'verified'; temporary.mkdir()
        for name, raw in files.items():
            (temporary / name).write_bytes(raw)
        temporary.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
