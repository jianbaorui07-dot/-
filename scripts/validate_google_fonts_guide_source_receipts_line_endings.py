"""Independently qualify original receipt absences against pinned parent/article provenance."""
import hashlib
import json
from pathlib import Path

from validate_uswds_font_metadata import digest, sha

ROOT = Path(__file__).resolve().parents[1]
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
QUALIFICATION = 'intake/discovery/20261031-google-fonts-knowledge-qualification.json'
QUALIFICATION_SHA = '66ccc9c477593f24ebcf2286f0c71a19051adeeaa2748028143e45dae46ccf2c'


def original_receipt_binding(plan_path, plan, article, article_ref, source_path):
    plan_path = Path(plan_path)
    assert not plan_path.is_absolute() and str(plan_path).startswith('intake/discovery/')
    source_plan_bytes = (ROOT / plan_path).read_bytes()
    assert json.loads(source_plan_bytes) == plan
    assert source_path.startswith('cc-by-sa/knowledge/modules/') and source_path in {article['source_path'], article['source_body_path']}
    candidates = [json.loads(line) for line in (ROOT / article_ref['path']).read_bytes().splitlines()]
    actual = next(row for row in candidates if row['sample_id'] == article_ref['record_id'])
    assert article == actual and digest(actual) == article_ref['record_sha256']
    repo_key = next(key for key in ('source_repo', 'repo') if key in plan)
    revision_key = next(key for key in ('source_revision', 'revision') if key in plan)
    assert plan[repo_key] == article['source_repo'] == 'google/fonts'
    assert plan[revision_key] == article['source_revision'] == REVISION
    assert plan['data_license'] == 'CC-BY-SA-4.0'
    assert plan['source_qualification'] == QUALIFICATION
    assert sha((ROOT / QUALIFICATION).read_bytes()) == plan['source_qualification_sha256'] == QUALIFICATION_SHA
    source_files = plan['source_files'] if 'source_files' in plan else plan['files']
    raw_receipt = source_files[source_path]
    present = {key: raw_receipt[key] for key in ('repo', 'revision', 'data_license') if key in raw_receipt}
    absent = [key for key in ('repo', 'revision', 'data_license') if key not in raw_receipt]
    if len(absent) == 0:
        assert present['repo'] == 'google/fonts' and present['revision'] == REVISION and present['data_license'] == 'CC-BY-SA-4.0'
        scope = 'original_complete_receipt_identity_agrees_with_original_parent_plan_and_article'
    else:
        assert absent == ['repo', 'revision', 'data_license']
        assert set(raw_receipt) in ({'bytes', 'git_blob_sha', 'sha256', 'cache', 'already_verified_source_reused'}, {'bytes', 'git_blob_sha', 'sha256', 'cache', 'already_verified_source_reused', 'original_crlf_pairs'})
        assert type(raw_receipt['already_verified_source_reused']) is bool
        scope = 'all_three_receipt_identity_fields_originally_absent_bound_to_original_parent_plan_and_article'
    cache = raw_receipt['cache'] if 'cache' in raw_receipt else plan.get('cache')
    assert isinstance(cache, str) and cache.startswith('.collection-work/source-checks/')
    result_receipt = dict(raw_receipt)
    result_receipt['cache'] = cache
    original_bytes = (ROOT / cache / raw_receipt['git_blob_sha']).read_bytes()
    assert sha(original_bytes) == raw_receipt['sha256'] and len(original_bytes) == raw_receipt['bytes']
    assert hashlib.sha1(b'blob ' + str(len(original_bytes)).encode() + b'\0' + original_bytes).hexdigest() == raw_receipt['git_blob_sha']
    declared_count = raw_receipt['original_crlf_pairs'] if 'original_crlf_pairs' in raw_receipt else None
    actual_count = sum(1 for index in range(len(original_bytes)-1) if original_bytes[index:index+2] == b'\r\n')
    if 'original_crlf_pairs' in raw_receipt:
        assert type(declared_count) is int and declared_count >= 0 and declared_count == actual_count
    return result_receipt, {
        'source_path': source_path, 'source_article_ref': article_ref,
        'original_source_plan': str(plan_path), 'original_source_plan_sha256': sha(source_plan_bytes),
        'original_receipt_sha256': digest(raw_receipt), 'original_receipt_identity_fields_present': present,
        'original_receipt_identity_fields_absent': absent,
        'original_parent_plan_identity_fields': {repo_key: plan[repo_key], revision_key: plan[revision_key], 'data_license': plan['data_license']},
        'original_article_repository_revision': {'source_repo': article['source_repo'], 'source_revision': article['source_revision']},
        'explicit_original_data_qualification': QUALIFICATION, 'explicit_original_data_qualification_sha256': QUALIFICATION_SHA,
        'identity_binding_scope': scope, 'original_crlf_pair_count_field_present': 'original_crlf_pairs' in raw_receipt, 'original_crlf_pair_count_original': declared_count, 'verified_source_CRLF_pairs': actual_count, 'source_line_endings_rewritten_or_absent_counter_filled': False, 'absent_receipt_fields_filled_or_renamed': False,
        'historical_reused_flag_promoted_to_current_download_or_process_evidence': False}
