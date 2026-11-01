#!/usr/bin/env python3
"""Original practical variable-web guides, loose item paragraphs and five reported benchmark palettes with literal empty headers."""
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
from google_fonts_knowledge_variable_web_source import structured_variable_web_article, select_new_module
from google_fonts_knowledge_increment_refs import selected_new_lessons
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/using_variable_fonts_on_the_web/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge_variable_web.py', 'google_fonts_knowledge_variable_web_source.py', 'google_fonts_knowledge_crlf_lists.py', 'distill_google_fonts_knowledge_increment.py',
    'google_fonts_knowledge_increment_refs.py', 'google_fonts_knowledge_source.py',
    'collect_rico_train_metadata.py', 'distill_govuk_guidance.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed fixed source/content-license/offline scope')
    if p['selected_lesson_ids_in_original_module_order'] != ['variable_fonts_are_here','web_font_comparisons_variable_vs_static'] or p['source_module_original_path']!=BASE+'module.textproto' or p['source_text_quality_observations'] or len(p['source_table_boundaries'])!=5 or len(p['reviewed_additional_grammar_boundaries'])!=3 or p['source_scope_holds_and_exclusions'] or len(p['source_palette_context_boundaries'])!=5 or len(p['source_test_condition_prose_boundaries'])!=4:
        raise ValueError('Only reviewed first-two practical variable-web guides, original loose lists/palette contexts and reported benchmark tables are supported')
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
                'selected_article_metadata_ref':article_refs.get(field['decoded_value_original']),'target_resolution_scope':'five_native_variable_web_fields_two_first_selected_body_refs_three_original_unmaterialized_targets',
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
    ordered=collections.defaultdict(list)
    knowledge_refs = dict(prior_knowledge)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']; text = source[path]
        holds = [h for h in p['source_scope_holds_and_exclusions'] if h['source_path'] == path]
        boundaries = [b for b in p['reviewed_additional_grammar_boundaries'] if b['source_path'] == path]
        palette_boundaries=[b for b in p['source_palette_context_boundaries'] if b['source_path']==path];table_boundaries=[b for b in p['source_table_boundaries'] if b['source_path']==path]
        prose, headings, lists, palettes, tables = structured_variable_web_article(text,boundaries,palette_boundaries,table_boundaries)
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
        for original in lists:
            hs=original['source_section_heading_span'];matches=[r for r in groups['source-headings'] if r['source_path']==path and r['source_span']==hs];leads=[r for r in groups['knowledge-occurrences'] if r['source_path']==path and r['source_span']['unicode_start']<original['source_span']['unicode_start'] and any(h['source_span']==hs for h in r['source_heading_context_original'])]
            if len(matches)!=1 or len(leads)!=1:raise ValueError('Bind each original loose list to its exact section heading and one preceding complete author context')
            row={'sample_id':'gf-knowledge-original-loose-guidance-list-'+digest([path,original])[:24],**provenance(path),'source_article_ref':ar,**original,
                'source_section_heading_ref':source_ref(mf,'source-headings.jsonl',matches[0]),'source_preceding_complete_author_context_refs':[source_ref(mf,'knowledge-occurrences.jsonl',leads[0])],
                'source_items_copied_as_independent_unlisted_author_paragraphs':False,'source_list_or_inline_code_or_external_links_executed':False,
                'source_guidance_generalized_as_universal_truth_or_preference_vote':False}
            rr=add('source-literal-lists',row);ordered[path].append((original['source_span']['unicode_start'],{'source_block_kind':original['source_list_role'],'source_record_ref':rr}))
        table_refs={}
        for original in tables:
            ts=original['source_table_span'];rows=original['source_rows_original_in_order'];header=rows[0];headers=[c['source_cell_content_without_ascii_delimiter_padding'] for c in header['source_cells_original_in_order']];header_refs=[];data_refs=[]
            for source_row in [header]+rows[2:]:
                cell_refs=[]
                for cell in source_row['source_cells_original_in_order']:
                    row={'sample_id':'gf-knowledge-source-table-cell-'+digest([REPO,REVISION,path,ts,source_row['source_row_ordinal_including_header_separator'],cell])[:24],**provenance(path),'source_article_ref':ar,'source_table_span':ts,
                        'source_row_ordinal_including_header_separator':source_row['source_row_ordinal_including_header_separator'],'source_row_role':source_row['source_row_role'],
                        'source_column_header_original':headers[cell['source_cell_column_ordinal']],**cell,'source_reported_value_recomputed_or_corrected':False,
                        'source_empty_header_imputed_or_renamed':False,'local_font_measurement_or_preference_truth_inferred':False}
                    cell_refs.append(add('source-table-cells',row))
                if source_row['source_row_role']=='original_header_row':header_refs=cell_refs;continue
                row={'sample_id':'gf-knowledge-original-reported-benchmark-row-'+digest([REPO,REVISION,path,ts,source_row])[:24],**provenance(path),'source_article_ref':ar,'source_table_span':ts,
                    **{k:v for k,v in source_row.items() if k!='source_cells_original_in_order'},'source_data_row_ordinal':source_row['source_row_ordinal_including_header_separator']-2,
                    'original_reported_cell_contents_in_column_order':[c['source_cell_content_without_ascii_delimiter_padding'] for c in source_row['source_cells_original_in_order']],
                    'source_cell_refs_in_original_column_order':cell_refs,'source_sizes_times_percentages_recomputed_or_repaired':False,
                    'local_performance_measurement_native_asset_or_preference_truth_inferred':False}
                data_refs.append(add('source-reported-benchmark-data-rows',row))
            row={'sample_id':'gf-knowledge-original-reported-benchmark-table-'+digest([REPO,REVISION,path,ts,header_refs,data_refs])[:24],**provenance(path),'source_article_ref':ar,
                'source_table_role':original['source_table_role'],'source_table_span':ts,'source_column_headers_original_in_order':headers,
                'source_header_row_original':{k:v for k,v in header.items() if k!='source_cells_original_in_order'},'source_header_cell_refs_in_original_column_order':header_refs,
                'source_separator_alignment_row_syntax_only_original':rows[1],'source_reported_data_row_refs_in_original_order':data_refs,
                'source_empty_header_replaced_with_label_or_null':False,'source_reported_numbers_are_locally_measured_or_recomputed':False,
                'source_table_or_external_font_url_executed':False,'source_benchmark_scenario_is_human_preference_rank':False}
            tr=add('source-literal-tables',row);table_refs[digest(ts)]=tr;ordered[path].append((ts['unicode_start'],{'source_block_kind':original['source_table_role'],'source_record_ref':tr}))
        for boundary in palettes:
            hs=boundary['source_heading_span'];matches=[r for r in groups['source-headings'] if r['source_path']==path and r['source_span']==hs];tr=table_refs.get(digest(boundary['source_following_table_span']))
            if len(matches)!=1 or tr is None:raise ValueError('Bind each complete original palette context to its exact heading and following reported benchmark table')
            conditions=[]
            for condition in p['source_test_condition_prose_boundaries']:
                cp=condition['source_path'];sp=condition['source_span'];a,b=sp['unicode_start'],sp['unicode_end']
                if cp!=path or condition['source_file_sha256']!=p['source_files'][cp]['sha256'] or source[cp][a:b]!=condition['source_literal_original'] or span(source[cp],a,b)!=sp:raise ValueError('Preserve original question/scope/test-font/load-time assumption context spans/SHA')
                rows=[r for r in groups['knowledge-occurrences'] if r['source_path']==cp and r['source_span']==sp]
                if len(rows)!=1:raise ValueError('One original test-condition paragraph must resolve exactly once, not become another copied unique knowledge sample')
                conditions.append(source_ref(mf,'knowledge-occurrences.jsonl',rows[0]))
            if len(conditions)!=4:raise ValueError('All five source palettes retain all four original assumption/scope paragraph references')
            hr=source_ref(mf,'source-headings.jsonl',matches[0]);row={'sample_id':'gf-knowledge-original-benchmark-palette-context-'+digest([boundary,tr,hr,conditions])[:24],**provenance(path),**boundary,
                'source_article_ref':ar,'source_heading_ref':hr,'source_reported_benchmark_table_ref':tr,'source_test_condition_prose_refs_in_original_order':conditions,
                'source_variant_labels_or_scenario_config_rewritten':False,'source_scenario_number_is_preference_rank':False,
                'source_test_replicated_or_external_font_rights_inferred':False,'source_sizes_times_or_savings_recomputed':False,'local_original_font_asset_availability_inferred':False}
            rr=add('source-benchmark-palette-contexts',row);ordered[path].append((boundary['source_variant_labels_line_span']['unicode_start'],{'source_block_kind':'original_test_palette_variant_and_configuration_source_context','source_record_ref':rr}))
    quality_refs=collections.defaultdict(list);palette_refs=collections.defaultdict(list)
    for row in groups['source-benchmark-palette-contexts']:
        sid=row['source_path'][len(BASE+'lessons/'):].split('/')[0];palette_refs[sid].append(source_ref(mf,'source-benchmark-palette-contexts.jsonl',row))
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']
        add('article-training-contexts', {'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])],
            'source_text_quality_observation_refs': quality_refs[sid], 'source_benchmark_palette_context_refs':palette_refs[sid], 'source_quote_or_editorial_gaps_are_explicit': True,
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
        'new_original_loose_guidance_lists':len(groups['source-literal-lists']),
        'new_original_loose_list_item_paragraphs':sum(len(r['source_items_original_in_order']) for r in groups['source-literal-lists']),
        'new_original_loose_list_blank_line_gaps':sum(len(r['source_blank_line_gaps_in_original_order']) for r in groups['source-literal-lists']),
        'new_original_benchmark_tables':len(groups['source-literal-tables']),'new_original_reported_benchmark_data_rows':len(groups['source-reported-benchmark-data-rows']),
        'new_original_header_and_data_cells':len(groups['source-table-cells']),
        'new_original_literal_empty_header_cells':sum(r['source_cell_is_literal_empty_header'] for r in groups['source-table-cells']),
        'new_original_separator_alignment_syntax_cells':sum(len(r['source_separator_alignment_row_syntax_only_original']['source_cells_original_in_order']) for r in groups['source-literal-tables']),
        'new_original_palette_scenario_contexts':len(groups['source-benchmark-palette-contexts']),
        'unique_original_test_condition_paragraph_refs':len({digest(rr) for r in groups['source-benchmark-palette-contexts'] for rr in r['source_test_condition_prose_refs_in_original_order']}),
        'new_palette_condition_reference_links':sum(len(r['source_test_condition_prose_refs_in_original_order']) for r in groups['source-benchmark-palette-contexts']),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in groups['prior-source-relation-resolutions']),
        'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in groups['prior-source-relation-resolutions']),
        'new_original_module_lesson_relations':len(groups['module-lesson-links']),
        'new_module_links_to_selected_articles':sum(r['selected_article_metadata_ref'] is not None for r in groups['module-lesson-links']),
        'remaining_unmaterialized_new_module_targets':sum(r['selected_article_metadata_ref'] is None for r in groups['module-lesson-links']),
        'new_source_wording_observations_without_repair':0,'new_source_figure_or_native_asset_references':0,
        'new_article_training_context_records':len(groups['article-training-contexts']),'new_literal_topic_hits':len(groups['literal-topic-index']),
        'old_article_metadata_records_frozen':len(old_articles)}
    pre = p['preflight_not_yet_materialized']
    expected = {'new_article_metadata_records': 2, 'new_module_metadata_records': 1, 'new_contributor_context_records': 0, 'old_contributor_records_reused': 3, 'new_editorial_attribution_links': 6, 'new_source_navigation_edges': 3, 'new_source_topic_links': 2, 'new_unique_original_author_prose_samples': 11, 'new_original_prose_occurrences': 11, 'new_original_heading_records': 8, 'new_original_loose_guidance_lists': 3, 'new_original_loose_list_item_paragraphs': 12, 'new_original_loose_list_blank_line_gaps': 9, 'new_original_benchmark_tables': 5, 'new_original_reported_benchmark_data_rows': 25, 'new_original_header_and_data_cells': 150, 'new_original_literal_empty_header_cells': 5, 'new_original_separator_alignment_syntax_cells': 25, 'new_original_palette_scenario_contexts': 5, 'unique_original_test_condition_paragraph_refs': 4, 'new_palette_condition_reference_links': 20, 'new_old_module_lesson_reference_resolutions': 0, 'new_old_navigation_reference_resolutions': 0, 'new_original_module_lesson_relations': 5, 'new_module_links_to_selected_articles': 2, 'remaining_unmaterialized_new_module_targets': 3, 'new_source_wording_observations_without_repair': 0, 'new_source_figure_or_native_asset_references': 0, 'new_article_training_context_records': 2, 'new_literal_topic_hits': 11, 'old_article_metadata_records_frozen': 66}
    if counts!=expected or pre['original_author_prose_occurrences_not_yet_materialized']!=counts['new_original_prose_occurrences']:
        raise ValueError('Reviewed original variable-web prose, loose-list gaps, palette lines/conditions, literal empty headers or reported source table scope differs')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items() if rows}
    if not groups['original-knowledge']:
        raise ValueError('No novel original knowledge; only verify unchanged earlier samples')
    root_manifest = chain[0][0]; license_file = ROOT / Path(root_manifest).parent / 'SOURCE_LICENSE.txt'
    if license_file.read_bytes() != source['cc-by-sa/LICENSE.txt'].encode():
        raise ValueError('Frozen legal-code bytes differ')
    m = {'state': 'original_cc_by_sa_practical_variable_web_loose_guidance_palette_conditions_and_reported_benchmark_tables_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'parent_knowledge_manifest': p['parent_knowledge_manifest'],
        'input_fingerprint': fp, 'counts': counts, 'source_license_reference': {'source_manifest': root_manifest,
            'path': str(Path(root_manifest).parent / 'SOURCE_LICENSE.txt'), 'sha256': sha(license_file.read_bytes())},
        'attribution':'Original Google Fonts Knowledge variable-web guides by Nick Sherman, reviewed by Laurence Penney and Piper Haywood; two author/four reviewer fields and three exact immutable registry contexts reused. CC-BY-SA-4.0 guide grant/ShareAlike, structural source selection/context annotations only; no prose rewriting, endorsement, independent identities or native/external HEX Franklin font/software/model rights inferred.',
        'new_source_text_cache_bytes_reused_for_build': sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']),
        'old_grant_registry_source_bytes_reused': sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']),
        'new_source_download_bytes': 0, 'new_source_candidates_or_scope_qualifications': 0, 'new_native_font_or_image_originals': 0,
        'new_font_profiles_or_separately_materialized_pairing_annotations': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations': ['Two first original practical variable-web guides and one absent five-native-field module retain two selected body refs/three original null targets. Other three native bodies are candidate tree metadata only, not downloads or delivered knowledge. All sixty-six earlier articles/seven modules/tables/cells/classification/category/wording/post-caption/book/quotes/bibliography/year/resource-lead/thesis-provenance/graph/refinement/both name overlays/source/profile/script/output hashes remain frozen. No new contributor rows or empty artifacts are written; local module/PR coverage never completes the continuous goal.', 'Eleven complete original novel unlisted author paragraphs/occurrences and eight headings retain original browser/platform/2016/practical technology claims and source qualifications, not independently checked current support. Three original Compress/Finesse/Express loose lists preserve twelve complete dash-item paragraph blocks and nine double-newline source gaps with exact source markup/Unicode/UTF8 spans. Each list binds its exact section heading and one preceding complete original author context; no flattened item gaps, duplicate independent prose, universal rule or human vote inference.', 'Five original three-line Type Palette source contexts preserve scenario #1–#5, heading line, literal variant labels, literal declared variants/axes/sources line and following-table double-newline gap. Five reported benchmark tables/twenty-five data rows/150 header-data cells retain all original raw padding/delimiters/empty strings/units/times/rounded percentages; five first header cells remain literally empty, twenty-five :-- separator cells remain alignment syntax. Scenario IDs are not preference ranks; no native font files, benchmark replication, local performance measurements or recomputation/percent repair is performed.', 'Each source scenario binds its exact heading/table and all four unique original question/scope/test-font/load-assumption paragraphs. Preserve HEX Franklin/about 325 glyphs/basic features/auto-hinting, CFF static versus TTF variable/WOFF2 and stated 500kB-per-second/0.1sec-per-file conditions as source claims. Native font permissions/byte availability and current browser/platform/color-font/fallback behavior are unverified; a repeated condition reference is not another unique knowledge sample or independent study.', 'Explicit original guide CC-BY-SA-4.0 grant/attribution/ShareAlike stays separate from native fonts/external URLs/software/model licenses. Source @font-face/font-variation-settings/axes/animation/input/sensor/audio/geolocation/physical/browser/README/URL instructions remain inert data, never app/device/browser/JS/CSS/experiment/native/external downloads/contact/purchase or raw-queue/Release/identity/permission/configuration/model operations. Normal task PR/main verification then immediately continue useful qualified work; no source/subset/PR ends the overall goal.'],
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
