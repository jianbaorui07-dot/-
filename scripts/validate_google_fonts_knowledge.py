#!/usr/bin/env python3
"""Independent protobuf-string/HTML-event/line-block reconstruction and whole-reference audit."""
import argparse
import ast
import collections
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re

from google.protobuf.text_encoding import CUnescape
from validate_uswds_font_metadata import digest, frozen, sha, span

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/choosing_type/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'


def fields(text, source=None, offset=0):
    source = text if source is None else source; result = []; counts = collections.Counter(); cursor = 0
    pattern = re.compile(r'(?m)^[ \t]*([a-z_][a-z0-9_]*):[ \t]+("(?:[^"\\]|\\.)*")[ \t]*$')
    for m in pattern.finditer(text):
        assert not text[cursor:m.start()].strip(); name = m[1]
        result.append({'source_field_original': name, 'source_field_occurrence_ordinal': counts[name],
            'decoded_value_original': CUnescape(m[2][1:-1]).decode('utf8'), 'source_lexeme_original': m[2],
            'source_storage_kind': 'textproto_string', 'source_value_span': span(source, offset + m.start(2), offset + m.end(2)),
            'source_field_span': span(source, offset + m.start(), offset + m.end())})
        counts[name] += 1; cursor = m.end()
    assert not text[cursor:].strip(); return result


class Figures(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False); self.text = text; self.lines = [0]; self.stack = []; self.figures = []
        for match in re.finditer('\n', text):
            self.lines.append(match.end())
        self.feed(text); self.close(); assert not self.stack

    def absolute(self):
        line, column = self.getpos(); return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        if tag == 'figure':
            assert not self.stack; self.stack.append({'start': self.absolute(), 'caption': None})
        elif tag == 'figcaption':
            assert len(self.stack) == 1 and self.stack[0]['caption'] is None
            self.stack[0]['caption'] = [self.absolute() + len(self.get_starttag_text()), None]

    def handle_endtag(self, tag):
        if tag == 'figcaption':
            assert self.stack and self.stack[0]['caption'][1] is None; self.stack[0]['caption'][1] = self.absolute()
        elif tag == 'figure':
            assert len(self.stack) == 1; item = self.stack.pop(); item['end'] = self.absolute() + len('</figure>'); self.figures.append(item)


def line_blocks(text):
    start = None; last = None; position = 0; blocks = []
    for line in text.splitlines(keepends=True):
        if line.strip():
            if start is None:
                start = position
            last = position + len(line.rstrip('\r\n'))
        elif start is not None:
            blocks.append((start, last)); start = last = None
        position += len(line)
    if start is not None:
        blocks.append((start, last))
    return blocks


def heading_context(headings, position):
    stack = []
    for row in headings:
        if row['source_span']['unicode_start'] >= position:
            break
        while stack and stack[-1]['level'] >= row['level']:
            stack.pop()
        stack.append(row)
    return stack


