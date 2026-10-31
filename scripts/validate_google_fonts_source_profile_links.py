#!/usr/bin/env python3
"""Independent complete exact-name scope and immutable family-profile reference-overlay audit."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import re

from validate_uswds_font_metadata import digest, frozen, sha

ROOT = Path(__file__).resolve().parents[1]


def ref(manifest, file, row, key='sample_id'):
    return {'source_manifest': manifest, 'path': str(Path(manifest).parent / file), 'record_id': row[key], 'record_sha256': digest(row)}


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, groups = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; pp = ROOT / m['plan']; p = json.loads(pp.read_text()); assert sha(pp.read_bytes()) == fp['plan_sha256']
    assert (m['source_repo'], m['source_revision']) == (p['source_repo'], p['source_revision']) == ('google/fonts', 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0')
    assert {x.name for x in output.iterdir()} == {'manifest.json'} | {e['path'] for e in m['outputs']}
    assert sum(x.stat().st_size for x in output.iterdir()) <= p['maximum_new_payload_bytes'] == 512 * 1024
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    pairing = ROOT / p['pairing_manifest']; assert sha(pairing.read_bytes()) == fp['pairing_manifest_sha256'] == p['pairing_manifest_sha256']
    pm, pg = frozen(pairing)
    for name, h in pm['input_fingerprint']['scripts'].items():
        assert sha((ROOT / 'scripts' / name).read_bytes()) == h
    assert pm['license'] == 'CC-BY-SA-4.0'
    audit = (ROOT / p['pairing_independent_validation']).read_bytes(); assert sha(audit) == p['pairing_independent_validation_sha256'] == fp['pairing_independent_validation_sha256']
    assert json.loads(audit)['manifest_sha256'] == sha(pairing.read_bytes())
    formal = ROOT / p['formal_font_manifest']; assert sha(formal.read_bytes()) == fp['formal_font_manifest_sha256'] == p['formal_font_manifest_sha256']
    fm, fg = frozen(formal); assert (fm['source_repo'], fm['source_revision']) == (p['source_repo'], p['source_revision'])
    formal_rows = {row['profile_id']: row for row in fg['font-families.jsonl']}; assert len(formal_rows) == 334
    expected_paths = [f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1, 78)]
    assert list(p['accepted_source_only_parent_manifests']) == expected_paths and fp['accepted_source_only_parent_manifests'] == p['accepted_source_only_parent_manifests']
    profiles_by_name = collections.defaultdict(list); profile_ids = set(); parent_revisions = {}
    for path, h in p['accepted_source_only_parent_manifests'].items():
        assert sha((ROOT / path).read_bytes()) == h; prior_m, prior_g = frozen(ROOT / path)
        assert prior_m['source_repo'] == 'google/fonts'
        assert all(type(prior_m[k]) is int and prior_m[k] == 0 for k in ('formal_font_profiles_promoted', 'native_fonts_downloaded'))
        assert re.fullmatch('[0-9a-f]{64}', prior_m['builder_sha256']) and re.fullmatch('[0-9a-f]{64}', prior_m['parser_helper_sha256'])
        parent_revisions[path] = prior_m['source_revision']
        for row in prior_g['family-profiles.jsonl']:
            assert row['profile_id'] not in profile_ids and row['profile_id'].startswith('source-font-family-'); profile_ids.add(row['profile_id'])
            profiles_by_name[row['name']].append((row, ref(path, 'family-profiles.jsonl', row, 'profile_id')))
    expected_overlays = []; expected_index = collections.defaultdict(list); expected_unresolved = []; old_formal = 0
    original_pairings = pg['author-proposed-font-pairings.jsonl']; assert len({r['sample_id'] for r in original_pairings}) == len(original_pairings) == 6
    for pair in original_pairings:
        pair_ref = ref(p['pairing_manifest'], 'author-proposed-font-pairings.jsonl', pair)
        assert len(pair['source_names_and_urls_original']) == len(pair['separate_original_font_profile_refs']) == 2
        for index, (name, original) in enumerate(zip(pair['source_names_and_urls_original'], pair['separate_original_font_profile_refs'])):
            label = name['name_original']; assert original['source_family_name_original'] == label and type(label) is str
            if original['exact_formal_family_profile_refs']:
                for fr in original['exact_formal_family_profile_refs']:
                    old = formal_rows[fr['record_id']]; assert old['name'] == label
                    assert fr == ref(p['formal_font_manifest'], 'font-families.jsonl', old, 'profile_id'); old_formal += 1
                continue
            candidates = profiles_by_name.get(label, []); assert len(candidates) <= 1, 'Ambiguous exact source family name'
            if not candidates:
                expected_unresolved.append({'sample_id': 'gf-pairing-current-scope-unresolved-name-' + digest([pair_ref, index, label])[:24],
                    'original_pairing_example_ref': pair_ref, 'source_name_position_original': index, 'source_family_name_original': label,
                    'checked_scope': 'frozen_334_formal_profiles_and_77_accepted_source_only_batches_exact_names_only',
                    'upstream_font_or_license_absence_inferred': False, 'source_name_normalized_or_fuzzy_matched': False})
                continue
            profile, pr = candidates[0]
            assert parent_revisions[pr['source_manifest']] == profile['metadata_reference']['revision'] == p['source_revision']
            assert profile['metadata_reference']['repo'] == p['source_repo'] and profile['native_font_availability_rechecked'] is False
            assert profile['native_variant_or_visual_verification_performed'] is False and profile['name'] == label
            row = {'sample_id': 'gf-knowledge-source-only-family-link-' + digest([pair_ref, index, pr])[:24],
                'original_pairing_example_ref': pair_ref, 'source_name_position_original': index, 'source_family_name_original': label,
                'accepted_source_only_family_profile_ref': pr, 'source_repo': p['source_repo'], 'source_revision': p['source_revision'],
                'source_metadata_path_original': profile['metadata_reference']['path'],
                'association_type': 'exact_original_family_name_to_existing_same_version_source_only_metadata',
                'old_pairing_or_profile_record_rewritten': False, 'formal_or_native_font_profile_promoted': False,
                'font_bytes_or_visual_compatibility_independently_verified': False, 'font_license_permission_or_human_preference_inferred': False,
                'article_content_license_applied_to_font_files': False}
            expected_overlays.append(row); expected_index[pair['sample_id']].append(ref(mf, 'profile-reference-overlays.jsonl', row))
    expected_deltas = []
    for pair in original_pairings:
        refs = expected_index.get(pair['sample_id'])
        if refs:
            pair_ref = ref(p['pairing_manifest'], 'author-proposed-font-pairings.jsonl', pair)
            expected_deltas.append({'sample_id': 'gf-pairing-profile-reference-delta-' + digest([pair_ref, refs])[:24],
                'original_pairing_example_ref': pair_ref, 'new_source_only_profile_overlay_refs_in_original_name_order': refs,
                'old_formal_profile_refs_or_pairing_rewritten': False})
    assert groups['profile-reference-overlays.jsonl'] == expected_overlays
    assert groups['pairing-reference-index-deltas.jsonl'] == expected_deltas and groups['scope-unresolved-name-index.jsonl'] == expected_unresolved
    assert set(groups) == {'profile-reference-overlays.jsonl', 'pairing-reference-index-deltas.jsonl', 'scope-unresolved-name-index.jsonl'}
    counts = {'new_exact_same_version_source_only_profile_refs': len(expected_overlays), 'existing_author_pairings_gaining_refs': len(expected_deltas),
        'scope_unresolved_original_name_occurrences': len(expected_unresolved), 'source_only_parent_manifests_checked': len(expected_paths),
        'existing_formal_profile_refs_frozen': old_formal}
    assert m['counts'] == counts and counts == {'new_exact_same_version_source_only_profile_refs': 8, 'existing_author_pairings_gaining_refs': 5,
        'scope_unresolved_original_name_occurrences': 2, 'source_only_parent_manifests_checked': 77, 'existing_formal_profile_refs_frozen': 2}
    assert {r['source_family_name_original'] for r in expected_unresolved} == {'Epilogue', 'Quattrocento Sans'}
    assert m['historical_accepted_fingerprint_records_checked_and_preserved_in_parent_manifests'] == 77
    assert m['old_source_only_batches_regenerated_or_source_caches_rehydrated'] is False
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_font_profiles_or_original_knowledge_samples', 'new_author_pairing_examples',
        'new_human_preference_votes', 'new_native_font_or_image_originals', 'new_source_download_bytes'))
    assert m['raw_material_counters_advanced'] is False and m['old_records_rewritten'] is False and m['model_training'] == 'not_performed'
    return {'state': 'independent_all_77_parent_selection_8_exact_profile_refs_5_index_deltas_and_scoped_unmatched_names_verified',
        'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts_checked': counts,
        'all_pairing_name_positions_case_source_versions_profile_names_and_record_sha_checked': True,
        'all_2_old_formal_profile_refs_and_6_original_pairings_preserved': True,
        'all_77_accepted_parent_outputs_and_historical_fingerprints_preserved_without_regeneration': True,
        'no_native_font_permission_visual_compatibility_upstream_absence_or_preference_vote_inferred': True,
        'all_plan_producer_and_current_output_sha_checked': True, 'source_network_calls': 0, 'new_font_profiles_knowledge_samples_images_or_votes': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', required=True, type=Path); parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output); raw = (json.dumps(result, indent=2) + '\n').encode()
        if args.report.exists():
            assert args.report.read_bytes() == raw, 'Preserve a different existing independent audit'
        else:
            args.report.write_bytes(raw)
        print(json.dumps(result))
