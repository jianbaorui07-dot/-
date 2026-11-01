#!/usr/bin/env python3
"""Original remaining variable-web layout/animation/efficiency guides, literal post-caption, question gaps and dated CSS context."""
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
from google_fonts_knowledge_variable_web_layout_source import asset_path, structured_layout_animation_article, select_remaining_module
from google_fonts_knowledge_increment_refs import selected_new_lessons
from google_fonts_knowledge_existing_module import exact_existing_module
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/using_variable_fonts_on_the_web/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge_variable_web_layout.py', 'google_fonts_knowledge_variable_web_layout_source.py', 'google_fonts_knowledge_crlf_lists.py', 'google_fonts_knowledge_cjk_source.py', 'distill_google_fonts_knowledge_increment.py',
    'google_fonts_knowledge_increment_refs.py', 'google_fonts_knowledge_existing_module.py', 'google_fonts_knowledge_source.py',
    'collect_rico_train_metadata.py', 'distill_govuk_guidance.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed fixed source/content-license/offline scope')
    if p['selected_lesson_ids_in_original_module_order'] != ['optimizing_typographic_space_with_variable_fonts','interactive_animations_with_variable_fonts','factors_that_influence_the_efficiency_of_variable_web_fonts'] or p['source_module_original_path']!=BASE+'module.textproto' or p['source_text_quality_observations'] or p['source_table_boundaries'] or len(p['reviewed_additional_grammar_boundaries'])!=1 or p['source_scope_holds_and_exclusions'] or len(p['source_post_figure_caption_boundaries'])!=1 or len(p['source_dated_context_boundaries'])!=1:
        raise ValueError('Only the three reviewed remaining variable-web guides, inert GIF/SVG refs, exact post-caption/question gaps and dated author context are supported')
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
    prior_refinements = {}
    for mf, m, groups in chain:
        if 'source_boundary_refinement' in m:
            rp = ROOT / m['source_boundary_refinement']; expected = m['input_fingerprint']['source_boundary_refinement_sha256']
            if sha(rp.read_bytes()) != expected: raise ValueError('Preserve accepted prior source boundary-refinement record SHA')
            prior_refinements[m['source_boundary_refinement']] = expected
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
        if tree['sha'] == '9adb9edcbb82503eaaf9246907256c803c28a778':
            trees = {BASE + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
    fp = {'parent_module_metadata_record_sha256':p['parent_module_metadata_record_sha256'],'prior_source_boundary_refinement_sha256':prior_refinements,'additional_source_qualification_sha256': p['additional_source_qualification_sha256'],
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
    if module!=p['parent_module_metadata_record'] or digest(module)!=p['parent_module_metadata_record_sha256']:raise ValueError('Preserve the complete exact old AR/VR module metadata record/hash')
    module_ref=exact_existing_module(module,entries['source-modules'])
    if module_ref!=p['parent_module_metadata_ref']:raise ValueError('Preserve the exact old module record reference/namespace')
    old_articles = {row['lesson_id_original']: (row, rr) for row, rr in entries['source-articles']}
    if len(old_articles) != len(entries['source-articles']):
        raise ValueError('Ambiguous earlier lesson identity')
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    selected = p['selected_lesson_ids_in_original_module_order']
    native_order = [f['decoded_value_original'] for f in fields if f['source_field_original'] == 'lessons']
    select_remaining_module(fields,old_articles,selected,available)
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
    knowledge_refs = dict(prior_knowledge)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']; text = source[path]
        holds = [h for h in p['source_scope_holds_and_exclusions'] if h['source_path'] == path]
        boundaries = [b for b in p['reviewed_additional_grammar_boundaries'] if b['source_path'] == path]
        post_boundaries=[b for b in p['source_post_figure_caption_boundaries'] if b['source_path']==path]
        prose, headings, images, lists = structured_layout_animation_article(text, holds, boundaries,post_boundaries)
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
                'source_asset_or_markup_executed': False, 'native_font_permission_or_independent_design_inferred': False,
                'native_gif_svg_animation_frames_or_pixels_downloaded_or_verified':False}
            rr = add('figure-source-associations', row)
            ordered[path].append((position, {'source_block_kind': 'inert_' + original['source_reference_syntax_original'] + '_alt_and_caption', 'source_record_ref': rr}))
        for original in lists:
            leads=[r for r in groups['knowledge-occurrences'] if r['source_path']==path and r['source_span']['unicode_end']<original['source_span']['unicode_start']]
            if len(leads)!=2:raise ValueError('Keep both complete original efficiency introduction/scope paragraphs before the ten source questions')
            row={'sample_id':'gf-knowledge-original-loose-question-guidance-list-'+digest([path,original])[:24],**provenance(path),'source_article_ref':ar,**original,
                'source_preceding_complete_author_context_refs':[source_ref(mf,'knowledge-occurrences.jsonl',r) for r in leads],
                'source_item_questions_executed_or_promoted_to_user_requests':False,'source_questions_relabelled_as_human_preference_votes_or_current_system_queries':False,
                'source_items_copied_as_independent_unlisted_author_paragraphs':False,'source_list_or_inline_code_or_external_links_executed':False}
            rr=add('source-literal-lists',row);ordered[path].append((original['source_span']['unicode_start'],{'source_block_kind':original['source_list_role'],'source_record_ref':rr}))
    post_refs=collections.defaultdict(list)
    for boundary in p['source_post_figure_caption_boundaries']:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0]
        matches=[r for r in groups['figure-source-associations'] if r['source_path']==path and r['source_figure_span']==boundary['source_preceding_figure_span']]
        if boundary['source_file_sha256']!=p['source_files'][path]['sha256'] or len(matches)!=1 or matches[0]['source_caption_span'] is not None or matches[0]['source_caption_text_original'] is not None:raise ValueError('Keep the exact original post-caption figure reference and inside-caption absence')
        fr=source_ref(mf,'figure-source-associations.jsonl',matches[0]);row={'sample_id':'gf-knowledge-post-figure-caption-'+digest([boundary,fr])[:24],**provenance(path),**boundary,
            'source_article_ref':article_refs[sid],'source_preceding_figure_ref':fr,'external_source_caption_hold_ref':None,'original_inside_figure_caption_absence_preserved':True,
            'source_caption_copied_into_author_prose':False,'native_gif_svg_font_rights_or_frame_truth_inferred':False}
        rr=add('source-post-figure-caption-contexts',row);post_refs[sid].append(rr)
        ordered[path].append((boundary['source_post_figure_caption_markup_span']['unicode_start'],{'source_block_kind':boundary['source_caption_status'],'source_record_ref':rr}))
    dated_refs=collections.defaultdict(list)
    for boundary in p['source_dated_context_boundaries']:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];text=source[path];sp=boundary['source_span'];a,b=sp['unicode_start'],sp['unicode_end'];value=text[a:b]
        if span(text,a,b)!=sp or value!=boundary['source_literal_original'] or boundary['source_file_sha256']!=p['source_files'][path]['sha256'] or not value.startswith('(As of October 2022,') or boundary['scope']!='complete_original_dated_october_2022_css_support_context_not_current_capability_verification':raise ValueError('Preserve the complete original dated October 2022 author context, never current support verification')
        occurrences=[r for r in groups['knowledge-occurrences'] if r['source_path']==path and r['source_span']==sp]
        if len(occurrences)!=1:raise ValueError('The dated source qualifier binds exactly one complete original author paragraph')
        occurrence=occurrences[0];rr=source_ref(mf,'knowledge-occurrences.jsonl',occurrence);date='October 2022';start=a+value.index(date)
        row={'sample_id':'gf-knowledge-original-dated-author-context-'+digest([boundary,rr])[:24],**provenance(path),**boundary,'source_article_ref':article_refs[sid],
            'source_complete_author_prose_occurrence_ref':rr,'original_knowledge_ref':occurrence['original_knowledge_ref'],
            'source_date_qualifier_lexeme_original':date,'source_date_qualifier_span':span(text,start,start+len(date)),
            'source_qualifier_is_original_historical_condition_not_current_capability_test':True,'source_current_browser_or_css_support_tested':False,
            'source_context_generalized_to_current_capability':False,'source_date_normalized_to_invented_day_or_timestamp':False,'original_prose_text_rewritten':False,'source_instructions_executed':False}
        dated_refs[sid].append(add('source-dated-author-contexts',row))
    quality_refs=collections.defaultdict(list)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']
        add('article-training-contexts', {'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])],
            'source_text_quality_observation_refs': quality_refs[sid], 'source_post_figure_caption_context_refs':post_refs[sid], 'source_dated_author_context_refs':dated_refs[sid], 'source_quote_or_editorial_gaps_are_explicit': True,
            'raw_article_file_copied_or_source_text_rewritten': False, 'native_image_training_readiness_or_human_preference_vote_inferred': False})
    for row in groups['original-knowledge']:
        for topic, label, pattern in topics():
            hits = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()} for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if hits:
                add('literal-topic-index', {'sample_id': 'gf-knowledge-literal-topic-' + digest([row['sample_id'], topic, hits])[:24],
                    'original_knowledge_ref': source_ref(mf, 'original-knowledge.jsonl', row), 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_source_matches': hits, 'independently_verified_semantics_or_preference_inferred': False})
    counts={'new_article_metadata_records':len(groups['source-articles']),'new_module_metadata_records':len(groups['source-modules']),
        'new_contributor_context_records':len(groups['source-contributors']),'old_contributor_records_reused':reused_contributors,
        'new_editorial_attribution_links':len(groups['article-contributor-links']),'new_source_navigation_edges':len(groups['source-navigation-links']),
        'new_source_topic_links':len(groups['source-topic-links']),'new_unique_original_author_prose_samples':len(groups['original-knowledge']),
        'new_original_prose_occurrences':len(groups['knowledge-occurrences']),'new_original_heading_records':len(groups['source-headings']),
        'new_source_figure_metadata_associations':len(groups['figure-source-associations']),
        'new_source_caption_annotations':sum(r['source_caption_text_original'] is not None for r in groups['figure-source-associations']),
        'new_source_figures_with_original_inside_caption_absence':sum(r['source_caption_span'] is None for r in groups['figure-source-associations']),
        'new_inert_gif_source_paths':sum(r['image_path_original'].endswith('.gif') for r in groups['figure-source-associations']),
        'new_inert_svg_source_paths':sum(r['image_path_original'].endswith('.svg') for r in groups['figure-source-associations']),
        'new_separate_post_figure_caption_contexts':len(groups['source-post-figure-caption-contexts']),
        'new_original_loose_question_guidance_lists':len(groups['source-literal-lists']),
        'new_original_loose_question_item_paragraphs':sum(len(r['source_items_original_in_order']) for r in groups['source-literal-lists']),
        'new_original_loose_question_blank_line_gaps':sum(len(r['source_blank_line_gaps_in_original_order']) for r in groups['source-literal-lists']),
        'new_question_list_preceding_author_context_refs':sum(len(r['source_preceding_complete_author_context_refs']) for r in groups['source-literal-lists']),
        'new_original_dated_css_author_contexts':len(groups['source-dated-author-contexts']),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in groups['prior-source-relation-resolutions']),
        'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in groups['prior-source-relation-resolutions']),
        'new_original_module_lesson_relations':len(groups['module-lesson-links']),
        'remaining_unmaterialized_existing_module_targets':sum(r['source_module_ref']==module_ref and r['source_field_original']['decoded_value_original'] not in article_refs for r,_ in entries['module-lesson-links']),
        'new_source_wording_observations_without_repair':0,'new_article_training_context_records':len(groups['article-training-contexts']),
        'new_literal_topic_hits':len(groups['literal-topic-index']),'old_article_metadata_records_frozen':len(old_articles)}
    pre = p['preflight_not_yet_materialized']
    expected = {'new_article_metadata_records': 3, 'new_module_metadata_records': 0, 'new_contributor_context_records': 0, 'old_contributor_records_reused': 3, 'new_editorial_attribution_links': 9, 'new_source_navigation_edges': 5, 'new_source_topic_links': 3, 'new_unique_original_author_prose_samples': 32, 'new_original_prose_occurrences': 32, 'new_original_heading_records': 6, 'new_source_figure_metadata_associations': 15, 'new_source_caption_annotations': 14, 'new_source_figures_with_original_inside_caption_absence': 1, 'new_inert_gif_source_paths': 12, 'new_inert_svg_source_paths': 3, 'new_separate_post_figure_caption_contexts': 1, 'new_original_loose_question_guidance_lists': 1, 'new_original_loose_question_item_paragraphs': 10, 'new_original_loose_question_blank_line_gaps': 9, 'new_question_list_preceding_author_context_refs': 2, 'new_original_dated_css_author_contexts': 1, 'new_old_module_lesson_reference_resolutions': 3, 'new_old_navigation_reference_resolutions': 1, 'new_original_module_lesson_relations': 0, 'remaining_unmaterialized_existing_module_targets': 0, 'new_source_wording_observations_without_repair': 0, 'new_article_training_context_records': 3, 'new_literal_topic_hits': 17, 'old_article_metadata_records_frozen': 68}
    if counts!=expected or pre['original_author_prose_occurrences_not_yet_materialized']!=counts['new_original_prose_occurrences']:
        raise ValueError('Reviewed remaining variable-web prose, inert GIF/SVG mixed captions, loose question gaps, dated source context or immutable old-target scope differs')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items() if rows}
    if not groups['original-knowledge']:
        raise ValueError('No novel original knowledge; only verify unchanged earlier samples')
    root_manifest = chain[0][0]; license_file = ROOT / Path(root_manifest).parent / 'SOURCE_LICENSE.txt'
    if license_file.read_bytes() != source['cc-by-sa/LICENSE.txt'].encode():
        raise ValueError('Frozen legal-code bytes differ')
    m = {'state': 'original_cc_by_sa_remaining_variable_web_layout_animation_efficiency_post_caption_question_gaps_and_dated_context_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'parent_knowledge_manifest': p['parent_knowledge_manifest'],
        'input_fingerprint': fp, 'counts': counts, 'source_license_reference': {'source_manifest': root_manifest,
            'path': str(Path(root_manifest).parent / 'SOURCE_LICENSE.txt'), 'sha256': sha(license_file.read_bytes())},
        'attribution':'Original Google Fonts Knowledge variable-web layout, animation and efficiency guides by Nick Sherman, reviewed by Laurence Penney and Piper Haywood; three author/six reviewer fields, all three exact immutable registry contexts reused. CC-BY-SA-4.0 guide grant/ShareAlike and structural source/context annotations only; no rewritten prose, endorsement, independent identities or native GIF/SVG/font/software/model rights/readiness inferred.',
        'new_source_text_cache_bytes_reused_for_build': sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']),
        'old_grant_registry_module_source_bytes_reused': sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']),
        'new_source_download_bytes': 0, 'new_source_candidates_or_scope_qualifications': 0, 'new_native_font_or_image_originals': 0,
        'new_font_profiles_or_separately_materialized_pairing_annotations': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations': ['Three already qualified remaining original variable-web guides reuse the exact old module/ref/hash/five native fields. Three old null module targets and one old navigation target gain immutable resolution deltas, with no new module/link/contributor artifact. All sixty-eight prior articles/eight modules/benchmark/spatial/language/axis tables/cells/palette conditions/category/wording/post-caption/book/quotes/bibliography/year/resource-lead/thesis-provenance/graph/refinement/both name overlays/source/profile/script/output hashes remain frozen. Module-target coverage never completes the continuous overall goal.', 'Thirty-two complete original novel author paragraphs/occurrences and six headings preserve original typographic layout/animation/font-service/CSS/browser assertions, qualifications, punctuation/spelling/Unicode/UTF8, omplimented/lin-height/possible smooth/squooshing and inline code/URLs without correction or execution. Ten complete original efficiency question-item paragraphs and nine double-newline gaps remain a single loose source guidance list with both preceding original scope paragraphs. Source prompts/questions are inert original knowledge, never user requests, current-system queries, independent unlisted prose or preference votes.', 'Fifteen original wrapped inert image refs/twelve GIF/three SVG preserve fourteen original inside captions and one literal inside-caption absence. The 3_3.gif caption is outside its original figure after exactly one source newline; an exact separate figure/gap/tag/text context preserves its original placement. No markup relocation/DOM rendering, GIF frame decoding/image/font downloads/pixel/glyph/animation-equivalence proof or manual visual review is inferred.', 'The complete original As of October 2022 CSS interpolation/unit-division paragraph retains one exact occurrence/knowledge/date-lexeme-span reference context. It is an original historical qualifier, never current CSS/browser feature verification or an invented day/timestamp. Width/extender/relative-unit/JavaScript/breakpoint/multiplexed-weight/grade/font-service/efficiency/CFF-TTF/WOFF2 claims stay attributed original statements, not independently certified current capability/performance/visual/scientific or universal aesthetic truth.', 'Original source author/reviewer attribution and CC-BY-SA-4.0 guide grant/ShareAlike stay separate from native fonts/GIF/SVG/linked tools/software/model licenses. Source Typetura/Font-To-Width/GitHub/CSS/JS/span/hover/font-service/README/URL/testing/sensor/device directions remain inert dataset text, never app/browser/code/device/native/external downloads/contact/purchase/configuration/raw-queue/Release/identity/model actions. Normal task PR/main then immediately continue useful independent work; no source/module/subset/PR completes the goal.'],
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
