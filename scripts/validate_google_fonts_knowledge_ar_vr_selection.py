#!/usr/bin/env python3
"""Independent remaining original AR/VR source/cell/classification/wording and immutable old-target audit."""
import argparse
from html.parser import HTMLParser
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
BASE = 'cc-by-sa/knowledge/modules/using_type_in_ar_and_vr/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'


from validate_google_fonts_knowledge_increment import chain
from validate_google_fonts_original_spatial_table import reconstruct as reconstruct_spatial_table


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
        if tree['sha'] == '6d936be1657c9d51e100ae5c95fc8130edc8fabd':
            assets = {BASE + e['path']: e for e in tree['tree'] if e['type'] == 'blob'}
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
    assert len(matches)==1 and matches[0][0]==expected_module==p['parent_module_metadata_record']
    mr=matches[0][1];assert mr==p['parent_module_metadata_ref'] and digest(expected_module)==p['parent_module_metadata_record_sha256']==fp['parent_module_metadata_record_sha256']
    assert not g.get('source-modules.jsonl')
    assert source[module_path].endswith('\n') and module_fields[-1]['source_field_span']['unicode_end']==len(source[module_path])-1
    selected = p['selected_lesson_ids_in_original_module_order']; native = [x['decoded_value_original'] for x in module_fields if x['source_field_original'] == 'lessons']
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    assert len(selected) == len(set(selected)) and set(selected) == available and not (set(selected) & old_articles.keys())
    assert native==['introducing_ar_vr','designing_for_ar_vr','type_selection_for_ar_vr','spatial_classification_of_typography_in_ar_vr','technical_challenges_for_typography_in_ar_vr'] and selected==native[2:]
    assert set(native)=={path[len(BASE+'lessons/'):].split('/')[0] for path in assets if path.endswith('/lesson.textproto')} and set(native[:2])<=old_articles.keys() and not set(native[2:])&old_articles.keys()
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
    assert g.get('source-contributors.jsonl',[])==contributors==[]
    articles = []; article_refs = {sid: rr for sid, (row, rr) in old_articles.items()}
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/lesson.textproto'; body = BASE + 'lessons/' + sid + '/content.md'; names = [f['decoded_value_original'] for f in article_fields[sid] if f['source_field_original'] == 'name']; assert len(names) == 1
        row = {'sample_id': 'gf-knowledge-article-' + digest([REPO, REVISION, path, p['source_files'][path]['sha256']])[:24], **provenance(path),
            'lesson_id_original': sid, 'source_article_title_original': names[0], 'source_fields_original_in_order': article_fields[sid],
            'source_body_path': body, 'source_body_sha256': p['source_files'][body]['sha256'], 'source_module_ref': mr,
            'source_values_repaired_or_field_order_changed': False, 'official_train_test_split_original': None}
        articles.append(row); article_refs[sid] = ref(mf, 'source-articles.jsonl', row)
    assert g['source-articles.jsonl'] == articles
    assert not g.get('module-lesson-links.jsonl')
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
    assert selected==['type_selection_for_ar_vr','spatial_classification_of_typography_in_ar_vr','technical_challenges_for_typography_in_ar_vr']
    assert len(roles)==9 and len(p['source_text_quality_observations'])==2 and len(p['source_table_boundaries'])==1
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
    assert g['prior-source-relation-resolutions.jsonl']==deltas and len(deltas)==4 and sum(r['source_relation_kind']=='module_lesson' for r in deltas)==3 and sum(r['source_relation_kind']=='navigation' for r in deltas)==1
    assert p['source_scope_holds_and_exclusions']==[] and not g.get('source-scope-holds.jsonl')
    extra_boundaries=[];guidance_index=0
    guidance_roles=['original_counter_aperture_guidance','original_font_weight_guidance','original_width_distance_guidance','original_x_height_guidance','original_stroke_joint_observation_guidance','original_stroke_ending_guidance']
    guidance_heading_names=['## Counters','## Font weight','## Width','## X-height','## Joints/Intersections','## Stroke Endings']
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];assert '\r' not in text;events=Figures(text);heading=None
        for a,b in line_blocks(text):
            raw=text[a:b]
            if any(a<f['end'] and f['start']<b for f in events.figures):continue
            if raw.startswith('#'):heading=raw
            elif raw.startswith('- ') or raw.startswith('Useful links:\n- '):
                resource=raw.startswith('Useful links:');lead='Useful links:' if resource else None;lines=raw.splitlines()[int(resource):];assert all(line.startswith('- ') for line in lines)
                if resource:role='original_remaining_ar_vr_useful_links_provenance_only'
                else:
                    assert sid=='type_selection_for_ar_vr' and heading==guidance_heading_names[guidance_index];role=guidance_roles[guidance_index];guidance_index+=1
                extra_boundaries.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,b),'kind':role,'source_item_count':len(lines),'source_lead_original':lead})
    assert guidance_index==6 and [r['source_item_count'] for r in extra_boundaries]==[3,7,4,4,4,3,2,3] and p['reviewed_additional_grammar_boundaries']==extra_boundaries
    ordered=collections.defaultdict(list)
    knowledge = {row['exact_text_sha256']: row for row in g['original-knowledge.jsonl']}; assert len(knowledge) == len(g['original-knowledge.jsonl'])
    used_new = set(); expected_headings = []; expected_occurrences = []; expected_figures = []; expected_lists = []; expected_resources = []; expected_tables=[]; expected_cells=[]; expected_data_rows=[]; expected_categories=[]; expected_table_boundaries=[]
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; ar = article_refs[sid]; events=Figures(text);figure_events = events.figures;assert all((f['caption'] is None)==(sid=='spatial_classification_of_typography_in_ar_vr') for f in figure_events)
        excluded = [(f['start'],f['end']) for f in figure_events]
        prose = []; headings = []; lists = []; table_chunks = []
        for a, b in line_blocks(text):
            original = text[a:b]
            if any(a < hi and lo < b for lo, hi in excluded):
                cursor=a
                for lo,hi in sorted(excluded):
                    if hi<=cursor or lo>=b:continue
                    assert not text[cursor:max(cursor,lo)].strip();cursor=max(cursor,min(b,hi))
                assert not text[cursor:b].strip();continue
            match = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', original)
            if match:
                headings.append({'level': len(match[1]), 'title_markup_original': match[2], 'source_span': span(text, a, b)})
            elif (path, span(text, a, b)) in [(x['source_path'], x['source_span']) for x in extra_boundaries]:
                lists.append((a, b, original))
            elif original.startswith('| '):
                assert sid=='spatial_classification_of_typography_in_ar_vr';table_chunks.append((a,b))
            else:
                assert not original.lstrip(' \t').startswith(('<', '>', '[//]:', '```', '{%', '![','#','|')) and not re.match(r'(?:[0-9]+\. |[-*] )', original) and '![' not in original and '[CAPTION:' not in original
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
            assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.(?:svg|jpg|png)', relative); caption = f['caption']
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
                item=line.rstrip('\r\n');marker='- '
                assert item.startswith(marker) and item[len(marker):].strip()
                items.append({'source_item_ordinal':ordinal,'source_item_markup_original':item,'source_item_text_original':item[len(marker):],
                    'source_indentation_spaces_original':0,'source_marker_lexeme_original':marker[:-1],'source_explicit_number_original':None,
                    'source_parent_item_ordinal_from_indentation':None,'source_item_span':span(text,cursor,cursor+len(item)),
                    'source_item_text_span':span(text,cursor+len(marker),cursor+len(item)),'source_following_line_ending_original':line[len(item):]});cursor+=len(line)
            assert cursor==b and len(items)==boundary['source_item_count']
            original_list={'source_list_role':boundary['kind'],'source_span':span(text,a,b),'source_list_markup_original':original,'source_lead_original':lead,'source_lead_span':lead_span,
                'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}
            resource=boundary['kind']=='original_remaining_ar_vr_useful_links_provenance_only';file='source-resource-lists.jsonl' if resource else 'source-literal-lists.jsonl'
            row={'sample_id':('gf-knowledge-source-resource-list-' if resource else 'gf-knowledge-source-literal-list-')+digest([path,original_list])[:24],**provenance(path),
                'source_article_ref':ar,**original_list,'source_heading_context_original':heading_context(headings,a),
                'resource_list_is_provenance_only':resource,'source_list_or_external_links_executed':False,
                'source_items_relabelled_as_independent_preference_or_universal_rules':False,'source_items_copied_as_independent_author_paragraphs':False,
                'external_resource_rights_or_readiness_inferred':False}
            (expected_resources if resource else expected_lists).append(row);ordered[path].append((a,{'source_block_kind':original_list['source_list_role'],'source_record_ref':ref(mf,file,row)}))
        for ta,tb in table_chunks:
            article_headings=[r for r in expected_headings if r['source_path']==path]
            boundary,table,cells,data_rows,categories=reconstruct_spatial_table(text,ta,tb,path,provenance(path),ar,mf,article_headings,expected_occurrences,expected_figures)
            expected_table_boundaries.append(boundary);expected_tables.append(table);expected_cells.extend(cells);expected_data_rows.extend(data_rows);expected_categories.extend(categories)
            ordered[path].append((ta,{'source_block_kind':table['source_table_role'],'source_record_ref':ref(mf,'source-literal-tables.jsonl',table)}))
    assert used_new == set(knowledge) and not (used_new & old_knowledge.keys())
    assert g['source-headings.jsonl'] == expected_headings and g['knowledge-occurrences.jsonl'] == expected_occurrences
    assert g['figure-source-associations.jsonl']==expected_figures and g['source-resource-lists.jsonl']==expected_resources and g['source-literal-lists.jsonl']==expected_lists
    assert p['source_table_boundaries']==expected_table_boundaries and g['source-literal-tables.jsonl']==expected_tables
    assert g['source-table-cells.jsonl']==expected_cells and g['source-spatial-classification-rows.jsonl']==expected_data_rows and g['source-spatial-category-contexts.jsonl']==expected_categories
    assert not g.get('source-caption-use-contexts.jsonl') and not g.get('source-post-figure-caption-contexts.jsonl')
    def binding(path,sp,scope):
        text=source[path];return {'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':sp,'source_literal_original':text[sp['unicode_start']:sp['unicode_end']],'scope':scope}
    technical=BASE+'lessons/technical_challenges_for_typography_in_ar_vr/content.md';classification=BASE+'lessons/spatial_classification_of_typography_in_ar_vr/content.md'
    paragraphs=[r for r in expected_occurrences if r['source_path']==technical and source[technical][r['source_span']['unicode_start']:r['source_span']['unicode_end']].startswith('FoV is the range')];assert len(paragraphs)==1
    fov_figures=[r for r in expected_figures if r['source_path']==technical and r['image_path_original']=='images/technical_challenges_for_typography_in_ar_vr_1.svg'];assert len(fov_figures)==1
    ticker_headings=[r for r in expected_headings if r['source_path']==classification and r['title_markup_original']=='Ticker text'];assert len(ticker_headings)==1
    ticker_figures=[r for r in expected_figures if r['source_path']==classification and r['image_path_original']=='images/spatial_classification_of_typography_in_ar_vr_6.svg'];assert len(ticker_figures)==1
    notes=[{'kind':'original_technical_fov_body_eye_rotation_and_figure_caption_head_movement_contexts_preserved_without_physiology_or_range_unification','source_values_repaired':False,'evidence_bindings':[
        binding(technical,paragraphs[0]['source_span'],'complete_original_ar_vr_author_prose_context'),binding(technical,fov_figures[0]['source_caption_span'],'original_ar_vr_inside_figure_caption_context')]},
        {'kind':'original_ticker_heading_and_ticket_alt_wording_preserved_without_spelling_repair_or_visual_truth_inference','source_values_repaired':False,'evidence_bindings':[
        binding(classification,ticker_headings[0]['source_span'],'original_ar_vr_complete_source_heading_context'),binding(classification,ticker_figures[0]['source_alt_span'],'original_ar_vr_figure_alt_context')]}]
    assert p['source_text_quality_observations']==notes
    evidence_records=[[(paragraphs[0],'knowledge-occurrences.jsonl','complete_original_author_paragraph','source_span'),(fov_figures[0],'figure-source-associations.jsonl','original_inside_figure_caption','source_caption_span')],
        [(ticker_headings[0],'source-headings.jsonl','original_complete_heading_markup','source_span'),(ticker_figures[0],'figure-source-associations.jsonl','original_figure_alt','source_alt_span')]]
    quality_rows=[];quality_refs=collections.defaultdict(list);classification_refs=collections.defaultdict(list)
    for note,record_group in zip(notes,evidence_records):
        evidence=[];article_order=[];distinct=[];source_ids=[]
        for bb,(record,file,kind,field) in zip(note['evidence_bindings'],record_group):
            path=bb['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];ar=article_refs[sid]
            assert record['source_path']==path and record[field]==bb['source_span'];article_order.append(ar)
            if ar not in distinct:distinct.append(ar);source_ids.append(sid)
            evidence.append({**bb,'source_context_ref':ref(mf,file,record),'source_context_kind':kind,'source_context_span_field':field})
        row={'sample_id':'gf-knowledge-cross-context-wording-observation-'+digest([note,evidence])[:24],**note,'source_article_refs_in_original_evidence_order':article_order,
            'distinct_source_article_refs_in_first_evidence_order':distinct,'source_field_evidence_refs':evidence,
            'interpretation_scope':'original_body_caption_heading_alt_wording_only_no_spelling_physiology_range_or_correctness_unification',
            'suggested_text_replacement':None,'source_values_or_contexts_unified_recomputed_or_rewritten':False,'native_visual_scientific_or_human_preference_truth_inferred':False}
        quality_rows.append(row)
        for sid in source_ids:quality_refs[sid].append(ref(mf,'source-text-quality-observations.jsonl',row))
    assert g['source-text-quality-observations.jsonl']==quality_rows
    for row in expected_categories:
        sid=row['source_path'][len(BASE+'lessons/'):].split('/')[0];classification_refs[sid].append(ref(mf,'source-spatial-category-contexts.jsonl',row))
    contexts = []
    for sid in selected:
        ar = article_refs[sid]; path = BASE + 'lessons/' + sid + '/content.md'
        contexts.append({'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])], 'source_text_quality_observation_refs':quality_refs[sid], 'source_classification_category_context_refs':classification_refs[sid],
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
    old_module_links=[r for r,_ in entries['module-lesson-links.jsonl'] if r['source_module_ref']==mr];assert len(old_module_links)==5
    counts={'new_article_metadata_records':len(articles),'new_module_metadata_records':0,'new_contributor_context_records':len(contributors),'old_contributor_records_reused':len(used_old),
        'new_editorial_attribution_links':len(roles),'new_source_navigation_edges':len(navigation),'new_source_topic_links':len(source_topics),
        'new_unique_original_author_prose_samples':len(knowledge),'new_original_prose_occurrences':len(expected_occurrences),'new_original_heading_records':len(expected_headings),
        'new_source_figure_metadata_associations':len(expected_figures),'new_source_caption_annotations':sum(r['source_caption_text_original'] is not None for r in expected_figures),
        'new_source_figures_with_original_caption_absence':sum(r['source_caption_text_original'] is None for r in expected_figures),
        'new_literal_guidance_lists':len(expected_lists),'new_literal_guidance_items':sum(len(r['source_items_original_in_order']) for r in expected_lists),
        'new_resource_provenance_lists':len(expected_resources),'new_resource_provenance_link_items':sum(len(r['source_items_original_in_order']) for r in expected_resources),
        'new_in_block_resource_leads':sum(r['source_lead_original'] is not None for r in expected_resources),
        'new_source_spatial_classification_tables':len(expected_tables),'new_source_spatial_classification_rows':len(expected_data_rows),
        'new_source_header_and_data_cells':len(expected_cells),'new_source_spatial_category_contexts':len(expected_categories),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in deltas),
        'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in deltas),
        'new_inert_svg_source_paths':sum(r['image_path_original'].endswith('.svg') for r in expected_figures),
        'new_inert_jpg_source_paths':sum(r['image_path_original'].endswith('.jpg') for r in expected_figures),
        'new_inert_png_source_paths':sum(r['image_path_original'].endswith('.png') for r in expected_figures),'new_original_module_lesson_relations':0,
        'remaining_unmaterialized_existing_module_targets':sum(r['source_field_original']['decoded_value_original'] not in article_refs for r in old_module_links),
        'new_source_wording_observations_without_repair':len(quality_rows),'new_exact_source_wording_evidence_bindings':sum(len(r['source_field_evidence_refs']) for r in quality_rows),
        'new_article_training_context_records':len(contexts),'new_literal_topic_hits':len(topic_rows),'old_article_metadata_records_frozen':len(old_articles)}
    assert m['counts']==counts
    assert (len(knowledge),len(expected_occurrences),len(articles),len(expected_headings),len(expected_figures),len(contributors),len(used_old),len(roles),len(navigation),len(source_topics),len(topic_rows),len(old_articles))==(40,40,3,21,16,0,3,9,5,5,23,63)
    assert [len(expected_tables),len(expected_data_rows),len(expected_cells),len(expected_categories)]==[1,6,42,6]
    assert [len(expected_lists),counts['new_literal_guidance_items'],len(expected_resources),counts['new_resource_provenance_link_items']]==[6,25,2,5]
    assert [counts['new_inert_svg_source_paths'],counts['new_inert_jpg_source_paths'],counts['new_inert_png_source_paths'],counts['new_source_caption_annotations'],counts['new_source_figures_with_original_caption_absence']]==[7,5,4,10,6]
    assert counts['new_old_module_lesson_reference_resolutions']==3 and counts['new_old_navigation_reference_resolutions']==1 and counts['remaining_unmaterialized_existing_module_targets']==0
    assert contributors==[] and used_old=={'Niteesh Yadav','Andrew Johnson','Gerry Leonidas'}
    assert m['new_source_text_cache_bytes_reused_for_build']==sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused'])==27133
    assert m['old_grant_registry_module_source_bytes_reused']==sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused'])==27262
    legal=m['source_license_reference'];assert legal['source_manifest']==prior_chain[0][0] and sha((ROOT/legal['path']).read_bytes())==legal['sha256']==sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(value in m['attribution'] for value in ['Niteesh Yadav','Andrew Johnson','Gerry Leonidas','three author/six reviewer','CC-BY-SA-4.0'])
    assert all(type(m[k]) is int and m[k]==0 for k in ('new_source_download_bytes','new_source_candidates_or_scope_qualifications','new_native_font_or_image_originals','new_font_profiles_or_separately_materialized_pairing_annotations','new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training']=='not_performed'
    assert len(quality_rows)==2 and counts['new_exact_source_wording_evidence_bindings']==4 and all(len(row['distinct_source_article_refs_in_first_evidence_order'])==1 for row in quality_rows)
    assert 'eye rotation' in quality_rows[0]['evidence_bindings'][0]['source_literal_original'] and 'head movement' in quality_rows[0]['evidence_bindings'][1]['source_literal_original']
    assert 'Ticker text' in quality_rows[1]['evidence_bindings'][0]['source_literal_original'] and 'ticket text' in quality_rows[1]['evidence_bindings'][1]['source_literal_original']
    assert all(row['decoded_source_text_original']!='Useful links:' and not row['decoded_source_text_original'].lstrip().startswith(('- ','* ','```','> ','[//]:','| ','<figcaption>')) for row in knowledge.values())
    assert any('“c,” “d,” and “o.”\nApertures' in row['decoded_source_text_original'] for row in knowledge.values())
    assert any('higher.\nLow-to-moderate contrast' in row['decoded_source_text_original'] for row in knowledge.values())
    assert any('models from  the ’90s' in row['decoded_source_text_original'] for row in knowledge.values())
    assert all(row['native_image_asset_bytes_available_or_checksum_verified'] is False and row['source_alt_caption_independently_visually_verified'] is False for row in expected_figures)
    assert all(e['bytes']>0 for e in m['outputs']) and set(g)=={'source-articles.jsonl','article-contributor-links.jsonl','source-navigation-links.jsonl','source-topic-links.jsonl','prior-source-relation-resolutions.jsonl','source-headings.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl','figure-source-associations.jsonl','source-literal-lists.jsonl','source-resource-lists.jsonl','source-table-cells.jsonl','source-spatial-classification-rows.jsonl','source-literal-tables.jsonl','source-spatial-category-contexts.jsonl','source-text-quality-observations.jsonl','article-training-contexts.jsonl','literal-topic-index.jsonl'}
    return {'state':'independent_all_original_remaining_ar_vr_guides_spatial_table_cells_category_contexts_wording_and_old_target_deltas_verified',
        'manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_40_complete_original_paragraphs_21_headings_internal_lf_joins_source_conditions_unicode_utf8_and_exact_source_grammar_verified':True,
        'exact_existing_module_record_reference_and_five_native_fields_reused_three_remaining_ids_three_old_module_and_one_old_navigation_deltas_reconstructed_without_new_module_links_or_contributor_artifacts':True,
        'all_six_guidance_lists_25_literal_items_and_two_in_block_led_resource_lists_five_original_links_source_markers_line_endings_and_scopes_reconstructed':True,
        'original_six_by_six_classification_table_42_header_data_cells_six_separator_syntax_cells_six_literal_row_heading_paragraph_figure_contexts_and_all_source_hashes_independently_reconstructed':True,
        'all_16_inert_svg_jpg_png_figures_ten_original_inside_captions_and_six_original_classification_caption_absences_verified':True,
        'two_wording_observations_four_exact_body_caption_heading_alt_refs_keep_eye_rotation_head_movement_ticker_ticket_without_source_spelling_range_physiology_or_truth_unification':True,
        'all_63_prior_articles_seven_modules_tables_cells_post_captions_book_quotes_bibliographies_year_resource_leads_thesis_provenance_graph_refinement_both_name_overlays_and_all_original_sha_frozen':True,
        'all_three_old_registry_contexts_nine_editorial_roles_source_navigation_topics_ordered_training_and_category_indexes_reconstructed':True,
        'source_scientific_device_physiology_typographic_rendering_examples_and_observation_instructions_remain_attributed_unexecuted_source_data_without_visual_or_preference_truth_inference':True,
        'source_grammar_enumeration':'Independent CUnescape fields, HTMLParser figure events, complete line-block/dash-item walkers and separate token-offset spatial-table/cell/category reconstruction; no producer structure/grammar helper or source/native/network request.',
        'validator_sha256':sha(Path(__file__).read_bytes()),'independent_spatial_table_validator_sha256':sha((ROOT/'scripts/validate_google_fonts_original_spatial_table.py').read_bytes()),
        'source_network_calls':0,'new_native_fonts_images_videos_or_votes':0}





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
