"""Exact caption targets preserve prior-main versus ordered, independently validated same-review batches."""
import json
from pathlib import Path

from build_google_fonts_source_profile_links import checked
from collect_source_font_metadata import checked as checked_source
from distill_rico_annotation_metadata import sha
from google_fonts_knowledge_source import source_ref

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def caption_targets(specifications, accepted_source_only_manifests):
    assert 1 <= len(specifications) <= 16
    assert list(accepted_source_only_manifests) == [f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1, len(accepted_source_only_manifests) + 1)]
    for path, value in accepted_source_only_manifests.items():
        checked(ROOT / path, value)
    # Current-review predecessors form an independently validated chain, never prior-main acceptance.
    staged = {}
    for spec in specifications.values():
        if spec['review_state_before_current_PR'] == 'new_source_only_metadata_independently_validated_for_same_current_PR':
            path = spec['source_manifest']
            if path in staged:
                assert all(staged[path][key] == spec[key] for key in ('manifest_sha256', 'independent_validation', 'independent_validation_sha256'))
            else:
                staged[path] = spec
    # Family-specific profile/cache refs may differ within one batch; only batch proof fields must match.
    current = dict(accepted_source_only_manifests); ancestors = {}
    for path in sorted(staged):
        spec = staged[path]
        assert path == f'catalog/distilled/font-knowledge/source-only-batch-{len(current) + 1:03d}/manifest.json'
        manifest, _ = checked(ROOT / path, spec['manifest_sha256'])
        assert manifest['prior_source_only_manifest_sha256'] == current
        proof_path = ROOT / spec['independent_validation']
        assert sha(proof_path.read_bytes()) == spec['independent_validation_sha256']
        proof = json.loads(proof_path.read_bytes())
        assert proof['state'] == 'independent_source_only_profile_literal_metadata_notice_provenance_and_empty_design_link_scope_verified'
        assert proof['manifest'] == path and proof['manifest_sha256'] == spec['manifest_sha256']
        assert proof['new_design_source_links'] == proof['native_fonts_downloaded'] == proof['formal_font_profiles_promoted'] == 0
        assert proof['validator_sha256'] == sha((ROOT / 'scripts/validate_source_font_metadata_batch.py').read_bytes())
        ancestors[path] = dict(current); current[path] = spec['manifest_sha256']
    targets, fingerprints, manifests = {}, {}, {}
    for name, spec in specifications.items():
        path = spec['source_manifest']; m, g = checked(ROOT / path, spec['manifest_sha256'])
        assert (m['source_repo'], m['source_revision'], m['native_fonts_downloaded'], m['formal_font_profiles_promoted']) == ('google/fonts', REV, 0, 0)
        rows = [r for r in g['family-profiles.jsonl'] if r['name'] == name]; assert len(rows) == 1
        row = rows[0]; rr = source_ref(path, 'family-profiles.jsonl', row, 'profile_id'); assert rr == spec['profile_reference']
        assert row['license'] == 'OFL'
        assert row['native_font_availability_rechecked'] is row['native_variant_or_visual_verification_performed'] is row['glyph_coverage_independently_checked'] is False
        originals = {}
        for source in [row['metadata_reference'], row['family_notice_reference']]:
            assert (source['repo'], source['revision']) == ('google/fonts', REV) and m['inputs'][source['path']] == source['sha256']
            checked_source((ROOT / spec['original_source_cache'] / source['git_blob_sha']).read_bytes(), source); originals[source['path']] = source['sha256']
        state = spec['review_state_before_current_PR']; audit = spec.get('independent_validation'); audit_sha = spec.get('independent_validation_sha256')
        assert state in ('accepted_on_prior_main', 'new_source_only_metadata_independently_validated_for_same_current_PR')
        if state == 'accepted_on_prior_main':
            assert accepted_source_only_manifests[path] == spec['manifest_sha256']
        else:
            assert path not in accepted_source_only_manifests and m['prior_source_only_manifest_sha256'] == ancestors[path]
            assert audit and sha((ROOT / audit).read_bytes()) == audit_sha
            proof = json.loads((ROOT / audit).read_bytes())
            assert proof['state'] == 'independent_source_only_profile_literal_metadata_notice_provenance_and_empty_design_link_scope_verified'
            assert proof['manifest'] == path and proof['manifest_sha256'] == spec['manifest_sha256']
            assert proof['native_fonts_downloaded'] == proof['formal_font_profiles_promoted'] == proof['new_design_source_links'] == 0
            assert sha((ROOT / 'scripts/validate_source_font_metadata_batch.py').read_bytes()) == proof['validator_sha256']
        fingerprints[name] = {'manifest_sha256': spec['manifest_sha256'], 'profile_reference': rr, 'original_source_sha256': originals,
                              'review_state_before_current_PR': state, 'independent_validation': audit, 'independent_validation_sha256': audit_sha,
                              'native_axis_defaults_or_visual_identity_reverified': False}
        targets[name] = (row, rr, state); manifests[path] = spec['manifest_sha256']
    return targets, fingerprints, manifests
