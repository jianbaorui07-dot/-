#!/usr/bin/env python3
"""Independent full mixed Markdown/source-field reconstruction; no producer parser imports."""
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
    assert selected == ['emotive_considerations_for_choosing_typefaces', 'choosing_reliable_typefaces', 'exploring_x_height_the_em_square']
    assert len(roles) == 32 and not p['source_text_quality_observations']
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
    expected_hold_intervals = []; extra_boundaries = []
    inline_attributions = set()
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]
        wrapped_intervals = [(f['start'], f['end']) for f in Figures(text).figures]
        for a, b in line_blocks(text):
            original = text[a:b]
            if original.startswith('[//]:'):
                expected_hold_intervals.append((path, span(text, a, b), 'editorial_comment_as_inert_source_data_not_training_prose'))
            if sid == 'emotive_considerations_for_choosing_typefaces':
                for name, marker in [('Jessica Hische', 'Jessica Hische talks about'), ('Matthew Carter', 'As Matthew Carter famously said'), ('David Carson', 'David Carson is known for saying')]:
                    if marker in original:
                        assert name not in inline_attributions and '“' in original and '”' in original; inline_attributions.add(name)
                        expected_hold_intervals.append((path, span(text, a, b), 'provenance_only_complete_paragraph_containing_external_attributed_inline_quotation'))
            if original.startswith('![') and not any(a < hi and lo < b for lo, hi in wrapped_intervals):
                assert sid == 'exploring_x_height_the_em_square'
                assert re.fullmatch(r'!\[[^\]\n]*\]\(images/2\.9\.1\.svg\)', original)
                extra_boundaries.append({'kind': 'standalone_markdown_image_only_not_original_prose', 'source_path': path, 'source_span': span(text, a, b)})
            elif original.startswith('- '):
                assert sid == 'choosing_reliable_typefaces'
                if original.startswith('- Language support\n'):
                    assert original.splitlines() == ['- Language support', '- Legible details', '- Multiple weights and styles', '- Alternate characters and other OpenType features.']
                    role = 'literal_source_reliability_checklist'
                else:
                    assert len(original.splitlines()) == 3
                    assert [re.search(r'\]\(/lesson/([^()]+)\)$', line)[1] for line in original.splitlines()] == ['exploring_typefaces_with_multiple_weights_or_grades', 'exploring_width_in_type', 'choosing_typefaces_that_have_optical_sizes']
                    role = 'literal_internal_article_reference_list'
                extra_boundaries.append({'kind': role, 'source_path': path, 'source_span': span(text, a, b)})
            assert not original.startswith('>'), 'No external block quotation can enter new prose'
    assert inline_attributions == {'Jessica Hische', 'Matthew Carter', 'David Carson'}
    assert [(h['source_path'], h['source_span'], h['scope']) for h in p['source_scope_holds_and_exclusions']] == expected_hold_intervals
    # The reviewed boundary list is stored by source path order, not extraction order.
    normalize = lambda rows: sorted(rows, key=lambda x: (x['source_path'], x['source_span']['unicode_start']))
    assert normalize(p['reviewed_additional_grammar_boundaries']) == normalize(extra_boundaries)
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
        prose = []; headings = []; lists = []; standalone = []
        for a, b in line_blocks(text):
            original = text[a:b]
            if any(a < hi and lo < b for lo, hi in excluded):
                continue
            match = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', original)
            if match:
                headings.append({'level': len(match[1]), 'title_markup_original': match[2], 'source_span': span(text, a, b)})
            elif original.startswith('!['):
                assert (path, span(text, a, b)) in [(x['source_path'], x['source_span']) for x in extra_boundaries if x['kind'] == 'standalone_markdown_image_only_not_original_prose']
                standalone.append({'start': a, 'end': b, 'caption': None, 'syntax': 'standalone_markdown_image'})
            elif original.startswith('- '):
                assert all(line.startswith('- ') for line in original.splitlines()); lists.append((a, b, original))
            else:
                assert not original.startswith(('<', '>', '[//]:', '```', '{%')) and '![' not in original; prose.append((a, b, original))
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
        for f in sorted([{**f, 'syntax': 'html_figure'} for f in figure_events] + standalone, key=lambda f: f['start']):
            a, b = f['start'], f['end']; raw = text[a:b]; opening = raw.index('!['); bracket = raw.index('](', opening); close = raw.index(')', bracket + 2); assert raw.count('![') == 1
            aa, ab = a + opening + 2, a + bracket; pa, pb = a + bracket + 2, a + close; relative = text[pa:pb]
            assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg', relative); caption = f['caption']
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
            items = []; cursor = a
            for ordinal, line in enumerate(original.splitlines(keepends=True)):
                item = line.rstrip('\r\n'); assert item.startswith('- ') and item[2:].strip()
                items.append({'source_item_ordinal': ordinal, 'source_item_markup_original': item,
                    'source_item_span': span(text, cursor, cursor + len(item)), 'source_item_text_span': span(text, cursor + 2, cursor + len(item))}); cursor += len(line)
            assert cursor == b
            original_list = {'source_list_role': matches[0]['kind'], 'source_span': span(text, a, b),
                'source_list_markup_original': original, 'source_items_original_in_order': items}
            row = {'sample_id': 'gf-knowledge-source-literal-list-' + digest([path, original_list])[:24], **provenance(path),
                'source_article_ref': ar, **original_list, 'source_heading_context_original': heading_context(headings, a),
                'source_list_or_external_links_executed': False, 'source_items_relabelled_as_independent_preference_or_universal_rules': False}
            expected_lists.append(row); ordered[path].append((a, {'source_block_kind': original_list['source_list_role'], 'source_record_ref': ref(mf, 'source-literal-lists.jsonl', row)}))
    assert used_new == set(knowledge) and not (used_new & old_knowledge.keys())
    assert g['source-headings.jsonl'] == expected_headings and g['knowledge-occurrences.jsonl'] == expected_occurrences
    assert g['figure-source-associations.jsonl'] == expected_figures and g['source-literal-lists.jsonl'] == expected_lists
    assert not g.get('source-resource-lists.jsonl') and not g.get('source-text-quality-observations.jsonl')
    contexts = []
    for sid in selected:
        ar = article_refs[sid]; path = BASE + 'lessons/' + sid + '/content.md'
        contexts.append({'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])], 'source_text_quality_observation_refs': [],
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
        'new_original_heading_records': len(expected_headings), 'new_source_figure_metadata_associations': len(expected_figures),
        'new_source_caption_annotations': sum(r['source_caption_text_original'] is not None for r in expected_figures), 'new_external_quote_or_comment_hold_records': len(holds),
        'new_old_module_lesson_reference_resolutions': sum(r['source_relation_kind'] == 'module_lesson' for r in deltas),
        'new_old_navigation_reference_resolutions': sum(r['source_relation_kind'] == 'navigation' for r in deltas),
        'new_standalone_markdown_image_references': sum(r['source_reference_syntax_original'] == 'standalone_markdown_image' for r in expected_figures),
        'new_wrapped_source_figure_references': sum(r['source_reference_syntax_original'] == 'html_figure' for r in expected_figures),
        'new_source_literal_list_records': len(expected_lists),
        'new_source_literal_list_items': sum(len(r['source_items_original_in_order']) for r in expected_lists),
        'new_inline_third_party_quote_context_holds': sum(r['scope'].startswith('provenance_only_complete_paragraph') for r in holds),
        'new_editorial_comment_exclusion_records': sum(r['scope'] == 'editorial_comment_as_inert_source_data_not_training_prose' for r in holds),
        'new_article_training_context_records': len(contexts),
        'new_literal_topic_hits': len(topic_rows), 'old_article_metadata_records_frozen': len(old_articles)}
    assert m['counts'] == counts
    assert (len(knowledge), len(expected_occurrences), len(expected_figures), len(expected_lists), len(used_old), len(contributors), len(deltas)) == (44, 44, 19, 2, 13, 5, 4)
    assert sum(row['source_caption_text_original'] is not None for row in expected_figures) == 9
    assert all(not row['decoded_source_text_original'].startswith(('![', '- ')) for row in knowledge.values())
    assert len([row for row in expected_figures if row['source_caption_text_original'] and 'Erik Spiekermann' in row['source_caption_text_original']]) == 1
    assert m['new_source_text_cache_bytes_reused_for_build'] == sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']) == 26624
    assert m['old_grant_module_contributor_source_bytes_reused'] == sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']) == 27792
    legal = m['source_license_reference']; assert legal['source_manifest'] == prior_chain[0][0]
    assert sha((ROOT / legal['path']).read_bytes()) == legal['sha256'] == sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert 'Elliot Jay Stocks' in m['attribution'] and 'CC-BY-SA-4.0' in m['attribution']
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_source_download_bytes', 'new_source_candidates_or_scope_qualifications',
        'new_native_font_or_image_originals', 'new_font_profiles_or_author_pairing_examples', 'new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    return {'state': 'independent_all_original_mixed_guide_prose_lists_standalone_image_inline_quote_holds_and_immutable_prior_resolutions_verified',
        'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts_checked': counts,
        'all_44_complete_original_prose_unicode_utf8_conditions_and_exact_text_dedup_verified': True,
        'all_32_editorial_role_occurrences_13_old_contributors_5_new_contributors_and_source_field_order_verified': True,
        'all_19_inert_image_references_one_standalone_image_9_captions_and_book_example_attribution_verified': True,
        'standalone_image_never_prose_two_complete_literal_lists_7_items_distinct_source_roles_verified': True,
        'all_3_whole_inline_quote_paragraphs_and_2_editorial_comments_explicitly_held_without_external_requests': True,
        'all_6_old_article_records_old_module_self_navigation_previous_deltas_and_new_4_exact_resolution_deltas_verified': True,
        'all_prior_source_license_artifact_script_output_sha_and_literal_topic_indexes_verified': True,
        'source_network_calls': 0, 'new_native_fonts_images_or_votes': 0}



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
