#!/usr/bin/env python3
"""Original CJK classification/layout/history, source post-figure captions and ununified width/Tsume contexts."""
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
from google_fonts_knowledge_cjk_source import asset_path, structured_cjk_article, select_new_module, checked_post_caption
from google_fonts_knowledge_increment_refs import selected_new_lessons
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/type_in_china_japan_and_korea/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge_cjk.py', 'google_fonts_knowledge_cjk_source.py', 'google_fonts_knowledge_crlf_lists.py', 'distill_google_fonts_knowledge_increment.py',
    'google_fonts_knowledge_increment_refs.py', 'google_fonts_knowledge_source.py',
    'collect_rico_train_metadata.py', 'distill_govuk_guidance.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed fixed source/content-license/offline scope')
    if p['selected_lesson_ids_in_original_module_order'] != ['type_classification_in_cjk_chinese', 'type_classification_in_cjk_japanese', 'type_classification_in_cjk_korean', 'cjk_typesetting_rules', 'japanese_typography_basics', 'the_evolution_of_hangeul_type_design'] or p['source_module_original_path'] != BASE + 'module.textproto' or len(p['source_text_quality_observations'])!=2 or p['source_table_boundaries'] or p['reviewed_additional_grammar_boundaries'] or len(p['source_post_figure_caption_boundaries'])!=2:
        raise ValueError('Only the reviewed new six-guide CJK module and literal post-figure captions/cross-context wording are supported')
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
        if tree['sha'] == 'af984ef320fe62d038e112649511fe921d57848b':
            trees = {BASE + 'lessons/' + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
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
                'selected_article_metadata_ref':article_refs[field['decoded_value_original']],'target_resolution_scope':'all_six_original_new_module_article_metadata_records_only',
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
    ordered = collections.defaultdict(list)
    for hold in p['source_scope_holds_and_exclusions']:
        path = hold['source_path']; text = source[path]; s = hold['source_span']
        if span(text, s['unicode_start'], s['unicode_end']) != s or hold['source_file_sha256'] != p['source_files'][path]['sha256']:
            raise ValueError('Pinned quote/editorial exclusion differs')
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(hold)[:24], **hold, 'source_text_copied_into_training_knowledge': False,
            'source_instructions_executed': False}; rr = add('source-scope-holds', row)
    knowledge_refs = dict(prior_knowledge)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']; text = source[path]
        holds = [h for h in p['source_scope_holds_and_exclusions'] if h['source_path'] == path]
        boundaries = [b for b in p['reviewed_additional_grammar_boundaries'] if b['source_path'] == path]
        post=[r for r in p['source_post_figure_caption_boundaries'] if r['source_path']==path]
        prose, headings, images, lists = structured_cjk_article(text, holds, post)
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
    post_refs=collections.defaultdict(list)
    for boundary in p['source_post_figure_caption_boundaries']:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0]
        if boundary['source_file_sha256']!=p['source_files'][path]['sha256']:raise ValueError('Preserve exact original post-caption source file SHA')
        matches=[r for r in groups['figure-source-associations'] if r['source_path']==path and r['source_figure_span']==boundary['source_preceding_figure_span']]
        if len(matches)!=1 or matches[0]['source_caption_text_original'] is not None or matches[0]['source_caption_span'] is not None:raise ValueError('A literal post-figure caption must not become an invented inside-figure caption')
        fr=source_ref(mf,'figure-source-associations.jsonl',matches[0]);hs=[r for r in groups['source-scope-holds'] if r['source_path']==path and r['source_span']==boundary['source_post_figure_caption_markup_span']]
        external=boundary['source_caption_status']=='external_book_attribution_provenance_only_native_scan_rights_unverified'
        if len(hs)!=(1 if external else 0):raise ValueError('Keep the explicit book attribution caption as provenance only')
        hr=source_ref(mf,'source-scope-holds.jsonl',hs[0]) if hs else None
        row={'sample_id':'gf-knowledge-post-figure-caption-'+digest([boundary,fr,hr])[:24],**provenance(path),**boundary,'source_article_ref':article_refs[sid],
            'source_preceding_figure_ref':fr,'external_source_caption_hold_ref':hr,'original_inside_figure_caption_absence_preserved':True,
            'source_caption_copied_into_author_prose':False,'native_book_scan_font_or_image_rights_inferred':False}
        rr=add('source-post-figure-caption-contexts',row);post_refs[sid].append(rr)
        ordered[path].append((boundary['source_post_figure_caption_markup_span']['unicode_start'],{'source_block_kind':boundary['source_caption_status'],'source_record_ref':rr}))
    quality_refs = collections.defaultdict(list)
    for note in p['source_text_quality_observations']:
        if note['source_values_repaired'] is not False or len(note['evidence_bindings'])!=3:raise ValueError('Keep each complete three-context CJK wording observation without source repair')
        evidence=[];article_sequence=[];distinct_articles=[];sid_sequence=[]
        for binding in note['evidence_bindings']:
            path=binding['source_path'];text=source[path];sp=binding['source_span'];a,b=sp['unicode_start'],sp['unicode_end'];sid=path[len(BASE+'lessons/'):].split('/')[0];ar=article_refs[sid];article_sequence.append(ar)
            if ar not in distinct_articles:distinct_articles.append(ar);sid_sequence.append(sid)
            if span(text,a,b)!=sp or text[a:b]!=binding['source_literal_original'] or binding['source_file_sha256']!=p['source_files'][path]['sha256']:raise ValueError('Preserve every original CJK wording path/SHA/Unicode/UTF8 source binding')
            if binding['scope']=='original_cjk_metadata_excerpt_field_context':
                article=new_articles[sid];fs=[f for f in article['source_fields_original_in_order'] if f['source_field_original']=='excerpt' and f['source_value_span']['unicode_start']<=a<=b<=f['source_value_span']['unicode_end']]
                if path!=article['source_path'] or len(fs)!=1:raise ValueError('Bind the exact original metadata excerpt field without rewriting it')
                evidence.append({**binding,'source_context_ref':ar,'source_context_kind':'original_article_metadata_excerpt','source_field_original':fs[0]})
            elif binding['scope']=='complete_original_cjk_author_prose_context':
                matches=[r for r in groups['knowledge-occurrences'] if r['source_path']==path and r['source_span']==sp]
                if len(matches)!=1:raise ValueError('Each width/Tsume statement is a complete original source paragraph at its own context')
                evidence.append({**binding,'source_context_ref':source_ref(mf,'knowledge-occurrences.jsonl',matches[0]),'source_context_kind':'knowledge-occurrences'})
            else:raise ValueError('Unreviewed source wording context kind')
        row={'sample_id':'gf-knowledge-cross-context-wording-observation-'+digest([note,evidence])[:24],**note,'source_article_refs_in_original_evidence_order':article_sequence,
            'distinct_source_article_refs_in_first_evidence_order':distinct_articles,'source_field_evidence_refs':evidence,'interpretation_scope':'original_cross_context_wording_only_no_metric_unification_or_correctness_judgment',
            'suggested_text_replacement':None,'source_values_or_contexts_unified_recomputed_or_rewritten':False,'native_font_linguistic_or_historical_truth_inferred':False}
        rr=add('source-text-quality-observations',row)
        for sid in sid_sequence:quality_refs[sid].append(rr)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']
        add('article-training-contexts', {'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])],
            'source_text_quality_observation_refs': quality_refs[sid], 'source_post_figure_caption_context_refs':post_refs[sid], 'source_quote_or_editorial_gaps_are_explicit': True,
            'raw_article_file_copied_or_source_text_rewritten': False, 'native_image_training_readiness_or_human_preference_vote_inferred': False})
    for row in groups['original-knowledge']:
        for topic, label, pattern in topics():
            hits = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()} for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if hits:
                add('literal-topic-index', {'sample_id': 'gf-knowledge-literal-topic-' + digest([row['sample_id'], topic, hits])[:24],
                    'original_knowledge_ref': source_ref(mf, 'original-knowledge.jsonl', row), 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_source_matches': hits, 'independently_verified_semantics_or_preference_inferred': False})
    counts = {'new_article_metadata_records': len(groups['source-articles']), 'new_module_metadata_records':len(groups['source-modules']),
        'new_contributor_context_records': len(groups['source-contributors']), 'old_contributor_records_reused': reused_contributors,
        'new_editorial_attribution_links': len(groups['article-contributor-links']), 'new_source_navigation_edges': len(groups['source-navigation-links']),
        'new_source_topic_links': len(groups['source-topic-links']), 'new_unique_original_author_prose_samples': len(groups['original-knowledge']),
        'new_original_prose_occurrences': len(groups['knowledge-occurrences']), 'new_original_heading_records': len(groups['source-headings']),
        'new_source_figure_metadata_associations': len(groups['figure-source-associations']),
        'new_source_caption_annotations': sum(row['source_caption_text_original'] is not None for row in groups['figure-source-associations']),
        'new_external_book_post_caption_provenance_hold_records': len(groups['source-scope-holds']),
        'new_old_module_lesson_reference_resolutions': sum(row['source_relation_kind'] == 'module_lesson' for row in groups['prior-source-relation-resolutions']),
        'new_old_navigation_reference_resolutions': sum(row['source_relation_kind'] == 'navigation' for row in groups['prior-source-relation-resolutions']),
        'new_inert_svg_source_paths': sum(row['image_path_original'].endswith('.svg') for row in groups['figure-source-associations']),
        'new_inert_jpg_source_paths': sum(row['image_path_original'].endswith('.jpg') for row in groups['figure-source-associations']),
        'new_original_module_lesson_relations':len(groups['module-lesson-links']),
        'new_wrapped_source_figure_references': sum(row['source_reference_syntax_original'] == 'html_figure' for row in groups['figure-source-associations']),
        'new_source_literal_list_records': len(groups['source-literal-lists']),
        'new_source_literal_list_items': sum(len(row['source_items_original_in_order']) for row in groups['source-literal-lists']),
        'remaining_unmaterialized_existing_module_targets': sum(r['selected_article_metadata_ref'] is None for r in groups['module-lesson-links']),
        'new_source_list_nested_item_lines': sum(item['source_parent_item_ordinal_from_indentation'] is not None for row in groups['source-literal-lists'] for item in row['source_items_original_in_order']),
        'new_source_list_lead_lines':sum(row['source_lead_original'] is not None for row in groups['source-literal-lists']),
        'new_separate_post_figure_caption_contexts':len(groups['source-post-figure-caption-contexts']),
        'new_post_figure_original_caption_metadata':sum(r['external_source_caption_hold_ref'] is None for r in groups['source-post-figure-caption-contexts']),
        'new_post_figure_external_book_attribution_contexts':sum(r['external_source_caption_hold_ref'] is not None for r in groups['source-post-figure-caption-contexts']),
        'new_exact_source_wording_evidence_bindings':sum(len(r['source_field_evidence_refs']) for r in groups['source-text-quality-observations']),
        'new_cross_article_width_source_contexts':len(groups['source-text-quality-observations'][0]['distinct_source_article_refs_in_first_evidence_order']),
        'new_original_author_field_occurrences':sum(f['source_field_original']=='authors' for fields in article_fields.values() for f in fields),
        'new_article_records_without_original_reviewer_fields':sum(not any(f['source_field_original']=='reviewers' for f in fields) for fields in article_fields.values()),
        'new_source_wording_observations_without_repair':len(groups['source-text-quality-observations']),
        'new_article_training_context_records': len(groups['article-training-contexts']), 'new_literal_topic_hits': len(groups['literal-topic-index']),
        'old_article_metadata_records_frozen': len(old_articles)}
    pre = p['preflight_not_yet_materialized']
    expected = {'new_article_metadata_records': 6, 'new_module_metadata_records': 1, 'new_contributor_context_records': 4, 'old_contributor_records_reused': 0, 'new_editorial_attribution_links': 24, 'new_source_navigation_edges': 11, 'new_source_topic_links': 6, 'new_unique_original_author_prose_samples': 57, 'new_original_prose_occurrences': 57, 'new_original_heading_records': 18, 'new_source_figure_metadata_associations': 35, 'new_source_caption_annotations': 0, 'new_external_book_post_caption_provenance_hold_records': 1, 'new_old_module_lesson_reference_resolutions': 0, 'new_old_navigation_reference_resolutions': 0, 'new_inert_svg_source_paths': 34, 'new_inert_jpg_source_paths': 1, 'new_original_module_lesson_relations': 6, 'new_wrapped_source_figure_references': 35, 'new_source_literal_list_records': 0, 'new_source_literal_list_items': 0, 'remaining_unmaterialized_existing_module_targets': 0, 'new_source_list_nested_item_lines': 0, 'new_source_list_lead_lines': 0, 'new_separate_post_figure_caption_contexts': 2, 'new_post_figure_original_caption_metadata': 1, 'new_post_figure_external_book_attribution_contexts': 1, 'new_exact_source_wording_evidence_bindings': 6, 'new_cross_article_width_source_contexts': 3, 'new_original_author_field_occurrences': 6, 'new_article_records_without_original_reviewer_fields': 0, 'new_source_wording_observations_without_repair': 2, 'new_article_training_context_records': 6, 'old_article_metadata_records_frozen': 50}
    if any(counts.get(k)!=value for k,value in expected.items()) or pre['original_author_prose_occurrences_not_yet_materialized']!=counts['new_original_prose_occurrences']:
        raise ValueError('Reviewed CJK original prose, source post-caption gaps/book provenance, cross-context wording, new module or zero-old-delta scope differs')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items() if rows}
    if not groups['original-knowledge']:
        raise ValueError('No novel original knowledge; only verify unchanged earlier samples')
    root_manifest = chain[0][0]; license_file = ROOT / Path(root_manifest).parent / 'SOURCE_LICENSE.txt'
    if license_file.read_bytes() != source['cc-by-sa/LICENSE.txt'].encode():
        raise ValueError('Frozen legal-code bytes differ')
    m = {'state': 'original_cc_by_sa_cjk_classification_layout_history_post_figure_captions_and_cross_context_wording_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'parent_knowledge_manifest': p['parent_knowledge_manifest'],
        'input_fingerprint': fp, 'counts': counts, 'source_license_reference': {'source_manifest': root_manifest,
            'path': str(Path(root_manifest).parent / 'SOURCE_LICENSE.txt'), 'sha256': sha(license_file.read_bytes())},
        'attribution': 'Original Google Fonts Knowledge guides by Lisa Huang and Min-Young Kim, reviewed by Lisa Huang, Min-Young Kim, Minjoo Ham and Shoko Mugikura as the exact individual source fields specify; six original author fields/eighteen reviewer fields, full original context and structural selection changes preserved. CC-BY-SA-4.0 applies to guide content, not separate system/commercial fonts or third-party book/sketch assets. No endorsement implied.',
        'new_source_text_cache_bytes_reused_for_build': sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']),
        'old_grant_registry_source_bytes_reused': sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']),
        'new_source_download_bytes': 0, 'new_source_candidates_or_scope_qualifications': 0, 'new_native_font_or_image_originals': 0,
        'new_font_profiles_or_separately_materialized_pairing_annotations': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations':['One genuinely new exact CJK module/six native lesson fields and all six original Chinese/Japanese/Korean classification/layout/basics/Hangeul-history bodies are materialized within the known fixed dataset. Six module links bind six selected article refs; zero old target deltas are emitted and no empty artifacts are written. All fifty earlier articles/four modules/table/cell/feature/opinion/name/graph/refinement/producer hashes and both explicit-name overlays stay frozen. Local module coverage never completes the continuous overall goal.', 'Fifty-seven complete original author paragraphs/occurrences retain source classification/calligraphy/history/regional usage and layout qualifications, Chinese seven-category claim with Yuanti described as a Heiti subgroup, JP/KR comparisons, punctuation/em-square/center-of-gravity/emphasis/ruby/Katakana, Kana/Kanji/alternative forms/Tsume/palt/Betagumi and Hangeul trend examples. Absolute baseline/italic/script/history/cultural recommendations and numbers are source author claims, not independently certified linguistic/cultural/historical/native metric/current capability or universal aesthetic truth.', 'Thirty-five original wrapped image refs (thirty-four SVG/one JPG) preserve exact paths/alt and zero captions inside the source figure markup. Two literal figcaption blocks follow their figures after one source newline: separate post-figure metadata contexts bind exact figure/gap/tag/text spans and immutable figure refs without moving source tags or rendering DOM. One explicit external 2014 book/sketch attribution has a complete caption provenance hold; native scan/image/book rights/readiness are unverified, and no scan/book/image/font bytes are requested.', 'Two observations/six exact source context bindings preserve Korean classification 850–970 units/85–97% and separate CJK/Hangeul 850–950 statements in their complete original paragraphs, plus Japanese excerpt kerning-system wording versus original Tsume/kerning/tracking distinctions. Cross-article refs and repeated evidence-order article refs remain explicit; no single range, UPM/percent calculation, excerpt repair or source-correctness judgment is imposed.', 'Four exact new source registry contexts/Lisa Huang, Min-Young Kim, Minjoo Ham and Shoko Mugikura support twenty-four original editorial role links. These are source attributions, not independently certified identities or human preference votes. Original module lacks a terminating newline; original CJK glyphs, heading trailing space, one leading-space Korean paragraph, other trailing/double spaces and transfered/san serif/grammar/names remain unchanged.', 'Original Noto links use the noto/specimen path outside frozen old official-specimen mention scope, and most source font examples occur only as alt text/plain labels. They remain original prose/metadata, never automatic profile matches, aliases, font licenses or current native availability. No old parser/overlay scope is silently expanded; no Noto URL/source application/README/Please read/browser/device/issue/contact/purchase instruction is executed.', 'Explicit original-folder CC-BY-SA-4.0 guide permission, original authors/reviewers, ShareAlike and structural selection/annotation changes accompany knowledge separately from system/commercial fonts/third-party book/images/software/model rights. No raw archive queue/cursor, Releases upload/identity/permission/capacity/configuration/local-machine/browser activity, new independent design/native count, visual audit or student-weight training advances. Continue valuable qualified source/module/annotation work after normal task PR/main verification.'],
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
