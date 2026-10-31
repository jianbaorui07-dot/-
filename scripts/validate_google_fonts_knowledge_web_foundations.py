#!/usr/bin/env python3
"""Independent original web/font-management fields/comments, fences, nested flow, standalone images and interleaved scenario audit."""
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
    assert len(matches) == 1 and matches[0][0] == expected_module and matches[0][1]['record_sha256'] == digest(expected_module)
    mr = matches[0][1]; assert not g.get('source-modules.jsonl')
    selected = p['selected_lesson_ids_in_original_module_order']; native = [x['decoded_value_original'] for x in module_fields if x['source_field_original'] == 'lessons']
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    assert len(selected) == len(set(selected)) and set(selected) == available and not (set(selected) & old_articles.keys())
    assert len(native) == len(set(native)) == 24 and [v for v in native if v in selected] == selected
    article_fields={};metadata_comments={};all_metadata_comments=[]
    for sid in selected:
        path=BASE+'lessons/'+sid+'/lesson.textproto';text=source[path];active=[];comments=[];ordinals=collections.Counter();offset=0
        for line in text.splitlines(keepends=True):
            raw=line.rstrip('\r\n')
            if raw.startswith('#'):
                assert raw=='# next_lessons: "to_do_styling_type_on_the_web"'
                comments.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,offset,offset+len(raw)),
                    'source_comment_markup_original':raw,'scope':'original_commented_textproto_next_lesson_not_an_active_field_or_edge','commented_source_field_activated':False})
            else:
                for original in fields(line,text,offset):
                    name=original['source_field_original'];original['source_field_occurrence_ordinal']=ordinals[name];ordinals[name]+=1;active.append(original)
            offset+=len(line)
        article_fields[sid]=active;metadata_comments[sid]=comments;all_metadata_comments.extend(comments)
    assert all_metadata_comments==p['source_metadata_comment_boundaries'] and len(all_metadata_comments)==1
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
    expected_metadata_comments=[];metadata_comment_refs=collections.defaultdict(list)
    for sid in selected:
        ar=article_refs[sid]
        for original in metadata_comments[sid]:
            row={'sample_id':'gf-knowledge-inactive-metadata-comment-'+digest([ar,original])[:24],**provenance(original['source_path']),
                'source_article_ref':ar,**original,'source_comment_instructions_executed':False,'commented_target_promoted_to_navigation_or_next_work':False}
            expected_metadata_comments.append(row);metadata_comment_refs[sid].append(ref(mf,'source-metadata-comment-contexts.jsonl',row))
    assert g['source-metadata-comment-contexts.jsonl']==expected_metadata_comments
    module_links = []; assert not g.get('module-lesson-links.jsonl')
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
    assert selected == ['installing_and_managing_fonts', 'using_web_fonts', 'the_foundations_of_web_typography', 'using_web_fonts_from_a_font_delivery_service', 'self_hosting_web_fonts']
    assert len(roles) == 24 and not p['source_text_quality_observations'] and not p['source_table_boundaries']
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
    expected_hold_intervals=[];extra_boundaries=[];complete_holds=[];expected_scenario_boundaries=[]
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];assert '\r' not in text
        fences=[];start=None;offset=0
        for line in text.splitlines(keepends=True):
            raw=line.rstrip('\n')
            if raw.startswith('```'):
                if start is None:
                    assert raw[3:] in ('','html','css');start=(offset,raw[3:])
                else:
                    assert raw=='```';fences.append((start[0],offset+3,start[1]));start=None
            offset+=len(line)
        assert start is None
        for a,b,info in fences:
            sp=span(text,a,b);scope='complete_original_web_font_html_css_or_unlabelled_fence_held_not_executed';expected_hold_intervals.append((path,sp,scope))
            complete_holds.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':sp,'scope':scope,'source_fence_info_string_original':info,'attribution_original':None})
        excluded=[(a,b) for a,b,_ in fences]+[(f['start'],f['end']) for f in Figures(text).figures]
        for a,b in line_blocks(text):
            raw=text[a:b]
            if any(a<hi and lo<b for lo,hi in excluded) or raw.startswith('!['):continue
            if raw.startswith('[//]:'):
                sp=span(text,a,b);scope='complete_original_web_font_editorial_comment_block_held_not_executed';expected_hold_intervals.append((path,sp,scope))
                complete_holds.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':sp,'scope':scope,'attribution_original':None})
            elif sid=='installing_and_managing_fonts' and raw[:3] in ('1. ','2. ','3. ','4. '):
                assert '\n' not in raw;expected_scenario_boundaries.append({'source_path':path,'kind':'original_variable_font_app_support_scenario_item','source_span':span(text,a,b),'source_explicit_number_original':raw[0]})
            elif raw.startswith('Here are some popular font managers:\n- '):
                lines=raw.splitlines();assert len(lines)==8 and all(line.startswith('- ') for line in lines[1:]);extra_boundaries.append({'source_path':path,'kind':'original_font_manager_reference_list_with_lead','source_span':span(text,a,b),'source_lead_original':lines[0],'source_item_count':7})
            elif raw.startswith('* '):
                lines=raw.splitlines();assert len(lines) in (4,5) and all(line.startswith('* ') for line in lines)
                role='original_html_block_element_names' if len(lines)==5 else 'original_html_inline_element_names'
                extra_boundaries.append({'source_path':path,'kind':role,'source_span':span(text,a,b),'source_lead_original':None,'source_item_count':len(lines)})
            elif raw.startswith('1. Browser requests a page'):
                lines=raw.splitlines();assert len(lines)==7 and all(line.startswith(str(i+1)+'. ') for i,line in enumerate(lines[:5])) and all(line.startswith('    - ') for line in lines[5:])
                extra_boundaries.append({'source_path':path,'kind':'original_five_browser_loading_steps_and_two_source_indented_font_arrival_branches','source_span':span(text,a,b),'source_lead_original':None,'source_item_count':7})
    assert len(expected_hold_intervals)==18 and len(extra_boundaries)==4 and len(expected_scenario_boundaries)==4
    assert p['source_scope_holds_and_exclusions']==complete_holds and p['reviewed_additional_grammar_boundaries']==extra_boundaries and p['source_interleaved_scenario_items']==expected_scenario_boundaries
    ordered = collections.defaultdict(list); holds = []
    for h in p['source_scope_holds_and_exclusions']:
        assert h['source_file_sha256'] == p['source_files'][h['source_path']]['sha256']
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(h)[:24], **h, 'source_text_copied_into_training_knowledge': False, 'source_instructions_executed': False}
        holds.append(row); ordered[h['source_path']].append((h['source_span']['unicode_start'], {'source_block_kind': h['scope'], 'source_record_ref': ref(mf, 'source-scope-holds.jsonl', row)}))
    assert g['source-scope-holds.jsonl'] == holds
    knowledge = {row['exact_text_sha256']: row for row in g['original-knowledge.jsonl']}; assert len(knowledge) == len(g['original-knowledge.jsonl'])
    used_new = set(); expected_headings = []; expected_occurrences = []; expected_figures = []; expected_lists = []; expected_scenario_items=[]
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; ar = article_refs[sid]; figure_events = Figures(text).figures
        image_events=[{**f,'syntax':'html_figure'} for f in figure_events]
        holds_for_path=[(s['unicode_start'],s['unicode_end']) for hp,s,_ in expected_hold_intervals if hp==path]
        for a,b in line_blocks(text):
            raw=text[a:b]
            if not raw.startswith('![') or any(a<f['end'] and f['start']<b for f in figure_events) or any(a<hi and lo<b for lo,hi in holds_for_path):continue
            assert '\n' not in raw and raw.index('![')==0;end=raw.index(')',raw.index('](')+2);assert end==len(raw)-1
            image_events.append({'start':a,'end':b,'caption':None,'syntax':'standalone_markdown_image'})
        image_events.sort(key=lambda r:r['start'])
        excluded=holds_for_path+[(f['start'],f['end']) for f in image_events]
        prose=[];headings=[];lists=[];scenario_blocks=[]
        for a, b in line_blocks(text):
            original = text[a:b]
            if any(a < hi and lo < b for lo, hi in excluded):
                continue
            match = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', original)
            if match:
                headings.append({'level': len(match[1]), 'title_markup_original': match[2], 'source_span': span(text, a, b)})
            elif (path, span(text, a, b)) in [(x['source_path'], x['source_span']) for x in extra_boundaries]:
                lists.append((a, b, original))
            elif (path,span(text,a,b)) in [(r['source_path'],r['source_span']) for r in expected_scenario_boundaries]:
                scenario_blocks.append((a,b,original))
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
        for f in image_events:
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
            boundary=matches[0];lines=original.splitlines(keepends=True);cursor=a;items=[];lead=boundary['source_lead_original'];lead_span=None
            if lead is not None:
                assert lines[0].rstrip('\r\n')==lead;lead_span=span(text,cursor,cursor+len(lead));cursor+=len(lines[0]);lines=lines[1:]
            for ordinal,line in enumerate(lines):
                item=line.rstrip('\r\n');stripped=item.lstrip(' ');indent=len(item)-len(stripped);marker,value=stripped.split(' ',1);assert value
                if boundary['kind']=='original_five_browser_loading_steps_and_two_source_indented_font_arrival_branches':
                    if ordinal<5:assert marker==str(ordinal+1)+'.' and indent==0;parent=None
                    else:assert marker=='-' and indent==4;parent=4
                else:assert indent==0 and marker==('-' if lead is not None else '*');parent=None
                items.append({'source_item_ordinal':ordinal,'source_item_markup_original':item,'source_item_text_original':value,
                    'source_indentation_spaces_original':indent,'source_marker_lexeme_original':marker,'source_explicit_number_original':marker[:-1] if marker.endswith('.') else None,
                    'source_parent_item_ordinal_from_indentation':parent,'source_item_span':span(text,cursor,cursor+len(item)),
                    'source_item_text_span':span(text,cursor+indent+len(marker)+1,cursor+len(item)),'source_following_line_ending_original':line[len(item):]});cursor+=len(line)
            assert cursor==b and len(items)==boundary['source_item_count']
            original_list={'source_list_role':boundary['kind'],'source_span':span(text,a,b),'source_list_markup_original':original,'source_lead_original':lead,'source_lead_span':lead_span,
                'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}
            row = {'sample_id': 'gf-knowledge-source-literal-list-' + digest([path, original_list])[:24], **provenance(path),
                'source_article_ref': ar, **original_list, 'source_heading_context_original': heading_context(headings, a),
                'source_list_or_external_links_executed': False, 'source_items_relabelled_as_independent_preference_or_universal_rules': False}
            expected_lists.append(row); ordered[path].append((a, {'source_block_kind': original_list['source_list_role'], 'source_record_ref': ref(mf, 'source-literal-lists.jsonl', row)}))
        for a,b,raw in scenario_blocks:
            number=raw.split('. ',1)[0];assert number in ('1','2','3','4') and '\n' not in raw;prefix=number+'. '
            original={'source_scenario_kind':'original_variable_font_app_support_scenario_item','source_explicit_number_original':number,'source_marker_lexeme_original':number+'.',
                'source_item_markup_original':raw,'source_item_text_original':raw[len(prefix):],'source_span':span(text,a,b),
                'source_item_text_span':span(text,a+len(prefix),b),'source_scenario_number_is_original_order_not_human_rank':True}
            row={'sample_id':'gf-knowledge-original-interleaved-scenario-item-'+digest([REPO,REVISION,path,original])[:24],**provenance(path),'source_article_ref':ar,**original,
                'source_scenario_or_external_actions_executed':False,'current_app_capability_font_permission_or_human_preference_inferred':False}
            expected_scenario_items.append(row);ordered[path].append((a,{'source_block_kind':'original_separate_variable_font_support_scenario_item','source_record_ref':ref(mf,'source-interleaved-scenario-items.jsonl',row)}))
    assert g['source-interleaved-scenario-items.jsonl']==expected_scenario_items
    assert used_new == set(knowledge) and not (used_new & old_knowledge.keys())
    assert g['source-headings.jsonl'] == expected_headings and g['knowledge-occurrences.jsonl'] == expected_occurrences
    assert g['figure-source-associations.jsonl'] == expected_figures and g['source-literal-lists.jsonl'] == expected_lists
    assert not g.get('source-resource-lists.jsonl')
    quality_rows=[];quality_refs=collections.defaultdict(list);assert not g.get('source-text-quality-observations.jsonl')
    scenario_group_refs=collections.defaultdict(list);expected_groups=[];observed_groups=[]
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];items=[r for r in expected_scenario_items if r['source_path']==path]
        if not items:continue
        assert sid=='installing_and_managing_fonts' and [r['source_explicit_number_original'] for r in items]==['1','2','3','4']
        leads=[r for r in expected_occurrences if r['source_path']==path and text[r['source_span']['unicode_start']:r['source_span']['unicode_end']].startswith('Also, support for variable fonts can differ')];assert len(leads)==1
        lead_row=leads[0];lead=lead_row['source_span'];lead_text=text[lead['unicode_start']:lead['unicode_end']];lo=items[0]['source_span']['unicode_start'];hi=items[-1]['source_span']['unicode_end']
        gaps=[r for r in expected_figures if r['source_path']==path and r['source_reference_syntax_original']=='standalone_markdown_image' and lo<r['source_figure_span']['unicode_start']<hi];assert len(gaps)==2
        original={'source_path':path,'kind':'original_four_numbered_app_support_scenarios_interleaved_with_two_inert_figures','source_lead_span':lead,'source_lead_text_original':lead_text,
            'source_item_numbers_in_original_order':['1','2','3','4'],'source_item_spans_in_original_order':[r['source_span'] for r in items],
            'source_covering_interval':span(text,lead['unicode_start'],hi),'interleaved_source_image_block_spans':[r['source_figure_span'] for r in gaps]};observed_groups.append(original)
        lead_ref=ref(mf,'knowledge-occurrences.jsonl',lead_row);item_refs=[ref(mf,'source-interleaved-scenario-items.jsonl',r) for r in items];gap_refs=[ref(mf,'figure-source-associations.jsonl',r) for r in gaps]
        parts=[(lead['unicode_start'],{'source_component_kind':'original_scenario_lead_prose','source_record_ref':lead_ref})]
        parts += [(r['source_span']['unicode_start'],{'source_component_kind':'original_numbered_support_scenario_item','source_record_ref':rr}) for r,rr in zip(items,item_refs)]
        parts += [(r['source_figure_span']['unicode_start'],{'source_component_kind':'inert_standalone_source_figure_gap','source_record_ref':rr}) for r,rr in zip(gaps,gap_refs)]
        row={'sample_id':'gf-knowledge-original-interleaved-scenario-group-'+digest([original,lead_ref,item_refs,gap_refs])[:24],**provenance(path),'source_article_ref':article_refs[sid],
            'source_sequence_role':original['kind'],'source_lead_span':lead,'original_source_lead_prose_occurrence_ref':lead_ref,'source_item_refs_in_original_number_order':item_refs,
            'source_inert_interleaved_figure_gap_refs':gap_refs,'source_components_in_original_order':[part for _,part in sorted(parts,key=lambda x:x[0])],
            'source_covering_interval':original['source_covering_interval'],'source_covering_interval_is_not_contiguous_prose_or_single_list_block':True,
            'source_sequence_is_noncontiguous_with_inert_figure_gaps':True,'source_scenarios_inferred_as_human_preference_current_app_truth_or_font_permission':False,'source_instructions_or_images_executed':False}
        expected_groups.append(row);scenario_group_refs[sid].append(ref(mf,'source-interleaved-scenario-groups.jsonl',row))
    assert observed_groups==p['source_interleaved_scenario_groups'] and g['source-interleaved-scenario-groups.jsonl']==expected_groups
    contexts = []
    for sid in selected:
        ar = article_refs[sid]; path = BASE + 'lessons/' + sid + '/content.md'
        contexts.append({'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])], 'source_text_quality_observation_refs': quality_refs[sid], 'inactive_source_metadata_comment_refs':metadata_comment_refs[sid], 'source_interleaved_numbered_scenario_group_refs':scenario_group_refs[sid],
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
        'new_source_caption_annotations': sum(r['source_caption_text_original'] is not None for r in expected_figures), 'new_inert_fence_or_editorial_hold_records': len(holds),
        'new_old_module_lesson_reference_resolutions': sum(r['source_relation_kind'] == 'module_lesson' for r in deltas),
        'new_old_navigation_reference_resolutions': sum(r['source_relation_kind'] == 'navigation' for r in deltas),
        'new_inert_svg_source_paths': sum(r['image_path_original'].endswith('.svg') for r in expected_figures),
        'new_inert_jpg_source_paths': sum(r['image_path_original'].endswith('.jpg') for r in expected_figures),
        'new_original_module_lesson_relations': len(module_links),
        'new_wrapped_source_figure_references': sum(r['source_reference_syntax_original'] == 'html_figure' for r in expected_figures),
        'new_source_literal_list_records': len(expected_lists),
        'new_source_literal_list_items': sum(len(r['source_items_original_in_order']) for r in expected_lists),
        'remaining_unmaterialized_existing_module_targets': sum(r['source_module_ref'] == mr and article_refs.get(r['source_field_original']['decoded_value_original']) is None for r, rr in entries['module-lesson-links.jsonl']),
        'new_source_list_nested_item_lines': sum(item['source_parent_item_ordinal_from_indentation'] is not None for r in expected_lists for item in r['source_items_original_in_order']),
        'new_source_list_lead_lines':sum(r['source_lead_original'] is not None for r in expected_lists),
        'new_complete_html_css_or_unlabelled_fence_holds':sum(r['scope']=='complete_original_web_font_html_css_or_unlabelled_fence_held_not_executed' for r in holds),
        'new_complete_editorial_comment_block_holds':sum(r['scope']=='complete_original_web_font_editorial_comment_block_held_not_executed' for r in holds),
        'new_standalone_svg_source_references':sum(r['source_reference_syntax_original']=='standalone_markdown_image' for r in expected_figures),
        'new_original_interleaved_scenario_items':len(expected_scenario_items),'new_original_interleaved_scenario_groups':len(expected_groups),
        'new_original_interleaved_source_figure_gaps':sum(len(r['source_inert_interleaved_figure_gap_refs']) for r in expected_groups),
        'new_inactive_original_metadata_comment_records':len(expected_metadata_comments),
        'new_original_author_field_occurrences':sum(f['source_field_original']=='authors' for fields in article_fields.values() for f in fields),
        'new_article_records_without_original_reviewer_fields':sum(not any(f['source_field_original']=='reviewers' for f in fields) for fields in article_fields.values()),
        'new_source_wording_observations_without_repair': len(quality_rows),
        'new_article_training_context_records': len(contexts),
        'new_literal_topic_hits': len(topic_rows), 'old_article_metadata_records_frozen': len(old_articles)}
    assert m['counts'] == counts
    assert (len(knowledge), len(expected_occurrences), len(expected_figures), len(expected_lists), len(used_old), len(contributors), len(deltas), len(module_links)) == (88, 88, 14, 4, 10, 1, 7, 0)
    assert sum(row['source_caption_text_original'] is not None for row in expected_figures) == 2
    assert counts['new_source_literal_list_items'] == 23 and counts['new_source_list_nested_item_lines'] == 2 and counts['remaining_unmaterialized_existing_module_targets'] == 4
    assert all('[CAPTION:' not in row['decoded_source_text_original'] and not row['decoded_source_text_original'].startswith(('![', '- ', '* ', '```')) for row in knowledge.values())
    assert m['new_source_text_cache_bytes_reused_for_build'] == sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused']) == 38444
    assert m['old_grant_registry_source_bytes_reused'] == sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused']) == 28030
    legal = m['source_license_reference']; assert legal['source_manifest'] == prior_chain[0][0]
    assert sha((ROOT / legal['path']).read_bytes()) == legal['sha256'] == sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(name in m['attribution'] for name in ['Elliot Jay Stocks','five original author','nineteen reviewer','CC-BY-SA-4.0']) and 'CC-BY-SA-4.0' in m['attribution']
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_source_download_bytes', 'new_source_candidates_or_scope_qualifications',
        'new_native_font_or_image_originals', 'new_font_profiles_or_separately_materialized_pairing_annotations', 'new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    assert sum(r['source_relation_kind']=='module_lesson' for r in deltas)==5 and sum(r['source_relation_kind']=='navigation' for r in deltas)==2
    assert {r['original_target_lesson_id'] for r in deltas}==set(selected)
    assert all(r['effective_target_resolution_scope']=='exact_new_and_frozen_materialized_article_ids_at_same_source_revision_cross_module_allowed' for r in deltas)
    assert counts['new_inactive_original_metadata_comment_records']==1 and counts['new_original_interleaved_scenario_items']==4 and counts['new_original_interleaved_scenario_groups']==1 and counts['new_original_interleaved_source_figure_gaps']==2
    assert counts['new_complete_html_css_or_unlabelled_fence_holds']==15 and counts['new_complete_editorial_comment_block_holds']==3
    assert counts['new_standalone_svg_source_references']==4 and counts['new_wrapped_source_figure_references']==10 and counts['new_source_list_lead_lines']==1
    assert counts['new_original_author_field_occurrences']==5 and counts['new_article_records_without_original_reviewer_fields']==0
    assert not any(f['decoded_value_original']=='to_do_styling_type_on_the_web' for fields in article_fields.values() for f in fields)
    assert not any(r['source_field_original']['decoded_value_original']=='to_do_styling_type_on_the_web' for r in navigation)
    for phrase in ['RobotoSerif[grad,opsz,wdth,wgth].ttf','C:\\Windows\\Fonts','C: \\Users\\Username','license allows for activation on more than one device']:
        assert any(phrase in r['decoded_source_text_original'] for r in knowledge.values())
    assert all(not r['decoded_source_text_original'].lstrip().startswith(('```','[//]:','![')) for r in knowledge.values())
    assert set(g)=={'source-contributors.jsonl','source-articles.jsonl','source-metadata-comment-contexts.jsonl','article-contributor-links.jsonl','source-topic-links.jsonl','source-navigation-links.jsonl','prior-source-relation-resolutions.jsonl','source-scope-holds.jsonl','source-headings.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl','figure-source-associations.jsonl','source-literal-lists.jsonl','source-interleaved-scenario-items.jsonl','source-interleaved-scenario-groups.jsonl','article-training-contexts.jsonl','literal-topic-index.jsonl'}
    return {'state':'independent_all_original_web_font_paragraphs_inactive_metadata_comments_interleaved_scenarios_nested_flow_fences_and_reference_deltas_verified',
        'manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_88_complete_original_prose_unicode_utf8_paths_nbsp_filename_token_licensing_and_typographic_conditions_verified':True,
        'one_original_commented_next_lesson_remains_inactive_with_exact_source_spans_and_active_repeated_field_ordinals':True,
        'all_four_separate_numbered_scenarios_original_lead_two_standalone_figure_gaps_and_noncontiguous_group_order_verified':True,
        'all_four_contiguous_lists_23_item_lines_font_manager_lead_two_four_space_browser_branches_and_source_parent_step_verified':True,
        'all_15_complete_html_css_unlabelled_fences_and_three_editorial_blocks_are_exact_inert_gaps_not_prose':True,
        'all_14_inert_svg_refs_ten_wrapped_four_standalone_original_alt_two_captions_and_absence_verified_without_native_requests':True,
        'all_24_editorial_roles_ten_old_contributors_one_new_registry_context_30_old_articles_and_all_old_table_name_refinement_sha_verified':True,
        'exact_old_module_five_old_module_targets_two_old_navigation_targets_four_remaining_targets_and_topic_indexes_verified':True,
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
