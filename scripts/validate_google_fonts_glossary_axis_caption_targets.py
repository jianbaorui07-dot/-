"""Independent exact source-only targets and accepted-prefix/same-PR validation boundaries."""
import hashlib
import json
from pathlib import Path

from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import frozen, sha

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def caption_targets(specifications, accepted_source_only_manifests):
    assert 1 <= len(specifications) <= 16
    assert list(accepted_source_only_manifests) == [f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1, len(accepted_source_only_manifests) + 1)]
    for path, value in accepted_source_only_manifests.items():
        assert sha((ROOT / path).read_bytes()) == value
        frozen(ROOT / path)
    targets, fingerprints, manifests = {}, {}, {}
    for name, spec in specifications.items():
        path = spec['source_manifest']; assert sha((ROOT / path).read_bytes()) == spec['manifest_sha256']; m, g = frozen(ROOT / path)
        assert m['source_repo'] == 'google/fonts' and m['source_revision'] == REV and m['native_fonts_downloaded'] == m['formal_font_profiles_promoted'] == 0
        rows = [r for r in g['family-profiles.jsonl'] if r['name'] == name]; assert len(rows) == 1
        row = rows[0]; rr = ref(path, 'family-profiles.jsonl', row, 'profile_id'); assert rr == spec['profile_reference'] and row['license'] == 'OFL'
        assert row['native_font_availability_rechecked'] is row['native_variant_or_visual_verification_performed'] is row['glyph_coverage_independently_checked'] is False
        originals = {}
        for source in (row['metadata_reference'], row['family_notice_reference']):
            assert source['repo'] == 'google/fonts' and source['revision'] == REV and m['inputs'][source['path']] == source['sha256']
            raw = (ROOT / spec['original_source_cache'] / source['git_blob_sha']).read_bytes()
            assert len(raw) == source['bytes'] and hashlib.sha256(raw).hexdigest() == source['sha256']
            assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == source['git_blob_sha']; originals[source['path']] = source['sha256']
        state = spec['review_state_before_current_PR']; audit = spec.get('independent_validation'); audit_sha = spec.get('independent_validation_sha256')
        if state == 'accepted_on_prior_main':
            assert accepted_source_only_manifests[path] == spec['manifest_sha256']
        else:
            assert state == 'new_source_only_metadata_independently_validated_for_same_current_PR' and path not in accepted_source_only_manifests
            assert m['prior_source_only_manifest_sha256'] == accepted_source_only_manifests
            assert sha((ROOT / audit).read_bytes()) == audit_sha; proof = json.loads((ROOT / audit).read_bytes())
            assert proof['state'] == 'independent_source_only_profile_literal_metadata_notice_provenance_and_empty_design_link_scope_verified'
            assert proof['manifest'] == path and proof['manifest_sha256'] == spec['manifest_sha256']
            assert proof['new_design_source_links'] == proof['native_fonts_downloaded'] == proof['formal_font_profiles_promoted'] == 0
            assert sha((ROOT / 'scripts/validate_source_font_metadata_batch.py').read_bytes()) == proof['validator_sha256']
        fingerprints[name] = {'manifest_sha256': spec['manifest_sha256'], 'profile_reference': rr, 'original_source_sha256': originals,
                              'review_state_before_current_PR': state, 'independent_validation': audit, 'independent_validation_sha256': audit_sha,
                              'native_axis_defaults_or_visual_identity_reverified': False}
        targets[name] = (row, rr, state); manifests[path] = spec['manifest_sha256']
    return targets, fingerprints, manifests
