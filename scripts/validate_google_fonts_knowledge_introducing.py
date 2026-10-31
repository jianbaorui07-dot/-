#!/usr/bin/env python3
"""Independent original introducing_type module, Latin-scoped source paragraphs, literal headings, lists and inactive-comment adjacency audit."""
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
BASE = 'cc-by-sa/knowledge/modules/introducing_type/'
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
        if tree['sha'] == '3778c189703da85efc3d7d5c2e496e76f2c85850':
            assets = {BASE + 'lessons/' + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
    entries = collections.defaultdict(list); seen_records = collections.defaultdict(set)
    prior_refinements = {}
    for path, pm, pg in prior_chain:
        if 'source_boundary_refinement' in pm:
            rp = ROOT / pm['source_boundary_refinement']; expected = pm['input_fingerprint']['source_boundary_refinement_sha256']
            assert sha(rp.read_bytes()) == expected; prior_refinements[pm['source_boundary_refinement']] = expected
        for file, rows in pg.items():
            for row in rows:
                assert row['sample_id'] not in seen_records[file]; seen_records[file].add(row['sample_id'])
                entries[file].append((row, ref(path, file, row)))
    assert fp['prior_source_boundary_refinement_sha256'] == prior_refinements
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
    matches = [(row, rr) for row, rr in entries['source-modules.jsonl'] if row['source_path'] == module_path]
    assert matches==[] and g['source-modules.jsonl']==[expected_module]
    mr=ref(mf,'source-modules.jsonl',expected_module)
    selected = p['selected_lesson_ids_in_original_module_order']; native = [x['decoded_value_original'] for x in module_fields if x['source_field_original'] == 'lessons']
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    assert len(selected) == len(set(selected)) and set(selected) == available and not (set(selected) & old_articles.keys())
    assert len(native) == len(set(native)) == 11 and [v for v in native if v in selected] == selected
    assert set(native)=={path[len(BASE+'lessons/'):].split('/')[0] for path in assets if path.endswith('/lesson.textproto')} and not set(native)&old_articles.keys()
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
    module_links=[]
    for field in module_fields:
        if field['source_field_original']=='lessons':
            module_links.append({'sample_id':'gf-knowledge-module-lesson-'+digest([mr,field])[:24],'source_module_ref':mr,'source_field_original':field,
                'selected_article_metadata_ref':article_refs[field['decoded_value_original']] if field['decoded_value_original'] in selected else None,
                'target_resolution_scope':'four_selected_new_article_metadata_records_only_other_seven_original_module_targets_remain_null','unselected_article_body_materialized':False})
    assert g['module-lesson-links.jsonl']==module_links and len(module_links)==11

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
    assert selected == ['why_care_about_typography', 'an_overview_of_latin_type_anatomy', 'making_sense_of_typographic_classifications', 'how_typefaces_are_designed_and_fonts_are_made']
    assert len(roles) == 28 and not p['source_text_quality_observations'] and not p['source_table_boundaries']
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
    expected_hold_intervals=[];extra_boundaries=[];complete_holds=[];adjacent_boundaries=[];html_headings=[]
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];assert '\r' not in text
        intervals=[(f['start'],f['end']) for f in Figures(text).figures]
        for a,b in line_blocks(text):
            raw=text[a:b]
            if any(a<hi and lo<b for lo,hi in intervals):continue
            if raw.startswith('[//]:'):
                first,separator,following=raw.partition('\n');assert sid=='making_sense_of_typographic_classifications' and first=='[//]: # (Didone / modern)' and separator=='\n'
                end=a+len(first);start=end+1;sp=span(text,a,end);scope='original_inactive_editorial_classification_comment_line_not_a_genre_item_or_instruction'
                expected_hold_intervals.append((path,sp,scope));complete_holds.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':sp,'scope':scope,'source_comment_markup_original':first,'attribution_original':None})
                adjacent_boundaries.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_block_span':span(text,a,b),'source_comment_span':sp,'source_following_unblanked_complete_list_span':span(text,start,b),'source_comment_markup_original':first,'source_separator_original':'\n'})
                assert len(following.splitlines())==3 and all(l.startswith('- ') for l in following.splitlines())
                extra_boundaries.append({'source_path':path,'kind':'original_historical_serif_classification_terms_after_inactive_comment','source_span':span(text,start,b),'source_item_count':3,'source_item_marker_original':'-','source_lead_original':None})
            elif raw.startswith(('- ','* ')):
                lines=raw.splitlines();marker=raw[0];assert all(line.startswith(marker+' ') for line in lines)
                if sid=='making_sense_of_typographic_classifications':
                    role='original_common_latin_genre_classification_terms' if len(lines)==4 else 'original_overlap_prone_latin_genre_terms' if '[Script]' in lines[0] else 'original_historical_sans_serif_classification_terms'
                else:
                    assert sid=='how_typefaces_are_designed_and_fonts_are_made' and len(lines)==5
                    role='original_five_typeface_design_brief_questions' if marker=='*' else 'original_five_type_design_bibliography_entries_not_book_content_or_fetch_instructions'
                extra_boundaries.append({'source_path':path,'kind':role,'source_span':span(text,a,b),'source_item_count':len(lines),'source_item_marker_original':marker,'source_lead_original':None})
            elif raw.startswith('<h2>'):
                assert raw.endswith('</h2>');title=raw[4:-5];assert title and not any(c in title for c in '<>\r\n')
                html_headings.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,b),'source_heading_level':2,'source_heading_title_original':title,'source_heading_markup_original':raw,'source_html_or_dom_executed':False})
    assert len(expected_hold_intervals)==len(adjacent_boundaries)==1 and len(extra_boundaries)==6 and len(html_headings)==10
    assert p['source_scope_holds_and_exclusions']==complete_holds and p['reviewed_additional_grammar_boundaries']==extra_boundaries
    assert p['reviewed_adjacent_comment_list_boundaries']==adjacent_boundaries and p['reviewed_literal_html_heading_boundaries']==html_headings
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
            adjacent=[r for r in adjacent_boundaries if r['source_path']==path and r['source_block_span']==span(text,a,b)]
            if adjacent:
                assert len(adjacent)==1;s=adjacent[0]['source_following_unblanked_complete_list_span'];la,lb=s['unicode_start'],s['unicode_end'];lists.append((la,lb,text[la:lb]));continue
            if any(a < hi and lo < b for lo, hi in excluded):continue
            if original.startswith('<h2>'):
                assert original.endswith('</h2>');title=original[4:-5];matches=[r for r in html_headings if r['source_path']==path and r['source_span']==span(text,a,b)];assert len(matches)==1 and title==matches[0]['source_heading_title_original']
                headings.append({'level':2,'title_markup_original':title,'source_span':span(text,a,b),'source_heading_storage_kind_original':'literal_html_h2','source_heading_markup_original':original,'source_html_or_dom_executed':False});continue
            match = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', original)
            if match:
                headings.append({'level': len(match[1]), 'title_markup_original': match[2], 'source_span': span(text, a, b),'source_heading_storage_kind_original':'markdown_atx','source_heading_markup_original':original,'source_html_or_dom_executed':False})
            elif (path, span(text, a, b)) in [(x['source_path'], x['source_span']) for x in extra_boundaries]:
                lists.append((a, b, original))
            else:
                assert not original.lstrip(' \t').startswith(('<', '>', '[//]:', '```', '{%', '![','#')) and not re.match(r'(?:[0-9]+\. |[-*] )', original) and '![' not in original and '[CAPTION:' not in original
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
            assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.(?:svg|jpg)', relative); caption = f['caption']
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
            boundary=matches[0];lines=original.splitlines(keepends=True);cursor=a;items=[];lead=boundary['source_lead_original'];lead_span=None
            if lead is not None:
                assert lines[0].rstrip('\r\n')==lead;lead_span=span(text,cursor,cursor+len(lead));cursor+=len(lines[0]);lines=lines[1:]
            for ordinal,line in enumerate(lines):
                item=line.rstrip('\r\n');marker=boundary['source_item_marker_original']+' '
                assert item.startswith(marker) and item[len(marker):].strip()
                items.append({'source_item_ordinal':ordinal,'source_item_markup_original':item,'source_item_text_original':item[len(marker):],
                    'source_indentation_spaces_original':0,'source_marker_lexeme_original':marker[:-1],'source_explicit_number_original':None,
                    'source_parent_item_ordinal_from_indentation':None,'source_item_span':span(text,cursor,cursor+len(item)),
                    'source_item_text_span':span(text,cursor+len(marker),cursor+len(item)),'source_following_line_ending_original':line[len(item):]});cursor+=len(line)
            assert cursor==b and len(items)==boundary['source_item_count']
            original_list={'source_list_role':boundary['kind'],'source_span':span(text,a,b),'source_list_markup_original':original,'source_lead_original':lead,'source_lead_span':lead_span,
                'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}
            row = {'sample_id': 'gf-knowledge-source-literal-list-' + digest([path, original_list])[:24], **provenance(path),
                'source_article_ref': ar, **original_list, 'source_heading_context_original': heading_context(headings, a),
                'source_list_or_external_links_executed': False, 'source_items_relabelled_as_independent_preference_or_universal_rules': False}
            expected_lists.append(row); ordered[path].append((a, {'source_block_kind': original_list['source_list_role'], 'source_record_ref': ref(mf, 'source-literal-lists.jsonl', row)}))
    assert used_new == set(knowledge) and not (used_new & old_knowledge.keys())
    assert g['source-headings.jsonl'] == expected_headings and g['knowledge-occurrences.jsonl'] == expected_occurrences
    assert g['figure-source-associations.jsonl'] == expected_figures and g['source-literal-lists.jsonl'] == expected_lists
    assert not g.get('source-resource-lists.jsonl')
    adjacency_rows=[];adjacent_refs=collections.defaultdict(list)
    for boundary in adjacent_boundaries:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0]
        hs=[r for r in holds if r['source_path']==path and r['source_span']==boundary['source_comment_span']]
        ls=[r for r in expected_lists if r['source_path']==path and r['source_span']==boundary['source_following_unblanked_complete_list_span']];assert len(hs)==len(ls)==1
        hr=ref(mf,'source-scope-holds.jsonl',hs[0]);lr=ref(mf,'source-literal-lists.jsonl',ls[0])
        row={'sample_id':'gf-knowledge-inactive-comment-list-adjacency-'+digest([boundary,hr,lr])[:24],**boundary,'source_article_ref':article_refs[sid],
            'inactive_source_comment_hold_ref':hr,'following_complete_original_list_ref':lr,'source_adjacency_is_literal_newline_only_not_semantic_relation':True,
            'inactive_comment_activated_or_following_list_dropped':False}
        adjacency_rows.append(row);adjacent_refs[sid].append(ref(mf,'source-comment-list-adjacencies.jsonl',row))
    assert g['source-comment-list-adjacencies.jsonl']==adjacency_rows
    quality_rows=[];quality_refs=collections.defaultdict(list);assert not g.get('source-text-quality-observations.jsonl')
    contexts = []
    for sid in selected:
        ar = article_refs[sid]; path = BASE + 'lessons/' + sid + '/content.md'
        contexts.append({'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])], 'source_text_quality_observation_refs': quality_refs[sid],
            'source_adjacent_comment_list_context_refs':adjacent_refs[sid], 'source_quote_or_editorial_gaps_are_explicit': True, 'raw_article_file_copied_or_source_text_rewritten': False,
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
        'new_source_caption_annotations': sum(r['source_caption_text_original'] is not None for r in expected_figures), 'new_inactive_editorial_comment_line_hold_records': len(holds),
        'new_old_module_lesson_reference_resolutions': sum(r['source_relation_kind'] == 'module_lesson' for r in deltas),
        'new_old_navigation_reference_resolutions': sum(r['source_relation_kind'] == 'navigation' for r in deltas),
        'new_inert_svg_source_paths': sum(r['image_path_original'].endswith('.svg') for r in expected_figures),
        'new_inert_jpg_source_paths': sum(r['image_path_original'].endswith('.jpg') for r in expected_figures),
        'new_original_module_lesson_relations': len(module_links),
        'new_wrapped_source_figure_references': sum(r['source_reference_syntax_original'] == 'html_figure' for r in expected_figures),
        'new_source_literal_list_records': len(expected_lists),
        'new_source_literal_list_items': sum(len(r['source_items_original_in_order']) for r in expected_lists),
        'remaining_unmaterialized_existing_module_targets': sum(r['selected_article_metadata_ref'] is None for r in module_links),
        'new_source_list_nested_item_lines': sum(item['source_parent_item_ordinal_from_indentation'] is not None for r in expected_lists for item in r['source_items_original_in_order']),
        'new_source_list_lead_lines':sum(r['source_lead_original'] is not None for r in expected_lists),
        'new_literal_html_h2_source_headings':sum(row['source_heading_storage_kind_original']=='literal_html_h2' for row in expected_headings),
        'new_adjacent_inactive_comment_and_source_list_contexts':len(adjacency_rows),
        'new_original_author_field_occurrences':sum(f['source_field_original']=='authors' for fields in article_fields.values() for f in fields),
        'new_article_records_without_original_reviewer_fields':sum(not any(f['source_field_original']=='reviewers' for f in fields) for fields in article_fields.values()),
        'new_source_wording_observations_without_repair': len(quality_rows),
        'new_article_training_context_records': len(contexts),
        'new_literal_topic_hits': len(topic_rows), 'old_article_metadata_records_frozen': len(old_articles)}
    assert m['counts']==counts
    assert (len(knowledge),len(expected_occurrences),len(expected_figures),len(expected_lists),len(used_old),len(contributors),len(deltas),len(module_links))==(50,50,18,6,16,1,2,11)
    assert len(expected_headings)==14 and sum(r['source_caption_text_original'] is not None for r in expected_figures)==5
    assert counts['new_source_literal_list_items']==23 and counts['new_source_list_nested_item_lines']==counts['new_source_list_lead_lines']==0
    assert counts['remaining_unmaterialized_existing_module_targets']==7 and len([r for r in module_links if r['selected_article_metadata_ref'] is not None])==4
    assert counts['new_original_author_field_occurrences']==4 and counts['new_article_records_without_original_reviewer_fields']==0
    assert {r['source_name_original'] for r in contributors}=={'Viviana Monsalve'} and counts['old_article_metadata_records_frozen']==39
    assert m['new_source_text_cache_bytes_reused_for_build']==sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused'])==29694
    assert m['old_grant_registry_source_bytes_reused']==sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused'])==26680
    legal=m['source_license_reference'];assert legal['source_manifest']==prior_chain[0][0]
    assert sha((ROOT/legal['path']).read_bytes())==legal['sha256']==sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(value in m['attribution'] for value in ['Elliot Jay Stocks','Jamie Clarke','four original author','twenty-four reviewer','CC-BY-SA-4.0'])
    assert all(type(m[k]) is int and m[k]==0 for k in ('new_source_download_bytes','new_source_candidates_or_scope_qualifications','new_native_font_or_image_originals','new_font_profiles_or_separately_materialized_pairing_annotations','new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training']=='not_performed'
    assert sum(r['source_relation_kind']=='module_lesson' for r in deltas)==0 and sum(r['source_relation_kind']=='navigation' for r in deltas)==2
    assert all(r['original_target_lesson_id'] in selected for r in deltas)
    assert all(r['effective_target_resolution_scope']=='exact_new_and_frozen_materialized_article_ids_at_same_source_revision_cross_module_allowed' for r in deltas)
    assert all(not r['decoded_source_text_original'].lstrip().startswith(('![','- ','* ','```','> ','[//]:','| ','<h2>')) and '[CAPTION:' not in r['decoded_source_text_original'] for r in knowledge.values())
    for literal in ['focussed','flat shade','or or','Latin script','nor are they mutually exclusive','client or audience','Bézier']:
        assert any(literal in r['decoded_source_text_original'] for r in knowledge.values())
    assert any(r['decoded_source_text_original'].endswith(' ') for r in knowledge.values())
    bibliography=[r for r in expected_lists if r['source_list_role']=='original_five_type_design_bibliography_entries_not_book_content_or_fetch_instructions'];assert len(bibliography)==1
    assert len(bibliography[0]['source_items_original_in_order'])==5 and bibliography[0]['source_items_original_in_order'][1]['source_item_text_original'].endswith(' ')
    assert all('Didone' not in r['source_list_markup_original'] for r in expected_lists)
    assert holds[0]['source_comment_markup_original']=='[//]: # (Didone / modern)' and len(holds)==len(adjacency_rows)==1
    assert sum(r['source_heading_storage_kind_original']=='literal_html_h2' for r in expected_headings)==10 and sum(r['source_heading_storage_kind_original']=='markdown_atx' for r in expected_headings)==4
    assert len([f for sid in selected for f in article_fields[sid] if f['source_field_original']=='related_content_urls'])==1
    assert set(g)=={'source-modules.jsonl','source-contributors.jsonl','source-articles.jsonl','module-lesson-links.jsonl','article-contributor-links.jsonl','source-navigation-links.jsonl','source-topic-links.jsonl','prior-source-relation-resolutions.jsonl','source-scope-holds.jsonl','source-headings.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl','figure-source-associations.jsonl','source-literal-lists.jsonl','source-comment-list-adjacencies.jsonl','article-training-contexts.jsonl','literal-topic-index.jsonl'}
    return {'state':'independent_all_original_introducing_type_basics_latin_scope_designer_process_literal_headings_adjacent_inactive_comment_list_and_module_refs_verified',
        'manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_50_complete_original_author_paragraphs_latin_overlap_historical_context_designer_process_conditions_and_source_trailing_spaces_verified':True,
        'one_exact_absent_module_eleven_native_fields_eleven_candidate_body_paths_four_selected_body_refs_seven_nulls_and_global_id_scope_verified':True,
        'all_ten_closed_literal_html_h2_and_four_original_markdown_headings_have_exact_markup_unicode_utf8_spans_and_no_dom_execution':True,
        'one_inactive_editorial_comment_original_newline_following_three_item_serif_list_and_exact_adjacency_refs_reconstructed_without_list_loss_or_comment_activation':True,
        'all_six_lists_23_original_flat_items_dash_star_markers_questions_bibliography_trailing_spaces_and_inert_source_links_verified':True,
        'all_18_inert_source_svg_refs_five_original_captions_28_editorial_roles_16_old_contributors_one_registry_increment_and_two_old_navigation_deltas_verified':True,
        'all_39_old_articles_three_modules_language_axis_tables_cells_feature_name_graph_refinement_license_script_and_output_sha_preserved':True,
        'all_original_topic_index_training_context_and_source_reference_hashes_verified':True,
        'validator_sha256':sha(Path(__file__).read_bytes()),'source_network_calls':0,'new_native_fonts_images_videos_or_votes':0}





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
