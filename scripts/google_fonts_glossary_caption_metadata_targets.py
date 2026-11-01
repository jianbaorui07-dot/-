"""Verify accepted literal-name caption targets without native/font-version inference."""
import json
from pathlib import Path

from build_google_fonts_source_profile_links import checked
from collect_source_font_metadata import checked as checked_source
from distill_rico_annotation_metadata import sha
from google_fonts_knowledge_source import source_ref

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def caption_targets(specifications):
    if not 1 <= len(specifications) <= 16:
        raise ValueError('Unreviewed target registry size')
    result, fingerprint, manifests = {}, {}, {}
    for name, spec in specifications.items():
        path = spec['source_manifest']
        manifest, groups = checked(ROOT / path, spec['manifest_sha256'])
        assert (manifest['source_repo'], manifest['source_revision']) == ('google/fonts', REV)
        assert spec['review_state_before_current_PR'] == 'accepted_on_prior_main'
        formal = spec['target_kind'] == 'accepted_formal_family_metadata_no_current_native_reverification'
        assert formal or spec['target_kind'] == 'accepted_source_only_family_metadata'
        file = 'font-families.jsonl' if formal else 'family-profiles.jsonl'
        candidates = [r for r in groups[file] if r['name'] == name]
        assert len(candidates) == 1
        profile = candidates[0]
        rr = source_ref(path, file, profile, 'profile_id')
        assert rr == spec['profile_reference'] and profile['glyph_coverage_independently_checked'] is False
        originals = {}
        receipt_sha = None
        if formal:
            assert manifest['summary']['font_family_profiles'] == 334
            cache = ROOT / spec['original_source_cache']
            receipt = cache / 'source-files.json'
            receipts = json.loads(receipt.read_bytes())
            receipt_sha = sha(receipt.read_bytes())
            assert receipt_sha == spec['original_source_receipts_sha256']
            for asset in [profile['metadata_asset'], *profile['license_assets']]:
                row = receipts[asset['source_path']]
                assert (row['repo'], row['revision'], row['path']) == ('google/fonts', REV, asset['source_path'])
                assert (row['bytes'], row['sha256']) == (asset['source_bytes'], asset['source_sha256']) == (asset['bytes'], asset['sha256'])
                assert row['historical_original_archive'] == asset['archive'] and row['historical_original_member'] == asset['member']
                assert row['small_source_bytes_match_original_archived_source_sha256'] is True and row['native_font_bytes_requested_or_recovered'] is False
                checked_source((cache / row['git_blob_sha']).read_bytes(), row)
                originals[row['path']] = row['sha256']
        else:
            assert manifest['native_fonts_downloaded'] == manifest['formal_font_profiles_promoted'] == 0
            assert profile['native_font_availability_rechecked'] is profile['native_variant_or_visual_verification_performed'] is False
            for row in [profile['metadata_reference'], profile['family_notice_reference']]:
                assert (row['repo'], row['revision']) == ('google/fonts', REV) and manifest['inputs'][row['path']] == row['sha256']
                checked_source((ROOT / spec['original_source_cache'] / row['git_blob_sha']).read_bytes(), row)
                originals[row['path']] = row['sha256']
        fingerprint[name] = {'target_kind': spec['target_kind'], 'manifest_sha256': spec['manifest_sha256'], 'profile_reference': rr,
                             'original_source_sha256': originals, 'original_source_receipts_sha256': receipt_sha,
                             'review_state_before_current_PR': 'accepted_on_prior_main', 'current_native_or_glyph_coverage_reverified': False}
        result[name] = (profile, rr, spec['target_kind'])
        manifests[path] = spec['manifest_sha256']
    return result, fingerprint, manifests
