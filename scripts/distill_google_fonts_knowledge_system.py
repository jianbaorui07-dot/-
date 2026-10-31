#!/usr/bin/env python3
"""Original designer/vertical-system/authenticity/language knowledge, literal table cells and exact old module reuse."""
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
from google_fonts_knowledge_increment_refs import resolution_delta
from google_fonts_knowledge_source import contributor_blocks, heading_context, literal_fields, paired_heading, source_ref
from google_fonts_knowledge_system_source import asset_path, structured_system_article
from google_fonts_knowledge_existing_module import exact_existing_module
from google_fonts_knowledge_increment_refs import selected_new_lessons
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/using_type/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge_system.py', 'google_fonts_knowledge_system_source.py', 'google_fonts_knowledge_existing_module.py', 'google_fonts_knowledge_crlf_lists.py', 'distill_google_fonts_knowledge_increment.py',
    'google_fonts_knowledge_increment_refs.py', 'google_fonts_knowledge_source.py',
    'collect_rico_train_metadata.py', 'distill_govuk_guidance.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    refinement_path = ROOT / 'intake/discovery/20261031-google-fonts-knowledge-using-type-system-001-boundary-refinement.json'
    refinement = json.loads(refinement_path.read_bytes())
    if refinement['original_plan'] != str(plan_path.relative_to(ROOT)) or refinement['original_plan_sha256'] != sha(plan_path.read_bytes()) or refinement['new_source_download_bytes'] != 0 or refinement['original_source_values_repaired'] is not False:
        raise ValueError('Original source boundary refinement must match the unchanged accepted preflight plan')
    if (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed fixed source/content-license/offline scope')
    if p['selected_lesson_ids_in_original_module_order'] != ['from_type_to_logotype', 'vertical_spacing_and_line_height_in_design_systems', 'how_to_make_type_feel_authentic', 'language_support_in_fonts'] or p['source_module_original_path'] != BASE + 'module.textproto' or p['source_text_quality_observations'] or p['source_scope_holds_and_exclusions']:
        raise ValueError('Only the reviewed existing-module designer/system/authenticity/language subset without source holds is supported')
    qualification = ROOT / p['source_qualification']
    if sha(qualification.read_bytes()) != p['source_qualification_sha256']:
        raise ValueError('Frozen explicit content qualification differs')
    q = json.loads(qualification.read_text()); source = {}
    additional = ROOT / p['additional_source_qualification']
    if sha(additional.read_bytes()) != p['additional_source_qualification_sha256']:
        raise ValueError('Frozen new original module-path qualification differs')
    aq = json.loads(additional.read_bytes())
    if (aq['source_repo'], aq['source_revision'], aq['source_content_license']) != (REPO, REVISION, 'CC-BY-SA-4.0') or aq['source_files'] != p['source_files'] or aq['candidate_tree_inventories'] != p['candidate_tree_inventories']:
        raise ValueError('Original new module-path source scope differs from fixed plan')
    checked_manifest(ROOT / p['parent_explicit_name_reference_overlay_manifest'], p['parent_explicit_name_reference_overlay_manifest_sha256'])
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
    for inventory in aq['candidate_tree_inventories']:
        raw = (ROOT / inventory['path']).read_bytes()
        if sha(raw) != inventory['sha256']:
            raise ValueError('Frozen source tree metadata SHA differs')
        tree = json.loads(raw)
        if tree['sha'] != inventory['tree_sha'] or tree['truncated'] is not False:
            raise ValueError('Partial or different upstream source tree metadata')
        tree_hashes[inventory['path']] = inventory['sha256']
        if tree['sha'] == '1d1a92aa1cfafb53fe57c7486f8fa59c77c62c26':
            trees = {BASE + 'lessons/' + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
    fp = {'source_boundary_refinement_sha256':sha(refinement_path.read_bytes()),'additional_source_qualification_sha256': p['additional_source_qualification_sha256'],
        'parent_explicit_name_reference_overlay_manifest_sha256': p['parent_explicit_name_reference_overlay_manifest_sha256'], 'plan_sha256': sha(plan_path.read_bytes()), 'qualification_sha256': p['source_qualification_sha256'],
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
    module_ref = exact_existing_module(module, entries['source-modules'])
    old_articles = {row['lesson_id_original']: (row, rr) for row, rr in entries['source-articles']}
    if len(old_articles) != len(entries['source-articles']):
        raise ValueError('Ambiguous earlier lesson identity')
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    selected = p['selected_lesson_ids_in_original_module_order']
    native_order = [f['decoded_value_original'] for f in fields if f['source_field_original'] == 'lessons']
    if len(native_order) != 24 or len(set(native_order)) != 24: raise ValueError('Retain the exact 24 original module fields')
    selected_new_lessons(native_order, old_articles, selected, available)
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
                    'source_edge_repaired_or_dropped': False, 'target_resolution_scope': 'exact_new_and_frozen_materialized_article_ids_at_same_source_revision_cross_module_allowed'})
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
                delta = {**delta, 'effective_target_resolution_scope': 'exact_new_and_frozen_materialized_article_ids_at_same_source_revision_cross_module_allowed'}
                add('prior-source-relation-resolutions', delta)
    ordered = collections.defaultdict(list)
    for hold in p['source_scope_holds_and_exclusions']:
        path = hold['source_path']; text = source[path]; s = hold['source_span']
        if span(text, s['unicode_start'], s['unicode_end']) != s or hold['source_file_sha256'] != p['source_files'][path]['sha256']:
            raise ValueError('Pinned quote/editorial exclusion differs')
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(hold)[:24], **hold, 'source_text_copied_into_training_knowledge': False,
            'source_instructions_executed': False}; rr = add('source-scope-holds', row)
        ordered[path].append((s['unicode_start'], {'source_block_kind': hold['scope'], 'source_record_ref': rr}))
    knowledge_refs = dict(prior_knowledge)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']; text = source[path]
        holds = [h for h in p['source_scope_holds_and_exclusions'] if h['source_path'] == path]
        boundaries = [b for b in p['reviewed_additional_grammar_boundaries'] if b['source_path'] == path]
        table_boundaries = [b for b in p['source_table_boundaries'] if b['source_path'] == path]
        heading_boundaries = [b for b in refinement['reviewed_unblanked_heading_boundaries'] if b['source_path'] == path]
        if any(b['source_file_sha256'] != p['source_files'][path]['sha256'] for b in heading_boundaries): raise ValueError('Pinned adjacent heading source SHA differs')
        prose, headings, images, lists, tables = structured_system_article(text, holds, boundaries, table_boundaries, heading_boundaries)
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
        for original in images:
            full = asset_path(path, original['image_path_original']); asset = trees.get(full)
            position = original['source_figure_span']['unicode_start']
            row = {'sample_id': 'gf-knowledge-figure-reference-' + digest([REPO, REVISION, path, original])[:24],
                **provenance(path), 'source_article_ref': ar, **original, 'source_asset_path_in_repository': full,
                'source_heading_context_original': heading_context(headings, position),
                'upstream_git_tree_asset_metadata_only': {'git_blob_sha': asset['sha'], 'publisher_size_bytes': asset['size']} if asset else None,
                'native_image_asset_bytes_available_or_checksum_verified': False, 'source_alt_caption_independently_visually_verified': False,
                'source_asset_or_markup_executed': False, 'native_font_permission_or_independent_design_inferred': False}
            rr = add('figure-source-associations', row)
            ordered[path].append((position, {'source_block_kind': 'inert_' + original['source_reference_syntax_original'] + '_alt_and_caption', 'source_record_ref': rr}))
        for original in lists:
            row = {'sample_id': 'gf-knowledge-source-literal-list-' + digest([path, original])[:24], **provenance(path),
                'source_article_ref': ar, **original, 'source_heading_context_original': heading_context(headings, original['source_span']['unicode_start']),
                'source_list_or_external_links_executed': False, 'source_items_relabelled_as_independent_preference_or_universal_rules': False}
            rr = add('source-literal-lists', row)
            ordered[path].append((original['source_span']['unicode_start'], {'source_block_kind': original['source_list_role'], 'source_record_ref': rr}))
        for original in tables:
            ts = original['source_table_span']; header = original['source_rows_original_in_order'][0]; separator = original['source_rows_original_in_order'][1]
            header_values = [c['source_cell_content_without_ascii_delimiter_padding'] for c in header['source_cells_original_in_order']]
            header_refs = []; row_refs = []; by_category = collections.defaultdict(list); missing_pipes = []
            for source_row in [header] + original['source_rows_original_in_order'][2:]:
                cell_refs = []
                for cell in source_row['source_cells_original_in_order']:
                    row = {'sample_id': 'gf-knowledge-source-table-cell-' + digest([REPO, REVISION, path, ts, source_row['source_row_ordinal_including_header_separator'], cell])[:24],
                        **provenance(path), 'source_article_ref': ar, 'source_table_span': ts,
                        'source_row_ordinal_including_header_separator': source_row['source_row_ordinal_including_header_separator'], 'source_row_role': source_row['source_row_role'],
                        'source_column_header_original': header_values[cell['source_cell_column_ordinal']], **cell,
                        'source_code_category_or_language_description_repaired': False, 'independent_language_metadata_or_current_noto_truth_inferred': False}
                    cell_refs.append(add('source-table-cells', row))
                if source_row['source_row_role'] == 'original_header_row':
                    header_refs = cell_refs; continue
                raw_values = [c['source_cell_content_without_ascii_delimiter_padding'] for c in source_row['source_cells_original_in_order']]
                row = {'sample_id': 'gf-knowledge-original-language-reference-row-' + digest([REPO, REVISION, path, ts, source_row])[:24],
                    **provenance(path), 'source_article_ref': ar, 'source_table_span': ts,
                    **{key: value for key, value in source_row.items() if key != 'source_cells_original_in_order'},
                    'source_data_row_ordinal': source_row['source_row_ordinal_including_header_separator'] - 2,
                    'original_code_description_category_content_in_column_order': raw_values, 'source_cell_refs_in_original_column_order': cell_refs,
                    'source_code_or_classification_corrected_or_aliased': False, 'independent_language_metadata_current_noto_truth_or_human_vote_inferred': False}
                rr = add('source-language-reference-rows', row); row_refs.append(rr); by_category[raw_values[2]].append(rr)
                if not source_row['source_row_has_trailing_pipe_original']:
                    missing_pipes.append({'source_row_ordinal_including_header_separator': source_row['source_row_ordinal_including_header_separator'], 'source_row_span': source_row['source_row_span']})
            boundary = next(b for b in table_boundaries if b['source_span'] == ts)
            if missing_pipes != boundary['source_rows_missing_trailing_pipe'] or {label: len(refs) for label, refs in by_category.items()} != boundary['original_category_row_counts_not_verified_language_truth']:
                raise ValueError('Retain original table category values, row order and missing trailing delimiters')
            row = {'sample_id': 'gf-knowledge-original-language-reference-table-' + digest([REPO, REVISION, path, ts, header_refs, row_refs])[:24],
                **provenance(path), 'source_article_ref': ar, 'source_table_role': original['source_table_role'], 'source_table_span': ts,
                'source_column_headers_original_in_order': header_values, 'source_header_row_original': {key: value for key, value in header.items() if key != 'source_cells_original_in_order'},
                'source_header_cell_refs_in_original_column_order': header_refs, 'source_separator_row_syntax_only_original': separator,
                'source_data_row_refs_in_original_order': row_refs, 'source_rows_missing_trailing_pipe_preserved': missing_pipes,
                'source_table_or_link_text_executed': False, 'source_codes_or_category_labels_normalized': False,
                'independent_language_truth_font_readiness_or_vote_inferred': False}
            tr = add('source-literal-tables', row); ordered[path].append((ts['unicode_start'], {'source_block_kind': original['source_table_role'], 'source_record_ref': tr}))
            for category, refs in by_category.items():
                add('source-language-category-index', {'sample_id': 'gf-knowledge-original-language-category-index-' + digest([tr, category, refs])[:24],
                    'source_table_ref': tr, 'source_literal_category_original': category, 'source_category_column_header_cell_ref': header_refs[2],
                    'original_language_row_refs_in_source_order': refs, 'declared_category_row_count': len(refs),
                    'source_category_is_original_author_annotation_only': True, 'verified_global_language_ontology_or_new_font_design_or_human_vote_inferred': False})
    quality_refs = collections.defaultdict(list)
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
    counts = {'new_article_metadata_records': len(groups['source-articles']), 'new_module_metadata_records': 0,
        'new_contributor_context_records': len(groups['source-contributors']), 'old_contributor_records_reused': reused_contributors,
        'new_editorial_attribution_links': len(groups['article-contributor-links']), 'new_source_navigation_edges': len(groups['source-navigation-links']),
        'new_source_topic_links': len(groups['source-topic-links']), 'new_unique_original_author_prose_samples': len(groups['original-knowledge']),
        'new_original_prose_occurrences': len(groups['knowledge-occurrences']), 'new_original_heading_records': len(groups['source-headings']),
        'new_source_figure_metadata_associations': len(groups['figure-source-associations']),
        'new_source_caption_annotations': sum(row['source_caption_text_original'] is not None for row in groups['figure-source-associations']),
        'new_code_or_editorial_hold_records': 0,
        'new_old_module_lesson_reference_resolutions': sum(row['source_relation_kind'] == 'module_lesson' for row in groups['prior-source-relation-resolutions']),
        'new_old_navigation_reference_resolutions': sum(row['source_relation_kind'] == 'navigation' for row in groups['prior-source-relation-resolutions']),
        'new_inert_svg_source_paths': sum(row['image_path_original'].endswith('.svg') for row in groups['figure-source-associations']),
        'new_inert_jpg_source_paths': sum(row['image_path_original'].endswith('.jpg') for row in groups['figure-source-associations']),
        'new_original_module_lesson_relations': 0,
        'new_wrapped_source_figure_references': sum(row['source_reference_syntax_original'] == 'html_figure' for row in groups['figure-source-associations']),
        'new_source_literal_list_records': len(groups['source-literal-lists']),
        'new_source_literal_list_items': sum(len(row['source_items_original_in_order']) for row in groups['source-literal-lists']),
        'remaining_unmaterialized_existing_module_targets': sum(row['source_module_ref'] == module_ref and article_refs.get(row['source_field_original']['decoded_value_original']) is None for row, rr in entries['module-lesson-links']),
        'new_source_list_nested_item_lines': sum(item['source_parent_item_ordinal_from_indentation'] is not None for row in groups['source-literal-lists'] for item in row['source_items_original_in_order']),
        'new_source_list_lead_lines': sum(row['source_lead_original'] is not None for row in groups['source-literal-lists']),
        'new_original_language_reference_tables': len(groups['source-literal-tables']), 'new_original_language_data_rows': len(groups['source-language-reference-rows']),
        'new_original_header_and_data_cells': len(groups['source-table-cells']), 'new_original_category_index_records': len(groups['source-language-category-index']),
        'original_language_rows_missing_trailing_pipe_preserved': sum(not row['source_row_has_trailing_pipe_original'] for row in groups['source-language-reference-rows']),
        'new_source_wording_observations_without_repair': 0,
        'new_article_training_context_records': len(groups['article-training-contexts']), 'new_literal_topic_hits': len(groups['literal-topic-index']),
        'old_article_metadata_records_frozen': len(old_articles)}
    pre = p['preflight_not_yet_materialized']
    expected = {'new_article_metadata_records': 4, 'new_module_metadata_records': 0, 'new_contributor_context_records': 4,
        'old_contributor_records_reused': 7, 'new_editorial_attribution_links': 14, 'new_source_navigation_edges': 8,
        'new_source_topic_links': 6, 'new_unique_original_author_prose_samples': 97, 'new_original_prose_occurrences': 98,
        'new_original_heading_records': 22, 'new_source_figure_metadata_associations': 62, 'new_source_caption_annotations': 12,
        'new_code_or_editorial_hold_records': 0, 'new_old_module_lesson_reference_resolutions': 4,
        'new_old_navigation_reference_resolutions': 1, 'new_inert_svg_source_paths': 50, 'new_inert_jpg_source_paths': 12,
        'new_original_module_lesson_relations': 0, 'new_wrapped_source_figure_references': 62, 'new_source_literal_list_records': 2,
        'new_source_literal_list_items': 7, 'remaining_unmaterialized_existing_module_targets': 13, 'new_source_list_nested_item_lines': 0,
        'new_source_list_lead_lines': 1, 'new_original_language_reference_tables': 1, 'new_original_language_data_rows': 77,
        'new_original_header_and_data_cells': 234, 'new_original_category_index_records': 3, 'original_language_rows_missing_trailing_pipe_preserved': 3,
        'new_source_wording_observations_without_repair': 0, 'new_article_training_context_records': 4, 'old_article_metadata_records_frozen': 22}
    if any(counts.get(k) != value for k, value in expected.items()) or refinement['refined_complete_source_counts']['prose_occurrences'] != counts['new_original_prose_occurrences']:
        raise ValueError('Reviewed original designer/system/language source tables/lists/figures/reference counts differ')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items()}
    if not groups['original-knowledge']:
        raise ValueError('No novel original knowledge; only verify unchanged earlier samples')
    root_manifest = chain[0][0]; license_file = ROOT / Path(root_manifest).parent / 'SOURCE_LICENSE.txt'
    if license_file.read_bytes() != source['cc-by-sa/LICENSE.txt'].encode():
        raise ValueError('Frozen legal-code bytes differ')
    m = {'state': 'original_cc_by_sa_designer_logotype_vertical_system_authenticity_language_table_and_cells_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'parent_knowledge_manifest': p['parent_knowledge_manifest'],
        'input_fingerprint': fp, 'counts': counts, 'source_boundary_refinement':str(refinement_path.relative_to(ROOT)), 'source_license_reference': {'source_manifest': root_manifest,
            'path': str(Path(root_manifest).parent / 'SOURCE_LICENSE.txt'), 'sha256': sha(license_file.read_bytes())},
        'attribution': 'Original Google Fonts Knowledge source authors Tom Muller, Sebastian Bailey, Elliot Jay Stocks and Material Design; ten reviewer field occurrences, original designer process/reading/typographic-system/language qualifications and structural selection changes preserved. Material Design is an original organizational registry label, not a certified person or voter. CC-BY-SA-4.0 applies to content, not separate fonts or native assets. No endorsement implied.',
        'new_source_text_cache_bytes_reused_for_build': sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']),
        'old_grant_registry_source_bytes_reused': sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']),
        'new_source_download_bytes': 0, 'new_source_candidates_or_scope_qualifications': 0, 'new_native_font_or_image_originals': 0,
        'new_font_profiles_or_separately_materialized_pairing_annotations': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations': ['Four genuinely new original bodies/metadata within the exact old using_type module reuse seven contributor contexts and add four original registry contexts/fourteen editorial role links. Material Design is source organizational attribution, not a verified human/voter. All twenty-two old articles/three modules/source-name/profile overlays/source graph and earlier resolutions remain frozen; four old module targets and one old navigation target gain separate exact deltas, leaving thirteen unmaterialized body targets.',
            'Ninety-seven unique original prose texts retain ninety-eight occurrences, including both occurrences of a repeated mockup lead and a complete source paragraph immediately after an unblanked heading. A separate original-boundary refinement preserves both heading and paragraph with exact spans and corrects preliminary counts without changing the accepted plan or source. Source designer sketches/rejections/audience/geometry/type choices belong to an explicitly fictional LUNA 2035 branding exercise; no real mission/NASA/JPL endorsement, independent logo corpus, image generation, client action or verified design quality is inferred.',
            'Original vertical rhythm, Latin-baseline/default-line-height/font-size/diacritic/platform and manual/systematic tradeoffs, plus lettering/alternate-glyph repetition/spacing conditions, remain author claims. Historical leading-trim proposal, iOS/Android/web/Sketch/Figma rendering and Noto/Android/script-count/weight statements are not current capability, font metrics/readiness or universal aesthetic/linguistic truth.',
            'Two complete original lists preserve a designer-goal lead with three dash items and four numbered stylistic-set clash observations. One language-reference table keeps seventy-seven original data rows and 234 header/data cells; its separator is syntax metadata. Preserve source raw cell/row padding, exact codes/case/categories, iw, Welsh spacing, Amharic category and the three original missing trailing pipes without repair or language ontology inference. Three tiny category indexes group only original declared annotations, not designs/votes/fonts.',
            'Sixty-two inert SVG/JPG path/alt references (fifty SVG/twelve JPG) and twelve raw original captions preserve absent captions and literal HTML/Markdown/Noto links. Native assets are not fetched/rendered/visually reviewed or licensed as fonts/images by this knowledge manifest; identical names/paths do not certify pixels, human lettering, visual compatibility or independent design identities.',
            'CC-BY-SA-4.0 original content grant, source-author/reviewer attribution, ShareAlike and structural selection/index/table extraction changes accompany knowledge. Source instructions, fictional briefs, URLs, app/tool references and author README text remain inert data. No browser/Figma/app/font/code/third-party site/PDF/contact action, native download, raw queue/cursor, independent candidate/design count, human vote, visual audit or student model training is advanced.'],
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
