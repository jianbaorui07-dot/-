#!/usr/bin/env python3
"""Offline traceable CC-BY-SA original type-pairing prose and source-only context relations."""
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
from google_fonts_knowledge_source import article_structure, asset_path, contributor_blocks, figure_text, heading_context, literal_fields, paired_heading, source_ref

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-google-fonts-knowledge-pairing-001-plan.json'
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/choosing_type/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge.py', 'google_fonts_knowledge_source.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'collect_rico_train_metadata.py', 'distill_govuk_guidance.py',
    'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def checked_prior(path, expected, ancillary_files=()):
    if sha(path.read_bytes()) != expected:
        raise ValueError('Frozen existing source/knowledge manifest differs')
    m, groups = frozen(path)
    if {x.name for x in path.parent.iterdir() if x.is_file()} != {'manifest.json'} | {e['path'] for e in m['outputs']} | set(ancillary_files):
        raise ValueError('Unexpected frozen prior file set')
    fp = m['input_fingerprint']
    if isinstance(fp, dict):
        for name, h in fp.get('scripts', {}).items():
            if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != h:
                raise ValueError('Frozen earlier producer/helper fingerprint differs')
    return m, groups


def build(output):
    output = output.resolve(); p = json.loads(PLAN.read_text())
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed original content identity/license/offline scope')
    qualification = ROOT / p['source_qualification']
    if sha(qualification.read_bytes()) != p['source_qualification_sha256']:
        raise ValueError('Original content-scope qualification differs')
    q = json.loads(qualification.read_text()); source = {}
    for path, e in p['files'].items():
        raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
        if sha(raw) != e['sha256'] or len(raw) > p['maximum_new_source_text_file_bytes']:
            raise ValueError('Fixed source text SHA or bounded size differs')
        source[path] = raw.decode()
    if 'Everything within this folder structure is covered by that license.' not in source['cc-by-sa/README.md'] or 'ShareAlike 4.0 International' not in source['cc-by-sa/README.md']:
        raise ValueError('Explicit knowledge-content CC-BY-SA grant differs; do not substitute font/code licenses')
    if not source['cc-by-sa/LICENSE.txt'].startswith('Attribution-ShareAlike 4.0 International'):
        raise ValueError('Original legal text differs')
    prior_knowledge = {}
    for path, h in p['prior_knowledge_manifests'].items():
        _, groups = checked_prior(ROOT / path, h)
        for row in groups['guidance-knowledge.jsonl']:
            if row['exact_text_sha256'] in prior_knowledge:
                raise ValueError('Ambiguous repeated accepted original knowledge text')
            prior_knowledge[row['exact_text_sha256']] = source_ref(path, 'guidance-knowledge.jsonl', row)
    font_path = ROOT / p['formal_font_manifest']; fm, fg = checked_prior(font_path, p['formal_font_manifest_sha256'], ('README.md',))
    if (fm['source_repo'], fm['source_revision']) != (REPO, REVISION):
        raise ValueError('Formal font references belong to a different source version')
    fonts = collections.defaultdict(list)
    for row in fg['font-families.jsonl']:
        fonts[row['name']].append(source_ref(p['formal_font_manifest'], 'font-families.jsonl', row, 'profile_id'))
    trees = {}; tree_hashes = {}
    for inventory in q['candidate_tree_inventories']:
        path = ROOT / inventory['path']; raw = path.read_bytes()
        if sha(raw) != inventory['sha256']:
            raise ValueError('Pinned upstream tree metadata differs')
        tree = json.loads(raw)
        if tree['sha'] != inventory['tree_sha'] or tree['truncated'] is not False:
            raise ValueError('Unreviewed partial source tree inventory')
        tree_hashes[inventory['path']] = inventory['sha256']
        if tree['sha'] == '0d03d8f9c0c68fae566e10cc6fb0e1768437561a':
            trees = {BASE + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
    fp = {'plan_sha256': sha(PLAN.read_bytes()), 'qualification_sha256': p['source_qualification_sha256'],
        'source_file_sha256': {path: e['sha256'] for path, e in p['files'].items()}, 'source_tree_metadata_sha256': tree_hashes,
        'prior_knowledge_manifests': p['prior_knowledge_manifests'], 'formal_font_manifest_sha256': p['formal_font_manifest_sha256'],
        'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json')
        if old['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Changed knowledge inputs require a new version; preserve old artifacts')
        print(json.dumps({'state': 'unchanged_after_source_qualification_prior_scripts_and_output_sha_verification', 'counts': old['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT)); groups = collections.defaultdict(list)
    def add(group, row):
        groups[group].append(row); return source_ref(mf, group + '.jsonl', row)
    def provenance(path):
        return {'source_repo': REPO, 'source_revision': REVISION, 'source_path': path,
            'source_file_sha256': p['files'][path]['sha256'], 'source_git_blob_sha': p['files'][path]['git_blob_sha']}
    module_path = BASE + 'module.textproto'; fields = literal_fields(source[module_path])
    module = {'sample_id': 'gf-knowledge-module-' + digest([REPO, REVISION, module_path, p['files'][module_path]['sha256']])[:24],
        **provenance(module_path), 'source_fields_original_in_order': fields, 'source_values_repaired': False}
    module_ref = add('source-modules', module)
    selected = p['selected_lesson_ids_in_original_module_order']; native_order = [f['decoded_value_original'] for f in fields if f['source_field_original'] == 'lessons']
    if [sid for sid in native_order if sid in set(selected)] != selected or len(selected) != len(set(selected)) or len(selected) != 3:
        raise ValueError('Reviewed three original article identities/order differ')
    article_fields = {sid: literal_fields(source[BASE + 'lessons/' + sid + '/lesson.textproto']) for sid in selected}
    needed = {f['decoded_value_original'] for rows in article_fields.values() for f in rows if f['source_field_original'] in ('authors', 'reviewers')}
    contributor_refs = {}
    for block in contributor_blocks(source[CONTRIBUTORS]):
        if block['source_name_original'] in needed:
            row = {'sample_id': 'gf-knowledge-contributor-' + digest([REPO, REVISION, p['files'][CONTRIBUTORS]['sha256'], block])[:24],
                **provenance(CONTRIBUTORS), **block, 'external_links_followed': False, 'person_identity_independently_certified': False}
            contributor_refs[block['source_name_original']] = add('source-contributors', row)
    article_refs = {}; article_records = {}
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/lesson.textproto'; body_path = BASE + 'lessons/' + sid + '/content.md'
        titles = [f['decoded_value_original'] for f in article_fields[sid] if f['source_field_original'] == 'name']
        if len(titles) != 1 or not titles[0]:
            raise ValueError('One exact original article title required')
        row = {'sample_id': 'gf-knowledge-article-' + digest([REPO, REVISION, path, p['files'][path]['sha256']])[:24],
            **provenance(path), 'lesson_id_original': sid, 'source_article_title_original': titles[0],
            'source_fields_original_in_order': article_fields[sid], 'source_body_path': body_path,
            'source_body_sha256': p['files'][body_path]['sha256'], 'source_module_ref': module_ref,
            'source_values_repaired_or_field_order_changed': False, 'official_train_test_split_original': None}
        article_records[sid] = row; article_refs[sid] = add('source-articles', row)
    for field in fields:
        if field['source_field_original'] == 'lessons':
            sid = field['decoded_value_original']; add('module-lesson-links', {
                'sample_id': 'gf-knowledge-module-lesson-' + digest([module_ref, field])[:24], 'source_module_ref': module_ref,
                'source_field_original': field, 'selected_article_metadata_ref': article_refs.get(sid),
                'target_resolution_scope': 'only_the_three_selected_article_metadata_records', 'unselected_article_body_materialized': False})
    for sid in selected:
        ar = article_refs[sid]
        for field in article_fields[sid]:
            key = field['source_field_original']; value = field['decoded_value_original']
            if key in ('authors', 'reviewers'):
                add('article-contributor-links', {'sample_id': 'gf-knowledge-article-contributor-' + digest([ar, field])[:24],
                    'source_article_ref': ar, 'source_field_original': field, 'source_contributor_ref': contributor_refs.get(value),
                    'resolution_is_exact_name_within_source_registry_only': True, 'role_is_editorial_attribution_not_preference_vote': True,
                    'independent_human_identity_inferred': False})
            elif key in ('prev_lessons', 'next_lessons'):
                add('source-navigation-links', {'sample_id': 'gf-knowledge-navigation-' + digest([ar, field])[:24],
                    'source_article_ref': ar, 'source_field_original': field, 'selected_target_article_ref': article_refs.get(value),
                    'source_self_navigation_edge': value == sid, 'source_edge_repaired_or_dropped': False,
                    'target_resolution_scope': 'only_the_three_selected_article_metadata_records'})
            elif key == 'topics':
                add('source-topic-links', {'sample_id': 'gf-knowledge-source-topic-' + digest([ar, field])[:24],
                    'source_article_ref': ar, 'source_field_original': field, 'source_topic_relabelled_or_semantically_inferred': False})
    source_holds = p['source_scope_holds_and_exclusions']; ordered = collections.defaultdict(list)
    for h in source_holds:
        path = h['source_path']; text = source[path]; s = h['source_span']
        from distill_uswds_type_spacing import span
        if span(text, s['unicode_start'], s['unicode_end']) != s or h['source_file_sha256'] != p['files'][path]['sha256']:
            raise ValueError('Pinned quote/editorial exclusion differs')
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(h)[:24], **h, 'source_text_copied_into_training_knowledge': False,
            'source_instructions_executed': False}; hr = add('source-scope-holds', row)
        ordered[path].append((s['unicode_start'], {'source_block_kind': h['scope'], 'source_record_ref': hr}))
    knowledge_refs = dict(prior_knowledge)
    for sid in selected:
        record = article_records[sid]; ar = article_refs[sid]; path = record['source_body_path']; text = source[path]
        holds = [h['source_span'] for h in source_holds if h['source_path'] == path]
        prose, headings, figures, citations = article_structure(text, holds)
        for heading in headings:
            row = {'sample_id': 'gf-knowledge-heading-' + digest([path, p['files'][path]['sha256'], heading])[:24],
                **provenance(path), 'source_article_ref': ar, **heading, 'source_markup_rendered': False}
            rr = add('source-headings', row); ordered[path].append((heading['source_span']['unicode_start'], {'source_block_kind': 'original_heading', 'source_record_ref': rr}))
            pair = paired_heading(text, heading)
            if pair:
                family_refs = [{'source_family_name_original': x['name_original'], 'exact_formal_family_profile_refs': fonts.get(x['name_original'], []),
                    'name_match_scope': 'exact_original_label_only_in_the_frozen_334_family_catalog', 'native_font_bytes_reverified_in_this_workspace': False}
                    for x in pair['source_names_and_urls_original']]
                add('author-proposed-font-pairings', {'sample_id': 'gf-knowledge-source-font-pair-' + digest([rr, pair])[:24],
                    'source_article_ref': ar, 'source_heading_ref': rr, **pair, 'separate_original_font_profile_refs': family_refs,
                    'relationship_type': 'author_proposed_named_typeface_pairing_example_only', 'human_preference_vote_or_strict_pairwise_relation': False,
                    'font_license_design_identity_or_measured_visual_compatibility_inferred': False})
        for item in prose:
            original = item['decoded_source_text_original']; h = sha(original.encode()); kr = knowledge_refs.get(h)
            if kr is None:
                row = {'sample_id': 'gf-original-typography-knowledge-' + digest([REPO, REVISION, h])[:24],
                    'decoded_source_text_original': original, 'exact_text_sha256': h, 'license': 'CC-BY-SA-4.0',
                    'original_text_rewritten': False, 'universal_aesthetic_or_independently_measured_truth': False,
                    'source_instructions_executed': False}
                kr = add('original-knowledge', row); knowledge_refs[h] = kr
            s = item['source_span']; row = {'sample_id': 'gf-typography-knowledge-occurrence-' + digest([path, p['files'][path]['sha256'], s])[:24],
                **provenance(path), 'source_article_ref': ar, 'source_span': s, 'source_heading_context_original': heading_context(headings, s['unicode_start']),
                'original_knowledge_ref': kr, 'attribution_is_from_original_article_metadata': True, 'source_qualifications_rewritten_or_generalized': False}
            rr = add('knowledge-occurrences', row); ordered[path].append((s['unicode_start'], {'source_block_kind': 'complete_original_author_prose', 'source_record_ref': rr}))
        for figure in figures:
            original = figure_text(text, figure); full_path = asset_path(path, original['image_path_original']); entry = trees.get(full_path)
            row = {'sample_id': 'gf-knowledge-figure-reference-' + digest([REPO, REVISION, path, original])[:24],
                **provenance(path), 'source_article_ref': ar, **original, 'source_asset_path_in_repository': full_path,
                'source_heading_context_original': heading_context(headings, figure.start()),
                'upstream_git_tree_asset_metadata_only': {'git_blob_sha': entry['sha'], 'publisher_size_bytes': entry['size']} if entry else None,
                'native_image_asset_bytes_available_or_checksum_verified': False, 'source_alt_caption_independently_visually_verified': False,
                'source_asset_or_markup_executed': False, 'native_font_permission_or_independent_design_inferred': False}
            rr = add('figure-source-associations', row); ordered[path].append((figure.start(), {'source_block_kind': 'inert_source_figure_alt_and_caption', 'source_record_ref': rr}))
        for citation in citations:
            row = {'sample_id': 'gf-knowledge-resource-list-' + digest([path, citation])[:24], **provenance(path), 'source_article_ref': ar,
                **citation, 'external_books_websites_or_download_links_followed': False}
            rr = add('source-resource-lists', row); ordered[path].append((citation['source_span']['unicode_start'], {'source_block_kind': 'inert_original_external_resource_list', 'source_record_ref': rr}))
        add('article-training-contexts', {'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])],
            'source_quote_or_editorial_gaps_are_explicit': True, 'raw_article_file_copied_or_source_text_rewritten': False,
            'native_image_training_readiness_or_human_preference_vote_inferred': False})
    for row in groups['original-knowledge']:
        for topic, label, pattern in topics():
            hits = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()} for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if hits:
                add('literal-topic-index', {'sample_id': 'gf-knowledge-literal-topic-' + digest([row['sample_id'], topic, hits])[:24],
                    'original_knowledge_ref': source_ref(mf, 'original-knowledge.jsonl', row), 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_source_matches': hits, 'independently_verified_semantics_or_preference_inferred': False})
    counts = {'source_article_metadata_records': len(groups['source-articles']), 'source_module_metadata_records': len(groups['source-modules']),
        'source_contributor_context_records': len(groups['source-contributors']), 'original_editorial_attribution_links': len(groups['article-contributor-links']),
        'original_module_lesson_links': len(groups['module-lesson-links']), 'original_navigation_edges': len(groups['source-navigation-links']),
        'original_self_navigation_edges_retained': sum(row['source_self_navigation_edge'] for row in groups['source-navigation-links']),
        'original_source_topic_links': len(groups['source-topic-links']), 'new_unique_original_author_prose_knowledge_samples': len(groups['original-knowledge']),
        'new_original_prose_occurrences': len(groups['knowledge-occurrences']), 'source_original_heading_records': len(groups['source-headings']),
        'source_figure_metadata_associations': len(groups['figure-source-associations']), 'source_original_alt_annotations': len(groups['figure-source-associations']),
        'source_original_caption_annotations': sum(row['source_caption_text_original'] is not None for row in groups['figure-source-associations']),
        'author_proposed_named_pairing_examples_not_votes': len(groups['author-proposed-font-pairings']),
        'exact_existing_formal_font_profile_refs': sum(len(x['exact_formal_family_profile_refs']) for row in groups['author-proposed-font-pairings'] for x in row['separate_original_font_profile_refs']),
        'source_scope_hold_and_comment_records': len(groups['source-scope-holds']), 'grounded_article_context_records': len(groups['article-training-contexts']),
        'new_literal_topic_hits': len(groups['literal-topic-index'])}
    if (counts['source_figure_metadata_associations'], counts['source_original_caption_annotations'], counts['original_self_navigation_edges_retained']) != (17, 3, 1):
        raise ValueError('Reviewed source figure/caption/navigation scope differs')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items()}
    files['SOURCE_LICENSE.txt'] = source['cc-by-sa/LICENSE.txt'].encode()
    files['ATTRIBUTION.txt'] = ('Google Fonts Knowledge; original guides by Elliot Jay Stocks, with editorial reviewers recorded per article.\n'
        'Source: https://github.com/google/fonts/tree/' + REVISION + '/cc-by-sa/knowledge\n'
        'Content: Creative Commons Attribution-ShareAlike 4.0 International, https://creativecommons.org/licenses/by-sa/4.0/ .\n'
        'Changes: selected and structured into traceable original-prose samples and source metadata associations; original prose not rewritten. The pinned external quotation and editorial comments are excluded from training prose. No endorsement implied.\n').encode()
    m = {'state': 'original_cc_by_sa_type_pairing_knowledge_with_source_attribution_and_metadata_only_figures_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(PLAN.relative_to(ROOT)), 'input_fingerprint': fp, 'counts': counts,
        'source_text_bytes_reused': sum(e['bytes'] for e in p['files'].values()), 'new_source_download_bytes': 0,
        'new_independent_source_candidates': 0, 'new_source_scope_qualification_records': 0, 'new_native_font_families_or_metadata_profiles': 0,
        'new_original_images_archived': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0, 'new_strict_pairwise_preference_relations': 0,
        'raw_material_counters_advanced': False, 'source_code_editorial_or_navigation_instructions_executed': False, 'model_training': 'not_performed',
        'limitations': ['Only the three reviewed original article prose samples and metadata/context associations are materialized; native article files and whole raw candidate corpora stay out of Git.',
            'CC-BY-SA-4.0 applies to the original knowledge contents; attribution, ShareAlike and indication of selection/structuring are retained. Independent font files, external books/sites and earlier profile licenses remain separate.',
            'Editorial reviewers/authors and named typeface pairing examples are source attribution/recommendations, never measured human votes or strict pairwise preferences.',
            'Seventeen source figure paths/alt texts and three captions remain source-only statements. Upstream tree blob/size values do not verify any locally downloaded image bytes, pixels or independent designs.',
            'The exact external-book blockquote stays provenance-only, three editorial TODO comments stay inert, and the original same-designer next_lessons self-edge is retained without repair.',
            'Source caveats, grammar, headings, field occurrence order and empty values remain original; no universal font compatibility, glyph metrics, human identities or visual training readiness are certified.',
            'Accepted font metadata and previous knowledge are immutable references. No fonts, SVGs, images, external articles/books/videos, old raw queue cursor, Release upload or student-model weights were produced.'],
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode(); size = sum(map(len, files.values()))
    if size > p['maximum_new_payload_bytes'] or any(len(raw) > 1024**2 for raw in files.values()) or shutil.disk_usage(ROOT).free < p['minimum_free_bytes'] + size:
        raise ValueError('Bounded derived knowledge payload or cloud reserve reached')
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
