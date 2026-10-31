#!/usr/bin/env python3
"""New exact source mention/profile edges over immutable accepted knowledge; zero source downloads."""
import argparse
import collections
import fcntl
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile

from build_google_fonts_source_profile_links import checked as checked_metadata
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain
from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen
from google_fonts_explicit_mentions import compose_span, context_field, exact_candidates, explicit_links, profile_index
from google_fonts_knowledge_source import source_ref

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
SCRIPTS = ['build_google_fonts_explicit_name_profiles.py', 'google_fonts_explicit_mentions.py', 'build_google_fonts_source_profile_links.py',
    'distill_google_fonts_knowledge_increment.py', 'google_fonts_knowledge_source.py', 'distill_uswds_font_metadata.py', 'distill_rico_annotation_metadata.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['article_content_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0) or p['original_source_cache_or_native_downloads_required'] is not False:
        raise ValueError('Unreviewed original-content/version/offline reference scope')
    if sha((ROOT / p['source_qualification']).read_bytes()) != p['source_qualification_sha256']:
        raise ValueError('Frozen explicit knowledge-content qualification differs')
    chain = knowledge_chain(ROOT / p['parent_knowledge_manifest'], p['parent_knowledge_manifest_sha256'])
    om, og = checked_manifest(ROOT / p['frozen_prior_pairing_profile_overlay_manifest'], p['frozen_prior_pairing_profile_overlay_manifest_sha256'])
    if (om['source_repo'], om['source_revision']) != (REPO, REVISION): raise ValueError('Frozen old heading-pairing overlay source differs')
    registry = {}; entries = collections.defaultdict(list)
    for mf, m, groups in chain:
        for file, rows in groups.items():
            for row in rows:
                key = (mf, file, row['sample_id'])
                if key in registry: raise ValueError('Repeated frozen source record identity')
                rr = source_ref(mf, file, row); registry[key] = (row, rr); entries[file].append((row, rr))
    def resolve(reference):
        key = (reference['source_manifest'], Path(reference['path']).name, reference['record_id'])
        row, rr = registry[key]
        if reference != rr: raise ValueError('Frozen source text/article reference or record SHA differs')
        return row
    profiles = []; parent_revisions = {}; historical = {}
    def descriptor(namespace, mf, m, file, row):
        if namespace == 'formal':
            source = row['metadata_asset']; identity = {'repo': m['source_repo'], 'revision': m['source_revision'], 'path': source['source_path'], 'sha256': source['source_sha256']}
        else:
            source = row['metadata_reference']; identity = {key: source[key] for key in ('repo', 'revision', 'path', 'sha256')}
            if identity['repo'] != m['source_repo'] or identity['revision'] != m['source_revision'] or row['native_font_availability_rechecked'] is not False or row['native_variant_or_visual_verification_performed'] is not False:
                raise ValueError('Source-only original metadata identity/readiness flags differ')
        if identity['repo'] != REPO or PurePosixPath(identity['path']).is_absolute() or '..' in PurePosixPath(identity['path']).parts or not re.fullmatch('[0-9a-f]{64}', identity['sha256']):
            raise ValueError('Unreviewed existing font metadata source locator/hash')
        return {'namespace': namespace, 'name': row['name'], 'profile_id': row['profile_id'], 'source_repo': m['source_repo'], 'source_revision': m['source_revision'],
            'metadata_identity': identity, 'profile_ref': source_ref(mf, file, row, 'profile_id')}
    fm, fg = checked_metadata(ROOT / p['formal_font_manifest'], p['formal_font_manifest_sha256'])
    if (fm['source_repo'], fm['source_revision']) != (REPO, REVISION) or len(fg['font-families.jsonl']) != 334:
        raise ValueError('Frozen complete formal metadata scope/version differs')
    profiles.extend(descriptor('formal', p['formal_font_manifest'], fm, 'font-families.jsonl', row) for row in fg['font-families.jsonl'])
    expected_paths = [f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1, 78)]
    if list(p['accepted_source_only_parent_manifests']) != expected_paths: raise ValueError('Check the complete accepted 77-manifest source-only scope')
    for mf, h in p['accepted_source_only_parent_manifests'].items():
        m, g = checked_metadata(ROOT / mf, h)
        if m['source_repo'] != REPO or any(type(m[k]) is not int or m[k] != 0 for k in ('formal_font_profiles_promoted', 'native_fonts_downloaded')):
            raise ValueError('Preserve historical integer-zero counters without native/profile promotion')
        if any(not re.fullmatch('[0-9a-f]{64}', m[k]) for k in ('builder_sha256', 'parser_helper_sha256')):
            raise ValueError('Preserve historical accepted producer/parser fingerprints')
        parent_revisions[mf] = m['source_revision']; historical[mf] = {key: m[key] for key in ('builder_sha256', 'parser_helper_sha256')}
        profiles.extend(descriptor('source_only', mf, m, 'family-profiles.jsonl', row) for row in g['family-profiles.jsonl'])
    names = profile_index(profiles, REPO)
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'qualification_sha256': p['source_qualification_sha256'],
        'all_knowledge_parent_manifests': {mf: sha((ROOT / mf).read_bytes()) for mf, _, _ in chain},
        'frozen_pairing_profile_overlay_sha256': p['frozen_prior_pairing_profile_overlay_manifest_sha256'],
        'formal_font_manifest_sha256': p['formal_font_manifest_sha256'], 'accepted_source_only_parent_manifests': p['accepted_source_only_parent_manifests'],
        'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json')
        if old['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Changed original source/profile/reference inputs need a new version')
        print(json.dumps({'state': 'unchanged_after_all_knowledge_profile_parent_script_and_output_sha_verification', 'counts': old['counts']})); return
    old_pairing_spans = set()
    for pair, rr in entries['author-proposed-font-pairings.jsonl']:
        article = resolve(pair['source_article_ref'])
        for original in pair['source_names_and_urls_original']:
            ns = original['name_source_span']; us = original['url_source_span']
            old_pairing_spans.add((article['source_body_path'], article['source_body_sha256'], ns['unicode_start'], ns['unicode_end'], us['unicode_start'], us['unicode_end']))
    contexts = []
    for file, kind in [('knowledge-occurrences.jsonl', 'accepted_original_prose_occurrence'), ('figure-source-associations.jsonl', 'accepted_original_image_caption'), ('video-source-associations.jsonl', 'accepted_unquoted_video_caption')]:
        for row, rr in entries[file]:
            fields = context_field(kind, row)
            if fields is None: continue
            field, source_span_key = fields
            if field == 'original_knowledge_ref':
                original = resolve(row[field]); text = original['decoded_source_text_original']; text_ref = row[field]; text_field = 'decoded_source_text_original'
            else:
                text = row[field]; text_ref = rr; text_field = field
            if (row['source_repo'], row['source_revision']) != (REPO, REVISION): raise ValueError('Original article/context version differs')
            contexts.append((kind, row, rr, text, row[source_span_key], text_ref, text_field))
    mf = str((output / 'manifest.json').relative_to(ROOT)); groups = collections.defaultdict(list); seen = set(); by_context = collections.defaultdict(lambda: {'mentions': [], 'links': [], 'unresolved': []}); context_refs = {}
    def add(group, row):
        groups[group].append(row); return source_ref(mf, group + '.jsonl', row)
    for kind, row, rr, text, base, text_ref, text_field in contexts:
        for original in explicit_links(text):
            ns = compose_span(base, text, *original['name_interval']); us = compose_span(base, text, *original['url_interval']); ls = compose_span(base, text, *original['link_interval'])
            identity = [REPO, REVISION, row['source_path'], row['source_file_sha256'], ns, us, original['source_name_original'], original['source_url_original']]
            key = digest(identity)
            if key in seen or (row['source_path'], row['source_file_sha256'], ns['unicode_start'], ns['unicode_end'], us['unicode_start'], us['unicode_end']) in old_pairing_spans:
                raise ValueError('Do not re-emit an original source mention or an already linked heading pairing name')
            seen.add(key); ck = digest(rr); context_refs[ck] = rr
            mention = {'sample_id': 'gf-knowledge-explicit-family-mention-' + key[:24], 'source_context_kind': kind, 'source_context_ref': rr,
                'original_text_record_ref': text_ref, 'original_text_field': text_field, 'source_article_ref': row['source_article_ref'],
                'source_repo': REPO, 'source_revision': REVISION, 'source_path': row['source_path'], 'source_file_sha256': row['source_file_sha256'], 'source_git_blob_sha': row['source_git_blob_sha'],
                'source_name_original': original['source_name_original'], 'source_url_original': original['source_url_original'], 'source_link_syntax_original': original['syntax'],
                'source_name_span': ns, 'source_url_span': us, 'source_link_markup_span': ls, 'source_content_license': 'CC-BY-SA-4.0',
                'source_name_normalized_or_fuzzy_matched': False, 'source_markup_or_urls_executed': False,
                'native_font_visual_truth_or_human_preference_inferred': False}
            mention_ref = add('source-font-mentions', mention); by_context[ck]['mentions'].append(mention_ref)
            candidates = exact_candidates(mention['source_name_original'], names, REVISION)
            if not candidates:
                unresolved = {'sample_id': 'gf-explicit-family-current-scope-unresolved-' + digest(mention_ref)[:24], 'original_source_font_mention_ref': mention_ref,
                    'source_name_original': mention['source_name_original'], 'checked_scope': 'exact_original_names_in_frozen_334_formal_profiles_and_77_accepted_source_only_manifests_at_the_article_revision',
                    'other_revision_exact_name_profile_refs': [p['profile_ref'] for p in names.get(mention['source_name_original'], []) if p['source_revision'] != REVISION],
                    'source_name_replaced_or_aliased': False, 'upstream_font_or_license_absence_inferred': False}
                by_context[ck]['unresolved'].append(add('scope-unresolved-font-mentions', unresolved))
            for profile in candidates:
                edge = {'sample_id': 'gf-explicit-family-typed-profile-link-' + digest([mention_ref, profile['namespace'], profile['profile_ref']])[:24],
                    'original_source_font_mention_ref': mention_ref, 'source_name_original': mention['source_name_original'],
                    'profile_namespace': profile['namespace'], 'exact_existing_family_profile_ref': profile['profile_ref'], 'source_profile_metadata_identity': profile['metadata_identity'],
                    'association_type': 'exact_original_display_name_to_existing_same_revision_typed_metadata_only',
                    'old_context_or_profile_rewritten': False, 'native_material_reverified_in_this_iteration': False,
                    'font_permissions_current_app_support_visual_compatibility_or_preference_inferred': False, 'article_content_license_applied_to_font_files': False}
                by_context[ck]['links'].append(add('mention-profile-reference-links', edge))
    for ck, parts in by_context.items():
        add('source-context-font-index-deltas', {'sample_id': 'gf-explicit-family-source-context-index-' + digest([context_refs[ck], parts])[:24],
            'original_source_context_ref': context_refs[ck], 'new_original_font_mention_refs_in_source_name_order': parts['mentions'],
            'new_exact_typed_profile_link_refs_in_source_name_order': parts['links'], 'new_scoped_unresolved_mention_refs_in_source_name_order': parts['unresolved'],
            'old_source_context_or_pairing_index_rewritten': False})
    counts = {'new_original_source_font_mentions': len(groups['source-font-mentions']), 'new_exact_same_revision_profile_links': len(groups['mention-profile-reference-links']),
        'new_formal_profile_reference_links': sum(r['profile_namespace'] == 'formal' for r in groups['mention-profile-reference-links']),
        'new_source_only_profile_reference_links': sum(r['profile_namespace'] == 'source_only' for r in groups['mention-profile-reference-links']),
        'new_scope_unresolved_mention_records': len(groups['scope-unresolved-font-mentions']), 'new_source_context_index_deltas': len(groups['source-context-font-index-deltas']),
        'distinct_original_display_names': len({r['source_name_original'] for r in groups['source-font-mentions']}),
        'original_prose_occurrence_mentions': sum(r['source_context_kind'] == 'accepted_original_prose_occurrence' for r in groups['source-font-mentions']),
        'original_image_caption_mentions': sum(r['source_context_kind'] == 'accepted_original_image_caption' for r in groups['source-font-mentions']),
        'original_unquoted_video_caption_mentions': sum(r['source_context_kind'] == 'accepted_unquoted_video_caption' for r in groups['source-font-mentions']),
        'accepted_original_source_text_contexts_scanned': len(contexts), 'accepted_source_only_parent_manifests_checked': len(expected_paths),
        'frozen_old_heading_pairing_examples': len(entries['author-proposed-font-pairings.jsonl']),
        'frozen_old_heading_pairing_profile_refs': om['counts']['new_exact_same_version_source_only_profile_refs'] + om['counts']['existing_formal_profile_refs_frozen']}
    if tuple(counts[k] for k in ('new_original_source_font_mentions', 'new_exact_same_revision_profile_links', 'new_formal_profile_reference_links', 'new_source_only_profile_reference_links',
        'new_scope_unresolved_mention_records', 'distinct_original_display_names', 'original_prose_occurrence_mentions', 'original_image_caption_mentions', 'original_unquoted_video_caption_mentions',
        'frozen_old_heading_pairing_examples', 'frozen_old_heading_pairing_profile_refs')) != (63, 46, 11, 35, 17, 46, 56, 7, 0, 6, 10):
        raise ValueError('Reviewed exact original mention/reference/exclusion/scope counts differ; no empty or duplicate activity')
    unresolved_names = sorted({r['source_name_original'] for r in groups['scope-unresolved-font-mentions']})
    if unresolved_names != p['preflight_not_yet_materialized']['unmatched_original_display_names_in_declared_scope']: raise ValueError('Keep original unmatched labels, never aliases')
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in rows).encode() for name, rows in groups.items()}
    license_ref = chain[-1][1]['source_license_reference']
    if sha((ROOT / license_ref['path']).read_bytes()) != license_ref['sha256']: raise ValueError('Frozen original knowledge legal reference differs')
    m = {'state': 'new_exact_original_specimen_link_mentions_and_typed_existing_profile_references_prepared', 'plan': str(plan_path.relative_to(ROOT)),
        'source_repo': REPO, 'source_revision': REVISION, 'article_content_license': 'CC-BY-SA-4.0', 'source_license_reference': license_ref,
        'input_fingerprint': fp, 'counts': counts, 'unmatched_original_names_in_declared_scope': unresolved_names,
        'historical_source_only_parent_revisions_preserved': parent_revisions, 'historical_accepted_builder_parser_fingerprints_preserved': historical,
        'attribution_and_changes': 'Original Google Fonts Knowledge authors/reviewers and conditions remain in the immutable source-context/article references. New exact display-name/reference associations and index deltas are structural metadata; CC-BY-SA-4.0 content permission is not a font grant. No endorsement implied.',
        'new_original_knowledge_samples': 0, 'new_font_profiles': 0, 'new_author_pairing_examples': 0, 'new_human_preference_votes': 0,
        'new_native_font_image_or_video_originals': 0, 'new_source_download_bytes': 0, 'source_network_calls': 0, 'raw_material_counters_advanced': False,
        'old_source_profile_or_pairing_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations': ['Only official specimen-link displayed names in accepted original prose or unheld captions are eligible. Heading pairings, alt guesses, plain-name captions, resources and held quote/code/editorial data are excluded; the complete accepted source context/hash/span is retained.',
            'Every new mention has source-global Unicode/UTF8 name/URL/markup spans composed from unchanged accepted original context bytes. Full source cache rehydration, URL/native-font fetch, rendering, name normalization, source repair or inferred aliases are unnecessary and not performed.',
            'Targets are exact original family-label matches to frozen same-revision metadata with formal and source-only namespaces separate. Existing metadata/notice/license/native-readiness flags remain only in immutable parent records; no current native availability, font permission, application support, visual compatibility or preference vote is certified.',
            'Seventeen unmatched original labels are unresolved only in the declared accepted metadata scope. Slabo, Playfair, Source Serif 4 and all other original spellings are not mapped to similar names or used to infer global font/license absence.',
            'All fifteen old articles, source knowledge/contexts, 334 formal profiles, 77 accepted source-only manifests and six old heading-pairing examples with their ten profile refs remain unchanged. The new mention/index grain does not add independent fonts/designs, source candidates, original samples, raw archive cursors, native assets or model weights.'],
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode(); size = sum(map(len, files.values()))
    if size > p['maximum_new_payload_bytes'] or any(len(raw) > 1024**2 for raw in files.values()) or shutil.disk_usage(ROOT).free < p['minimum_free_bytes'] + size:
        raise ValueError('Bounded source-reference payload or cloud reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.' + output.name + '-', dir=output.parent) as directory:
        temp = Path(directory) / 'verified'; temp.mkdir()
        for name, raw in files.items(): (temp / name).write_bytes(raw)
        temp.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True); parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
