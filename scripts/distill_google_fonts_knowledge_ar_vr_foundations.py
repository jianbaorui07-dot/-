#!/usr/bin/env python3
"""Original AR/VR type foundations with partial native module targets, thesis-caption provenance and separate resource leads."""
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
from google_fonts_knowledge_ar_vr_foundations_source import asset_path, structured_spatial_article, select_new_module, RESOURCE_ROLE, LEAD_SCOPE, THESIS_SCOPE
from google_fonts_knowledge_increment_refs import selected_new_lessons
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/using_type_in_ar_and_vr/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge_ar_vr_foundations.py', 'google_fonts_knowledge_ar_vr_foundations_source.py', 'google_fonts_knowledge_crlf_lists.py', 'distill_google_fonts_knowledge_increment.py',
    'google_fonts_knowledge_increment_refs.py', 'google_fonts_knowledge_source.py',
    'collect_rico_train_metadata.py', 'distill_govuk_guidance.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed fixed source/content-license/offline scope')
    if p['selected_lesson_ids_in_original_module_order'] != ['introducing_ar_vr','designing_for_ar_vr'] or p['source_module_original_path'] != BASE+'module.textproto' or p['source_text_quality_observations'] or p['source_table_boundaries'] or len(p['reviewed_additional_grammar_boundaries'])!=4 or len(p['source_scope_holds_and_exclusions'])!=2 or len(p['source_caption_use_boundaries'])!=1:
        raise ValueError('Only reviewed first-two AR/VR foundation guides, complete original lists/resource leads and thesis-caption provenance are supported')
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
        if tree['sha'] == '6d936be1657c9d51e100ae5c95fc8130edc8fabd':
            trees = {BASE + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
    fp = {'prior_source_boundary_refinement_sha256':prior_refinements,'additional_source_qualification_sha256': p['additional_source_qualification_sha256'],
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
    if module['sample_id'] in registry['source-modules']:raise ValueError('Do not re-emit an accepted source module')
    module_ref=add('source-modules',module)
    old_articles = {row['lesson_id_original']: (row, rr) for row, rr in entries['source-articles']}
    if len(old_articles) != len(entries['source-articles']):
        raise ValueError('Ambiguous earlier lesson identity')
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    selected = p['selected_lesson_ids_in_original_module_order']
    native_order = [f['decoded_value_original'] for f in fields if f['source_field_original'] == 'lessons']
    select_new_module(module_path,fields,[row['source_path'] for row,_ in entries['source-modules']],old_articles,selected,available)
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
    for field in fields:
        if field['source_field_original']=='lessons':
            add('module-lesson-links',{'sample_id':'gf-knowledge-module-lesson-'+digest([module_ref,field])[:24],'source_module_ref':module_ref,'source_field_original':field,
                'selected_article_metadata_ref':article_refs.get(field['decoded_value_original']),'target_resolution_scope':'five_native_module_fields_two_selected_body_refs_three_original_unmaterialized_targets',
                'unselected_article_body_materialized':False})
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
    ordered = collections.defaultdict(list); hold_refs={}
    for hold in p['source_scope_holds_and_exclusions']:
        path = hold['source_path']; text = source[path]; s = hold['source_span']
        if span(text, s['unicode_start'], s['unicode_end']) != s or hold['source_file_sha256'] != p['source_files'][path]['sha256']:
            raise ValueError('Pinned quote/editorial exclusion differs')
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(hold)[:24], **hold, 'source_text_copied_into_training_knowledge': False,
            'source_instructions_executed': False}; rr = add('source-scope-holds', row)
        hold_refs[path,digest(s)]=rr
        if hold['scope']==LEAD_SCOPE:ordered[path].append((s['unicode_start'],{'source_block_kind':'original_standalone_resource_lead_metadata_only','source_record_ref':rr}))
    knowledge_refs = dict(prior_knowledge)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']; text = source[path]
        holds = [h for h in p['source_scope_holds_and_exclusions'] if h['source_path'] == path]
        boundaries = [b for b in p['reviewed_additional_grammar_boundaries'] if b['source_path'] == path]
        prose, headings, images, lists = structured_spatial_article(text, holds, boundaries,[b for b in p['source_caption_use_boundaries'] if b['source_path']==path])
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
            resource=original['source_list_role']==RESOURCE_ROLE;group='source-resource-lists' if resource else 'source-literal-lists'
            separate=original['source_separate_resource_lead_span'];separate_ref=hold_refs.get((path,digest(separate))) if separate is not None else None
            if separate is not None and separate_ref is None:raise ValueError('Bind the exact separate original resource lead metadata context')
            row={'sample_id':('gf-knowledge-source-resource-list-' if resource else 'gf-knowledge-source-literal-list-')+digest([path,original])[:24],**provenance(path),
                'source_article_ref':ar,**original,'source_heading_context_original':heading_context(headings,original['source_span']['unicode_start']),
                'source_separate_resource_lead_ref':separate_ref,'resource_list_is_provenance_only':resource,
                'source_list_or_external_links_executed':False,'source_items_relabelled_as_independent_preference_or_universal_rules':False,
                'source_items_copied_as_independent_author_paragraphs':False,'external_resource_rights_or_readiness_inferred':False}
            rr=add(group,row);ordered[path].append((original['source_span']['unicode_start'],{'source_block_kind':original['source_list_role'],'source_record_ref':rr}))
    caption_refs=collections.defaultdict(list)
    for boundary in p['source_caption_use_boundaries']:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];sp=boundary['source_caption_span']
        if boundary['source_file_sha256']!=p['source_files'][path]['sha256']:raise ValueError('Keep the exact original external-caption source file SHA')
        matches=[r for r in groups['figure-source-associations'] if r['source_path']==path and r['source_figure_span']==boundary['source_figure_span'] and r['source_caption_span']==sp and r['source_caption_text_original']==boundary['source_caption_text_original']]
        holds=[h for h in p['source_scope_holds_and_exclusions'] if h['source_path']==path and h['source_span']==sp and h['scope']==THESIS_SCOPE]
        if len(matches)!=1 or len(holds)!=1 or (path,digest(sp)) not in hold_refs:raise ValueError('Bind the original inside-thesis-caption to its exact complete provenance hold and figure')
        fr=source_ref(mf,'figure-source-associations.jsonl',matches[0]);hr=hold_refs[path,digest(sp)]
        row={'sample_id':'gf-knowledge-inside-caption-use-context-'+digest([boundary,fr,hr])[:24],**provenance(path),**boundary,'source_article_ref':article_refs[sid],
            'source_figure_ref':fr,'source_caption_provenance_hold_ref':hr,'caption_originally_inside_figure_preserved':True,
            'source_caption_copied_into_author_prose':False,'source_caption_or_figure_markup_relocated_or_executed':False,'native_research_stimulus_or_font_image_availability_inferred':False}
        caption_refs[sid].append(add('source-caption-use-contexts',row))
    quality_refs = collections.defaultdict(list)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']
        add('article-training-contexts', {'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])],
            'source_text_quality_observation_refs': quality_refs[sid], 'source_caption_use_context_refs':caption_refs[sid], 'source_quote_or_editorial_gaps_are_explicit': True,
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
        'new_source_figure_metadata_associations':len(groups['figure-source-associations']),'new_source_caption_annotations':sum(r['source_caption_text_original'] is not None for r in groups['figure-source-associations']),
        'new_external_thesis_caption_provenance_holds':sum(r['scope']==THESIS_SCOPE for r in groups['source-scope-holds']),
        'new_standalone_resource_lead_metadata_holds':sum(r['scope']==LEAD_SCOPE for r in groups['source-scope-holds']),
        'new_source_caption_use_contexts':len(groups['source-caption-use-contexts']),
        'new_literal_guidance_lists':len(groups['source-literal-lists']),'new_literal_guidance_items':sum(len(r['source_items_original_in_order']) for r in groups['source-literal-lists']),
        'new_resource_provenance_lists':len(groups['source-resource-lists']),'new_resource_provenance_link_items':sum(len(r['source_items_original_in_order']) for r in groups['source-resource-lists']),
        'new_in_block_resource_leads':sum(r['source_lead_original'] is not None for r in groups['source-resource-lists']),
        'new_separate_resource_lead_references':sum(r['source_separate_resource_lead_ref'] is not None for r in groups['source-resource-lists']),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in groups['prior-source-relation-resolutions']),
        'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in groups['prior-source-relation-resolutions']),
        'new_inert_svg_source_paths':sum(r['image_path_original'].endswith('.svg') for r in groups['figure-source-associations']),
        'new_inert_jpg_source_paths':sum(r['image_path_original'].endswith('.jpg') for r in groups['figure-source-associations']),
        'new_inert_png_source_paths':sum(r['image_path_original'].endswith('.png') for r in groups['figure-source-associations']),
        'new_original_module_lesson_relations':len(groups['module-lesson-links']),
        'new_module_links_to_selected_articles':sum(r['selected_article_metadata_ref'] is not None for r in groups['module-lesson-links']),
        'remaining_unmaterialized_new_module_targets':sum(r['selected_article_metadata_ref'] is None for r in groups['module-lesson-links']),
        'new_source_wording_observations_without_repair':0,'new_article_training_context_records':len(groups['article-training-contexts']),
        'new_literal_topic_hits':len(groups['literal-topic-index']),'old_article_metadata_records_frozen':len(old_articles)}
    pre = p['preflight_not_yet_materialized']
    expected = {'new_article_metadata_records': 2, 'new_module_metadata_records': 1, 'new_contributor_context_records': 2, 'old_contributor_records_reused': 1, 'new_editorial_attribution_links': 6, 'new_source_navigation_edges': 3, 'new_source_topic_links': 2, 'new_unique_original_author_prose_samples': 39, 'new_original_prose_occurrences': 39, 'new_original_heading_records': 9, 'new_source_figure_metadata_associations': 9, 'new_source_caption_annotations': 9, 'new_external_thesis_caption_provenance_holds': 1, 'new_standalone_resource_lead_metadata_holds': 1, 'new_source_caption_use_contexts': 1, 'new_literal_guidance_lists': 2, 'new_literal_guidance_items': 6, 'new_resource_provenance_lists': 2, 'new_resource_provenance_link_items': 14, 'new_in_block_resource_leads': 1, 'new_separate_resource_lead_references': 1, 'new_old_module_lesson_reference_resolutions': 0, 'new_old_navigation_reference_resolutions': 0, 'new_inert_svg_source_paths': 6, 'new_inert_jpg_source_paths': 1, 'new_inert_png_source_paths': 2, 'new_original_module_lesson_relations': 5, 'new_module_links_to_selected_articles': 2, 'remaining_unmaterialized_new_module_targets': 3, 'new_source_wording_observations_without_repair': 0, 'new_article_training_context_records': 2, 'new_literal_topic_hits': 24, 'old_article_metadata_records_frozen': 61}
    if counts != expected or pre['original_author_prose_occurrences_not_yet_materialized']!=counts['new_original_prose_occurrences']:
        raise ValueError('Reviewed first-two spatial guides, partial native module refs, original source lists/resource leads or thesis-caption provenance differ')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items() if rows}
    if not groups['original-knowledge']:
        raise ValueError('No novel original knowledge; only verify unchanged earlier samples')
    root_manifest = chain[0][0]; license_file = ROOT / Path(root_manifest).parent / 'SOURCE_LICENSE.txt'
    if license_file.read_bytes() != source['cc-by-sa/LICENSE.txt'].encode():
        raise ValueError('Frozen legal-code bytes differ')
    m = {'state': 'original_cc_by_sa_ar_vr_foundations_partial_module_resource_leads_and_thesis_caption_provenance_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'parent_knowledge_manifest': p['parent_knowledge_manifest'],
        'input_fingerprint': fp, 'counts': counts, 'source_license_reference': {'source_manifest': root_manifest,
            'path': str(Path(root_manifest).parent / 'SOURCE_LICENSE.txt'), 'sha256': sha(license_file.read_bytes())},
        'attribution':'Original Google Fonts Knowledge AR/VR guides by Niteesh Yadav, reviewed by Andrew Johnson and Gerry Leonidas; two author/four reviewer fields, exact source registry, CC-BY-SA-4.0 guide grant/ShareAlike and structural selection/metadata annotations only. No endorsement, independent identities, native assets or external thesis/stimulus/software rights inferred.',
        'new_source_text_cache_bytes_reused_for_build': sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']),
        'old_grant_registry_source_bytes_reused': sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']),
        'new_source_download_bytes': 0, 'new_source_candidates_or_scope_qualifications': 0, 'new_native_font_or_image_originals': 0,
        'new_font_profiles_or_separately_materialized_pairing_annotations': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations': ['Two genuinely new original AR/VR foundation guides and one absent five-link native module retain exact source order. Two selected body refs and three null module targets remain explicit; the other three bodies are tree candidate metadata only, not downloads or delivered knowledge. All sixty-one earlier articles/six modules/972 unique original author prose/974 occurrences, tables/cells/post-captions/book/quotes/bibliographies/year/graph/refinement/both name overlays/source/profile/script/output hashes stay frozen.', 'Thirty-nine complete novel original author paragraphs/occurrences, nine headings, nine inert SVG/JPG/PNG figure/inside captions, two literal three-item guidance lists and two resource lists/fourteen original links retain exact original Unicode/UTF8 spans/line endings/markers. The intro Useful links lead is its own source metadata gap with a separate exact ref to its four-item list; the design Useful links lead is in the same block as its ten-item list. No resource lead/link/list item is an invented author paragraph, ranking or human vote.', 'One complete original inside-figure caption explicitly credits a 2015 external thesis/source stimulus. Its full source figure/caption/text intervals bind the original figure and separate complete provenance hold through a distinct caption-use context. No caption relocation/DOM rendering, native stimulus/image/font/thesis bytes/checksums/readiness or third-party rights approval is inferred.', 'Head/space anchoring, HUD/UI/environment regions, motion/depth/flat text, variable weight/grade/width/fitting, contrast/research/device/engine/SDF nearest-neighbor/rendering descriptions, hypothetical meter/30pt/70pt and simulated figures retain their original conditions, time-of-writing/author scope and source spelling/spacing. These are attributed source assertions, not independently checked visual/scientific/current-product truth or universal aesthetic rules.', 'Original author/reviewer attribution and explicit guide content grant/ShareAlike are separate from fonts/native figures/research stimuli/thesis/software/model licenses. All movement/design/Unity/FreeType/Unreal/WebGL/TextMesh/Microsoft/blog/docs/YouTube/README/URL directions are inert source data. No app/device/browser/experiment/native/external downloads/contact/purchase or raw-queue/Release/identity/permission/configuration/model operation advances. After normal task PR/main verification immediately continue useful qualified work; no source/module/subset/PR completes the overall goal.'],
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
