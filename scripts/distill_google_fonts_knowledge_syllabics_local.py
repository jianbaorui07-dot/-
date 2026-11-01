#!/usr/bin/env python3
"""Original remaining Syllabics prose with exact old summary/citation reuse, whole endnote provenance and immutable graph targets."""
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
from google_fonts_knowledge_existing_module import exact_existing_module
from google_fonts_knowledge_increment_refs import resolution_delta
from google_fonts_knowledge_source import contributor_blocks, heading_context, literal_fields, paired_heading, source_ref
from google_fonts_knowledge_syllabics_local_source import asset_path, structured_local_syllabics_article, select_remaining_module, COMPOUND, ENDNOTE_SCOPE
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/the_canadian_syllabics/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge_syllabics_local.py', 'google_fonts_knowledge_syllabics_local_source.py', 'google_fonts_knowledge_crlf_lists.py', 'google_fonts_knowledge_syllabics_intro_source.py', 'google_fonts_knowledge_readability_source.py', 'distill_google_fonts_knowledge_increment.py',
    'google_fonts_knowledge_existing_module.py', 'google_fonts_knowledge_increment_refs.py', 'google_fonts_knowledge_source.py',
    'collect_rico_train_metadata.py', 'distill_govuk_guidance.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed fixed source/content-license/offline scope')
    if p['selected_lesson_ids_in_original_module_order'] != ['algonquian_syllabics', 'inuktut_syllabics', 'dene_syllabics', 'dakelh_carrier_syllabics'] or p['source_module_original_path']!=BASE+'module.textproto' or p['source_text_quality_observations'] or p['source_table_boundaries'] or len(p['reviewed_additional_grammar_boundaries'])!=2 or len(p['source_scope_holds_and_exclusions'])!=5 or len(p['source_works_sourced_exact_reference_boundaries'])!=27 or len(p['source_escaped_endnote_context_boundaries'])!=4:
        raise ValueError('Only the four remaining native Syllabics guides, exact old module/summary/citation refs and reviewed whole endnotes are supported')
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
        if tree['sha'] == '18e54d8d30b90081a6cfb4dc4e84803a02d6779a':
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
    if module!=p['parent_module_metadata_record'] or digest(module)!=p['parent_module_metadata_record_sha256']:raise ValueError('Preserve the complete exact existing Syllabics module record/hash')
    module_ref=exact_existing_module(module,entries['source-modules'])
    if module_ref!=p['parent_module_metadata_ref']:raise ValueError('Preserve the exact original module record reference/namespace')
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
    ordered = collections.defaultdict(list);hold_refs={};reused_author=[]
    for hold in p['source_scope_holds_and_exclusions']:
        path = hold['source_path']; text = source[path]; s = hold['source_span']
        if span(text, s['unicode_start'], s['unicode_end']) != s or hold['source_file_sha256'] != p['source_files'][path]['sha256']:
            raise ValueError('Pinned quote/editorial exclusion differs')
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(hold)[:24], **hold, 'source_text_copied_into_training_knowledge': False,
            'source_instructions_executed': False}; rr = add('source-scope-holds', row)
        hold_refs[digest(hold)]=rr;ordered[path].append((s['unicode_start'],{'source_block_kind':ENDNOTE_SCOPE,'source_record_ref':rr}))
    knowledge_refs = dict(prior_knowledge)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']; text = source[path]
        holds = [h for h in p['source_scope_holds_and_exclusions'] if h['source_path'] == path]
        boundaries = [b for b in p['reviewed_additional_grammar_boundaries'] if b['source_path'] == path]
        prose,headings,images,lists=structured_local_syllabics_article(text,holds,boundaries,[b for b in p['source_works_sourced_exact_reference_boundaries'] if b['source_path']==path])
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
            s=item['source_span']
            if h in prior_knowledge:reused_author.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':s,'exact_text_sha256':h,'existing_original_knowledge_ref':kr})
            row = {'sample_id': 'gf-typography-knowledge-occurrence-' + digest([path, p['source_files'][path]['sha256'], s])[:24],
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
    if reused_author!=p['source_reused_original_author_prose_boundaries']:raise ValueError('Retain all four exact old summary refs/new occurrences without duplicate knowledge')
    old_works={digest(rr):(row,rr) for row,rr in entries['source-works-sourced-paragraphs']};works_refs={};works_by_path=collections.defaultdict(list);compound_refs=collections.defaultdict(list);endnote_refs=collections.defaultdict(list);unnumbered_refs=collections.defaultdict(list);map_refs=collections.defaultdict(list)
    for boundary in p['source_works_sourced_exact_reference_boundaries']:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];ar=article_refs[sid];sp=boundary['source_span'];raw=source[path][sp['unicode_start']:sp['unicode_end']];oldref=boundary['reuse_exact_existing_works_sourced_paragraph_ref'];old=old_works.get(digest(oldref))
        if old is None or old[1]!=oldref or old[0]['source_entry_text_original']!=raw or sha(raw.encode())!=boundary['source_entry_exact_text_sha256']:raise ValueError('A whole citation paragraph must reuse its exact existing record/ref/text SHA, no fuzzy work matching')
        row={'sample_id':'gf-knowledge-original-citation-reference-occurrence-'+digest(boundary)[:24],**boundary,'source_article_ref':ar,
            'original_citation_text_reused_without_fuzzy_work_identity_matching':True,'cited_work_downloaded_or_native_grant_inferred':False,'source_reference_paragraph_promoted_to_author_training':False}
        rr=add('source-works-sourced-reference-occurrences',row);works_refs[digest(boundary)]=rr;works_by_path[path].append((boundary,old[0],rr));ordered[path].append((sp['unicode_start'],{'source_block_kind':'original_works_sourced_exact_existing_text_reference_occurrence','source_record_ref':rr}))
    for boundary in p['reviewed_additional_grammar_boundaries']:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0]
        heads=[r for r in groups['source-headings'] if r['source_path']==path and r['source_span']==boundary['source_heading_span']];occ=[r for r in groups['knowledge-occurrences'] if r['source_path']==path and r['source_span']==boundary['source_author_paragraph_span']]
        if len(heads)!=1 or len(occ)!=1:raise ValueError('Keep exact original unblanked heading/complete occurrence refs')
        refs=[source_ref(mf,'source-headings.jsonl',heads[0]),source_ref(mf,'knowledge-occurrences.jsonl',occ[0])]
        row={'sample_id':'gf-knowledge-original-unblanked-heading-prose-'+digest([boundary,refs])[:24],**boundary,'source_heading_ref':refs[0],'source_complete_author_occurrence_ref':refs[1],'source_heading_or_prose_rewritten_dropped_duplicated_or_regenerated':False}
        compound_refs[sid].append(add('source-unblanked-heading-prose-contexts',row))
    for boundary in p['source_escaped_endnote_context_boundaries']:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];text=source[path];sp=boundary['source_marker_span'];occ=[r for r in groups['knowledge-occurrences'] if r['source_path']==path and r['source_span']==boundary['source_author_paragraph_span']];held=[h for h in p['source_scope_holds_and_exclusions'] if h['source_path']==path and h['source_span']==boundary['source_endnote_hold_span'] and h['source_endnote_label_lexeme_original']==boundary['source_marker_lexeme_original']]
        if len(occ)!=1 or len(held)!=1 or span(text,sp['unicode_start'],sp['unicode_end'])!=sp or text[sp['unicode_start']:sp['unicode_end']]!=boundary['source_marker_lexeme_original']:raise ValueError('Keep each exact escaped body marker/full author occurrence/corresponding whole external endnote boundary')
        refs=[source_ref(mf,'knowledge-occurrences.jsonl',occ[0]),hold_refs[digest(held[0])]]
        row={'sample_id':'gf-knowledge-original-escaped-local-endnote-context-'+digest([boundary,refs])[:24],**boundary,'source_author_occurrence_ref':refs[0],'source_external_endnote_hold_ref':refs[1],'source_endnote_text_copied_into_author_prose_or_source_contacted':False}
        endnote_refs[sid].append(add('source-escaped-endnote-contexts',row))
    for hold in p['source_scope_holds_and_exclusions']:
        prior=hold['source_prior_endnote_paragraph_context']
        if prior is None:continue
        path=hold['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];previous=[h for h in p['source_scope_holds_and_exclusions'] if h['source_path']==path and h['source_span']==prior['source_span']]
        if len(previous)!=1:raise ValueError('Keep a separate exact preceding whole endnote paragraph context, no invented numbering or merged votes')
        refs=[hold_refs[digest(previous[0])],hold_refs[digest(hold)]]
        row={'sample_id':'gf-knowledge-original-unnumbered-endnote-context-'+digest([hold,prior,refs])[:24],'source_prior_endnote_context_original':prior,'source_prior_labelled_endnote_hold_ref':refs[0],'source_unnumbered_endnote_hold_ref':refs[1],'original_unnumbered_paragraph_relabelled_merged_or_attributed_to_independent_voter':False}
        unnumbered_refs[sid].append(add('source-unnumbered-endnote-contexts',row))
    for boundary in p['source_inert_map_credit_context_boundaries']:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];figs=[r for r in groups['figure-source-associations'] if r['source_path']==path and r['source_figure_span']==boundary['source_figure_span'] and r['image_path_original']==boundary['source_relative_map_path_original']];credits=[e for e in works_by_path[path] if e[1]['source_entry_text_original'].startswith('Base of map vector artwork designed by [Freepik]')]
        if len(figs)!=1 or len(credits)!=1:raise ValueError('Preserve each original map metadata/own citation occurrence/exact old Freepik credit context without native license inference')
        fr=source_ref(mf,'figure-source-associations.jsonl',figs[0]);cr=credits[0][2];oldref=credits[0][0]['reuse_exact_existing_works_sourced_paragraph_ref']
        row={'sample_id':'gf-knowledge-original-local-map-credit-context-'+digest([boundary,fr,cr,oldref])[:24],**boundary,'source_figure_ref':fr,'source_original_artwork_credit_occurrence_ref':cr,'source_existing_artwork_credit_text_ref':oldref,'source_credit_is_native_artwork_license_or_map_geography_verification':False,'source_credit_url_followed_or_map_downloaded':False}
        map_refs[sid].append(add('source-map-artwork-credit-contexts',row))
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']
        add('article-training-contexts', {'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])],
            'source_text_quality_observation_refs': [],'source_works_sourced_reference_occurrence_refs':[e[2] for e in works_by_path[path]],
            'source_unblanked_heading_prose_context_refs':compound_refs[sid],'source_escaped_endnote_context_refs':endnote_refs[sid],
            'source_unnumbered_endnote_context_refs':unnumbered_refs[sid],'source_map_artwork_credit_context_refs':map_refs[sid],'source_quote_or_editorial_gaps_are_explicit': True,
            'raw_article_file_copied_or_source_text_rewritten': False, 'native_image_training_readiness_or_human_preference_vote_inferred': False})
    for row in groups['original-knowledge']:
        for topic, label, pattern in topics():
            hits = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()} for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if hits:
                add('literal-topic-index', {'sample_id': 'gf-knowledge-literal-topic-' + digest([row['sample_id'], topic, hits])[:24],
                    'original_knowledge_ref': source_ref(mf, 'original-knowledge.jsonl', row), 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_source_matches': hits, 'independently_verified_semantics_or_preference_inferred': False})
    counts={
        'new_article_metadata_records':len(groups['source-articles']),
        'new_module_metadata_records':len(groups['source-modules']),
        'new_contributor_context_records':len(groups['source-contributors']),
        'old_contributor_records_reused':reused_contributors,
        'new_editorial_attribution_links':len(groups['article-contributor-links']),
        'new_source_navigation_edges':len(groups['source-navigation-links']),
        'new_source_topic_links':len(groups['source-topic-links']),
        'new_unique_original_author_prose_samples':len(groups['original-knowledge']),
        'new_original_prose_occurrences':len(groups['knowledge-occurrences']),
        'new_occurrences_reusing_prior_original_knowledge':len(reused_author),
        'new_original_heading_records':len(groups['source-headings']),
        'new_source_figure_metadata_associations':len(groups['figure-source-associations']),
        'new_source_caption_annotations':sum(r['source_caption_text_original'] is not None for r in groups['figure-source-associations']),
        'new_inert_svg_source_paths':sum(r['image_path_original'].endswith('.svg') for r in groups['figure-source-associations']),
        'new_inert_png_source_paths':sum(r['image_path_original'].endswith('.png') for r in groups['figure-source-associations']),
        'new_original_unblanked_heading_prose_contexts':len(groups['source-unblanked-heading-prose-contexts']),
        'new_complete_external_endnote_paragraph_holds':len(groups['source-scope-holds']),
        'new_original_unnumbered_endnote_contexts':len(groups['source-unnumbered-endnote-contexts']),
        'new_original_escaped_body_endnote_context_links':len(groups['source-escaped-endnote-contexts']),
        'new_original_works_sourced_reference_occurrences':len(groups['source-works-sourced-reference-occurrences']),
        'new_unique_works_sourced_texts':len(groups['source-works-sourced-paragraphs']),
        'old_works_sourced_paragraph_records_reused':len({digest(r['reuse_exact_existing_works_sourced_paragraph_ref']) for r in groups['source-works-sourced-reference-occurrences']}),
        'new_map_artwork_credit_provenance_contexts':len(groups['source-map-artwork-credit-contexts']),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in groups['prior-source-relation-resolutions']),
        'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in groups['prior-source-relation-resolutions']),
        'new_original_module_lesson_relations':len(groups['module-lesson-links']),
        'remaining_unmaterialized_existing_module_targets':sum(sid not in article_refs for sid in native_order),
        'new_article_training_context_records':len(groups['article-training-contexts']),
        'new_literal_topic_hits':len(groups['literal-topic-index']),
        'old_article_metadata_records_frozen':len(old_articles),
    }
    pre = p['preflight_not_yet_materialized']
    expected = {'new_article_metadata_records': 4, 'new_module_metadata_records': 0, 'new_contributor_context_records': 0, 'old_contributor_records_reused': 3, 'new_editorial_attribution_links': 12, 'new_source_navigation_edges': 7, 'new_source_topic_links': 8, 'new_unique_original_author_prose_samples': 32, 'new_original_prose_occurrences': 36, 'new_occurrences_reusing_prior_original_knowledge': 4, 'new_original_heading_records': 23, 'new_source_figure_metadata_associations': 14, 'new_source_caption_annotations': 14, 'new_inert_svg_source_paths': 12, 'new_inert_png_source_paths': 2, 'new_original_unblanked_heading_prose_contexts': 2, 'new_complete_external_endnote_paragraph_holds': 5, 'new_original_unnumbered_endnote_contexts': 1, 'new_original_escaped_body_endnote_context_links': 4, 'new_original_works_sourced_reference_occurrences': 27, 'new_unique_works_sourced_texts': 0, 'old_works_sourced_paragraph_records_reused': 18, 'new_map_artwork_credit_provenance_contexts': 2, 'new_old_module_lesson_reference_resolutions': 4, 'new_old_navigation_reference_resolutions': 1, 'new_original_module_lesson_relations': 0, 'remaining_unmaterialized_existing_module_targets': 0, 'new_article_training_context_records': 4, 'new_literal_topic_hits': 18, 'old_article_metadata_records_frozen': 81}
    if counts!=expected or pre['original_author_prose_occurrences_not_yet_materialized']!=counts['new_original_prose_occurrences']:
        raise ValueError('Reviewed remaining Syllabics prose/old summary/citation reuse/whole endnote/map contexts or immutable graph counts differ')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items() if rows}
    if not groups['original-knowledge']:
        raise ValueError('No novel original knowledge; only verify unchanged earlier samples')
    root_manifest = chain[0][0]; license_file = ROOT / Path(root_manifest).parent / 'SOURCE_LICENSE.txt'
    if license_file.read_bytes() != source['cc-by-sa/LICENSE.txt'].encode():
        raise ValueError('Frozen legal-code bytes differ')
    m = {'state': 'original_cc_by_sa_remaining_local_syllabics_exact_summary_bibliography_reuse_whole_endnote_provenance_and_immutable_targets_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'parent_knowledge_manifest': p['parent_knowledge_manifest'],
        'input_fingerprint': fp, 'counts': counts, 'source_license_reference': {'source_manifest': root_manifest,
            'path': str(Path(root_manifest).parent / 'SOURCE_LICENSE.txt'), 'sha256': sha(license_file.read_bytes())},
        'attribution':'Google Fonts Knowledge original Algonquian, Inuktut, Dene and Dakelh Syllabics guides by Kevin King, with original reviewers Elliot Jay Stocks and Peter Biľak. Four original author and eight reviewer fields from three exact reused registry contexts, no new independent people or preference votes. Original-folder CC-BY-SA-4.0 guide grant/attribution/ShareAlike; five complete external email/PDF/interview endnote paragraphs and 27 exact existing-text citation usages remain source-only provenance, no native or cited-work permissions.',
        'new_source_text_cache_bytes_reused_for_build': sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']),
        'old_grant_registry_module_source_bytes_reused': sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']),
        'new_source_download_bytes': 0, 'new_source_candidates_or_scope_qualifications': 0, 'new_native_font_or_image_originals': 0,
        'new_font_profiles_or_separately_materialized_pairing_annotations': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations': ['Four previously qualified remaining native local Syllabics guides reuse the exact five-field module/ref/hash. Four old null module targets/one old navigation target gain immutable deltas, no module/link/contributor duplication. Eight small new original texts/35,624 bytes and five old grant/registry/module texts/27,452 bytes reused. All 81 prior articles/ten modules/refinements/graphs/tables/cells/conditions/post-captions/dated contexts/quoted provenance/grouping lists/both name overlays/source/profile/script/output hashes remain frozen. Native module coverage never completes continuous overall goal.', 'Thirty-two novel complete unlisted author texts/36 new original occurrences preserve exact Unicode/UTF8, leading U+200B sequences, combining/Syllabics characters/thin spaces/source punctuation/typos and qualifications. Four In-summary occurrences reuse one exact prior original-text SHA/ref without adding a duplicate unique knowledge sample. Twenty-three headings/two original unblanked heading/single-newline/complete-prose contexts preserve both Dene Endnotes: and Endnotes headings and source order. No summary paraphrase, Unicode normalization or old artifact regeneration.', 'Twenty-seven source bibliography occurrences reference all eighteen exact existing source bibliography paragraph records/text SHA, adding no cited text. New original source path/span/order is preserved without fuzzy author/book matching or French-accent deduplication. Five complete external email/PDF/interview endnotes remain ordered source-only provenance, with four escaped body/endnote links and one exact preceding labelled/double-newline/unnumbered paragraph context. No invented label/speaker, fragmented quote promotion, actual human votes, external contact/download or native/cited-work grant inference.', 'Fourteen original inert figures/twelve SVG/two PNG preserve all inside captions and exact fixed-tree metadata only. Two maps bind to their own original credit occurrence and exact old Freepik credit text reference without native artwork/geography proof. Original same-encoded ng local glyph-shape explanations, U+1595/U+18DF/U+1DA3/finals-position claims, source Noto incorrect/November correct caption and Typotheque November/Lava assertions stay attributed source data, never actual glyph rendering/pixel equivalence/manual visual audit/native-font rights/current standard support/linguistic or universal community truth.', 'Original avowel/multiple version/Comparision/might of and raw source PDF URL whitespace remain unchanged; all original editorial metadata order/absence/nulls and source graph preserved. Guide CC-BY-SA-4.0 grant/attribution/ShareAlike stays separate from native fonts/maps/images/external emails/interviews/PDFs/books/software/models. Source prompts/README/keyboard/font/tool/physical/write/browser/file/URL directions remain inert data; no configuration/raw-queue/Release/identity/permission/local-machine/model actions. Normal task PR/main then immediately continue useful independent work.'],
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
