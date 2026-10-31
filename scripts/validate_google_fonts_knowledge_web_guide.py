#!/usr/bin/env python3
"""Independent full HTML-event/attribute/source-line audit of inert video and held web-guide quotations."""
import argparse
import ast
import collections
import fcntl
import json
from pathlib import Path, PurePosixPath
import re

from validate_google_fonts_knowledge import Figures, fields, heading_context, line_blocks, ref
from validate_uswds_font_metadata import digest, frozen, sha, span

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/choosing_type/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'


from validate_google_fonts_knowledge_increment import chain


class InertVideos(Figures):
    def __init__(self, text):
        self.video_tags = []; self.active_video = None; super().__init__(text); assert self.active_video is None

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        if tag == 'video':
            assert len(self.stack) == 1 and self.active_video is None
            self.active_video = {'start': self.absolute(), 'open_end': self.absolute() + len(self.get_starttag_text()), 'attrs': attrs}

    def handle_endtag(self, tag):
        if tag == 'video':
            assert self.active_video is not None and self.absolute() == self.active_video['open_end']
            self.video_tags.append({**self.active_video, 'end': self.absolute() + len('</video>')}); self.active_video = None
        super().handle_endtag(tag)




def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, g = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; pp = ROOT / m['plan']; p = json.loads(pp.read_text()); assert sha(pp.read_bytes()) == fp['plan_sha256']
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['source_repo'], p['source_revision'], p['data_license']) == (REPO, REVISION, 'CC-BY-SA-4.0')
    assert p['maximum_new_download_bytes'] == 0 and {x.name for x in output.iterdir()} == {'manifest.json'} | {e['path'] for e in m['outputs']}
    assert sum(x.stat().st_size for x in output.iterdir()) <= p['maximum_new_payload_bytes'] == 2 * 1024**2
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    prior_chain = chain(ROOT / p['parent_knowledge_manifest'], p['parent_knowledge_manifest_sha256'])
    assert fp['parent_knowledge_manifest_sha256'] == p['parent_knowledge_manifest_sha256'] and m['parent_knowledge_manifest'] == p['parent_knowledge_manifest']
    assert fp['all_prior_knowledge_manifests'] == {path: sha((ROOT / path).read_bytes()) for path, _, _ in prior_chain}
    overlay = ROOT / p['parent_profile_reference_overlay_manifest']; assert sha(overlay.read_bytes()) == p['parent_profile_reference_overlay_manifest_sha256'] == fp['parent_profile_reference_overlay_manifest_sha256']
    om, og = frozen(overlay)
    for name, h in om['input_fingerprint']['scripts'].items():
        assert sha((ROOT / 'scripts' / name).read_bytes()) == h
    source = {}
    for path, e in p['source_files'].items():
        raw = (ROOT / e['cache'] / e['git_blob_sha']).read_bytes()
        import hashlib
        assert len(raw) == e['bytes'] <= p['maximum_source_text_file_bytes']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        assert sha(raw) == e['sha256'] == fp['source_file_sha256'][path]; source[path] = raw.decode()
    assert 'Everything within this folder structure is covered by that license.' in source['cc-by-sa/README.md']
    assert 'Creative Commons Attribution ShareAlike 4.0 International' in source['cc-by-sa/README.md']
    qpath = ROOT / p['source_qualification']; assert sha(qpath.read_bytes()) == p['source_qualification_sha256'] == fp['qualification_sha256']; q = json.loads(qpath.read_text())
    assets = {}
    for inventory in q['candidate_tree_inventories']:
        raw = (ROOT / inventory['path']).read_bytes(); assert sha(raw) == inventory['sha256'] == fp['source_tree_metadata_sha256'][inventory['path']]
        tree = json.loads(raw); assert tree['sha'] == inventory['tree_sha'] and tree['truncated'] is False
        if tree['sha'] == '0d03d8f9c0c68fae566e10cc6fb0e1768437561a':
            assets = {BASE + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
    entries = collections.defaultdict(list); seen_records = collections.defaultdict(set)
    for path, pm, pg in prior_chain:
        for file, rows in pg.items():
            for row in rows:
                assert row['sample_id'] not in seen_records[file]; seen_records[file].add(row['sample_id'])
                entries[file].append((row, ref(path, file, row)))
    old_articles = {row['lesson_id_original']: (row, rr) for row, rr in entries['source-articles.jsonl']}; assert len(old_articles) == len(entries['source-articles.jsonl'])
    old_contributors = {row['source_name_original']: (row, rr) for row, rr in entries['source-contributors.jsonl']}
    old_knowledge = {row['exact_text_sha256']: rr for row, rr in entries['original-knowledge.jsonl']}
    assert fp['prior_guidance_manifests'] == p['prior_guidance_manifests']
    for path, h in p['prior_guidance_manifests'].items():
        assert sha((ROOT / path).read_bytes()) == h; prior_m, prior_g = frozen(ROOT / path)
        for row in prior_g['guidance-knowledge.jsonl']:
            old_knowledge.setdefault(row['exact_text_sha256'], ref(path, 'guidance-knowledge.jsonl', row))
    def provenance(path):
        return {'source_repo': REPO, 'source_revision': REVISION, 'source_path': path,
            'source_file_sha256': p['source_files'][path]['sha256'], 'source_git_blob_sha': p['source_files'][path]['git_blob_sha']}
    module_path = BASE + 'module.textproto'; module_fields = fields(source[module_path])
    expected_module = {'sample_id': 'gf-knowledge-module-' + digest([REPO, REVISION, module_path, p['source_files'][module_path]['sha256']])[:24],
        **provenance(module_path), 'source_fields_original_in_order': module_fields, 'source_values_repaired': False}
    modules = [(row, rr) for row, rr in entries['source-modules.jsonl'] if row['sample_id'] == expected_module['sample_id']]
    assert len(modules) == 1 and modules[0][0] == expected_module; mr = modules[0][1]; assert not g.get('source-modules.jsonl')
    selected = p['selected_lesson_ids_in_original_module_order']; native = [x['decoded_value_original'] for x in module_fields if x['source_field_original'] == 'lessons']
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    assert len(selected) == len(set(selected)) and set(selected) == available and not (set(selected) & old_articles.keys())
    assert [sid for sid in native if sid in selected] == selected
    article_fields = {sid: fields(source[BASE + 'lessons/' + sid + '/lesson.textproto']) for sid in selected}
    needed = {f['decoded_value_original'] for rows in article_fields.values() for f in rows if f['source_field_original'] in ('authors', 'reviewers')}
    contributors = []; contributor_refs = {}; registry_text = source[CONTRIBUTORS]; used_old = set()
    for block in re.finditer(r'(?m)^contributors \{\n([\s\S]*?)^\}(?:\n|$)', registry_text):
        original_fields = fields(block[1], registry_text, block.start(1)); names = [f['decoded_value_original'] for f in original_fields if f['source_field_original'] == 'name']; assert len(names) == 1
        if names[0] not in needed:
            continue
        original = {'source_name_original': names[0], 'source_fields_original': original_fields, 'source_block_span': span(registry_text, block.start(), block.end())}
        row = {'sample_id': 'gf-knowledge-contributor-' + digest([REPO, REVISION, p['source_files'][CONTRIBUTORS]['sha256'], original])[:24],
            **provenance(CONTRIBUTORS), **original, 'external_links_followed': False, 'person_identity_independently_certified': False}
        if names[0] in old_contributors:
            old, rr = old_contributors[names[0]]; assert row == old; contributor_refs[names[0]] = rr; used_old.add(names[0])
        else:
            contributors.append(row); contributor_refs[names[0]] = ref(mf, 'source-contributors.jsonl', row)
    assert g['source-contributors.jsonl'] == contributors
    articles = []; article_refs = {sid: rr for sid, (row, rr) in old_articles.items()}
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/lesson.textproto'; body = BASE + 'lessons/' + sid + '/content.md'; names = [f['decoded_value_original'] for f in article_fields[sid] if f['source_field_original'] == 'name']; assert len(names) == 1
        row = {'sample_id': 'gf-knowledge-article-' + digest([REPO, REVISION, path, p['source_files'][path]['sha256']])[:24], **provenance(path),
            'lesson_id_original': sid, 'source_article_title_original': names[0], 'source_fields_original_in_order': article_fields[sid],
            'source_body_path': body, 'source_body_sha256': p['source_files'][body]['sha256'], 'source_module_ref': mr,
            'source_values_repaired_or_field_order_changed': False, 'official_train_test_split_original': None}
        articles.append(row); article_refs[sid] = ref(mf, 'source-articles.jsonl', row)
    assert g['source-articles.jsonl'] == articles
    roles = []; navigation = []; source_topics = []
    for sid in selected:
        ar = article_refs[sid]
        for field in article_fields[sid]:
            key, value = field['source_field_original'], field['decoded_value_original']
            if key in ('authors', 'reviewers'):
                roles.append({'sample_id': 'gf-knowledge-article-contributor-' + digest([ar, field])[:24], 'source_article_ref': ar,
                    'source_field_original': field, 'source_contributor_ref': contributor_refs.get(value), 'resolution_is_exact_name_within_source_registry_only': True,
                    'role_is_editorial_attribution_not_preference_vote': True, 'independent_human_identity_inferred': False})
            elif key in ('prev_lessons', 'next_lessons'):
                navigation.append({'sample_id': 'gf-knowledge-navigation-' + digest([ar, field])[:24], 'source_article_ref': ar,
                    'source_field_original': field, 'selected_target_article_ref': article_refs.get(value), 'source_self_navigation_edge': value == sid,
                    'source_edge_repaired_or_dropped': False, 'target_resolution_scope': 'new_and_frozen_materialized_article_metadata_in_the_same_source_module'})
            elif key == 'topics':
                source_topics.append({'sample_id': 'gf-knowledge-source-topic-' + digest([ar, field])[:24], 'source_article_ref': ar,
                    'source_field_original': field, 'source_topic_relabelled_or_semantically_inferred': False})
    assert g['article-contributor-links.jsonl'] == roles and g['source-navigation-links.jsonl'] == navigation and g['source-topic-links.jsonl'] == source_topics
    assert selected == ['choosing_web_fonts_beginners_guide']
    assert len(roles) == 9 and len(p['source_text_quality_observations']) == 2
    previous_deltas = {}
    for row, rr in entries['prior-source-relation-resolutions.jsonl']:
        key = digest(row['original_source_relation_ref']); assert key not in previous_deltas; previous_deltas[key] = row
    deltas = []
    for file, kind, target_key in [('module-lesson-links.jsonl', 'module_lesson', 'selected_article_metadata_ref'),
                                   ('source-navigation-links.jsonl', 'navigation', 'selected_target_article_ref')]:
        for old, old_ref in entries[file]:
            target_id = old['source_field_original']['decoded_value_original']; target = article_refs.get(target_id); previous = previous_deltas.get(digest(old_ref))
            if old[target_key] is not None:
                assert previous is None and old[target_key] == target
            elif previous:
                assert previous['original_source_relation_ref'] == old_ref and previous['new_selected_article_metadata_ref'] == target
            elif target is not None:
                deltas.append({'sample_id': 'gf-knowledge-source-relation-resolution-' + digest([old_ref, kind, target])[:24],
                    'original_source_relation_ref': old_ref, 'source_relation_kind': kind, 'original_target_lesson_id': target_id,
                    'new_selected_article_metadata_ref': target, 'effective_target_resolution_scope': 'new_and_frozen_materialized_article_metadata_in_the_same_source_module',
                    'previous_target_was_unresolved_in_original_record': True, 'original_source_edge_or_target_id_rewritten': False,
                    'previously_resolved_target_replaced': False, 'upstream_absence_or_semantic_equivalence_inferred': False})
    assert g['prior-source-relation-resolutions.jsonl'] == deltas
    body_scope = 'provenance_only_complete_paragraph_containing_external_attributed_inline_quotation'
    caption_scope = 'provenance_only_attributed_interview_caption_inside_inert_video_figure'
    expected_holds = []; media_sources = {}; expected_boundaries = []
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; events = InertVideos(text); assert len(events.figures) == len(events.video_tags) == 4
        figures = events.figures; media_sources[path] = []
        for a, b in line_blocks(text):
            raw = text[a:b]
            if any(a < f['end'] and f['start'] < b for f in figures): continue
            names = []
            for name, marker in [('Robert Bringhurst', 'whose Elements of Typographic Style'), ('Ellen Lupton', 'writes design critic Ellen Lupton'), ('Octavio Pardo', '“Look at the shapes'), ('Yuin Chen', 'says designer Yuin Chen')]:
                if marker in raw: names.append(name)
            if names:
                assert len(names) == 1 and '“' in raw and '”' in raw
                expected_holds.append((path, span(text, a, b), body_scope, names[0]))
        for figure in figures:
            tags = [tag for tag in events.video_tags if figure['start'] < tag['start'] < tag['end'] < figure['end']]; assert len(tags) == 1; tag = tags[0]
            assert tag['attrs'][:2] == [('autoplay', None), ('muted', None)]
            assert [name for name, value in tag['attrs']] == ['autoplay', 'muted', 'src', 'type']
            assert re.fullmatch(r'images/web-fonts[2-5]\.mp4', tag['attrs'][2][1]) and tag['attrs'][3][1] == 'video/mp4'
            raw_tag = text[tag['start']:tag['open_end']]; cursor = len('<video'); attributes = []
            for name, value in tag['attrs']:
                a = raw_tag.index(name, cursor); assert raw_tag[cursor:a].strip() == ''
                lexeme = None if value is None else '"' + value + '"'
                b = a + len(name) if value is None else a + len(name) + 1 + len(lexeme)
                assert raw_tag[a:b] == name + ('' if value is None else '=' + lexeme)
                value_span = None if value is None else span(text, tag['start'] + a + len(name) + 1, tag['start'] + b)
                attributes.append({'source_attribute_name_original': name, 'source_attribute_occurrence_ordinal': 0,
                    'decoded_value_original': value, 'source_value_lexeme_original': lexeme, 'source_lexeme_original': raw_tag[a:b],
                    'source_storage_kind': 'html_boolean_attribute_presence' if value is None else 'html_quoted_attribute',
                    'source_attribute_span': span(text, tag['start'] + a, tag['start'] + b), 'source_value_span': value_span}); cursor = b
            assert raw_tag[cursor:] == '>'
            caption_blocks = [(a, b) for a, b in line_blocks(text) if figure['start'] < a < b < figure['end'] and text[a:b].startswith('*')]
            assert len(caption_blocks) == 1; a, b = caption_blocks[0]; caption = text[a:b]; assert caption.endswith('*')
            blocks_in_figure = [(x, y) for x, y in line_blocks(text) if figure['start'] <= x < y <= figure['end']]
            assert len(blocks_in_figure) == 4
            assert [text[x:y] for x, y in blocks_in_figure] == ['<figure>', text[tag['start']:tag['end']], caption, '</figure>']
            names = [name for name in ('Octavio Pardo', 'Eben Sorkin') if name in caption]
            assert len(names) <= 1
            if names:
                assert caption.startswith('*“'); expected_holds.append((path, span(text, a, b), caption_scope, names[0]))
            original = {'source_figure_span': span(text, figure['start'], figure['end']), 'source_video_tag_span': span(text, tag['start'], tag['end']),
                'source_video_attributes_original_in_order': attributes, 'source_video_path_original': tag['attrs'][2][1],
                'source_caption_presence_original': True, 'source_caption_block_span': span(text, a, b),
                'source_caption_status': 'present_external_attribution_text_held' if names else 'present_original_text_kept',
                'source_caption_markup_original': None if names else caption, 'source_caption_hold_scope': caption_scope if names else None,
                'source_video_requested_played_or_transcribed': False, 'source_html_or_caption_links_executed': False}
            media_sources[path].append(original)
            expected_boundaries.append({'kind': 'inert_relative_mp4_video_figure_with_original_emphasized_markdown_caption', 'source_path': path,
                'source_span': original['source_figure_span'], 'source_video_path_original': original['source_video_path_original'],
                'source_video_tag_span': original['source_video_tag_span'], 'source_caption_block_span': original['source_caption_block_span'],
                'source_caption_quoted_attribution_held': bool(names)})
    assert [(h['source_path'], h['source_span'], h['scope'], h['source_attribution_name_original']) for h in p['source_scope_holds_and_exclusions']] == expected_holds
    assert len(expected_holds) == 6 and p['reviewed_additional_grammar_boundaries'] == expected_boundaries
    ordered = collections.defaultdict(list); holds = []; hold_refs = {}
    for h in p['source_scope_holds_and_exclusions']:
        assert h['source_file_sha256'] == p['source_files'][h['source_path']]['sha256']
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(h)[:24], **h, 'source_text_copied_into_training_knowledge': False, 'source_instructions_executed': False}
        holds.append(row); rr = ref(mf, 'source-scope-holds.jsonl', row); hold_refs[(h['source_path'], digest(h['source_span']))] = rr
        if h['scope'] == body_scope: ordered[h['source_path']].append((h['source_span']['unicode_start'], {'source_block_kind': h['scope'], 'source_record_ref': rr}))
    assert g['source-scope-holds.jsonl'] == holds
    knowledge = {row['exact_text_sha256']: row for row in g['original-knowledge.jsonl']}; assert len(knowledge) == len(g['original-knowledge.jsonl'])
    used_new = set(); expected_headings = []; expected_occurrences = []; expected_videos = []; expected_publications = []
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; ar = article_refs[sid]
        excluded = [(h[1]['unicode_start'], h[1]['unicode_end']) for h in expected_holds if h[0] == path and h[2] == body_scope]
        excluded += [(v['source_figure_span']['unicode_start'], v['source_figure_span']['unicode_end']) for v in media_sources[path]]
        prose = []; headings = []; publications = []
        for a, b in line_blocks(text):
            raw = text[a:b]
            if any(a < hi and lo < b for lo, hi in excluded): continue
            match = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', raw)
            if match:
                headings.append({'level': len(match[1]), 'title_markup_original': match[2], 'source_span': span(text, a, b)})
            elif raw.startswith('This guide was originally published on '):
                assert raw == 'This guide was originally published on [Google Design](https://design.google/library/choosing-web-fonts-beginners-guide).'
                url = p['original_publication_alias_not_new_source']; ua = text.index(url, a, b)
                publications.append({'source_span': span(text, a, b), 'source_publication_notice_markup_original': raw,
                    'source_publication_name_original': 'Google Design', 'source_publication_url_original': url, 'source_publication_url_span': span(text, ua, ua + len(url))})
            else:
                assert not raw.startswith(('<', '>', '[//]:', '```', '{%', '![')) and not re.match(r'(?:[0-9]+\. |[-*] )', raw) and '![' not in raw
                prose.append((a, b, raw))
        for h in headings:
            row = {'sample_id': 'gf-knowledge-heading-' + digest([path, p['source_files'][path]['sha256'], h])[:24], **provenance(path), 'source_article_ref': ar, **h, 'source_markup_rendered': False}
            expected_headings.append(row); ordered[path].append((h['source_span']['unicode_start'], {'source_block_kind': 'original_heading', 'source_record_ref': ref(mf, 'source-headings.jsonl', row)}))
        for a, b, original in prose:
            h = sha(original.encode()); kr = old_knowledge.get(h)
            if kr is None:
                row = knowledge[h]; assert row['decoded_source_text_original'] == original and row['license'] == 'CC-BY-SA-4.0'
                assert row['sample_id'] == 'gf-original-typography-knowledge-' + digest([REPO, REVISION, h])[:24]
                assert all(row[key] is False for key in ('original_text_rewritten', 'universal_aesthetic_or_independently_measured_truth', 'source_instructions_executed'))
                used_new.add(h); kr = ref(mf, 'original-knowledge.jsonl', row)
            s = span(text, a, b); row = {'sample_id': 'gf-typography-knowledge-occurrence-' + digest([path, p['source_files'][path]['sha256'], s])[:24],
                **provenance(path), 'source_article_ref': ar, 'source_span': s, 'source_heading_context_original': heading_context(headings, a),
                'original_knowledge_ref': kr, 'attribution_is_from_original_article_metadata': True, 'source_qualifications_rewritten_or_generalized': False}
            expected_occurrences.append(row); ordered[path].append((a, {'source_block_kind': 'complete_original_author_prose', 'source_record_ref': ref(mf, 'knowledge-occurrences.jsonl', row)}))
        for original in media_sources[path]:
            full = str(PurePosixPath(path).parent / original['source_video_path_original']); asset = assets.get(full); held_ref = hold_refs.get((path, digest(original['source_caption_block_span'])))
            row = {'sample_id': 'gf-knowledge-inert-video-source-' + digest([REPO, REVISION, path, original])[:24], **provenance(path), 'source_article_ref': ar,
                **original, 'source_caption_scope_hold_ref': held_ref, 'source_asset_path_in_repository': full,
                'source_heading_context_original': heading_context(headings, original['source_figure_span']['unicode_start']),
                'upstream_git_tree_asset_metadata_only': {'git_blob_sha': asset['sha'], 'publisher_size_bytes': asset['size']} if asset else None,
                'native_video_bytes_available_or_checksum_verified': False, 'source_video_content_independently_visually_or_audibly_verified': False,
                'source_font_compatibility_or_image_preference_inferred': False}
            assert bool(held_ref) == (row['source_caption_markup_original'] is None)
            expected_videos.append(row); ordered[path].append((original['source_figure_span']['unicode_start'], {'source_block_kind': 'inert_source_mp4_video_and_scoped_original_caption', 'source_record_ref': ref(mf, 'video-source-associations.jsonl', row)}))
        for original in publications:
            row = {'sample_id': 'gf-knowledge-original-publication-alias-' + digest([path, original])[:24], **provenance(path), 'source_article_ref': ar, **original,
                'independent_new_source_or_dataset_count_inferred': False, 'external_publication_requested': False, 'publication_notice_promoted_as_aesthetic_training_prose': False}
            expected_publications.append(row); ordered[path].append((original['source_span']['unicode_start'], {'source_block_kind': 'original_publication_notice_as_provenance_only', 'source_record_ref': ref(mf, 'source-publication-aliases.jsonl', row)}))
    assert used_new == set(knowledge) and not (used_new & old_knowledge.keys())
    assert g['source-headings.jsonl'] == expected_headings and g['knowledge-occurrences.jsonl'] == expected_occurrences
    assert g['video-source-associations.jsonl'] == expected_videos and g['source-publication-aliases.jsonl'] == expected_publications
    quality = []; quality_refs = collections.defaultdict(list)
    for note in p['source_text_quality_observations']:
        path = note['source_path']; text = source[path]; s = note['source_span']; assert span(text, s['unicode_start'], s['unicode_end']) == s
        original = text[s['unicode_start']:s['unicode_end']]; sid = path[len(BASE + 'lessons/'):].split('/')[0]
        if note['kind'] == 'source_diacritic_name_grave_has_original_u00e1_accented_a_example':
            occurrences = [row for row in expected_occurrences if row['source_path'] == path and row['source_span'] == s]; assert len(occurrences) == 1
            assert 'grave (á)' in original and [hex(ord(x)) for x in 'á'] == ['0xe1']
            bindings = [{'source_record_ref': ref(mf, 'knowledge-occurrences.jsonl', occurrences[0]), 'source_field_original': 'complete_original_author_prose', 'source_span': s}]
        else:
            assert note['kind'] == 'source_quoted_body_attribution_yuin_chen_differs_from_source_reviewer_yuin_chien'
            matched_holds = [row for row in holds if row['source_path'] == path and row['source_span'] == s]; assert len(matched_holds) == 1 and matched_holds[0]['source_attribution_name_original'] == 'Yuin Chen'
            field = note['source_reviewer_field']; assert field in article_fields[sid] and field['source_field_original'] == 'reviewers' and field['decoded_value_original'] == 'Yuin Chien'
            assert 'says designer Yuin Chen' in original; a = text.index('Yuin Chen', s['unicode_start'], s['unicode_end'])
            bindings = [{'source_record_ref': ref(mf, 'source-scope-holds.jsonl', matched_holds[0]), 'source_field_original': 'source_attribution_name_original', 'source_span': span(text, a, a + len('Yuin Chen'))},
                {'source_record_ref': article_refs[sid], 'source_field_original': 'source_fields_original_in_order.reviewers', 'source_span': field['source_value_span']}]
        row = {'sample_id': 'gf-knowledge-source-wording-observation-' + digest([note, bindings])[:24], **note, 'source_article_ref': article_refs[sid],
            'exact_source_wording_evidence_refs_in_order': bindings, 'interpretation_scope': 'literal_source_wording_unicode_code_point_and_source_role_names_only',
            'suggested_text_replacement': None, 'source_wording_repaired_or_person_identity_inferred': False, 'native_glyph_visual_truth_or_human_preference_inferred': False}
        quality.append(row); quality_refs[sid].append(ref(mf, 'source-text-quality-observations.jsonl', row))
    assert g['source-text-quality-observations.jsonl'] == quality
    contexts = []
    for sid in selected:
        ar = article_refs[sid]; path = BASE + 'lessons/' + sid + '/content.md'
        contexts.append({'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])], 'source_text_quality_observation_refs': quality_refs[sid],
            'source_quote_or_editorial_gaps_are_explicit': True, 'raw_article_file_copied_or_source_text_rewritten': False,
            'native_image_training_readiness_or_human_preference_vote_inferred': False})
    assert g['article-training-contexts.jsonl'] == contexts
    definitions = [ast.literal_eval(n.value) for n in ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text()).body if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets)]; assert len(definitions) == 1; topic_rows = []
    for row in g['original-knowledge.jsonl']:
        for topic, label, pattern in definitions[0]:
            hits = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()} for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if hits:
                topic_rows.append({'sample_id': 'gf-knowledge-literal-topic-' + digest([row['sample_id'], topic, hits])[:24], 'original_knowledge_ref': ref(mf, 'original-knowledge.jsonl', row),
                    'topic': topic, 'label': label, 'rule_regex': pattern, 'literal_source_matches': hits, 'independently_verified_semantics_or_preference_inferred': False})
    assert g['literal-topic-index.jsonl'] == topic_rows
    for file, rows in g.items():
        assert not ({r['sample_id'] for r in rows} & seen_records[file]), 'Do not re-emit an accepted source/context record'
    counts = {'new_article_metadata_records': len(articles), 'new_module_metadata_records': 0, 'new_contributor_context_records': len(contributors),
        'old_contributor_records_reused': len(used_old), 'new_editorial_attribution_links': len(roles), 'new_source_navigation_edges': len(navigation),
        'new_source_topic_links': len(source_topics), 'new_unique_original_author_prose_samples': len(knowledge), 'new_original_prose_occurrences': len(expected_occurrences),
        'new_original_heading_records': len(expected_headings), 'new_inert_source_video_associations': len(expected_videos),
        'new_original_video_attribute_occurrences': sum(len(row['source_video_attributes_original_in_order']) for row in expected_videos),
        'new_original_unquoted_video_caption_annotations': sum(row['source_caption_status'] == 'present_original_text_kept' for row in expected_videos),
        'new_attributed_video_caption_holds': sum(row['source_caption_status'] == 'present_external_attribution_text_held' for row in expected_videos),
        'new_whole_body_quote_paragraph_holds': sum(row['scope'] == body_scope for row in holds), 'new_source_scope_hold_records': len(holds),
        'new_original_publication_alias_records_not_training_prose': len(expected_publications),
        'new_old_module_lesson_reference_resolutions': sum(row['source_relation_kind'] == 'module_lesson' for row in deltas),
        'new_old_navigation_reference_resolutions': sum(row['source_relation_kind'] == 'navigation' for row in deltas),
        'new_source_wording_observations_without_repair': len(quality), 'new_article_training_context_records': len(contexts),
        'new_literal_topic_hits': len(topic_rows), 'old_article_metadata_records_frozen': len(old_articles)}
    assert m['counts'] == counts
    assert (len(knowledge), len(expected_occurrences), len(expected_videos), len(expected_publications), len(contributors), len(deltas), len(quality)) == (28, 28, 4, 1, 9, 1, 2)
    assert counts['new_whole_body_quote_paragraph_holds'] == 4 and counts['new_attributed_video_caption_holds'] == counts['new_original_unquoted_video_caption_annotations'] == 2
    assert len(expected_occurrences) + len(expected_publications) == p['preflight_not_yet_materialized']['new_original_prose_occurrences_not_yet_materialized'] == 29
    assert all('This guide was originally published on ' not in row['decoded_source_text_original'] for row in knowledge.values())
    assert set(g) == {'source-modules.jsonl', 'source-contributors.jsonl', 'source-articles.jsonl', 'article-contributor-links.jsonl', 'source-navigation-links.jsonl', 'source-topic-links.jsonl',
        'prior-source-relation-resolutions.jsonl', 'source-scope-holds.jsonl', 'source-headings.jsonl', 'original-knowledge.jsonl', 'knowledge-occurrences.jsonl',
        'video-source-associations.jsonl', 'source-publication-aliases.jsonl', 'source-text-quality-observations.jsonl', 'article-training-contexts.jsonl', 'literal-topic-index.jsonl'}
    assert m['new_source_text_cache_bytes_reused_for_build'] == sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']) == 22142
    assert m['old_grant_module_contributor_source_bytes_reused'] == sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']) == 27792
    legal = m['source_license_reference']; assert legal['source_manifest'] == prior_chain[0][0]
    assert sha((ROOT / legal['path']).read_bytes()) == legal['sha256'] == sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert 'Charles Berret' in m['attribution'] and 'CC-BY-SA-4.0' in m['attribution']
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_source_download_bytes', 'new_source_candidates_or_scope_qualifications',
        'new_native_font_or_image_originals', 'new_font_profiles_or_separately_materialized_pairing_annotations', 'new_native_video_originals', 'new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    return {'state': 'independent_all_original_web_guide_prose_inert_video_attributes_quote_caption_gaps_and_publication_alias_verified',
        'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts_checked': counts,
        'all_28_complete_original_prose_8_headings_unicode_utf8_qualifiers_and_prior_text_dedup_verified': True,
        'all_4_literal_video_tags_16_ordered_attributes_boolean_presence_quoted_lexemes_and_relative_paths_verified_without_media_requests': True,
        'all_4_whole_body_quote_paragraphs_2_held_interview_captions_and_2_kept_original_captions_distinct_from_absence_verified': True,
        'source_publication_notice_is_one_exact_alias_provenance_record_not_an_aesthetic_sample_or_new_source': True,
        'original_grave_example_code_point_and_held_yuin_chen_versus_reviewer_yuin_chien_evidence_preserved_without_repair_or_alias': True,
        'all_9_new_contributor_contexts_9_editorial_links_11_old_articles_previous_deltas_and_one_new_null_module_target_resolution_verified': True,
        'all_prior_source_license_artifact_script_output_sha_and_literal_topic_indexes_verified': True,
        'source_network_calls': 0, 'new_native_fonts_images_videos_or_votes': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', required=True, type=Path); parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output); raw = (json.dumps(result, indent=2) + '\n').encode()
        if args.report.exists():
            assert args.report.read_bytes() == raw, 'Preserve a different existing independent audit'
        else:
            args.report.write_bytes(raw)
        print(json.dumps(result))
