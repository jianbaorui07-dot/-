"""Bind two observed receipt formats to immutable source plans without filling absent fields."""
import hashlib
import json
from pathlib import Path

from distill_rico_annotation_metadata import digest, sha

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
QUALIFICATION = 'intake/discovery/20261031-google-fonts-knowledge-qualification.json'
QUALIFICATION_SHA = '66ccc9c477593f24ebcf2286f0c71a19051adeeaa2748028143e45dae46ccf2c'


def qualified_receipt(plan_path, plan, article, article_ref, source_path):
    """Return the original receipt/cache and a separate explicit identity binding."""
    plan_path = Path(plan_path)
    assert not plan_path.is_absolute() and str(plan_path).startswith('intake/discovery/')
    raw_plan = (ROOT / plan_path).read_bytes()
    assert json.loads(raw_plan) == plan
    assert source_path in (article['source_path'], article['source_body_path'])
    assert source_path.startswith('cc-by-sa/knowledge/modules/')
    article_rows = [json.loads(line) for line in (ROOT / article_ref['path']).read_bytes().splitlines()]
    original_article = next(row for row in article_rows if row['sample_id'] == article_ref['record_id'])
    assert original_article == article and digest(original_article) == article_ref['record_sha256']
    repo_field = 'source_repo' if 'source_repo' in plan else 'repo'
    revision_field = 'source_revision' if 'source_revision' in plan else 'revision'
    assert (plan[repo_field], plan[revision_field], plan['data_license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    assert (article['source_repo'], article['source_revision']) == ('google/fonts', REV)
    assert (plan['source_qualification'], plan['source_qualification_sha256']) == (QUALIFICATION, QUALIFICATION_SHA)
    assert sha((ROOT / QUALIFICATION).read_bytes()) == QUALIFICATION_SHA
    files = plan.get('source_files', plan.get('files', {}))
    original = files[source_path]
    identity_keys = ('repo', 'revision', 'data_license')
    present = {key: original[key] for key in identity_keys if key in original}
    if present:
        assert present == dict(repo='google/fonts', revision=REV, data_license='CC-BY-SA-4.0'), 'Partial or conflicting receipt identities are not reviewed'
        identity_scope = 'original_complete_receipt_identity_agrees_with_original_parent_plan_and_article'
    else:
        assert set(original) in ({'bytes', 'git_blob_sha', 'sha256', 'cache', 'already_verified_source_reused'}, {'bytes', 'git_blob_sha', 'sha256', 'cache', 'already_verified_source_reused', 'original_crlf_pairs'}), 'Unreviewed identity-absent receipt shape'
        assert type(original['already_verified_source_reused']) is bool
        identity_scope = 'all_three_receipt_identity_fields_originally_absent_bound_to_original_parent_plan_and_article'
    receipt = {**original, 'cache': original.get('cache', plan.get('cache'))}
    assert isinstance(receipt['cache'], str) and receipt['cache'].startswith('.collection-work/source-checks/')
    raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
    assert len(raw) == receipt['bytes'] and sha(raw) == receipt['sha256']
    assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == receipt['git_blob_sha']
    original_count = original.get('original_crlf_pairs')
    observed_count = raw.count(b'\r\n')
    if 'original_crlf_pairs' in original:
        assert type(original_count) is int and original_count >= 0 and original_count == observed_count
    binding = {'source_path': source_path, 'source_article_ref': article_ref,
               'original_source_plan': str(plan_path), 'original_source_plan_sha256': sha(raw_plan),
               'original_receipt_sha256': digest(original), 'original_receipt_identity_fields_present': present,
               'original_receipt_identity_fields_absent': [key for key in identity_keys if key not in original],
               'original_parent_plan_identity_fields': {repo_field: plan[repo_field], revision_field: plan[revision_field], 'data_license': plan['data_license']},
               'original_article_repository_revision': {'source_repo': article['source_repo'], 'source_revision': article['source_revision']},
               'explicit_original_data_qualification': QUALIFICATION, 'explicit_original_data_qualification_sha256': QUALIFICATION_SHA,
               'identity_binding_scope': identity_scope, 'original_crlf_pair_count_field_present': 'original_crlf_pairs' in original, 'original_crlf_pair_count_original': original_count, 'verified_source_CRLF_pairs': observed_count, 'source_line_endings_rewritten_or_absent_counter_filled': False, 'absent_receipt_fields_filled_or_renamed': False,
               'historical_reused_flag_promoted_to_current_download_or_process_evidence': False}
    return receipt, binding
