#!/usr/bin/env python3
"""Independent original spatial type foundation source/module/lists/resource leads/inside thesis caption provenance audit."""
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
    assert matches==[] and g['source-modules.jsonl']==[expected_module]
    mr=ref(mf,'source-modules.jsonl',expected_module)
    assert source[module_path].endswith('\n') and module_fields[-1]['source_field_span']['unicode_end']==len(source[module_path])-1
    selected = p['selected_lesson_ids_in_original_module_order']; native = [x['decoded_value_original'] for x in module_fields if x['source_field_original'] == 'lessons']
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    assert len(selected) == len(set(selected)) and set(selected) == available and not (set(selected) & old_articles.keys())
    assert native==['introducing_ar_vr','designing_for_ar_vr','type_selection_for_ar_vr','spatial_classification_of_typography_in_ar_vr','technical_challenges_for_typography_in_ar_vr'] and selected==native[:2]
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
                'selected_article_metadata_ref':article_refs.get(field['decoded_value_original']),'target_resolution_scope':'five_native_module_fields_two_selected_body_refs_three_original_unmaterialized_targets','unselected_article_body_materialized':False})
    assert g['module-lesson-links.jsonl']==module_links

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
    assert selected == ['introducing_ar_vr','designing_for_ar_vr']
    assert len(roles)==6 and p['source_text_quality_observations']==[] and not p['source_table_boundaries']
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
    assert g.get('prior-source-relation-resolutions.jsonl',[])==deltas==[]
    extra_boundaries=[];complete_holds=[];caption_boundaries=[]
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];assert '\r' not in text;events=Figures(text)
        for figure in events.figures:
            assert figure['caption'] is not None;ta,tb=figure['caption'];caption=text[ta:tb]
            if 'Source: Chlumsky, V.' in caption:
                attribution='Chlumsky, V. Shape Decomposition for Multi-channel Distance Fields. Master’s thesis, Czech Technical University, 2015';assert attribution in caption
                complete_holds.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,ta,tb),
                    'scope':'complete_inside_figure_external_thesis_attribution_caption_provenance_only','attribution_original':attribution})
                caption_boundaries.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_figure_span':span(text,figure['start'],figure['end']),
                    'source_caption_span':span(text,ta,tb),'source_caption_text_original':caption,'scope':'complete_inside_figure_external_thesis_attribution_caption_provenance_only','native_research_stimulus_or_thesis_rights_inferred':False})
        separate_lead=None
        for a,b in line_blocks(text):
            raw=text[a:b]
            if any(a<figure['end'] and figure['start']<b for figure in events.figures):continue
            if raw=='Useful links:':
                assert sid=='introducing_ar_vr';separate_lead=span(text,a,b)
                complete_holds.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':separate_lead,
                    'scope':'original_standalone_useful_links_lead_source_metadata_only','attribution_original':None,'source_resource_lead_original':raw})
            elif raw.startswith('- ') or raw.startswith('Useful links:\n- '):
                lead='Useful links:' if raw.startswith('Useful links:') else None
                if lead is not None or sid=='introducing_ar_vr':role='original_ar_vr_useful_links_provenance_only'
                elif raw.startswith('- The legibility of text outdoors'):role='original_three_spatial_variable_axis_examples'
                else:assert raw.startswith('- Keep 3D text limited');role='original_three_3d_2d_legibility_tips'
                lines=raw.splitlines()[int(lead is not None):];assert all(line.startswith('- ') for line in lines)
                separate=separate_lead if role=='original_ar_vr_useful_links_provenance_only' and lead is None else None
                if separate is not None:assert text[separate['unicode_end']:a]=='\n\n'
                extra_boundaries.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,b),
                    'kind':role,'source_item_count':len(lines),'source_lead_original':lead,'source_separate_resource_lead_span':separate})
    assert len(complete_holds)==2 and len(caption_boundaries)==1 and len(extra_boundaries)==4 and [r['source_item_count'] for r in extra_boundaries]==[4,3,3,10]
    assert p['source_scope_holds_and_exclusions']==complete_holds and p['reviewed_additional_grammar_boundaries']==extra_boundaries and p['source_caption_use_boundaries']==caption_boundaries
    ordered = collections.defaultdict(list); holds = []
    for h in p['source_scope_holds_and_exclusions']:
        assert h['source_file_sha256'] == p['source_files'][h['source_path']]['sha256']
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(h)[:24], **h, 'source_text_copied_into_training_knowledge': False, 'source_instructions_executed': False}
        holds.append(row)
        if h['scope']=='original_standalone_useful_links_lead_source_metadata_only':ordered[h['source_path']].append((h['source_span']['unicode_start'],{'source_block_kind':'original_standalone_resource_lead_metadata_only','source_record_ref':ref(mf,'source-scope-holds.jsonl',row)}))
    assert g['source-scope-holds.jsonl'] == holds
    knowledge = {row['exact_text_sha256']: row for row in g['original-knowledge.jsonl']}; assert len(knowledge) == len(g['original-knowledge.jsonl'])
    used_new = set(); expected_headings = []; expected_occurrences = []; expected_figures = []; expected_lists = []; expected_resources = []
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; ar = article_refs[sid]; events=Figures(text);figure_events = events.figures;assert all(f['caption'] is not None for f in figure_events)
        excluded = [(f['start'],f['end']) for f in figure_events]
        prose = []; headings = []; lists = []
        for a, b in line_blocks(text):
            original = text[a:b]
            if any(h['source_path']==path and h['source_span']==span(text,a,b) for h in complete_holds):continue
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
                'source_separate_resource_lead_span':boundary['source_separate_resource_lead_span'],'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}
            resource=boundary['kind']=='original_ar_vr_useful_links_provenance_only';file='source-resource-lists.jsonl' if resource else 'source-literal-lists.jsonl'
            separate=boundary['source_separate_resource_lead_span'];hs=[h for h in holds if h['source_path']==path and h['source_span']==separate] if separate is not None else []
            assert len(hs)==int(separate is not None);separate_ref=ref(mf,'source-scope-holds.jsonl',hs[0]) if hs else None
            row={'sample_id':('gf-knowledge-source-resource-list-' if resource else 'gf-knowledge-source-literal-list-')+digest([path,original_list])[:24],**provenance(path),
                'source_article_ref':ar,**original_list,'source_heading_context_original':heading_context(headings,a),
                'source_separate_resource_lead_ref':separate_ref,'resource_list_is_provenance_only':resource,
                'source_list_or_external_links_executed':False,'source_items_relabelled_as_independent_preference_or_universal_rules':False,
                'source_items_copied_as_independent_author_paragraphs':False,'external_resource_rights_or_readiness_inferred':False}
            (expected_resources if resource else expected_lists).append(row);ordered[path].append((a,{'source_block_kind':original_list['source_list_role'],'source_record_ref':ref(mf,file,row)}))
    assert used_new == set(knowledge) and not (used_new & old_knowledge.keys())
    assert g['source-headings.jsonl'] == expected_headings and g['knowledge-occurrences.jsonl'] == expected_occurrences
    assert g['figure-source-associations.jsonl']==expected_figures and g['source-resource-lists.jsonl']==expected_resources and g['source-literal-lists.jsonl']==expected_lists
    assert not g.get('source-text-quality-observations.jsonl') and not g.get('source-post-figure-caption-contexts.jsonl')
    caption_rows=[];caption_refs=collections.defaultdict(list)
    for boundary in caption_boundaries:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];sp=boundary['source_caption_span']
        figures=[r for r in expected_figures if r['source_path']==path and r['source_figure_span']==boundary['source_figure_span'] and r['source_caption_span']==sp and r['source_caption_text_original']==boundary['source_caption_text_original']]
        hs=[h for h in holds if h['source_path']==path and h['source_span']==sp and h['scope']==boundary['scope']];assert len(figures)==len(hs)==1
        fr=ref(mf,'figure-source-associations.jsonl',figures[0]);hr=ref(mf,'source-scope-holds.jsonl',hs[0])
        row={'sample_id':'gf-knowledge-inside-caption-use-context-'+digest([boundary,fr,hr])[:24],**provenance(path),**boundary,'source_article_ref':article_refs[sid],
            'source_figure_ref':fr,'source_caption_provenance_hold_ref':hr,'caption_originally_inside_figure_preserved':True,
            'source_caption_copied_into_author_prose':False,'source_caption_or_figure_markup_relocated_or_executed':False,'native_research_stimulus_or_font_image_availability_inferred':False}
        caption_rows.append(row);caption_refs[sid].append(ref(mf,'source-caption-use-contexts.jsonl',row))
    assert g['source-caption-use-contexts.jsonl']==caption_rows
    contexts = []
    for sid in selected:
        ar = article_refs[sid]; path = BASE + 'lessons/' + sid + '/content.md'
        contexts.append({'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])], 'source_text_quality_observation_refs': [], 'source_caption_use_context_refs':caption_refs[sid],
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
    counts={'new_article_metadata_records':len(articles),'new_module_metadata_records':len(module_links) and len(g['source-modules.jsonl']),
        'new_contributor_context_records':len(contributors),'old_contributor_records_reused':len(used_old),'new_editorial_attribution_links':len(roles),
        'new_source_navigation_edges':len(navigation),'new_source_topic_links':len(source_topics),'new_unique_original_author_prose_samples':len(knowledge),
        'new_original_prose_occurrences':len(expected_occurrences),'new_original_heading_records':len(expected_headings),
        'new_source_figure_metadata_associations':len(expected_figures),'new_source_caption_annotations':sum(r['source_caption_text_original'] is not None for r in expected_figures),
        'new_external_thesis_caption_provenance_holds':sum(r['scope']=='complete_inside_figure_external_thesis_attribution_caption_provenance_only' for r in holds),
        'new_standalone_resource_lead_metadata_holds':sum(r['scope']=='original_standalone_useful_links_lead_source_metadata_only' for r in holds),
        'new_source_caption_use_contexts':len(caption_rows),'new_literal_guidance_lists':len(expected_lists),
        'new_literal_guidance_items':sum(len(r['source_items_original_in_order']) for r in expected_lists),'new_resource_provenance_lists':len(expected_resources),
        'new_resource_provenance_link_items':sum(len(r['source_items_original_in_order']) for r in expected_resources),
        'new_in_block_resource_leads':sum(r['source_lead_original'] is not None for r in expected_resources),
        'new_separate_resource_lead_references':sum(r['source_separate_resource_lead_ref'] is not None for r in expected_resources),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in deltas),
        'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in deltas),
        'new_inert_svg_source_paths':sum(r['image_path_original'].endswith('.svg') for r in expected_figures),
        'new_inert_jpg_source_paths':sum(r['image_path_original'].endswith('.jpg') for r in expected_figures),
        'new_inert_png_source_paths':sum(r['image_path_original'].endswith('.png') for r in expected_figures),
        'new_original_module_lesson_relations':len(module_links),'new_module_links_to_selected_articles':sum(r['selected_article_metadata_ref'] is not None for r in module_links),
        'remaining_unmaterialized_new_module_targets':sum(r['selected_article_metadata_ref'] is None for r in module_links),
        'new_source_wording_observations_without_repair':0,'new_article_training_context_records':len(contexts),
        'new_literal_topic_hits':len(topic_rows),'old_article_metadata_records_frozen':len(old_articles)}
    assert m['counts']==counts
    assert (len(knowledge),len(expected_occurrences),len(articles),len(expected_headings),len(expected_figures),len(contributors),len(used_old),len(roles),len(navigation),len(source_topics),len(topic_rows),len(old_articles))==(39,39,2,9,9,2,1,6,3,2,24,61)
    assert len(holds)==2 and len(expected_lists)==len(expected_resources)==2 and counts['new_literal_guidance_items']==6 and counts['new_resource_provenance_link_items']==14
    assert counts['new_external_thesis_caption_provenance_holds']==counts['new_standalone_resource_lead_metadata_holds']==counts['new_source_caption_use_contexts']==counts['new_in_block_resource_leads']==counts['new_separate_resource_lead_references']==1
    assert len(module_links)==5 and [r['selected_article_metadata_ref'] is not None for r in module_links]==[True,True,False,False,False] and deltas==[]
    assert [counts['new_inert_svg_source_paths'],counts['new_inert_jpg_source_paths'],counts['new_inert_png_source_paths']]==[6,1,2]
    assert {r['source_name_original'] for r in contributors}=={'Niteesh Yadav','Andrew Johnson'} and used_old=={'Gerry Leonidas'}
    assert m['new_source_text_cache_bytes_reused_for_build']==sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused'])==25358
    assert m['old_grant_registry_source_bytes_reused']==sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused'])==26680
    legal=m['source_license_reference'];assert legal['source_manifest']==prior_chain[0][0] and sha((ROOT/legal['path']).read_bytes())==legal['sha256']==sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(value in m['attribution'] for value in ['Niteesh Yadav','Andrew Johnson','Gerry Leonidas','two author/four reviewer','CC-BY-SA-4.0'])
    assert all(type(m[k]) is int and m[k]==0 for k in ('new_source_download_bytes','new_source_candidates_or_scope_qualifications','new_native_font_or_image_originals','new_font_profiles_or_separately_materialized_pairing_annotations','new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training']=='not_performed'
    assert all(row['decoded_source_text_original']!='Useful links:' and 'Source: Chlumsky, V.' not in row['decoded_source_text_original'] and not row['decoded_source_text_original'].lstrip().startswith(('- ','* ','```','> ','[//]:','| ','<figcaption>')) for row in knowledge.values())
    for literal in ['nearest-neighbor','At the time of writing','a AR/VR  app','30pt','70pt','surface of a building']:
        assert any(literal in row['decoded_source_text_original'] for row in knowledge.values())
    assert any('can corrected' in item['source_item_text_original'] for row in expected_lists for item in row['source_items_original_in_order'])
    assert all(row['native_image_asset_bytes_available_or_checksum_verified'] is False and row['source_alt_caption_independently_visually_verified'] is False for row in expected_figures)
    assert all(e['bytes']>0 for e in m['outputs']) and set(g)=={'source-modules.jsonl','source-contributors.jsonl','source-articles.jsonl','module-lesson-links.jsonl','article-contributor-links.jsonl','source-navigation-links.jsonl','source-topic-links.jsonl','source-scope-holds.jsonl','source-headings.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl','figure-source-associations.jsonl','source-literal-lists.jsonl','source-resource-lists.jsonl','source-caption-use-contexts.jsonl','article-training-contexts.jsonl','literal-topic-index.jsonl'}
    return {'state':'independent_all_original_ar_vr_foundation_source_partial_module_thesis_caption_and_distinct_resource_leads_verified',
        'manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_39_complete_original_source_paragraphs_nine_headings_unicode_utf8_source_grammar_scope_and_conditions_reconstructed':True,
        'exact_absent_five_field_native_module_two_selected_refs_three_null_targets_and_no_old_edge_rewrites_verified':True,
        'two_guidance_lists_six_literal_items_and_two_resource_lists_fourteen_links_original_markers_line_endings_lead_spans_and_scope_reconstructed':True,
        'intro_standalone_useful_links_metadata_gap_exact_separate_list_ref_and_design_same_block_lead_remain_distinct_not_author_prose':True,
        'all_nine_inert_svg_jpg_png_figures_inside_captions_and_one_complete_external_thesis_caption_figure_hold_use_context_reconstructed_without_native_research_rights_readiness_or_markup_relocation':True,
        'two_new_one_old_exact_registry_contexts_six_original_editorial_roles_and_source_navigation_topics_indexes_verified':True,
        'all_61_prior_articles_six_modules_tables_cells_post_captions_quotes_book_bibliography_year_graph_refinement_both_name_overlays_and_all_original_sha_frozen':True,
        'source_device_scientific_rendering_ux_historical_conditions_approximate_examples_simulated_figures_spacing_and_grammar_not_rewritten_or_certified':True,
        'all_ordered_training_contexts_source_reference_hashes_and_no_empty_artifacts_reconstructed':True,
        'source_grammar_enumeration':'Independent HTMLParser figure/caption events, line-block interval coverage, CUnescape metadata fields and complete dash-item/lead line walker; no producer grammar/structure helper or source/native/network request.',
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
