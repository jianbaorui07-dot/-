#!/usr/bin/env python3
"""New original guides and source-edge deltas; accepted article/module/profile records stay frozen."""
import argparse
import collections
import fcntl
import json
import re
import shutil
import tempfile
from pathlib import Path

from collect_rico_train_metadata import checked
from distill_govuk_guidance import topics
from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen
from distill_uswds_type_spacing import span
from google_fonts_knowledge_increment_refs import resolution_delta, selected_new_lessons
from google_fonts_knowledge_source import article_structure, asset_path, contributor_blocks, figure_text, heading_context, literal_fields, paired_heading, source_ref

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/choosing_type/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge_increment.py', 'google_fonts_knowledge_increment_refs.py', 'google_fonts_knowledge_source.py',
    'collect_rico_train_metadata.py', 'distill_govuk_guidance.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def checked_manifest(path, expected):
    if sha(path.read_bytes()) != expected:
        raise ValueError('Frozen artifact manifest differs')
    m, groups = frozen(path); fp = m.get('input_fingerprint')
    for name, h in fp.get('scripts', {}).items() if isinstance(fp, dict) else []:
        if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != h:
            raise ValueError('Accepted current producer/helper fingerprint differs')
    return m, groups


def knowledge_chain(path, expected, seen=None):
    path = path.resolve(); relative = str(path.relative_to(ROOT)); seen = set() if seen is None else seen
    if relative in seen or not relative.startswith('catalog/distilled/google-fonts-knowledge/'):
        raise ValueError('Unreviewed knowledge ancestry path/cycle')
    seen.add(relative); m, groups = checked_manifest(path, expected)
    if (m['source_repo'], m['source_revision'], m['license']) != (REPO, REVISION, 'CC-BY-SA-4.0'):
        raise ValueError('Frozen original-knowledge identity/content grant differs')
    if sha((ROOT / m['plan']).read_bytes()) != m['input_fingerprint']['plan_sha256']:
        raise ValueError('Frozen original-knowledge source plan differs')
    result = []
    if 'parent_knowledge_manifest' in m:
        result += knowledge_chain(ROOT / m['parent_knowledge_manifest'], m['input_fingerprint']['parent_knowledge_manifest_sha256'], seen)
    result.append((relative, m, groups)); return result


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed fixed source/content-license/offline scope')
    qualification = ROOT / p['source_qualification']
    if sha(qualification.read_bytes()) != p['source_qualification_sha256']:
        raise ValueError('Frozen explicit content qualification differs')
    q = json.loads(qualification.read_text()); source = {}
    for path, entry in p['source_files'].items():
        raw = (ROOT / entry['cache'] / entry['git_blob_sha']).read_bytes(); checked(raw, entry['git_blob_sha'], entry['bytes'])
        if sha(raw) != entry['sha256'] or len(raw) > p['maximum_source_text_file_bytes']:
            raise ValueError('Fixed bounded source text SHA differs')
        source[path] = raw.decode()
    if 'Everything within this folder structure is covered by that license.' not in source['cc-by-sa/README.md'] or 'ShareAlike 4.0 International' not in source['cc-by-sa/README.md']:
        raise ValueError('Explicit original knowledge content grant differs')
    chain = knowledge_chain(ROOT / p['parent_knowledge_manifest'], p['parent_knowledge_manifest_sha256'])
    old_profile_m, _ = checked_manifest(ROOT / p['parent_profile_reference_overlay_manifest'], p['parent_profile_reference_overlay_manifest_sha256'])
    if old_profile_m['source_repo'] != REPO or old_profile_m['source_revision'] != REVISION:
        raise ValueError('Frozen source-only profile overlay scope differs')
    entries = collections.defaultdict(list); registry = collections.defaultdict(dict)
    for mf, m, groups in chain:
        for file, rows in groups.items():
            for row in rows:
                group = file.removesuffix('.jsonl'); sid = row['sample_id']
                if sid in registry[group]:
                    raise ValueError('Repeated accepted knowledge/context identity')
                ref = source_ref(mf, file, row); registry[group][sid] = (row, ref); entries[group].append((row, ref))
    prior_knowledge = {}
    for row, rr in entries['original-knowledge']:
        if row['exact_text_sha256'] in prior_knowledge:
            raise ValueError('Repeated accepted original prose text identity')
        prior_knowledge[row['exact_text_sha256']] = rr
    for path, h in p['prior_guidance_manifests'].items():
        _, groups = checked_manifest(ROOT / path, h)
        for row in groups['guidance-knowledge.jsonl']:
            prior_knowledge.setdefault(row['exact_text_sha256'], source_ref(path, 'guidance-knowledge.jsonl', row))
    trees = {}; tree_hashes = {}
    for inventory in q['candidate_tree_inventories']:
        raw = (ROOT / inventory['path']).read_bytes()
        if sha(raw) != inventory['sha256']:
            raise ValueError('Frozen source tree metadata SHA differs')
        tree = json.loads(raw)
        if tree['sha'] != inventory['tree_sha'] or tree['truncated'] is not False:
            raise ValueError('Partial or different upstream source tree metadata')
        tree_hashes[inventory['path']] = inventory['sha256']
        if tree['sha'] == '0d03d8f9c0c68fae566e10cc6fb0e1768437561a':
            trees = {BASE + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'qualification_sha256': p['source_qualification_sha256'],
        'parent_knowledge_manifest_sha256': p['parent_knowledge_manifest_sha256'],
        'all_prior_knowledge_manifests': {mf: sha((ROOT / mf).read_bytes()) for mf, _, _ in chain},
        'parent_profile_reference_overlay_manifest_sha256': p['parent_profile_reference_overlay_manifest_sha256'],
        'prior_guidance_manifests': p['prior_guidance_manifests'], 'source_file_sha256': {path: e['sha256'] for path, e in p['source_files'].items()},
        'source_tree_metadata_sha256': tree_hashes, 'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json')
        if old['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Changed source increment requires a new output version')
        print(json.dumps({'state': 'unchanged_after_all_source_parent_script_and_output_sha_verification', 'counts': old['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT)); groups = collections.defaultdict(list)
    def add(group, row):
        old = registry[group].get(row['sample_id'])
        if old:
            if digest(old[0]) != digest(row):
                raise ValueError('Immutable earlier source record differs')
            return old[1]
        groups[group].append(row); rr = source_ref(mf, group + '.jsonl', row); registry[group][row['sample_id']] = (row, rr); return rr
    def provenance(path):
        return {'source_repo': REPO, 'source_revision': REVISION, 'source_path': path,
            'source_file_sha256': p['source_files'][path]['sha256'], 'source_git_blob_sha': p['source_files'][path]['git_blob_sha']}
    module_path = BASE + 'module.textproto'; fields = literal_fields(source[module_path])
    module = {'sample_id': 'gf-knowledge-module-' + digest([REPO, REVISION, module_path, p['source_files'][module_path]['sha256']])[:24],
        **provenance(module_path), 'source_fields_original_in_order': fields, 'source_values_repaired': False}
    if module['sample_id'] not in registry['source-modules']:
        raise ValueError('This increment reuses the already accepted original source module')
    module_ref = add('source-modules', module); native_order = [f['decoded_value_original'] for f in fields if f['source_field_original'] == 'lessons']
    old_articles = {row['lesson_id_original']: (row, rr) for row, rr in entries['source-articles']}
    if len(old_articles) != len(entries['source-articles']):
        raise ValueError('Ambiguous earlier lesson identity')
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    selected = p['selected_lesson_ids_in_original_module_order']; selected_new_lessons(native_order, old_articles, selected, available)
    article_fields = {sid: literal_fields(source[BASE + 'lessons/' + sid + '/lesson.textproto']) for sid in selected}
    needed = {f['decoded_value_original'] for rows in article_fields.values() for f in rows if f['source_field_original'] in ('authors', 'reviewers')}
    contributor_refs = {}; reused_contributors = 0
    for block in contributor_blocks(source[CONTRIBUTORS]):
        if block['source_name_original'] in needed:
            row = {'sample_id': 'gf-knowledge-contributor-' + digest([REPO, REVISION, p['source_files'][CONTRIBUTORS]['sha256'], block])[:24],
                **provenance(CONTRIBUTORS), **block, 'external_links_followed': False, 'person_identity_independently_certified': False}
            reused_contributors += row['sample_id'] in registry['source-contributors']; contributor_refs[block['source_name_original']] = add('source-contributors', row)
    article_refs = {sid: rr for sid, (_, rr) in old_articles.items()}; new_articles = {}
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/lesson.textproto'; body = BASE + 'lessons/' + sid + '/content.md'
        titles = [f['decoded_value_original'] for f in article_fields[sid] if f['source_field_original'] == 'name']
        if len(titles) != 1 or body not in source:
            raise ValueError('New article requires one original title and its exact source body')
        row = {'sample_id': 'gf-knowledge-article-' + digest([REPO, REVISION, path, p['source_files'][path]['sha256']])[:24],
            **provenance(path), 'lesson_id_original': sid, 'source_article_title_original': titles[0], 'source_fields_original_in_order': article_fields[sid],
            'source_body_path': body, 'source_body_sha256': p['source_files'][body]['sha256'], 'source_module_ref': module_ref,
            'source_values_repaired_or_field_order_changed': False, 'official_train_test_split_original': None}
        new_articles[sid] = row; article_refs[sid] = add('source-articles', row)
    for sid in selected:
        ar = article_refs[sid]
        for field in article_fields[sid]:
            key, value = field['source_field_original'], field['decoded_value_original']
            if key in ('authors', 'reviewers'):
                add('article-contributor-links', {'sample_id': 'gf-knowledge-article-contributor-' + digest([ar, field])[:24], 'source_article_ref': ar,
                    'source_field_original': field, 'source_contributor_ref': contributor_refs.get(value), 'resolution_is_exact_name_within_source_registry_only': True,
                    'role_is_editorial_attribution_not_preference_vote': True, 'independent_human_identity_inferred': False})
            elif key in ('prev_lessons', 'next_lessons'):
                add('source-navigation-links', {'sample_id': 'gf-knowledge-navigation-' + digest([ar, field])[:24], 'source_article_ref': ar,
                    'source_field_original': field, 'selected_target_article_ref': article_refs.get(value), 'source_self_navigation_edge': value == sid,
                    'source_edge_repaired_or_dropped': False, 'target_resolution_scope': 'new_and_frozen_materialized_article_metadata_in_the_same_source_module'})
            elif key == 'topics':
                add('source-topic-links', {'sample_id': 'gf-knowledge-source-topic-' + digest([ar, field])[:24], 'source_article_ref': ar,
                    'source_field_original': field, 'source_topic_relabelled_or_semantically_inferred': False})
    old_deltas = {}
    for row, rr in entries['prior-source-relation-resolutions']:
        key = digest(row['original_source_relation_ref'])
        if key in old_deltas:
            raise ValueError('Repeated earlier source relation resolution')
        old_deltas[key] = row
    for group, kind in [('module-lesson-links', 'module_lesson'), ('source-navigation-links', 'navigation')]:
        for row, rr in entries[group]:
            delta = resolution_delta(row, rr, kind, article_refs, old_deltas)
            if delta:
                add('prior-source-relation-resolutions', delta)
    ordered = collections.defaultdict(list)
    for hold in p['source_scope_holds_and_exclusions']:
        path = hold['source_path']; text = source[path]; s = hold['source_span']
        if span(text, s['unicode_start'], s['unicode_end']) != s or hold['source_file_sha256'] != p['source_files'][path]['sha256']:
            raise ValueError('Pinned quote/editorial exclusion differs')
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(hold)[:24], **hold, 'source_text_copied_into_training_knowledge': False,
            'source_instructions_executed': False}; rr = add('source-scope-holds', row)
        ordered[path].append((s['unicode_start'], {'source_block_kind': hold['scope'], 'source_record_ref': rr}))
    figure_refs = {}; source_headings = {}; knowledge_refs = dict(prior_knowledge)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']; text = source[path]
        holds = [h['source_span'] for h in p['source_scope_holds_and_exclusions'] if h['source_path'] == path]
        prose, headings, figures, citations = article_structure(text, holds); source_headings[sid] = headings
        for heading in headings:
            row = {'sample_id': 'gf-knowledge-heading-' + digest([path, p['source_files'][path]['sha256'], heading])[:24],
                **provenance(path), 'source_article_ref': ar, **heading, 'source_markup_rendered': False}
            rr = add('source-headings', row); ordered[path].append((heading['source_span']['unicode_start'], {'source_block_kind': 'original_heading', 'source_record_ref': rr}))
            if paired_heading(text, heading) is not None:
                raise ValueError('A newly named pairing example requires a separately reviewed profile-reference scope')
        for item in prose:
            original = item['decoded_source_text_original']; h = sha(original.encode()); kr = knowledge_refs.get(h)
            if kr is None:
                row = {'sample_id': 'gf-original-typography-knowledge-' + digest([REPO, REVISION, h])[:24],
                    'decoded_source_text_original': original, 'exact_text_sha256': h, 'license': 'CC-BY-SA-4.0',
                    'original_text_rewritten': False, 'universal_aesthetic_or_independently_measured_truth': False, 'source_instructions_executed': False}
                kr = add('original-knowledge', row); knowledge_refs[h] = kr
            s = item['source_span']; row = {'sample_id': 'gf-typography-knowledge-occurrence-' + digest([path, p['source_files'][path]['sha256'], s])[:24],
                **provenance(path), 'source_article_ref': ar, 'source_span': s, 'source_heading_context_original': heading_context(headings, s['unicode_start']),
                'original_knowledge_ref': kr, 'attribution_is_from_original_article_metadata': True, 'source_qualifications_rewritten_or_generalized': False}
            rr = add('knowledge-occurrences', row); ordered[path].append((s['unicode_start'], {'source_block_kind': 'complete_original_author_prose', 'source_record_ref': rr}))
        for figure in figures:
            original = figure_text(text, figure); full = asset_path(path, original['image_path_original']); asset = trees.get(full)
            row = {'sample_id': 'gf-knowledge-figure-reference-' + digest([REPO, REVISION, path, original])[:24],
                **provenance(path), 'source_article_ref': ar, **original, 'source_asset_path_in_repository': full,
                'source_heading_context_original': heading_context(headings, figure.start()),
                'upstream_git_tree_asset_metadata_only': {'git_blob_sha': asset['sha'], 'publisher_size_bytes': asset['size']} if asset else None,
                'native_image_asset_bytes_available_or_checksum_verified': False, 'source_alt_caption_independently_visually_verified': False,
                'source_asset_or_markup_executed': False, 'native_font_permission_or_independent_design_inferred': False}
            rr = add('figure-source-associations', row); figure_refs[(path, digest(original['source_alt_span']))] = rr
            ordered[path].append((figure.start(), {'source_block_kind': 'inert_source_figure_alt_and_caption', 'source_record_ref': rr}))
        for citation in citations:
            row = {'sample_id': 'gf-knowledge-resource-list-' + digest([path, citation])[:24], **provenance(path), 'source_article_ref': ar,
                **citation, 'external_books_websites_or_download_links_followed': False}
            rr = add('source-resource-lists', row); ordered[path].append((citation['source_span']['unicode_start'], {'source_block_kind': 'inert_original_external_resource_list', 'source_record_ref': rr}))
    quality_refs = collections.defaultdict(list)
    for observation in p['source_text_quality_observations']:
        path = observation['source_path']; text = source[path]; s = observation['source_span']; key = (path, digest(s))
        if span(text, s['unicode_start'], s['unicode_end']) != s or key not in figure_refs:
            raise ValueError('Original alt-text quality observation scope differs')
        if observation['kind'] == 'source_alt_has_two_on_the_left_phrases_while_adjacent_original_prose_says_left_regular_right_semibold' and text[s['unicode_start']:s['unicode_end']].lower().count('on the left') != 2:
            raise ValueError('Keep the literal source left/left wording; do not silently repair it')
        sid = path[len(BASE + 'lessons/'):].split('/')[0]
        row = {'sample_id': 'gf-knowledge-source-wording-observation-' + digest(observation)[:24], **observation,
            'source_article_ref': article_refs[sid], 'source_figure_ref': figure_refs[key],
            'interpretation_scope': 'original_source_prose_and_alt_wording_only', 'suggested_text_replacement': None}
        quality_refs[sid].append(add('source-text-quality-observations', row))
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']
        add('article-training-contexts', {'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])],
            'source_text_quality_observation_refs': quality_refs[sid], 'source_quote_or_editorial_gaps_are_explicit': True,
            'raw_article_file_copied_or_source_text_rewritten': False, 'native_image_training_readiness_or_human_preference_vote_inferred': False})
    for row in groups['original-knowledge']:
        for topic, label, pattern in topics():
            hits = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()} for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if hits:
                add('literal-topic-index', {'sample_id': 'gf-knowledge-literal-topic-' + digest([row['sample_id'], topic, hits])[:24],
                    'original_knowledge_ref': source_ref(mf, 'original-knowledge.jsonl', row), 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_source_matches': hits, 'independently_verified_semantics_or_preference_inferred': False})
    counts = {'new_article_metadata_records': len(groups['source-articles']), 'new_module_metadata_records': len(groups['source-modules']),
        'new_contributor_context_records': len(groups['source-contributors']), 'old_contributor_records_reused': reused_contributors,
        'new_editorial_attribution_links': len(groups['article-contributor-links']), 'new_source_navigation_edges': len(groups['source-navigation-links']),
        'new_source_topic_links': len(groups['source-topic-links']), 'new_unique_original_author_prose_samples': len(groups['original-knowledge']),
        'new_original_prose_occurrences': len(groups['knowledge-occurrences']), 'new_original_heading_records': len(groups['source-headings']),
        'new_source_figure_metadata_associations': len(groups['figure-source-associations']),
        'new_source_caption_annotations': sum(row['source_caption_text_original'] is not None for row in groups['figure-source-associations']),
        'new_external_quote_or_comment_hold_records': len(groups['source-scope-holds']),
        'new_old_module_lesson_reference_resolutions': sum(row['source_relation_kind'] == 'module_lesson' for row in groups['prior-source-relation-resolutions']),
        'new_old_navigation_reference_resolutions': sum(row['source_relation_kind'] == 'navigation' for row in groups['prior-source-relation-resolutions']),
        'new_source_wording_observations_without_repair': len(groups['source-text-quality-observations']),
        'new_article_training_context_records': len(groups['article-training-contexts']), 'new_literal_topic_hits': len(groups['literal-topic-index']),
        'old_article_metadata_records_frozen': len(old_articles)}
    pre = p['preflight_not_yet_materialized']
    if (counts['new_original_prose_occurrences'], counts['new_source_figure_metadata_associations'], counts['new_source_caption_annotations'],
            counts['new_old_module_lesson_reference_resolutions'], counts['new_old_navigation_reference_resolutions']) != (
            pre['new_original_prose_blocks_not_yet_materialized'], pre['new_source_figures_not_image_bytes'], pre['new_original_caption_fields'],
            pre['old_module_membership_refs_newly_resolvable'], pre['old_navigation_edges_newly_resolvable']):
        raise ValueError('Reviewed source/body/previous-target-absence scope differs')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items()}
    if not groups['original-knowledge']:
        raise ValueError('No novel original knowledge; only verify unchanged earlier samples')
    root_manifest = chain[0][0]; license_file = ROOT / Path(root_manifest).parent / 'SOURCE_LICENSE.txt'
    if license_file.read_bytes() != source['cc-by-sa/LICENSE.txt'].encode():
        raise ValueError('Frozen legal-code bytes differ')
    m = {'state': 'novel_cc_by_sa_original_weight_width_optical_knowledge_and_source_reference_deltas_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'parent_knowledge_manifest': p['parent_knowledge_manifest'],
        'input_fingerprint': fp, 'counts': counts, 'source_license_reference': {'source_manifest': root_manifest,
            'path': str(Path(root_manifest).parent / 'SOURCE_LICENSE.txt'), 'sha256': sha(license_file.read_bytes())},
        'attribution': 'Original Google Fonts Knowledge guides by Elliot Jay Stocks; per-article editorial attribution and changes/selection preserved. CC-BY-SA-4.0 applies to content, not separate fonts. No endorsement implied.',
        'new_source_text_cache_bytes_reused_for_build': sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']),
        'old_grant_module_contributor_source_bytes_reused': sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']),
        'new_source_download_bytes': 0, 'new_source_candidates_or_scope_qualifications': 0, 'new_native_font_or_image_originals': 0,
        'new_font_profiles_or_author_pairing_examples': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations': ['Only genuinely new article/author occurrence/prose/figure records and previously unresolved exact source-reference deltas are emitted; accepted modules, contributor/article records, original text and font-profile references remain frozen.',
            'Weight/grade, screen/print, arbitrary width naming, optical-size axis cost and perceived distance statements retain all original caveats as authored source knowledge, never universal or independently measured font/glyph truth.',
            'The external book quotation retains its original source soft-hyphen bytes only in pinned provenance; editorial TODO is inert. Neither enters training prose or triggers external requests.',
            'Original figure alt text includes the source repeated left/left wording; the literal wording discrepancy is separately attributed, never corrected or visually verified. Original multiline caption line breaks remain.',
            'CC-BY-SA-4.0 grant, attribution and structural-change/selection notes apply to original knowledge. Fonts, external books/reports, SVG/image bytes, pixels, human identity and preference votes remain unverified/separately licensed.',
            'Source navigation is exact metadata, including all old self-edges and new unresolved targets. No archive cursor, old queue recovery, native-material count, source instruction execution or model-weight training is advanced.'],
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode(); size = sum(map(len, files.values()))
    if size > p['maximum_new_payload_bytes'] or any(len(raw) > 1024**2 for raw in files.values()) or shutil.disk_usage(ROOT).free < p['minimum_free_bytes'] + size:
        raise ValueError('New bounded knowledge payload or cloud reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.' + output.name + '-', dir=output.parent) as folder:
        temp = Path(folder) / 'verified'; temp.mkdir()
        for name, raw in files.items():
            (temp / name).write_bytes(raw)
        temp.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True); parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
