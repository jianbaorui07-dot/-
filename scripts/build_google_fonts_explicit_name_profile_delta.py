#!/usr/bin/env python3
"""New article-only literal specimen-link/profile deltas with immutable old-context exclusion and URL-shaped display labels."""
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
from google_fonts_explicit_mention_delta import new_context_manifests,literal_label_boundary,label_candidates,claim_new_mention

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
SCRIPTS = ['build_google_fonts_explicit_name_profile_delta.py', 'google_fonts_explicit_mention_delta.py', 'google_fonts_explicit_mentions.py', 'build_google_fonts_source_profile_links.py',
    'distill_google_fonts_knowledge_increment.py', 'google_fonts_knowledge_source.py', 'distill_uswds_font_metadata.py', 'distill_rico_annotation_metadata.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['article_content_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0) or p['original_source_cache_or_native_downloads_required'] is not False:
        raise ValueError('Unreviewed original-content/version/offline reference scope')
    if sha((ROOT / p['source_qualification']).read_bytes()) != p['source_qualification_sha256']:
        raise ValueError('Frozen explicit knowledge-content qualification differs')
    chain = knowledge_chain(ROOT / p['parent_knowledge_manifest'], p['parent_knowledge_manifest_sha256'])
    prior_m,prior_g=checked_manifest(ROOT/p['frozen_prior_explicit_name_overlay_manifest'],p['frozen_prior_explicit_name_overlay_manifest_sha256'])
    if (prior_m['source_repo'],prior_m['source_revision'],prior_m['article_content_license'])!=(REPO,REVISION,'CC-BY-SA-4.0') or p['exclude_old_knowledge_context_manifests']!=prior_m['input_fingerprint']['all_knowledge_parent_manifests']:
        raise ValueError('Exclude the complete exact old explicit-overlay source context map')
    all_parents={mf:sha((ROOT/mf).read_bytes()) for mf,_,_ in chain};new_manifests=new_context_manifests(all_parents,p['exclude_old_knowledge_context_manifests'])
    if tuple(prior_m['counts'][k] for k in ('new_original_source_font_mentions','new_exact_same_revision_profile_links','new_scope_unresolved_mention_records','new_source_context_index_deltas'))!=(63,46,17,21):raise ValueError('Freeze all first-overlay mentions/edges/unresolved/index records')
    old_mention_ids={r['sample_id'] for r in prior_g['source-font-mentions.jsonl']};prior_refinements={}
    for _,ancestor,_ in chain:
        if 'source_boundary_refinement' in ancestor:
            path=ancestor['source_boundary_refinement'];expected=ancestor['input_fingerprint']['source_boundary_refinement_sha256']
            if sha((ROOT/path).read_bytes())!=expected:raise ValueError('Preserve old original-source boundary-refinement SHA')
            prior_refinements[path]=expected
    if prior_refinements!=p['prior_source_boundary_refinement_sha256']:raise ValueError('Preserve the complete accepted source-boundary refinement map')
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
    fp = {'frozen_prior_explicit_name_overlay_manifest_sha256':p['frozen_prior_explicit_name_overlay_manifest_sha256'], 'exclude_old_knowledge_context_manifests':p['exclude_old_knowledge_context_manifests'],'prior_source_boundary_refinement_sha256':prior_refinements,'plan_sha256': sha(plan_path.read_bytes()), 'qualification_sha256': p['source_qualification_sha256'],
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
    contexts = [];old_contexts_excluded=0
    for file, kind in [('knowledge-occurrences.jsonl', 'accepted_original_prose_occurrence'), ('figure-source-associations.jsonl', 'accepted_original_image_caption'), ('video-source-associations.jsonl', 'accepted_unquoted_video_caption')]:
        for row, rr in entries[file]:
            fields = context_field(kind, row)
            if fields is None: continue
            if rr['source_manifest'] not in new_manifests:
                old_contexts_excluded+=1;continue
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
            if (row['source_path'], row['source_file_sha256'], ns['unicode_start'], ns['unicode_end'], us['unicode_start'], us['unicode_end']) in old_pairing_spans:
                raise ValueError('Do not re-emit an original source mention or an already linked heading pairing name')
            mention_id=claim_new_mention(key,seen,old_mention_ids); ck = digest(rr); context_refs[ck] = rr
            mention = {'sample_id': mention_id, **literal_label_boundary(original['source_name_original']), 'source_context_kind': kind, 'source_context_ref': rr,
                'original_text_record_ref': text_ref, 'original_text_field': text_field, 'source_article_ref': row['source_article_ref'],
                'source_repo': REPO, 'source_revision': REVISION, 'source_path': row['source_path'], 'source_file_sha256': row['source_file_sha256'], 'source_git_blob_sha': row['source_git_blob_sha'],
                'source_name_original': original['source_name_original'], 'source_url_original': original['source_url_original'], 'source_link_syntax_original': original['syntax'],
                'source_name_span': ns, 'source_url_span': us, 'source_link_markup_span': ls, 'source_content_license': 'CC-BY-SA-4.0',
                'source_name_normalized_or_fuzzy_matched': False, 'source_markup_or_urls_executed': False,
                'native_font_visual_truth_or_human_preference_inferred': False}
            mention_ref = add('source-font-mentions', mention); by_context[ck]['mentions'].append(mention_ref)
            candidates = label_candidates(mention['source_name_original'], names, REVISION)
            if not candidates:
                unresolved = {'sample_id': 'gf-explicit-family-current-scope-unresolved-' + digest(mention_ref)[:24], 'original_source_font_mention_ref': mention_ref,
                    'source_name_original': mention['source_name_original'], 'scope_unresolved_reason':'url_shaped_source_display_label_no_family_name_inferred' if mention['source_display_label_is_url_shaped'] else 'no_exact_same_revision_profile_in_declared_accepted_metadata_scope', 'checked_scope': 'exact_original_names_in_frozen_334_formal_profiles_and_77_accepted_source_only_manifests_at_the_article_revision',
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
        'old_eligible_original_source_contexts_excluded':old_contexts_excluded,
        'old_explicit_source_mentions_frozen':len(prior_g['source-font-mentions.jsonl']),
        'old_explicit_profile_reference_links_frozen':len(prior_g['mention-profile-reference-links.jsonl']),
        'old_explicit_scoped_unresolved_mentions_frozen':len(prior_g['scope-unresolved-font-mentions.jsonl']),
        'old_explicit_context_indexes_frozen':len(prior_g['source-context-font-index-deltas.jsonl']),
        'new_original_articles_in_scope':sum(rr['source_manifest'] in new_manifests for _,rr in entries['source-articles.jsonl']),
        'old_original_articles_excluded':sum(rr['source_manifest'] not in new_manifests for _,rr in entries['source-articles.jsonl']),
        'url_shaped_literal_display_label_occurrences':sum(r['source_display_label_is_url_shaped'] for r in groups['source-font-mentions']),
        'frozen_old_heading_pairing_examples': len(entries['author-proposed-font-pairings.jsonl']),
        'frozen_old_heading_pairing_profile_refs': om['counts']['new_exact_same_version_source_only_profile_refs'] + om['counts']['existing_formal_profile_refs_frozen']}
    if tuple(counts[k] for k in ('new_original_source_font_mentions', 'new_exact_same_revision_profile_links', 'new_formal_profile_reference_links', 'new_source_only_profile_reference_links',
        'new_scope_unresolved_mention_records', 'distinct_original_display_names', 'original_prose_occurrence_mentions', 'original_image_caption_mentions', 'original_unquoted_video_caption_mentions',
        'frozen_old_heading_pairing_examples', 'frozen_old_heading_pairing_profile_refs')) != (34, 18, 8, 10, 16, 24, 16, 18, 0, 6, 10):
        raise ValueError('Reviewed exact original mention/reference/exclusion/scope counts differ; no empty or duplicate activity')
    if tuple(counts[k] for k in ('new_source_context_index_deltas','accepted_original_source_text_contexts_scanned','old_eligible_original_source_contexts_excluded','new_original_articles_in_scope','old_original_articles_excluded','url_shaped_literal_display_label_occurrences'))!=(26,570,349,35,15,1):raise ValueError('Only genuinely new exact original context/label scope is supported')
    unresolved_names = sorted({r['source_name_original'] for r in groups['scope-unresolved-font-mentions']})
    if unresolved_names != p['preflight_not_yet_materialized']['unmatched_original_display_names_in_declared_scope']: raise ValueError('Keep original unmatched labels, never aliases')
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in rows).encode() for name, rows in groups.items()}
    license_ref = chain[-1][1]['source_license_reference']
    if sha((ROOT / license_ref['path']).read_bytes()) != license_ref['sha256']: raise ValueError('Frozen original knowledge legal reference differs')
    m = {'state': 'new_article_only_literal_specimen_display_labels_and_exact_existing_profile_reference_delta_prepared', 'plan': str(plan_path.relative_to(ROOT)),
        'source_repo': REPO, 'source_revision': REVISION, 'article_content_license': 'CC-BY-SA-4.0', 'source_license_reference': license_ref,
        'input_fingerprint': fp, 'counts': counts, 'frozen_prior_explicit_name_overlay_manifest':p['frozen_prior_explicit_name_overlay_manifest'], 'unmatched_original_names_in_declared_scope': unresolved_names,
        'historical_source_only_parent_revisions_preserved': parent_revisions, 'historical_accepted_builder_parser_fingerprints_preserved': historical,
        'attribution_and_changes': 'Original Google Fonts Knowledge authors/reviewers and conditions remain in the immutable source-context/article references. New exact display-name/reference associations and index deltas are structural metadata; CC-BY-SA-4.0 content permission is not a font grant. No endorsement implied.',
        'new_original_knowledge_samples': 0, 'new_font_profiles': 0, 'new_author_pairing_examples': 0, 'new_human_preference_votes': 0,
        'new_native_font_image_or_video_originals': 0, 'new_source_download_bytes': 0, 'source_network_calls': 0, 'raw_material_counters_advanced': False,
        'old_source_profile_or_pairing_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations':['Only thirty-five newly materialized article contexts after the first explicit-name overlay are scanned. All 349 old eligible contexts/fifteen old articles are excluded by their exact frozen knowledge-manifest hash map; the old 63 mentions/46 edges/17 scoped unresolved/21 context indexes and six heading-pairing examples/ten refs stay byte/SHA-frozen. The new 34 mentions/18 exact existing-profile refs/16 scoped unresolved/26 context indexes are structural metadata, never independent fonts/designs/raw samples/votes.', 'Original official specimen-link display labels in complete accepted author prose or unheld original captions retain exact source-global Unicode/UTF8 name/URL/whole-markup spans composed from immutable context bytes/record hashes. No raw source-cache rehydration, URL/profile/native download, source repair, Unicode normalization, fuzzy matching, aliases or browser/DOM execution occurs.', 'The one source display label fonts.google.com/specimen/EB+Garamond is explicitly URL-shaped literal link text, not an asserted family name. It stays scoped unresolved with a specific reason; no path/plus decoding into EB Garamond or forced metadata match is performed. Every original source label remains literal, not an independently certified family identity.', 'Exact original plain-label matches use all frozen 334 formal-family records and all 77 accepted source-only manifests, with separate typed namespaces, repo/revision/path/content/record hashes and same-namespace ambiguity failure. Historical source-only revisions/builder-parser fingerprints/native-readiness flags and old formal native records remain immutable references, not proof of current native availability, font permission, glyph/pixel compatibility, application support or human preference.', 'Sixteen unmatched occurrences/twelve distinct literal labels are unresolved only within this declared existing metadata/version scope, including the URL-shaped label. No global font/license absence, spelling repair, alias, scope expansion or historical-to-current revision bridge is inferred. Original-content CC-BY-SA-4.0 is separate from individual font rights.', 'All fifty original articles/four modules/original prose/occurrences/lists/images/tables/cells/feature/opinion/graph/source-refinement and existing profile/overlay/script/output hashes remain unchanged. New mentions/edges/indexes carry original author/reviewer and ShareAlike/source-selection provenance through immutable references, without copying complete prose/profiles into the delta. No source/network/native/raw archive queue/cursor, Releases/identity/permission/capacity/configuration or model-weight activity advances. Continue another valuable independent source/module/annotation task after normal task PR/main verification.'],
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
