"""Independent profile reference/archived-member/small fixed-source reconstruction."""
import hashlib
import json
from pathlib import Path

from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import frozen, sha

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def caption_targets(specifications):
    assert 1 <= len(specifications) <= 16
    targets, fingerprint, manifests = {}, {}, {}
    def source(cache, row):
        raw = (cache / row['git_blob_sha']).read_bytes()
        assert len(raw) == row['bytes'] and sha(raw) == row['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == row['git_blob_sha']
    for name, spec in specifications.items():
        path = spec['source_manifest']
        assert sha((ROOT / path).read_bytes()) == spec['manifest_sha256']
        m, g = frozen(ROOT / path)
        assert (m['source_repo'], m['source_revision']) == ('google/fonts', REV)
        assert spec['review_state_before_current_PR'] == 'accepted_on_prior_main'
        assert spec['target_kind'] in ('accepted_formal_family_metadata_no_current_native_reverification', 'accepted_source_only_family_metadata')
        is_formal = spec['target_kind'] == 'accepted_formal_family_metadata_no_current_native_reverification'
        file = 'font-families.jsonl' if is_formal else 'family-profiles.jsonl'
        rows = [r for r in g[file] if r['name'] == name]
        assert len(rows) == 1
        row = rows[0]
        reference = ref(path, file, row, 'profile_id')
        assert reference == spec['profile_reference'] and row['glyph_coverage_independently_checked'] is False
        originals = {}
        receipt_sha = None
        cache = ROOT / spec['original_source_cache']
        if is_formal:
            assert m['summary']['font_family_profiles'] == 334
            raw = (cache / 'source-files.json').read_bytes()
            receipt_sha = sha(raw)
            assert receipt_sha == spec['original_source_receipts_sha256']
            receipts = json.loads(raw)
            for asset in [row['metadata_asset'], *row['license_assets']]:
                r = receipts[asset['source_path']]
                assert r['repo'] == 'google/fonts' and r['revision'] == REV and r['path'] == asset['source_path']
                assert r['bytes'] == asset['bytes'] == asset['source_bytes'] and r['sha256'] == asset['sha256'] == asset['source_sha256']
                assert r['historical_original_archive'] == asset['archive'] and r['historical_original_member'] == asset['member']
                assert r['small_source_bytes_match_original_archived_source_sha256'] is True and r['native_font_bytes_requested_or_recovered'] is False
                source(cache, r)
                originals[r['path']] = r['sha256']
        else:
            assert m['native_fonts_downloaded'] == m['formal_font_profiles_promoted'] == 0
            assert row['native_font_availability_rechecked'] is row['native_variant_or_visual_verification_performed'] is False
            for r in [row['metadata_reference'], row['family_notice_reference']]:
                assert r['repo'] == 'google/fonts' and r['revision'] == REV and m['inputs'][r['path']] == r['sha256']
                source(cache, r)
                originals[r['path']] = r['sha256']
        fingerprint[name] = {'target_kind': spec['target_kind'], 'manifest_sha256': spec['manifest_sha256'], 'profile_reference': reference,
                             'original_source_sha256': originals, 'original_source_receipts_sha256': receipt_sha,
                             'review_state_before_current_PR': 'accepted_on_prior_main', 'current_native_or_glyph_coverage_reverified': False}
        targets[name] = (row, reference, spec['target_kind'])
        manifests[path] = spec['manifest_sha256']
    return targets, fingerprint, manifests
