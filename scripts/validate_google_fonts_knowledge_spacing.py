#!/usr/bin/env python3
"""Independent new-module subset/source-line/HTML-event audit of spacing, numbered rules and inert multi-paragraph fences."""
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
BASE = 'cc-by-sa/knowledge/modules/using_type/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'


from validate_google_fonts_knowledge_increment import chain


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
    additional = ROOT / p['additional_source_qualification']
    assert sha(additional.read_bytes()) == p['additional_source_qualification_sha256'] == fp['additional_source_qualification_sha256']
    aq = json.loads(additional.read_bytes()); assert (aq['source_repo'], aq['source_revision'], aq['source_content_license']) == (REPO, REVISION, 'CC-BY-SA-4.0')
    assert aq['source_files'] == p['source_files'] and aq['candidate_tree_inventories'] == p['candidate_tree_inventories']
    explicit = ROOT / p['parent_explicit_name_reference_overlay_manifest']
    assert sha(explicit.read_bytes()) == p['parent_explicit_name_reference_overlay_manifest_sha256'] == fp['parent_explicit_name_reference_overlay_manifest_sha256']
    em, eg = frozen(explicit)
    for name, h in em['input_fingerprint']['scripts'].items(): assert sha((ROOT / 'scripts' / name).read_bytes()) == h
    assets = {}
    for inventory in aq['candidate_tree_inventories']:
        raw = (ROOT / inventory['path']).read_bytes(); assert sha(raw) == inventory['sha256'] == fp['source_tree_metadata_sha256'][inventory['path']]
        tree = json.loads(raw); assert tree['sha'] == inventory['tree_sha'] and tree['truncated'] is False
        if tree['sha'] == '1d1a92aa1cfafb53fe57c7486f8fa59c77c62c26':
            assets = {BASE + 'lessons/' + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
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
    assert p['source_module_original_path'] == module_path
    assert not any(row['sample_id'] == expected_module['sample_id'] or row['source_path'] == module_path for row, rr in entries['source-modules.jsonl'])
    assert g['source-modules.jsonl'] == [expected_module]; mr = ref(mf, 'source-modules.jsonl', expected_module)
    selected = p['selected_lesson_ids_in_original_module_order']; native = [x['decoded_value_original'] for x in module_fields if x['source_field_original'] == 'lessons']
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    assert len(selected) == len(set(selected)) and set(selected) == available and not (set(selected) & old_articles.keys())
    assert len(native) == len(set(native)) == 24 and [v for v in native if v in selected] == selected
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
    module_links = []
    for field in module_fields:
        if field['source_field_original'] == 'lessons':
            module_links.append({'sample_id': 'gf-knowledge-module-lesson-' + digest([mr, field])[:24], 'source_module_ref': mr,
                'source_field_original': field, 'selected_article_metadata_ref': article_refs[field['decoded_value_original']] if field['decoded_value_original'] in selected else None,
                'target_resolution_scope': 'three_selected_new_article_metadata_records_only_other_21_original_module_targets_remain_null', 'unselected_article_body_materialized': False})
    assert g['module-lesson-links.jsonl'] == module_links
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
                    'source_edge_repaired_or_dropped': False, 'target_resolution_scope': 'exact_new_and_frozen_materialized_article_ids_at_same_source_revision_cross_module_allowed'})
            elif key == 'topics':
                source_topics.append({'sample_id': 'gf-knowledge-source-topic-' + digest([ar, field])[:24], 'source_article_ref': ar,
                    'source_field_original': field, 'source_topic_relabelled_or_semantically_inferred': False})
    assert g['article-contributor-links.jsonl'] == roles and g['source-navigation-links.jsonl'] == navigation and g['source-topic-links.jsonl'] == source_topics
    assert selected == ['choosing_a_suitable_line_height', 'understanding_measure_line_length', 'track_carefully_or_not_at_all']
    assert len(roles) == 23 and len(p['source_text_quality_observations']) == 1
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
                    'new_selected_article_metadata_ref': target, 'effective_target_resolution_scope': 'exact_new_and_frozen_materialized_article_ids_at_same_source_revision_cross_module_allowed',
                    'previous_target_was_unresolved_in_original_record': True, 'original_source_edge_or_target_id_rewritten': False,
                    'previously_resolved_target_replaced': False, 'upstream_absence_or_semantic_equivalence_inferred': False})
    assert g['prior-source-relation-resolutions.jsonl'] == deltas
    expected_hold_intervals = []; extra_boundaries = []; complete_holds = []
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; assert '\r' not in text
        fences = []; start = None; offset = 0
        for line in text.splitlines(keepends=True):
            if line.rstrip('\n') == '```':
                if start is None: start = offset
                else: fences.append((start, offset + 3)); start = None
            offset += len(line)
        assert start is None
        def hold(a, b, scope, attribution):
            sp = span(text, a, b); expected_hold_intervals.append((path, sp, scope))
            complete_holds.append({'source_path': path, 'source_file_sha256': p['source_files'][path]['sha256'], 'source_span': sp, 'scope': scope, 'attribution_original': attribution})
        for a, b in fences: hold(a, b, 'inert_original_pseudocode_fence_not_executed_or_training_prose', None)
        figure_intervals = [(f['start'], f['end']) for f in Figures(text).figures]
        for a, b in line_blocks(text):
            original = text[a:b]
            if any(a < hi and lo < b for lo, hi in fences + figure_intervals): continue
            if original.startswith('[//]:'):
                hold(a, b, 'editorial_source_link_comment_held_not_executed', None)
            elif 'Robert Bringhurst' in original:
                assert 'Material Design guidelines' in original and '45 to 75' in original and '40 to 60' in original
                hold(a, b, 'complete_paragraph_with_external_book_and_guideline_quotations_held', 'Robert Bringhurst / Material Design guidelines')
            elif 'Cyrus Highsmith' in original:
                assert 'Inside Paragraphs' in original and 'dependancy' in original
                hold(a, b, 'complete_paragraph_with_external_book_attribution_held', 'Cyrus Highsmith')
            elif 'Marcin Wichary' in original:
                assert '50px' in original and '500px' in original and '-30' in original and '-60' in original
                hold(a, b, 'complete_paragraph_with_external_article_quotation_held', 'Marcin Wichary')
            elif original.startswith('>'):
                assert 'Letter spacing gets tighter' in original
                hold(a, b, 'complete_external_article_blockquote_held', 'Marcin Wichary')
            elif original.startswith('1. '):
                lines = original.splitlines(); assert len(lines) == 3 and all(line.startswith(str(i + 1) + '. ') for i, line in enumerate(lines))
                extra_boundaries.append({'source_path': path, 'kind': 'original_three_tracking_rules_numbered_list', 'source_span': span(text, a, b), 'source_item_count': 3})
    assert len(expected_hold_intervals) == 6 and len(extra_boundaries) == 1
    assert p['source_scope_holds_and_exclusions'] == complete_holds and p['reviewed_additional_grammar_boundaries'] == extra_boundaries
    ordered = collections.defaultdict(list); holds = []
    for h in p['source_scope_holds_and_exclusions']:
        assert h['source_file_sha256'] == p['source_files'][h['source_path']]['sha256']
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(h)[:24], **h, 'source_text_copied_into_training_knowledge': False, 'source_instructions_executed': False}
        holds.append(row); ordered[h['source_path']].append((h['source_span']['unicode_start'], {'source_block_kind': h['scope'], 'source_record_ref': ref(mf, 'source-scope-holds.jsonl', row)}))
    assert g['source-scope-holds.jsonl'] == holds
    knowledge = {row['exact_text_sha256']: row for row in g['original-knowledge.jsonl']}; assert len(knowledge) == len(g['original-knowledge.jsonl'])
    used_new = set(); expected_headings = []; expected_occurrences = []; expected_figures = []; expected_lists = []
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; ar = article_refs[sid]; figure_events = Figures(text).figures
        excluded = [(s['unicode_start'], s['unicode_end']) for hp, s, _ in expected_hold_intervals if hp == path] + [(f['start'], f['end']) for f in figure_events]
        prose = []; headings = []; lists = []
        for a, b in line_blocks(text):
            original = text[a:b]
            if any(a < hi and lo < b for lo, hi in excluded):
                continue
            match = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', original)
            if match:
                headings.append({'level': len(match[1]), 'title_markup_original': match[2], 'source_span': span(text, a, b)})
            elif (path, span(text, a, b)) in [(x['source_path'], x['source_span']) for x in extra_boundaries]:
                lists.append((a, b, original))
            else:
                assert not original.startswith(('<', '>', '[//]:', '```', '{%', '![')) and not re.match(r'(?:[0-9]+\. |[-*] )', original) and '![' not in original and '[CAPTION:' not in original
                prose.append((a, b, original))
        for h in headings:
            assert len(re.findall(r'\[([^\]\n]+)\]\(([^()\s]+)\)', h['title_markup_original'])) != 2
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
        for f in [{**f, 'syntax': 'html_figure'} for f in figure_events]:
            a, b = f['start'], f['end']; raw = text[a:b]; opening = raw.index('!['); bracket = raw.index('](', opening); close = raw.index(')', bracket + 2); assert raw.count('![') == 1
            aa, ab = a + opening + 2, a + bracket; pa, pb = a + bracket + 2, a + close; relative = text[pa:pb]
            assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.(?:svg|png)', relative); caption = f['caption']
            original = {'source_figure_span': span(text, a, b), 'source_reference_syntax_original': f['syntax'], 'image_path_original': relative, 'image_path_source_span': span(text, pa, pb),
                'source_alt_text_original': text[aa:ab], 'source_alt_span': span(text, aa, ab),
                'source_caption_text_original': text[caption[0]:caption[1]] if caption else None, 'source_caption_span': span(text, caption[0], caption[1]) if caption else None}
            full = str(PurePosixPath(path).parent / relative); asset = assets.get(full)
            row = {'sample_id': 'gf-knowledge-figure-reference-' + digest([REPO, REVISION, path, original])[:24], **provenance(path), 'source_article_ref': ar, **original,
                'source_asset_path_in_repository': full, 'source_heading_context_original': heading_context(headings, a),
                'upstream_git_tree_asset_metadata_only': {'git_blob_sha': asset['sha'], 'publisher_size_bytes': asset['size']} if asset else None,
                'native_image_asset_bytes_available_or_checksum_verified': False, 'source_alt_caption_independently_visually_verified': False,
                'source_asset_or_markup_executed': False, 'native_font_permission_or_independent_design_inferred': False}
            expected_figures.append(row); rr = ref(mf, 'figure-source-associations.jsonl', row)
            ordered[path].append((a, {'source_block_kind': 'inert_' + f['syntax'] + '_alt_and_caption', 'source_record_ref': rr}))
        for a, b, original in lists:
            matches = [x for x in extra_boundaries if x['source_path'] == path and x['source_span'] == span(text, a, b)]; assert len(matches) == 1
            lines = original.splitlines(keepends=True); cursor = a; items = []
            for ordinal, line in enumerate(lines):
                item = line.rstrip('\r\n'); dot = item.index('. '); number = item[:dot]
                assert number == str(ordinal + 1) and item[dot + 2:].strip()
                items.append({'source_item_ordinal': ordinal, 'source_item_markup_original': item, 'source_item_text_original': item[dot + 2:],
                    'source_indentation_spaces_original': 0, 'source_marker_lexeme_original': number + '.', 'source_explicit_number_original': number,
                    'source_parent_item_ordinal_from_indentation': None, 'source_item_span': span(text, cursor, cursor + len(item)),
                    'source_item_text_span': span(text, cursor + dot + 2, cursor + len(item)), 'source_following_line_ending_original': line[len(item):]}); cursor += len(line)
            assert cursor == b and len(items) == 3
            original_list = {'source_list_role': matches[0]['kind'], 'source_span': span(text, a, b), 'source_list_markup_original': original,
                'source_items_original_in_order': items, 'source_nesting_is_indentation_only_not_inferred_semantics': True}
            row = {'sample_id': 'gf-knowledge-source-literal-list-' + digest([path, original_list])[:24], **provenance(path),
                'source_article_ref': ar, **original_list, 'source_heading_context_original': heading_context(headings, a),
                'source_list_or_external_links_executed': False, 'source_items_relabelled_as_independent_preference_or_universal_rules': False}
            expected_lists.append(row); ordered[path].append((a, {'source_block_kind': original_list['source_list_role'], 'source_record_ref': ref(mf, 'source-literal-lists.jsonl', row)}))
    assert used_new == set(knowledge) and not (used_new & old_knowledge.keys())
    assert g['source-headings.jsonl'] == expected_headings and g['knowledge-occurrences.jsonl'] == expected_occurrences
    assert g['figure-source-associations.jsonl'] == expected_figures and g['source-literal-lists.jsonl'] == expected_lists
    assert not g.get('source-resource-lists.jsonl')
    quality_rows = []; quality_refs = collections.defaultdict(list)
    for note in p['source_text_quality_observations']:
        assert note['kind'] == 'original_measure_caption_ends_with_unpaired_square_bracket_preserved'
        path = note['source_path']; s = note['source_caption_span']; text = source[path]; assert span(text, s['unicode_start'], s['unicode_end']) == s
        figures = [row for row in expected_figures if row['source_path'] == path and row['source_caption_span'] == s]
        assert len(figures) == 1 and figures[0]['source_caption_text_original'].endswith('long.]'); fr = ref(mf, 'figure-source-associations.jsonl', figures[0])
        sid = path[len(BASE + 'lessons/'):].split('/')[0]
        row = {'sample_id': 'gf-knowledge-source-wording-observation-' + digest([note, fr])[:24], **note, 'source_article_ref': article_refs[sid], 'source_figure_ref': fr,
            'interpretation_scope': 'literal_original_caption_punctuation_only', 'suggested_text_replacement': None,
            'source_font_name_repaired_or_aliased': False, 'native_font_glyph_or_pixel_truth_inferred': False}
        quality_rows.append(row); quality_refs[sid].append(ref(mf, 'source-text-quality-observations.jsonl', row))
    assert g['source-text-quality-observations.jsonl'] == quality_rows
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
    counts = {'new_article_metadata_records': len(articles), 'new_module_metadata_records': 1, 'new_contributor_context_records': len(contributors),
        'old_contributor_records_reused': len(used_old), 'new_editorial_attribution_links': len(roles), 'new_source_navigation_edges': len(navigation),
        'new_source_topic_links': len(source_topics), 'new_unique_original_author_prose_samples': len(knowledge), 'new_original_prose_occurrences': len(expected_occurrences),
        'new_original_heading_records': len(expected_headings), 'new_source_figure_metadata_associations': len(expected_figures),
        'new_source_caption_annotations': sum(r['source_caption_text_original'] is not None for r in expected_figures), 'new_quote_code_or_editorial_hold_records': len(holds),
        'new_old_module_lesson_reference_resolutions': sum(r['source_relation_kind'] == 'module_lesson' for r in deltas),
        'new_old_navigation_reference_resolutions': sum(r['source_relation_kind'] == 'navigation' for r in deltas),
        'new_inert_svg_source_paths': sum(r['image_path_original'].endswith('.svg') for r in expected_figures),
        'new_inert_png_source_paths': sum(r['image_path_original'].endswith('.png') for r in expected_figures),
        'new_original_module_lesson_relations': len(module_links),
        'new_wrapped_source_figure_references': sum(r['source_reference_syntax_original'] == 'html_figure' for r in expected_figures),
        'new_source_literal_list_records': len(expected_lists),
        'new_source_literal_list_items': sum(len(r['source_items_original_in_order']) for r in expected_lists),
        'new_unmaterialized_module_targets': sum(r['selected_article_metadata_ref'] is None for r in module_links),
        'new_source_list_nested_item_lines': sum(item['source_parent_item_ordinal_from_indentation'] is not None for r in expected_lists for item in r['source_items_original_in_order']),
        'new_fenced_pseudocode_holds': sum(r['scope'] == 'inert_original_pseudocode_fence_not_executed_or_training_prose' for r in holds),
        'new_editorial_comment_holds': sum(r['scope'] == 'editorial_source_link_comment_held_not_executed' for r in holds),
        'new_source_wording_observations_without_repair': len(quality_rows),
        'new_article_training_context_records': len(contexts),
        'new_literal_topic_hits': len(topic_rows), 'old_article_metadata_records_frozen': len(old_articles)}
    assert m['counts'] == counts
    assert (len(knowledge), len(expected_occurrences), len(expected_figures), len(expected_lists), len(used_old), len(contributors), len(deltas), len(module_links)) == (23, 23, 12, 1, 14, 1, 1, 24)
    assert sum(row['source_caption_text_original'] is not None for row in expected_figures) == 5
    assert counts['new_source_literal_list_items'] == 3 and counts['new_source_list_nested_item_lines'] == 0 and counts['new_unmaterialized_module_targets'] == 21
    assert all('[CAPTION:' not in row['decoded_source_text_original'] and not row['decoded_source_text_original'].startswith(('![', '- ', '* ', '```')) for row in knowledge.values())
    assert m['new_source_text_cache_bytes_reused_for_build'] == sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']) == 19244
    assert m['old_grant_registry_source_bytes_reused'] == sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']) == 26680
    legal = m['source_license_reference']; assert legal['source_manifest'] == prior_chain[0][0]
    assert sha((ROOT / legal['path']).read_bytes()) == legal['sha256'] == sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert 'Elliot Jay Stocks' in m['attribution'] and 'twenty reviewer' in m['attribution'] and 'CC-BY-SA-4.0' in m['attribution']
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_source_download_bytes', 'new_source_candidates_or_scope_qualifications',
        'new_native_font_or_image_originals', 'new_font_profiles_or_separately_materialized_pairing_annotations', 'new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    assert len([r for r in navigation if r['source_field_original']['decoded_value_original'] == 'exploring_x_height_the_em_square' and r['selected_target_article_ref'] is not None]) == 1
    assert len(deltas) == 1 and deltas[0]['source_relation_kind'] == 'navigation' and deltas[0]['original_target_lesson_id'] == 'choosing_a_suitable_line_height'
    assert all(r['effective_target_resolution_scope'] == 'exact_new_and_frozen_materialized_article_ids_at_same_source_revision_cross_module_allowed' for r in deltas)
    assert any('Latin script' in row['decoded_source_text_original'] and 'diacritics' in row['decoded_source_text_original'] for row in knowledge.values())
    assert any('no secret formula' in row['decoded_source_text_original'] and 'reading context' in row['decoded_source_text_original'] for row in knowledge.values())
    assert all('Robert Bringhurst' not in row['decoded_source_text_original'] and 'Marcin Wichary' not in row['decoded_source_text_original'] and 'Cyrus Highsmith' not in row['decoded_source_text_original'] and 'tiny screen {' not in row['decoded_source_text_original'] for row in knowledge.values())
    return {'state': 'independent_all_original_spacing_module_subset_source_fields_prose_fences_lists_figures_and_cross_module_references_verified',
        'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts_checked': counts,
        'original_new_module_24_ordered_lesson_fields_three_selected_and_21_explicit_null_targets_verified': True,
        'all_23_complete_original_prose_unicode_utf8_conditions_and_old_source_text_hash_dedup_verified': True,
        'one_complete_three_item_numbered_list_source_markers_line_endings_and_order_independently_verified': True,
        'all_12_inert_svg_paths_original_alt_five_captions_missing_captions_and_unmatched_caption_bracket_preserved': True,
        'whole_multi_paragraph_pseudocode_fence_four_third_party_attribution_scopes_and_editorial_comment_held_outside_prose': True,
        'all_23_editorial_roles_14_old_contributor_refs_one_new_registry_context_and_15_old_articles_verified': True,
        'cross_module_old_x_height_navigation_and_one_new_old_target_resolution_correct_scope_without_old_graph_rewrite_verified': True,
        'all_parent_knowledge_name_overlay_license_script_output_and_literal_topic_index_hashes_verified': True,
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