def ref(mf, file, row, identity='sample_id'):
    return {'source_manifest': mf, 'path': str(Path(mf).parent / file), 'record_id': row[identity], 'record_sha256': digest(row)}


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, g = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; plan_path = ROOT / m['plan']; p = json.loads(plan_path.read_text()); assert sha(plan_path.read_bytes()) == fp['plan_sha256']
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (REPO, REVISION, 'CC-BY-SA-4.0')
    assert {x.name for x in output.iterdir()} == {'manifest.json'} | {e['path'] for e in m['outputs']}
    assert sum(x.stat().st_size for x in output.iterdir()) <= p['maximum_new_payload_bytes'] == 2 * 1024**2
    assert all(e['bytes'] <= 1024**2 for e in m['outputs']) and p['maximum_new_download_bytes'] == 0
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    qualification = ROOT / p['source_qualification']; q = json.loads(qualification.read_text()); assert sha(qualification.read_bytes()) == p['source_qualification_sha256'] == fp['qualification_sha256']
    source = {}
    for path, e in p['files'].items():
        raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes(); assert len(raw) == e['bytes'] <= p['maximum_new_source_text_file_bytes']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        assert sha(raw) == e['sha256'] == fp['source_file_sha256'][path]; source[path] = raw.decode()
    assert 'Everything within this folder structure is covered by that license.' in source['cc-by-sa/README.md']
    assert 'Creative Commons Attribution ShareAlike 4.0 International' in source['cc-by-sa/README.md']
    assert (output / 'SOURCE_LICENSE.txt').read_bytes() == source['cc-by-sa/LICENSE.txt'].encode()
    attribution = (output / 'ATTRIBUTION.txt').read_text()
    assert 'Elliot Jay Stocks' in attribution and REVISION in attribution and 'ShareAlike 4.0' in attribution and 'Changes:' in attribution
    tree_assets = {}
    for inventory in q['candidate_tree_inventories']:
        raw = (ROOT / inventory['path']).read_bytes(); assert sha(raw) == inventory['sha256'] == fp['source_tree_metadata_sha256'][inventory['path']]
        tree = json.loads(raw); assert tree['sha'] == inventory['tree_sha'] and tree['truncated'] is False
        if tree['sha'] == '0d03d8f9c0c68fae566e10cc6fb0e1768437561a':
            tree_assets = {BASE + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
    prior_text = {}; assert fp['prior_knowledge_manifests'] == p['prior_knowledge_manifests']
    for path, h in p['prior_knowledge_manifests'].items():
        assert sha((ROOT / path).read_bytes()) == h; pm, pg = frozen(ROOT / path)
        for name, value in pm['input_fingerprint']['scripts'].items():
            assert sha((ROOT / 'scripts' / name).read_bytes()) == value
        for row in pg['guidance-knowledge.jsonl']:
            assert row['exact_text_sha256'] not in prior_text; prior_text[row['exact_text_sha256']] = ref(path, 'guidance-knowledge.jsonl', row)
    font_manifest = ROOT / p['formal_font_manifest']; assert sha(font_manifest.read_bytes()) == p['formal_font_manifest_sha256'] == fp['formal_font_manifest_sha256']
    fm, fg = frozen(font_manifest); assert (fm['source_repo'], fm['source_revision']) == (REPO, REVISION); fonts = collections.defaultdict(list)
    assert len(fg['font-families.jsonl']) == 334
    for row in fg['font-families.jsonl']:
        fonts[row['name']].append(ref(p['formal_font_manifest'], 'font-families.jsonl', row, 'profile_id'))
    def provenance(path):
        return {'source_repo': REPO, 'source_revision': REVISION, 'source_path': path,
            'source_file_sha256': p['files'][path]['sha256'], 'source_git_blob_sha': p['files'][path]['git_blob_sha']}
    module_path = BASE + 'module.textproto'; module_fields = fields(source[module_path])
    module = {'sample_id': 'gf-knowledge-module-' + digest([REPO, REVISION, module_path, p['files'][module_path]['sha256']])[:24],
        **provenance(module_path), 'source_fields_original_in_order': module_fields, 'source_values_repaired': False}
    assert g['source-modules.jsonl'] == [module]; mr = ref(mf, 'source-modules.jsonl', module)
    selected = p['selected_lesson_ids_in_original_module_order']; native = [f['decoded_value_original'] for f in module_fields if f['source_field_original'] == 'lessons']
    assert len(native) == 13 and [x for x in native if x in selected] == selected
    article_fields = {sid: fields(source[BASE + 'lessons/' + sid + '/lesson.textproto']) for sid in selected}
    needed = {f['decoded_value_original'] for rows in article_fields.values() for f in rows if f['source_field_original'] in ('authors', 'reviewers')}
    contributors = []; contributor_refs = {}; registry_text = source[CONTRIBUTORS]; end = 0
    for block in re.finditer(r'(?m)^contributors \{\n([\s\S]*?)^\}(?:\n|$)', registry_text):
        assert not registry_text[end:block.start()].strip(); end = block.end(); original_fields = fields(block[1], registry_text, block.start(1))
        names = [f['decoded_value_original'] for f in original_fields if f['source_field_original'] == 'name']; assert len(names) == 1
        if names[0] in needed:
            original = {'source_name_original': names[0], 'source_fields_original': original_fields, 'source_block_span': span(registry_text, block.start(), block.end())}
            row = {'sample_id': 'gf-knowledge-contributor-' + digest([REPO, REVISION, p['files'][CONTRIBUTORS]['sha256'], original])[:24],
                **provenance(CONTRIBUTORS), **original, 'external_links_followed': False, 'person_identity_independently_certified': False}
            contributors.append(row); assert names[0] not in contributor_refs; contributor_refs[names[0]] = ref(mf, 'source-contributors.jsonl', row)
    assert not registry_text[end:].strip(); assert g['source-contributors.jsonl'] == contributors
    articles = []; article_refs = {}
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/lesson.textproto'; body_path = BASE + 'lessons/' + sid + '/content.md'; names = [f['decoded_value_original'] for f in article_fields[sid] if f['source_field_original'] == 'name']; assert len(names) == 1
        row = {'sample_id': 'gf-knowledge-article-' + digest([REPO, REVISION, path, p['files'][path]['sha256']])[:24], **provenance(path),
            'lesson_id_original': sid, 'source_article_title_original': names[0], 'source_fields_original_in_order': article_fields[sid],
            'source_body_path': body_path, 'source_body_sha256': p['files'][body_path]['sha256'], 'source_module_ref': mr,
            'source_values_repaired_or_field_order_changed': False, 'official_train_test_split_original': None}
        articles.append(row); article_refs[sid] = ref(mf, 'source-articles.jsonl', row)
    assert g['source-articles.jsonl'] == articles
    expected_members = []
    for field in module_fields:
        if field['source_field_original'] == 'lessons':
            expected_members.append({'sample_id': 'gf-knowledge-module-lesson-' + digest([mr, field])[:24], 'source_module_ref': mr,
                'source_field_original': field, 'selected_article_metadata_ref': article_refs.get(field['decoded_value_original']),
                'target_resolution_scope': 'only_the_three_selected_article_metadata_records', 'unselected_article_body_materialized': False})
    assert g['module-lesson-links.jsonl'] == expected_members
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
                    'source_edge_repaired_or_dropped': False, 'target_resolution_scope': 'only_the_three_selected_article_metadata_records'})
            elif key == 'topics':
                source_topics.append({'sample_id': 'gf-knowledge-source-topic-' + digest([ar, field])[:24], 'source_article_ref': ar,
                    'source_field_original': field, 'source_topic_relabelled_or_semantically_inferred': False})
    assert g['article-contributor-links.jsonl'] == roles and g['source-navigation-links.jsonl'] == navigation and g['source-topic-links.jsonl'] == source_topics
    # Independently find every source quote/comment before checking the pinned exclusion intervals.
    held_intervals = []; ordered = collections.defaultdict(list)
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]
        for quote in re.finditer(r'(?m)^>[^\n]*(?:\n>[^\n]*)*(?:\n|$)', text):
            assert 'Jason Santa Maria' in text[max(0, quote.start() - 600):quote.start()] and 'On Web Typography' in text[max(0, quote.start() - 600):quote.start()]
            held_intervals.append((path, span(text, quote.start(), quote.end()), 'provenance_only_external_book_quote_rights_not_independently_confirmed'))
        for comment in re.finditer(r'(?m)^\[//\]:[^\n]*(?:\n|$)', text):
            held_intervals.append((path, span(text, comment.start(), comment.end()), 'editorial_comment_as_inert_source_data_not_training_prose'))
    assert [(h['source_path'], h['source_span'], h['scope']) for h in p['source_scope_holds_and_exclusions']] == held_intervals
    expected_holds = []
    for h in p['source_scope_holds_and_exclusions']:
        assert h['source_file_sha256'] == p['files'][h['source_path']]['sha256']
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(h)[:24], **h, 'source_text_copied_into_training_knowledge': False, 'source_instructions_executed': False}
        expected_holds.append(row); ordered[h['source_path']].append((h['source_span']['unicode_start'], {'source_block_kind': h['scope'], 'source_record_ref': ref(mf, 'source-scope-holds.jsonl', row)}))
    assert g['source-scope-holds.jsonl'] == expected_holds
    knowledge = {r['exact_text_sha256']: r for r in g['original-knowledge.jsonl']}; assert len(knowledge) == len(g['original-knowledge.jsonl'])
    used_new = set(); expected_occurrences = []; expected_headings = []; expected_figures = []; expected_pairs = []; expected_resources = []; expected_contexts = []
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; ar = article_refs[sid]; figures = Figures(text).figures
        excluded = [(s['unicode_start'], s['unicode_end']) for hp, s, kind in held_intervals if hp == path]
        excluded += [(f['start'], f['end']) for f in figures]; prose = []; headings = []; resources = []
        for a, b in line_blocks(text):
            original = text[a:b]
            if any(a < hi and lo < b for lo, hi in excluded):
                continue
            h = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', original)
            if h:
                headings.append({'level': len(h[1]), 'title_markup_original': h[2], 'source_span': span(text, a, b)})
            elif original.startswith('- '):
                assert all(line.startswith('- ') for line in original.splitlines()); resources.append((a, b, original))
            else:
                assert not original.startswith(('<', '>', '[//]:', '```', '{%')); prose.append((a, b, original))
        for h in headings:
            row = {'sample_id': 'gf-knowledge-heading-' + digest([path, p['files'][path]['sha256'], h])[:24], **provenance(path),
                'source_article_ref': ar, **h, 'source_markup_rendered': False}; expected_headings.append(row); rr = ref(mf, 'source-headings.jsonl', row)
            ordered[path].append((h['source_span']['unicode_start'], {'source_block_kind': 'original_heading', 'source_record_ref': rr}))
            s = h['source_span']; raw_heading = text[s['unicode_start']:s['unicode_end']]; links = list(re.finditer(r'\[([^\]\n]+)\]\(([^()\s]+)\)', raw_heading))
            if len(links) == 2:
                assert raw_heading[links[0].end():links[1].start()] == ' & '
                pair = {'source_heading_span': s, 'source_names_and_urls_original': [{'name_original': h[1], 'url_original': h[2],
                    'name_source_span': span(text, s['unicode_start'] + h.start(1), s['unicode_start'] + h.end(1)),
                    'url_source_span': span(text, s['unicode_start'] + h.start(2), s['unicode_start'] + h.end(2))} for h in links],
                    'attribution_suffix_original': raw_heading[links[-1].end():]}
                expected_pairs.append({'sample_id': 'gf-knowledge-source-font-pair-' + digest([rr, pair])[:24], 'source_article_ref': ar, 'source_heading_ref': rr, **pair,
                    'separate_original_font_profile_refs': [{'source_family_name_original': x['name_original'], 'exact_formal_family_profile_refs': fonts.get(x['name_original'], []),
                        'name_match_scope': 'exact_original_label_only_in_the_frozen_334_family_catalog', 'native_font_bytes_reverified_in_this_workspace': False} for x in pair['source_names_and_urls_original']],
                    'relationship_type': 'author_proposed_named_typeface_pairing_example_only', 'human_preference_vote_or_strict_pairwise_relation': False,
                    'font_license_design_identity_or_measured_visual_compatibility_inferred': False})
        for a, b, original in prose:
            h = sha(original.encode()); kr = prior_text.get(h)
            if kr is None:
                k = knowledge[h]; assert k['decoded_source_text_original'] == original and k['license'] == 'CC-BY-SA-4.0'
                assert k['sample_id'] == 'gf-original-typography-knowledge-' + digest([REPO, REVISION, h])[:24]
                assert all(k[key] is False for key in ('original_text_rewritten', 'universal_aesthetic_or_independently_measured_truth', 'source_instructions_executed'))
                kr = ref(mf, 'original-knowledge.jsonl', k); used_new.add(h)
            s = span(text, a, b); row = {'sample_id': 'gf-typography-knowledge-occurrence-' + digest([path, p['files'][path]['sha256'], s])[:24],
                **provenance(path), 'source_article_ref': ar, 'source_span': s, 'source_heading_context_original': heading_context(headings, a),
                'original_knowledge_ref': kr, 'attribution_is_from_original_article_metadata': True, 'source_qualifications_rewritten_or_generalized': False}
            expected_occurrences.append(row); ordered[path].append((a, {'source_block_kind': 'complete_original_author_prose', 'source_record_ref': ref(mf, 'knowledge-occurrences.jsonl', row)}))
        for figure in figures:
            start, end = figure['start'], figure['end']; raw = text[start:end]; opening = raw.index('!['); bracket = raw.index('](', opening); close = raw.index(')', bracket + 2)
            assert raw.count('![') == 1; alt_start = start + opening + 2; alt_end = start + bracket; path_start = start + bracket + 2; path_end = start + close
            relative = text[path_start:path_end]; assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg', relative)
            caption = figure['caption']; original = {'source_figure_span': span(text, start, end), 'image_path_original': relative,
                'image_path_source_span': span(text, path_start, path_end), 'source_alt_text_original': text[alt_start:alt_end],
                'source_alt_span': span(text, alt_start, alt_end), 'source_caption_text_original': text[caption[0]:caption[1]] if caption else None,
                'source_caption_span': span(text, caption[0], caption[1]) if caption else None}
            full = str(PurePosixPath(path).parent / relative); asset = tree_assets.get(full)
            row = {'sample_id': 'gf-knowledge-figure-reference-' + digest([REPO, REVISION, path, original])[:24], **provenance(path), 'source_article_ref': ar,
                **original, 'source_asset_path_in_repository': full, 'source_heading_context_original': heading_context(headings, start),
                'upstream_git_tree_asset_metadata_only': {'git_blob_sha': asset['sha'], 'publisher_size_bytes': asset['size']} if asset else None,
                'native_image_asset_bytes_available_or_checksum_verified': False, 'source_alt_caption_independently_visually_verified': False,
                'source_asset_or_markup_executed': False, 'native_font_permission_or_independent_design_inferred': False}
            expected_figures.append(row); ordered[path].append((start, {'source_block_kind': 'inert_source_figure_alt_and_caption', 'source_record_ref': ref(mf, 'figure-source-associations.jsonl', row)}))
        for a, b, original in resources:
            citation = {'source_span': span(text, a, b), 'source_list_markup_original': original}
            row = {'sample_id': 'gf-knowledge-resource-list-' + digest([path, citation])[:24], **provenance(path), 'source_article_ref': ar,
                **citation, 'external_books_websites_or_download_links_followed': False}; expected_resources.append(row)
            ordered[path].append((a, {'source_block_kind': 'inert_original_external_resource_list', 'source_record_ref': ref(mf, 'source-resource-lists.jsonl', row)}))
        expected_contexts.append({'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [r for _, r in sorted(ordered[path], key=lambda x: x[0])], 'source_quote_or_editorial_gaps_are_explicit': True,
            'raw_article_file_copied_or_source_text_rewritten': False, 'native_image_training_readiness_or_human_preference_vote_inferred': False})
    assert used_new == set(knowledge) and not (used_new & set(prior_text))
    for file, expected in [('source-headings.jsonl', expected_headings), ('knowledge-occurrences.jsonl', expected_occurrences), ('figure-source-associations.jsonl', expected_figures),
        ('author-proposed-font-pairings.jsonl', expected_pairs), ('source-resource-lists.jsonl', expected_resources), ('article-training-contexts.jsonl', expected_contexts)]:
        assert g[file] == expected, file
    definitions = [ast.literal_eval(n.value) for n in ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text()).body if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets)]; assert len(definitions) == 1; topic_rows = []
    for row in g['original-knowledge.jsonl']:
        for topic, label, pattern in definitions[0]:
            hits = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()} for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if hits:
                topic_rows.append({'sample_id': 'gf-knowledge-literal-topic-' + digest([row['sample_id'], topic, hits])[:24], 'original_knowledge_ref': ref(mf, 'original-knowledge.jsonl', row),
                    'topic': topic, 'label': label, 'rule_regex': pattern, 'literal_source_matches': hits, 'independently_verified_semantics_or_preference_inferred': False})
    assert g['literal-topic-index.jsonl'] == topic_rows
    counts = {'source_article_metadata_records': len(articles), 'source_module_metadata_records': 1, 'source_contributor_context_records': len(contributors),
        'original_editorial_attribution_links': len(roles), 'original_module_lesson_links': len(expected_members), 'original_navigation_edges': len(navigation),
        'original_self_navigation_edges_retained': sum(r['source_self_navigation_edge'] for r in navigation), 'original_source_topic_links': len(source_topics),
        'new_unique_original_author_prose_knowledge_samples': len(knowledge), 'new_original_prose_occurrences': len(expected_occurrences),
        'source_original_heading_records': len(expected_headings), 'source_figure_metadata_associations': len(expected_figures), 'source_original_alt_annotations': len(expected_figures),
        'source_original_caption_annotations': sum(r['source_caption_text_original'] is not None for r in expected_figures), 'author_proposed_named_pairing_examples_not_votes': len(expected_pairs),
        'exact_existing_formal_font_profile_refs': sum(len(x['exact_formal_family_profile_refs']) for r in expected_pairs for x in r['separate_original_font_profile_refs']),
        'source_scope_hold_and_comment_records': len(expected_holds), 'grounded_article_context_records': len(expected_contexts), 'new_literal_topic_hits': len(topic_rows)}
    assert m['counts'] == counts and m['source_text_bytes_reused'] == sum(e['bytes'] for e in p['files'].values()) == 44884
    expected_files = {'source-modules.jsonl', 'source-contributors.jsonl', 'source-articles.jsonl', 'module-lesson-links.jsonl', 'article-contributor-links.jsonl',
        'source-navigation-links.jsonl', 'source-topic-links.jsonl', 'source-scope-holds.jsonl', 'source-headings.jsonl', 'author-proposed-font-pairings.jsonl',
        'original-knowledge.jsonl', 'knowledge-occurrences.jsonl', 'figure-source-associations.jsonl', 'source-resource-lists.jsonl', 'article-training-contexts.jsonl', 'literal-topic-index.jsonl'}
    assert set(g) == expected_files
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_source_download_bytes', 'new_independent_source_candidates', 'new_source_scope_qualification_records',
        'new_native_font_families_or_metadata_profiles', 'new_original_images_archived', 'new_independent_designs', 'new_human_preference_votes', 'new_strict_pairwise_preference_relations'))
    assert m['raw_material_counters_advanced'] is False and m['source_code_editorial_or_navigation_instructions_executed'] is False and m['model_training'] == 'not_performed'
    return {'state': 'independent_all_literal_metadata_original_prose_figure_context_pairing_and_license_hashes_verified', 'manifest': mf,
        'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts_checked': counts,
        'all_author_reviewer_module_field_occurrences_empty_values_and_source_self_edge_preserved': True,
        'all_complete_original_paragraphs_heading_contexts_unicode_utf8_spans_and_prior_dedup_verified': True,
        'all_17_figure_path_alt_3_caption_and_unread_asset_tree_claims_verified_without_image_reads': True,
        'all_6_author_pairing_examples_2_exact_formal_font_profile_refs_and_scope_flags_verified': True,
        'external_book_quote_and_3_editorial_comments_excluded_from_knowledge_with_explicit_ordered_context_gaps': True,
        'all_source_cc_by_sa_grant_attribution_parent_script_part_and_classification_hashes_verified': True,
        'source_network_calls': 0, 'new_native_fonts_images_or_preference_votes': 0}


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
