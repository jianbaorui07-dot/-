#!/usr/bin/env python3
"""Original remaining AR/VR source selection/classification/technical guides, literal six-column table and immutable module targets."""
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
from google_fonts_knowledge_ar_vr_selection_source import asset_path, structured_remaining_spatial_article, select_remaining_module, RESOURCE_ROLE
from google_fonts_knowledge_increment_refs import selected_new_lessons
from google_fonts_knowledge_existing_module import exact_existing_module
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/using_type_in_ar_and_vr/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge_ar_vr_selection.py', 'google_fonts_knowledge_ar_vr_selection_source.py', 'google_fonts_knowledge_crlf_lists.py', 'distill_google_fonts_knowledge_increment.py',
    'google_fonts_knowledge_increment_refs.py', 'google_fonts_knowledge_existing_module.py', 'google_fonts_knowledge_source.py',
    'collect_rico_train_metadata.py', 'distill_govuk_guidance.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed fixed source/content-license/offline scope')
    if p['selected_lesson_ids_in_original_module_order'] != ['type_selection_for_ar_vr','spatial_classification_of_typography_in_ar_vr','technical_challenges_for_typography_in_ar_vr'] or p['source_module_original_path']!=BASE+'module.textproto' or len(p['source_text_quality_observations'])!=2 or len(p['source_table_boundaries'])!=1 or len(p['reviewed_additional_grammar_boundaries'])!=8 or p['source_scope_holds_and_exclusions']:
        raise ValueError('Only the three reviewed remaining native AR/VR guides, complete lists/table/category contexts and original wording are supported')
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
        table_boundaries=[b for b in p['source_table_boundaries'] if b['source_path']==path]
        prose, headings, images, lists, tables = structured_remaining_spatial_article(text, holds, boundaries,table_boundaries)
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
            row={'sample_id':('gf-knowledge-source-resource-list-' if resource else 'gf-knowledge-source-literal-list-')+digest([path,original])[:24],**provenance(path),
                'source_article_ref':ar,**original,'source_heading_context_original':heading_context(headings,original['source_span']['unicode_start']),
                'resource_list_is_provenance_only':resource,'source_list_or_external_links_executed':False,
                'source_items_relabelled_as_independent_preference_or_universal_rules':False,'source_items_copied_as_independent_author_paragraphs':False,
                'external_resource_rights_or_readiness_inferred':False}
            rr=add(group,row);ordered[path].append((original['source_span']['unicode_start'],{'source_block_kind':original['source_list_role'],'source_record_ref':rr}))
        for original in tables:
            ts=original['source_table_span'];source_rows=original['source_rows_original_in_order'];header=source_rows[0];header_values=[c['source_cell_content_without_ascii_delimiter_padding'] for c in header['source_cells_original_in_order']];header_refs=[];row_refs=[];data_rows=[]
            for source_row in [header]+source_rows[2:]:
                cell_refs=[]
                for cell in source_row['source_cells_original_in_order']:
                    row={'sample_id':'gf-knowledge-source-table-cell-'+digest([REPO,REVISION,path,ts,source_row['source_row_ordinal_including_header_separator'],cell])[:24],**provenance(path),'source_article_ref':ar,'source_table_span':ts,
                        'source_row_ordinal_including_header_separator':source_row['source_row_ordinal_including_header_separator'],'source_row_role':source_row['source_row_role'],
                        'source_column_header_original':header_values[cell['source_cell_column_ordinal']],**cell,
                        'source_cell_value_rewritten_or_multi_values_exploded':False,'independent_scientific_ontology_preference_or_native_truth_inferred':False}
                    cell_refs.append(add('source-table-cells',row))
                if source_row['source_row_role']=='original_header_row':header_refs=cell_refs;continue
                raw_values=[c['source_cell_content_without_ascii_delimiter_padding'] for c in source_row['source_cells_original_in_order']]
                row={'sample_id':'gf-knowledge-original-spatial-classification-row-'+digest([REPO,REVISION,path,ts,source_row])[:24],**provenance(path),'source_article_ref':ar,'source_table_span':ts,
                    **{k:v for k,v in source_row.items() if k!='source_cells_original_in_order'},'source_data_row_ordinal':source_row['source_row_ordinal_including_header_separator']-2,
                    'original_classification_cell_values_in_column_order':raw_values,'source_cell_refs_in_original_column_order':cell_refs,
                    'source_classification_repaired_aliased_or_cartesian_expanded':False,'independent_visual_scientific_or_preference_truth_inferred':False}
                rr=add('source-spatial-classification-rows',row);row_refs.append(rr);data_rows.append(row)
            row={'sample_id':'gf-knowledge-original-spatial-classification-table-'+digest([REPO,REVISION,path,ts,header_refs,row_refs])[:24],**provenance(path),'source_article_ref':ar,
                'source_table_role':original['source_table_role'],'source_table_span':ts,'source_column_headers_original_in_order':header_values,
                'source_header_row_original':{k:v for k,v in header.items() if k!='source_cells_original_in_order'},'source_header_cell_refs_in_original_column_order':header_refs,
                'source_separator_row_syntax_only_original':source_rows[1],'source_data_row_refs_in_original_order':row_refs,
                'source_table_or_link_text_executed':False,'source_categories_or_multi_values_normalized_or_exploded':False,
                'independent_visual_scientific_ontology_or_human_vote_inferred':False}
            tr=add('source-literal-tables',row);ordered[path].append((ts['unicode_start'],{'source_block_kind':original['source_table_role'],'source_record_ref':tr}))
            boundary=next(b for b in table_boundaries if b['source_span']==ts)
            for binding in boundary['reviewed_source_category_row_heading_bindings']:
                ordinal=binding['source_data_row_ordinal'];dr=data_rows[ordinal];hs=binding['source_heading_span'];matches=[r for r in groups['source-headings'] if r['source_path']==path and r['source_span']==hs]
                if len(matches)!=1 or matches[0]['title_markup_original']!=binding['source_heading_markup_original'] or dr['original_classification_cell_values_in_column_order'][0]!=binding['source_category_cell_value_original']:raise ValueError('Keep each reviewed original literal category-cell/full-heading source binding without label aliasing')
                hr=source_ref(mf,'source-headings.jsonl',matches[0]);body_refs=[source_ref(mf,'knowledge-occurrences.jsonl',r) for r in groups['knowledge-occurrences'] if r['source_path']==path and any(h['source_span']==hs for h in r['source_heading_context_original'])]
                figure_refs=[source_ref(mf,'figure-source-associations.jsonl',r) for r in groups['figure-source-associations'] if r['source_path']==path and any(h['source_span']==hs for h in r['source_heading_context_original'])]
                if len(body_refs)!=1 or len(figure_refs)!=1:raise ValueError('Each original spatial category keeps its one complete original paragraph and one original captionless figure context')
                row={'sample_id':'gf-knowledge-original-spatial-category-context-'+digest([tr,row_refs[ordinal],binding,hr,body_refs,figure_refs])[:24],**provenance(path),'source_article_ref':ar,
                    **binding,'source_table_ref':tr,'source_classification_row_ref':row_refs[ordinal],'source_category_header_cell_ref':header_refs[0],
                    'source_category_cell_ref':dr['source_cell_refs_in_original_column_order'][0],'source_heading_ref':hr,
                    'source_complete_author_paragraph_refs_in_original_order':body_refs,'source_figure_refs_in_original_order':figure_refs,
                    'source_table_quoted_label_and_heading_spelling_preserved':True,'source_label_rewritten_fuzzy_aliased_or_preference_rank_inferred':False,
                    'independent_visual_classification_or_scientific_truth_inferred':False}
                add('source-spatial-category-contexts',row)
    quality_refs=collections.defaultdict(list);classification_refs=collections.defaultdict(list)
    for row in groups['source-spatial-category-contexts']:
        sid=row['source_path'][len(BASE+'lessons/'):].split('/')[0];classification_refs[sid].append(source_ref(mf,'source-spatial-category-contexts.jsonl',row))
    for note in p['source_text_quality_observations']:
        if note['source_values_repaired'] is not False or len(note['evidence_bindings'])!=2:raise ValueError('Keep each two-context original wording observation without repair')
        evidence=[];article_sequence=[];distinct=[];sids=[]
        for binding in note['evidence_bindings']:
            path=binding['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];ar=article_refs[sid];sp=binding['source_span'];a,b=sp['unicode_start'],sp['unicode_end'];text=source[path];article_sequence.append(ar)
            if ar not in distinct:distinct.append(ar);sids.append(sid)
            if span(text,a,b)!=sp or text[a:b]!=binding['source_literal_original'] or binding['source_file_sha256']!=p['source_files'][path]['sha256']:raise ValueError('Preserve exact full original wording path/SHA/Unicode/UTF8 spans')
            scopes={'complete_original_ar_vr_author_prose_context':('knowledge-occurrences','source_span','complete_original_author_paragraph'),
                'original_ar_vr_inside_figure_caption_context':('figure-source-associations','source_caption_span','original_inside_figure_caption'),
                'original_ar_vr_complete_source_heading_context':('source-headings','source_span','original_complete_heading_markup'),
                'original_ar_vr_figure_alt_context':('figure-source-associations','source_alt_span','original_figure_alt')}
            if binding['scope'] not in scopes:raise ValueError('Unreviewed original source wording context')
            group,field,kind=scopes[binding['scope']];matches=[r for r in groups[group] if r['source_path']==path and r[field]==sp]
            if len(matches)!=1:raise ValueError('Each original wording binding requires one exact typed original source context')
            evidence.append({**binding,'source_context_ref':source_ref(mf,group+'.jsonl',matches[0]),'source_context_kind':kind,'source_context_span_field':field})
        row={'sample_id':'gf-knowledge-cross-context-wording-observation-'+digest([note,evidence])[:24],**note,'source_article_refs_in_original_evidence_order':article_sequence,
            'distinct_source_article_refs_in_first_evidence_order':distinct,'source_field_evidence_refs':evidence,
            'interpretation_scope':'original_body_caption_heading_alt_wording_only_no_spelling_physiology_range_or_correctness_unification',
            'suggested_text_replacement':None,'source_values_or_contexts_unified_recomputed_or_rewritten':False,'native_visual_scientific_or_human_preference_truth_inferred':False}
        rr=add('source-text-quality-observations',row)
        for sid in sids:quality_refs[sid].append(rr)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']
        add('article-training-contexts', {'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])],
            'source_text_quality_observation_refs': quality_refs[sid], 'source_classification_category_context_refs':classification_refs[sid], 'source_quote_or_editorial_gaps_are_explicit': True,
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
        'new_source_figures_with_original_caption_absence':sum(r['source_caption_text_original'] is None for r in groups['figure-source-associations']),
        'new_literal_guidance_lists':len(groups['source-literal-lists']),'new_literal_guidance_items':sum(len(r['source_items_original_in_order']) for r in groups['source-literal-lists']),
        'new_resource_provenance_lists':len(groups['source-resource-lists']),'new_resource_provenance_link_items':sum(len(r['source_items_original_in_order']) for r in groups['source-resource-lists']),
        'new_in_block_resource_leads':sum(r['source_lead_original'] is not None for r in groups['source-resource-lists']),
        'new_source_spatial_classification_tables':len(groups['source-literal-tables']),'new_source_spatial_classification_rows':len(groups['source-spatial-classification-rows']),
        'new_source_header_and_data_cells':len(groups['source-table-cells']),'new_source_spatial_category_contexts':len(groups['source-spatial-category-contexts']),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in groups['prior-source-relation-resolutions']),
        'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in groups['prior-source-relation-resolutions']),
        'new_inert_svg_source_paths':sum(r['image_path_original'].endswith('.svg') for r in groups['figure-source-associations']),
        'new_inert_jpg_source_paths':sum(r['image_path_original'].endswith('.jpg') for r in groups['figure-source-associations']),
        'new_inert_png_source_paths':sum(r['image_path_original'].endswith('.png') for r in groups['figure-source-associations']),
        'new_original_module_lesson_relations':len(groups['module-lesson-links']),
        'remaining_unmaterialized_existing_module_targets':sum(r['source_module_ref']==module_ref and r['source_field_original']['decoded_value_original'] not in article_refs for r,_ in entries['module-lesson-links']),
        'new_source_wording_observations_without_repair':len(groups['source-text-quality-observations']),
        'new_exact_source_wording_evidence_bindings':sum(len(r['source_field_evidence_refs']) for r in groups['source-text-quality-observations']),
        'new_article_training_context_records':len(groups['article-training-contexts']),'new_literal_topic_hits':len(groups['literal-topic-index']),
        'old_article_metadata_records_frozen':len(old_articles)}
    pre = p['preflight_not_yet_materialized']
    expected = {'new_article_metadata_records': 3, 'new_module_metadata_records': 0, 'new_contributor_context_records': 0, 'old_contributor_records_reused': 3, 'new_editorial_attribution_links': 9, 'new_source_navigation_edges': 5, 'new_source_topic_links': 5, 'new_unique_original_author_prose_samples': 40, 'new_original_prose_occurrences': 40, 'new_original_heading_records': 21, 'new_source_figure_metadata_associations': 16, 'new_source_caption_annotations': 10, 'new_source_figures_with_original_caption_absence': 6, 'new_literal_guidance_lists': 6, 'new_literal_guidance_items': 25, 'new_resource_provenance_lists': 2, 'new_resource_provenance_link_items': 5, 'new_in_block_resource_leads': 2, 'new_source_spatial_classification_tables': 1, 'new_source_spatial_classification_rows': 6, 'new_source_header_and_data_cells': 42, 'new_source_spatial_category_contexts': 6, 'new_old_module_lesson_reference_resolutions': 3, 'new_old_navigation_reference_resolutions': 1, 'new_inert_svg_source_paths': 7, 'new_inert_jpg_source_paths': 5, 'new_inert_png_source_paths': 4, 'new_original_module_lesson_relations': 0, 'remaining_unmaterialized_existing_module_targets': 0, 'new_source_wording_observations_without_repair': 2, 'new_exact_source_wording_evidence_bindings': 4, 'new_article_training_context_records': 3, 'new_literal_topic_hits': 23, 'old_article_metadata_records_frozen': 63}
    if counts!=expected or pre['original_author_prose_occurrences_not_yet_materialized']!=counts['new_original_prose_occurrences']:
        raise ValueError('Reviewed remaining native guides, exact classification table/category contexts, source lists/wording or immutable old-target deltas differ')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items() if rows}
    if not groups['original-knowledge']:
        raise ValueError('No novel original knowledge; only verify unchanged earlier samples')
    root_manifest = chain[0][0]; license_file = ROOT / Path(root_manifest).parent / 'SOURCE_LICENSE.txt'
    if license_file.read_bytes() != source['cc-by-sa/LICENSE.txt'].encode():
        raise ValueError('Frozen legal-code bytes differ')
    m = {'state': 'original_cc_by_sa_remaining_ar_vr_selection_classification_table_source_wording_and_immutable_targets_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'parent_knowledge_manifest': p['parent_knowledge_manifest'],
        'input_fingerprint': fp, 'counts': counts, 'source_license_reference': {'source_manifest': root_manifest,
            'path': str(Path(root_manifest).parent / 'SOURCE_LICENSE.txt'), 'sha256': sha(license_file.read_bytes())},
        'attribution':'Original Google Fonts Knowledge AR/VR guides by Niteesh Yadav, reviewed by Andrew Johnson and Gerry Leonidas; three author/six reviewer fields, all three exact original-registry contexts reused. CC-BY-SA-4.0 guide grant/ShareAlike and structural source selection/metadata annotations only, no prose rewriting, endorsement, independent identities, native-font/image or software/research rights inference.',
        'new_source_text_cache_bytes_reused_for_build': sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']),
        'old_grant_registry_module_source_bytes_reused': sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']),
        'new_source_download_bytes': 0, 'new_source_candidates_or_scope_qualifications': 0, 'new_native_font_or_image_originals': 0,
        'new_font_profiles_or_separately_materialized_pairing_annotations': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations': ['Three previously qualified remaining original AR/VR guides reuse the exact old module record/ref/hash/five native fields. No new module, module-link or contributor artifact is written; three old null module targets and one old navigation target gain immutable deltas only. All sixty-three prior articles/seven modules/tables/cells/post-captions/book/quotes/bibliographies/year/resource-lead/thesis-provenance/graph/refinement/both name overlays/source/profile/script/output hashes remain frozen. Local module-target coverage never completes the overall continuous goal.', 'Forty complete original novel author paragraphs/occurrences and twenty-one headings preserve source paragraphs with internal LF joins, original conditions, typo/spacing/Unicode/UTF8 and source Latin-type/device/simulation/PPD/FoV/rendering/physiology assertions without independent scientific/visual/current-product verification. Six complete guidance lists/twenty-five original items and two in-block-led resource lists/five links remain exact structured source metadata, never unconditioned independent paragraphs, preference ranks or votes.', 'One original six-row/six-column spatial-classification table retains all original header/data/separator/row/cell markup, spaces, delimiters, quoted category labels, case and multi-valued viewing/text/user states/examples. Forty-two header/data cells are source annotations; six separator cells are syntax only. Six reviewed quoted-table-cell/heading contexts retain exact original row/heading/complete paragraph/captionless figure refs without aliasing, row expansion, exclusive taxonomy or preference/scientific truth inference.', 'Sixteen original wrapped image refs retain seven SVG/five JPG/four PNG inert paths/alt text, ten inside captions and six literal caption absences in the classification guide. Two wording observations/four exact typed source refs retain FoV eye-rotation body versus head-movement caption and Ticker heading versus ticket alt without spelling/range/physiology/correctness unification. No native typeface/profile association from plain specimen names, image/font byte readiness/checksum/rights approval or manual visual audit is inferred.', 'Original source author/reviewer attribution, explicit CC-BY-SA-4.0 guide grant/ShareAlike remain separate from fonts/native figures/software/research/model licenses. All source headset/bare-eye/testing/physical movement/YouTube/blog/README/URL directions are inert dataset text, never app/device/browser/experiment/native/external downloads/contact/purchase or raw-queue/Release/identity/permission/configuration/model actions. Normal task PR/main verification then immediately continue useful independent work; no source/module/PR finishes the continuous goal.'],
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
