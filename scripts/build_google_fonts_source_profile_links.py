#!/usr/bin/env python3
"""Attach only new accepted source-only family-profile refs to immutable author examples."""
import argparse
import collections
import fcntl
import json
import shutil
import tempfile
from pathlib import Path

from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen
from google_fonts_knowledge_source import source_ref
from google_fonts_profile_links import select_links

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-google-fonts-knowledge-source-profile-links-001-plan.json'
SCRIPTS = ['build_google_fonts_source_profile_links.py', 'google_fonts_profile_links.py', 'google_fonts_knowledge_source.py',
    'distill_uswds_font_metadata.py', 'distill_rico_annotation_metadata.py']


def checked(path, expected):
    if sha(path.read_bytes()) != expected:
        raise ValueError('Accepted metadata manifest differs')
    m, g = frozen(path)
    if any(Path(e['path']).name != e['path'] for e in m['outputs']):
        raise ValueError('Unreviewed metadata part path')
    fingerprint = m.get('input_fingerprint')
    scripts = fingerprint.get('scripts', {}) if isinstance(fingerprint, dict) else {}
    for name, h in scripts.items():
        if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != h:
            raise ValueError('Frozen current producer/helper differs')
    return m, g


def build(output):
    output = output.resolve(); p = json.loads(PLAN.read_text())
    if (p['source_repo'], p['source_revision'], p['maximum_new_download_bytes']) != ('google/fonts', 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0', 0):
        raise ValueError('Reviewed fixed source metadata/reference scope differs')
    expected_paths = [f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1, 78)]
    if list(p['accepted_source_only_parent_manifests']) != expected_paths:
        raise ValueError('Reviewed complete accepted source-only parent scope differs')
    pm, pg = checked(ROOT / p['pairing_manifest'], p['pairing_manifest_sha256'])
    if sha((ROOT / p['pairing_independent_validation']).read_bytes()) != p['pairing_independent_validation_sha256']:
        raise ValueError('Original pairing audit differs')
    fm, fg = checked(ROOT / p['formal_font_manifest'], p['formal_font_manifest_sha256'])
    if pm['license'] != 'CC-BY-SA-4.0' or (fm['source_repo'], fm['source_revision']) != (p['source_repo'], p['source_revision']):
        raise ValueError('Frozen knowledge license or formal font version differs')
    profiles = []; historical = {}
    for path, h in p['accepted_source_only_parent_manifests'].items():
        m, g = checked(ROOT / path, h)
        if m['source_repo'] != p['source_repo'] or m['formal_font_profiles_promoted'] or m['native_fonts_downloaded']:
            raise ValueError('Accepted source-only profile scope was promoted or differs')
        if any(type(m[key]) is not str or len(m[key]) != 64 for key in ('builder_sha256', 'parser_helper_sha256')):
            raise ValueError('Historical accepted builder/parser fingerprint differs')
        historical[path] = m['source_revision']
        for row in g['family-profiles.jsonl']:
            profiles.append((row, source_ref(path, 'family-profiles.jsonl', row, 'profile_id')))
    fp = {'plan_sha256': sha(PLAN.read_bytes()), 'pairing_manifest_sha256': p['pairing_manifest_sha256'],
        'pairing_independent_validation_sha256': p['pairing_independent_validation_sha256'],
        'formal_font_manifest_sha256': p['formal_font_manifest_sha256'], 'accepted_source_only_parent_manifests': p['accepted_source_only_parent_manifests'],
        'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json')
        if old['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Changed profile-link inputs need a new version')
        print(json.dumps({'state': 'unchanged_after_all_old_parent_scripts_and_output_sha_verification', 'counts': old['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT)); links, unresolved = select_links(pg['author-proposed-font-pairings.jsonl'], profiles)
    if len(links) != p['preflight_not_yet_materialized']['new_source_only_profile_refs_available'] or not links:
        raise ValueError('Novel exact-name reference selection differs; do not create duplicate/empty activity')
    by_profile = {row['profile_id']: row for row in fg['font-families.jsonl']}
    for pair in pg['author-proposed-font-pairings.jsonl']:
        for original in pair['separate_original_font_profile_refs']:
            for old in original['exact_formal_family_profile_refs']:
                row = by_profile[old['record_id']]
                if old != source_ref(p['formal_font_manifest'], 'font-families.jsonl', row, 'profile_id') or row['name'] != original['source_family_name_original']:
                    raise ValueError('Frozen formal name/profile association differs')
    overlays = []; groups = collections.defaultdict(list); unresolved_rows = []
    for pair, index, profile, pr in links:
        original = pair['source_names_and_urls_original'][index]; pair_ref = source_ref(p['pairing_manifest'], 'author-proposed-font-pairings.jsonl', pair)
        if historical[pr['source_manifest']] != p['source_revision'] or profile['metadata_reference']['revision'] != p['source_revision'] or profile['metadata_reference']['repo'] != p['source_repo'] or profile['name'] != original['name_original']:
            raise ValueError('Exact same-version source-only family metadata required')
        if profile['native_font_availability_rechecked'] or profile['native_variant_or_visual_verification_performed']:
            raise ValueError('Do not promote source-only metadata to native-font readiness')
        row = {'sample_id': 'gf-knowledge-source-only-family-link-' + digest([pair_ref, index, pr])[:24],
            'original_pairing_example_ref': pair_ref, 'source_name_position_original': index, 'source_family_name_original': original['name_original'],
            'accepted_source_only_family_profile_ref': pr, 'source_repo': p['source_repo'], 'source_revision': p['source_revision'],
            'source_metadata_path_original': profile['metadata_reference']['path'],
            'association_type': 'exact_original_family_name_to_existing_same_version_source_only_metadata',
            'old_pairing_or_profile_record_rewritten': False, 'formal_or_native_font_profile_promoted': False,
            'font_bytes_or_visual_compatibility_independently_verified': False, 'font_license_permission_or_human_preference_inferred': False,
            'article_content_license_applied_to_font_files': False}
        overlays.append(row); groups[pair['sample_id']].append(source_ref(mf, 'profile-reference-overlays.jsonl', row))
    index_rows = [{'sample_id': 'gf-pairing-profile-reference-delta-' + digest([pair_ref, refs])[:24], 'original_pairing_example_ref': pair_ref,
        'new_source_only_profile_overlay_refs_in_original_name_order': refs, 'old_formal_profile_refs_or_pairing_rewritten': False}
        for pair in pg['author-proposed-font-pairings.jsonl'] if (refs := groups.get(pair['sample_id']))
        for pair_ref in [source_ref(p['pairing_manifest'], 'author-proposed-font-pairings.jsonl', pair)]]
    for pair, index in unresolved:
        pair_ref = source_ref(p['pairing_manifest'], 'author-proposed-font-pairings.jsonl', pair); name = pair['source_names_and_urls_original'][index]['name_original']
        unresolved_rows.append({'sample_id': 'gf-pairing-current-scope-unresolved-name-' + digest([pair_ref, index, name])[:24],
            'original_pairing_example_ref': pair_ref, 'source_name_position_original': index, 'source_family_name_original': name,
            'checked_scope': 'frozen_334_formal_profiles_and_77_accepted_source_only_batches_exact_names_only',
            'upstream_font_or_license_absence_inferred': False, 'source_name_normalized_or_fuzzy_matched': False})
    counts = {'new_exact_same_version_source_only_profile_refs': len(overlays), 'existing_author_pairings_gaining_refs': len(index_rows),
        'scope_unresolved_original_name_occurrences': len(unresolved_rows), 'source_only_parent_manifests_checked': len(expected_paths),
        'existing_formal_profile_refs_frozen': sum(len(x['exact_formal_family_profile_refs']) for pair in pg['author-proposed-font-pairings.jsonl'] for x in pair['separate_original_font_profile_refs'])}
    output_groups = {'profile-reference-overlays': overlays, 'pairing-reference-index-deltas': index_rows, 'scope-unresolved-name-index': unresolved_rows}
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in output_groups.items()}
    m = {'state': 'novel_exact_source_only_font_profile_references_attached_to_frozen_pairing_examples', 'plan': str(PLAN.relative_to(ROOT)),
        'source_repo': p['source_repo'], 'source_revision': p['source_revision'], 'input_fingerprint': fp, 'counts': counts,
        'historical_accepted_fingerprint_records_checked_and_preserved_in_parent_manifests': len(historical),
        'old_source_only_batches_regenerated_or_source_caches_rehydrated': False,
        'new_font_profiles_or_original_knowledge_samples': 0, 'new_author_pairing_examples': 0, 'new_human_preference_votes': 0,
        'new_native_font_or_image_originals': 0, 'new_source_download_bytes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten': False, 'model_training': 'not_performed', 'limitations': [
            'The new edges match exact original family labels to accepted same-revision source-only metadata; no native files, current availability, visual compatibility, font permissions or voted preferences are certified.',
            'All original six pairing examples, two formal profile refs and accepted family profiles remain immutable. The separate index contains only five examples gaining genuinely new links.',
            'Epilogue and Quattrocento Sans are unmatched only in the declared frozen formal/source-only metadata scope. No upstream absence, missing license or fuzzy-name equivalence is inferred.',
            'Old metadata/notice input SHA and historical builder/parser fingerprints remain preserved in accepted parent manifests. Old source-only batches are verified as accepted artifacts, not regenerated or rehydrated from raw queues.',
            'The original article CC-BY-SA content grant is not applied to separate font files. No archive cursor, original-font/image count, source knowledge count or model weights are advanced.'],
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode(); size = sum(map(len, files.values()))
    if size > p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free < p['minimum_free_bytes'] + size:
        raise ValueError('Bounded profile-reference payload or cloud reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.' + output.name + '-', dir=output.parent) as folder:
        temp = Path(folder) / 'verified'; temp.mkdir()
        for name, raw in files.items():
            (temp / name).write_bytes(raw)
        temp.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.output)
