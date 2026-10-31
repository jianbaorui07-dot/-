#!/usr/bin/env python3
"""Original web-font guidance with inert video metadata, explicit quote holds and publication provenance."""
import argparse
import collections
import fcntl
import json
import re
import shutil
import tempfile
from pathlib import Path, PurePosixPath

from collect_rico_train_metadata import checked
from distill_govuk_guidance import topics
from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen
from distill_uswds_type_spacing import span
from google_fonts_knowledge_increment_refs import resolution_delta, selected_new_lessons
from google_fonts_knowledge_source import contributor_blocks, heading_context, literal_fields, paired_heading, source_ref
from google_fonts_knowledge_inert_video import BODY_HOLD, CAPTION_HOLD, structured_web_guide
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/choosing_type/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'
SCRIPTS = ['distill_google_fonts_knowledge_web_guide.py', 'google_fonts_knowledge_inert_video.py', 'google_fonts_knowledge_crlf_lists.py', 'distill_google_fonts_knowledge_increment.py',
    'google_fonts_knowledge_increment_refs.py', 'google_fonts_knowledge_source.py',
    'collect_rico_train_metadata.py', 'distill_govuk_guidance.py', 'distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve(); p = json.loads(plan_path.read_text())
    if (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC-BY-SA-4.0', 0):
        raise ValueError('Unreviewed fixed source/content-license/offline scope')
    if p['selected_lesson_ids_in_original_module_order'] != ['choosing_web_fonts_beginners_guide'] or len(p['source_text_quality_observations']) != 2:
        raise ValueError('Only the reviewed web-font guide and exact wording observations are supported')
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
    ordered = collections.defaultdict(list); hold_refs = {}
    for hold in p['source_scope_holds_and_exclusions']:
        path = hold['source_path']; text = source[path]; s = hold['source_span']
        if span(text, s['unicode_start'], s['unicode_end']) != s or hold['source_file_sha256'] != p['source_files'][path]['sha256']:
            raise ValueError('Pinned quote/editorial exclusion differs')
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(hold)[:24], **hold, 'source_text_copied_into_training_knowledge': False,
            'source_instructions_executed': False}; rr = add('source-scope-holds', row)
        hold_refs[(path, digest(s))] = rr
        if hold['scope'] == BODY_HOLD:
            ordered[path].append((s['unicode_start'], {'source_block_kind': hold['scope'], 'source_record_ref': rr}))
    knowledge_refs = dict(prior_knowledge)
    for sid in selected:
        ar = article_refs[sid]; path = new_articles[sid]['source_body_path']; text = source[path]
        holds = [h for h in p['source_scope_holds_and_exclusions'] if h['source_path'] == path]
        boundaries = [b for b in p['reviewed_additional_grammar_boundaries'] if b['source_path'] == path]
        prose, headings, videos, publications = structured_web_guide(text, holds, boundaries, p['original_publication_alias_not_new_source'])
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
        for original in videos:
            full = str(PurePosixPath(path).parent / original['source_video_path_original']); asset = trees.get(full)
            cs = original['source_caption_block_span']; held_ref = hold_refs.get((path, digest(cs)))
            if (held_ref is not None) != (original['source_caption_status'] == 'present_external_attribution_text_held'):
                raise ValueError('Caption withholding must link its exact source scope hold without copying quoted text')
            row = {'sample_id': 'gf-knowledge-inert-video-source-' + digest([REPO, REVISION, path, original])[:24],
                **provenance(path), 'source_article_ref': ar, **original, 'source_caption_scope_hold_ref': held_ref,
                'source_asset_path_in_repository': full, 'source_heading_context_original': heading_context(headings, original['source_figure_span']['unicode_start']),
                'upstream_git_tree_asset_metadata_only': {'git_blob_sha': asset['sha'], 'publisher_size_bytes': asset['size']} if asset else None,
                'native_video_bytes_available_or_checksum_verified': False,
                'source_video_content_independently_visually_or_audibly_verified': False, 'source_font_compatibility_or_image_preference_inferred': False}
            rr = add('video-source-associations', row)
            ordered[path].append((original['source_figure_span']['unicode_start'], {'source_block_kind': 'inert_source_mp4_video_and_scoped_original_caption', 'source_record_ref': rr}))
        for original in publications:
            row = {'sample_id': 'gf-knowledge-original-publication-alias-' + digest([path, original])[:24], **provenance(path), 'source_article_ref': ar,
                **original, 'independent_new_source_or_dataset_count_inferred': False, 'external_publication_requested': False,
                'publication_notice_promoted_as_aesthetic_training_prose': False}
            rr = add('source-publication-aliases', row)
            ordered[path].append((original['source_span']['unicode_start'], {'source_block_kind': 'original_publication_notice_as_provenance_only', 'source_record_ref': rr}))
    quality_refs = collections.defaultdict(list)
    for note in p['source_text_quality_observations']:
        path = note['source_path']; text = source[path]; s = note['source_span']
        if span(text, s['unicode_start'], s['unicode_end']) != s: raise ValueError('Pinned original wording span differs')
        raw = text[s['unicode_start']:s['unicode_end']]; bindings = []
        if note['kind'] == 'source_diacritic_name_grave_has_original_u00e1_accented_a_example':
            occurrences = [r for r in groups['knowledge-occurrences'] if r['source_path'] == path and r['source_span'] == s]
            if len(occurrences) != 1 or 'grave (á)' not in raw or ord('á') != 0x00E1:
                raise ValueError('Keep source grave/example wording and literal Unicode code point without glyph repair')
            bindings.append({'source_record_ref': source_ref(mf, 'knowledge-occurrences.jsonl', occurrences[0]),
                'source_field_original': 'complete_original_author_prose', 'source_span': s})
        elif note['kind'] == 'source_quoted_body_attribution_yuin_chen_differs_from_source_reviewer_yuin_chien':
            hold_ref = hold_refs.get((path, digest(s))); sid = path[len(BASE + 'lessons/'):].split('/')[0]; field = note['source_reviewer_field']
            if hold_ref is None or 'says designer Yuin Chen' not in raw or field not in article_fields[sid] or field['decoded_value_original'] != 'Yuin Chien':
                raise ValueError('Keep held body name and original reviewer name distinct without a person alias')
            a = text.index('Yuin Chen', s['unicode_start'], s['unicode_end'])
            bindings = [{'source_record_ref': hold_ref, 'source_field_original': 'source_attribution_name_original', 'source_span': span(text, a, a + len('Yuin Chen'))},
                {'source_record_ref': article_refs[sid], 'source_field_original': 'source_fields_original_in_order.reviewers', 'source_span': field['source_value_span']}]
        else:
            raise ValueError('Unreviewed web-guide wording observation')
        sid = path[len(BASE + 'lessons/'):].split('/')[0]
        row = {'sample_id': 'gf-knowledge-source-wording-observation-' + digest([note, bindings])[:24], **note, 'source_article_ref': article_refs[sid],
            'exact_source_wording_evidence_refs_in_order': bindings, 'interpretation_scope': 'literal_source_wording_unicode_code_point_and_source_role_names_only',
            'suggested_text_replacement': None, 'source_wording_repaired_or_person_identity_inferred': False,
            'native_glyph_visual_truth_or_human_preference_inferred': False}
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
        'new_inert_source_video_associations': len(groups['video-source-associations']),
        'new_original_video_attribute_occurrences': sum(len(r['source_video_attributes_original_in_order']) for r in groups['video-source-associations']),
        'new_original_unquoted_video_caption_annotations': sum(r['source_caption_status'] == 'present_original_text_kept' for r in groups['video-source-associations']),
        'new_attributed_video_caption_holds': sum(r['source_caption_status'] == 'present_external_attribution_text_held' for r in groups['video-source-associations']),
        'new_whole_body_quote_paragraph_holds': sum(r['scope'] == BODY_HOLD for r in groups['source-scope-holds']),
        'new_source_scope_hold_records': len(groups['source-scope-holds']), 'new_original_publication_alias_records_not_training_prose': len(groups['source-publication-aliases']),
        'new_old_module_lesson_reference_resolutions': sum(r['source_relation_kind'] == 'module_lesson' for r in groups['prior-source-relation-resolutions']),
        'new_old_navigation_reference_resolutions': sum(r['source_relation_kind'] == 'navigation' for r in groups['prior-source-relation-resolutions']),
        'new_source_wording_observations_without_repair': len(groups['source-text-quality-observations']),
        'new_article_training_context_records': len(groups['article-training-contexts']), 'new_literal_topic_hits': len(groups['literal-topic-index']),
        'old_article_metadata_records_frozen': len(old_articles)}
    pre = p['preflight_not_yet_materialized']
    if counts['new_original_prose_occurrences'] + counts['new_original_publication_alias_records_not_training_prose'] != pre['new_original_prose_occurrences_not_yet_materialized']:
        raise ValueError('Preserve the publication notice as provenance rather than treating it as new aesthetic training prose')
    if (counts['new_unique_original_author_prose_samples'], counts['new_inert_source_video_associations'], counts['new_original_video_attribute_occurrences'],
            counts['new_original_unquoted_video_caption_annotations'], counts['new_attributed_video_caption_holds'], counts['new_whole_body_quote_paragraph_holds'],
            counts['new_source_scope_hold_records'], counts['new_old_module_lesson_reference_resolutions'], counts['new_old_navigation_reference_resolutions']) != (28, 4, 16, 2, 2, 4, 6, 1, 0):
        raise ValueError('Reviewed complete source prose/media/caption/quote/old-target scope differs')
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items()}
    if not groups['original-knowledge']:
        raise ValueError('No novel original knowledge; only verify unchanged earlier samples')
    root_manifest = chain[0][0]; license_file = ROOT / Path(root_manifest).parent / 'SOURCE_LICENSE.txt'
    if license_file.read_bytes() != source['cc-by-sa/LICENSE.txt'].encode():
        raise ValueError('Frozen legal-code bytes differ')
    m = {'state': 'original_cc_by_sa_web_font_knowledge_inert_video_captions_quote_holds_and_publication_alias_prepared', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'parent_knowledge_manifest': p['parent_knowledge_manifest'],
        'input_fingerprint': fp, 'counts': counts, 'source_license_reference': {'source_manifest': root_manifest,
            'path': str(Path(root_manifest).parent / 'SOURCE_LICENSE.txt'), 'sha256': sha(license_file.read_bytes())},
        'attribution': 'Original Google Fonts Knowledge guide by Charles Berret; exact eight reviewer occurrences, source qualifications and changes/selection preserved. Original Google Design publication alias retained without another source count. CC-BY-SA-4.0 applies to content, not separate fonts/media. No endorsement implied.',
        'new_source_text_cache_bytes_reused_for_build': sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']),
        'old_grant_module_contributor_source_bytes_reused': sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']),
        'new_source_download_bytes': 0, 'new_source_candidates_or_scope_qualifications': 0, 'new_native_font_or_image_originals': 0,
        'new_font_profiles_or_separately_materialized_pairing_annotations': 0, 'new_native_video_originals': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
        'limitations': ['Twenty-eight genuinely new complete original prose samples are retained. The original publication notice is one separate source alias record rather than another aesthetic sample or independent source; all eleven old guide and prior module/contributor/prose/figure/list/wording/graph records remain frozen.',
            'Four literal relative MP4 tags preserve sixteen original attributes, including boolean autoplay/muted presence and quoted src/type lexemes, as inert source metadata. No video/image/font bytes are requested, played, heard, transcribed, checksum-verified or treated as native originals.',
            'Four whole quoted body paragraphs and two attributed interview-caption blocks remain provenance-only by exact source span/hash and original attribution. Caption existence with held text remains distinct from absent or empty captions; two unquoted authored captions keep their literal emphasized Markdown/HTML links without execution.',
            'Project duration, text length, international-script and source point-size recommendations remain conditional author knowledge, never universal aesthetics, font metrics/compatibility, automatic px conversion, script coverage verification or human preference votes.',
            'The source grave (á) example and body Yuin Chen versus original reviewer Yuin Chien are preserved with exact evidence bindings and no correction, person alias, independently verified glyph or speaker identity claim.',
            'CC-BY-SA-4.0 grant, Charles Berret original attribution, eight source reviewer roles, ShareAlike and structuring/selection changes accompany new knowledge. External font/provider/contact links, quoted writings, videos and the publication alias are never fetched as part of the offline build.',
            'No historical queue/process takeover, raw archive cursor, native font/image/video count, independent design or source, original vote count, source instruction execution or model-weight training is advanced.'],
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
