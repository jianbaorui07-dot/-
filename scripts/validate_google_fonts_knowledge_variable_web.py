#!/usr/bin/env python3
"""Independent original practical variable-web source/loose-item/palette/condition/reported benchmark audit."""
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
BASE = 'cc-by-sa/knowledge/modules/using_variable_fonts_on_the_web/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'


from validate_google_fonts_knowledge_increment import chain
from validate_google_fonts_original_benchmark_tables import reconstruct as reconstruct_benchmark_table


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
        if tree['sha'] == '9adb9edcbb82503eaaf9246907256c803c28a778':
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
    assert native==['variable_fonts_are_here','web_font_comparisons_variable_vs_static','optimizing_typographic_space_with_variable_fonts','interactive_animations_with_variable_fonts','factors_that_influence_the_efficiency_of_variable_web_fonts'] and selected==native[:2]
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
    module_links=[]
    for field in module_fields:
        if field['source_field_original']=='lessons':
            module_links.append({'sample_id':'gf-knowledge-module-lesson-'+digest([mr,field])[:24],'source_module_ref':mr,'source_field_original':field,
                'selected_article_metadata_ref':article_refs.get(field['decoded_value_original']),'target_resolution_scope':'five_native_variable_web_fields_two_first_selected_body_refs_three_original_unmaterialized_targets','unselected_article_body_materialized':False})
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
    assert selected==['variable_fonts_are_here','web_font_comparisons_variable_vs_static']
    assert len(roles)==6 and p['source_text_quality_observations']==[] and len(p['source_table_boundaries'])==5 and not p['source_scope_holds_and_exclusions']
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
    ordered=collections.defaultdict(list);knowledge={r['exact_text_sha256']:r for r in g['original-knowledge.jsonl']};assert len(knowledge)==len(g['original-knowledge.jsonl'])
    used_new=set();expected_headings=[];expected_occurrences=[];expected_lists=[];expected_tables=[];expected_cells=[];expected_data_rows=[];expected_palettes=[]
    source_loose_boundaries=[];source_table_boundaries=[];source_palette_boundaries=[];source_conditions=[];palette_refs=collections.defaultdict(list)
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];ar=article_refs[sid];assert '\r' not in text and not any(mark in text for mark in ('<figure>','<video>','```','!['))
        blocks=line_blocks(text);prose=[];headings=[];items_by_section=collections.defaultdict(list);section_heads={};palette_blocks=[];table_blocks=[];section=None
        for a,b in blocks:
            raw=text[a:b]
            if raw.startswith('## Type Palette #'):
                lines=raw.splitlines(keepends=True);assert len(lines)==3;first=lines[0].rstrip('\r\n');number=first.removeprefix('## Type Palette #');assert number in list('12345')
                variant=lines[1].rstrip('\r\n');descriptor=lines[2].rstrip('\r\n');va=a+len(lines[0]);da=va+len(lines[1]);hs=span(text,a,a+len(first))
                h={'level':2,'title_markup_original':first[3:],'source_span':hs};headings.append(h)
                palette_blocks.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_block_span':span(text,a,b),
                    'kind':'original_three_line_variable_static_test_palette_context','source_palette_ordinal_lexeme_original':number,'source_heading_span':hs,
                    'source_heading_level':2,'source_heading_title_markup_original':first[3:],'source_variant_labels_line_original':variant,
                    'source_variant_labels_line_span':span(text,va,va+len(variant)),'source_declared_variants_axes_sources_line_original':descriptor,
                    'source_declared_variants_axes_sources_line_span':span(text,da,da+len(descriptor)),'source_scenario_is_original_test_palette_not_preference_rank':True})
            elif raw.startswith('## '):
                assert '\n' not in raw;section=raw[3:];assert section in ('Compress','Finesse','Express');h={'level':2,'title_markup_original':section,'source_span':span(text,a,b)};headings.append(h);section_heads[section]=h
            elif raw.startswith('- '):
                assert sid=='variable_fonts_are_here' and section in section_heads and '\n' not in raw;items_by_section[section].append((a,b,raw))
            elif raw.startswith('|'):assert sid=='web_font_comparisons_variable_vs_static';table_blocks.append((a,b))
            else:
                assert not raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','#')) and not re.match(r'(?:[0-9]+\. |[-*] )',raw)
                prose.append((a,b,raw))
        for h in headings:
            row={'sample_id':'gf-knowledge-heading-'+digest([path,p['source_files'][path]['sha256'],h])[:24],**provenance(path),'source_article_ref':ar,**h,'source_markup_rendered':False}
            expected_headings.append(row);ordered[path].append((h['source_span']['unicode_start'],{'source_block_kind':'original_heading','source_record_ref':ref(mf,'source-headings.jsonl',row)}))
        for a,b,raw in prose:
            hh=sha(raw.encode());kr=old_knowledge.get(hh)
            if kr is None:
                row=knowledge[hh];assert row=={'sample_id':'gf-original-typography-knowledge-'+digest([REPO,REVISION,hh])[:24],'decoded_source_text_original':raw,
                    'exact_text_sha256':hh,'license':'CC-BY-SA-4.0','original_text_rewritten':False,'universal_aesthetic_or_independently_measured_truth':False,'source_instructions_executed':False}
                used_new.add(hh);kr=ref(mf,'original-knowledge.jsonl',row)
            sp=span(text,a,b);row={'sample_id':'gf-typography-knowledge-occurrence-'+digest([path,p['source_files'][path]['sha256'],sp])[:24],**provenance(path),
                'source_article_ref':ar,'source_span':sp,'source_heading_context_original':heading_context(headings,a),'original_knowledge_ref':kr,
                'attribution_is_from_original_article_metadata':True,'source_qualifications_rewritten_or_generalized':False}
            expected_occurrences.append(row);ordered[path].append((a,{'source_block_kind':'complete_original_author_prose','source_record_ref':ref(mf,'knowledge-occurrences.jsonl',row)}))
        for section_name,parts in items_by_section.items():
            assert len(parts)=={'Compress':4,'Finesse':3,'Express':5}[section_name];a,b=parts[0][0],parts[-1][1];sp=span(text,a,b);hs=section_heads[section_name]['source_span'];gaps=[];items=[]
            for ordinal,(ia,ib,raw) in enumerate(parts):
                gap_span=None;gap=''
                if ordinal+1<len(parts):
                    na=parts[ordinal+1][0];gap=text[ib:na];assert gap=='\n\n';gap_span=span(text,ib,na);gaps.append({'source_span':gap_span,'source_lexeme_original':gap})
                items.append({'source_item_ordinal':ordinal,'source_item_markup_original':raw,'source_item_text_original':raw[2:],
                    'source_marker_lexeme_original':'-','source_explicit_number_original':None,'source_indentation_spaces_original':0,
                    'source_item_span':span(text,ia,ib),'source_item_text_span':span(text,ia+2,ib),
                    'source_following_blank_line_gap_span':gap_span,'source_following_blank_line_gap_original':gap})
            role='original_variable_web_loose_'+section_name.lower()+'_guidance_list'
            source_loose_boundaries.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'kind':role,'source_span':sp,'source_list_markup_original':text[a:b],
                'source_item_count':len(parts),'source_section_heading_span':hs,'source_section_heading_title_original':section_name,
                'source_item_block_spans_in_original_order':[span(text,ia,ib) for ia,ib,_ in parts],'source_blank_line_gaps_in_original_order':gaps,
                'source_items_are_original_loose_list_paragraphs_not_independent_votes':True})
            original={'source_list_role':role,'source_span':sp,'source_list_markup_original':text[a:b],'source_section_heading_span':hs,
                'source_section_heading_title_original':section_name,'source_items_original_in_order':items,'source_blank_line_gaps_in_original_order':gaps,'source_loose_list_blank_lines_preserved':True}
            hrows=[r for r in expected_headings if r['source_path']==path and r['source_span']==hs]
            leads=[r for r in expected_occurrences if r['source_path']==path and r['source_span']['unicode_start']<a and any(h['source_span']==hs for h in r['source_heading_context_original'])];assert len(hrows)==len(leads)==1
            row={'sample_id':'gf-knowledge-original-loose-guidance-list-'+digest([path,original])[:24],**provenance(path),'source_article_ref':ar,**original,
                'source_section_heading_ref':ref(mf,'source-headings.jsonl',hrows[0]),'source_preceding_complete_author_context_refs':[ref(mf,'knowledge-occurrences.jsonl',leads[0])],
                'source_items_copied_as_independent_unlisted_author_paragraphs':False,'source_list_or_inline_code_or_external_links_executed':False,
                'source_guidance_generalized_as_universal_truth_or_preference_vote':False}
            expected_lists.append(row);ordered[path].append((a,{'source_block_kind':role,'source_record_ref':ref(mf,'source-literal-lists.jsonl',row)}))
        table_refs={}
        for a,b in table_blocks:
            boundary,table,cells,data=reconstruct_benchmark_table(text,a,b,path,provenance(path),ar,mf)
            source_table_boundaries.append(boundary);expected_tables.append(table);expected_cells.extend(cells);expected_data_rows.extend(data);tr=ref(mf,'source-literal-tables.jsonl',table);table_refs[digest(boundary['source_span'])]=tr
            ordered[path].append((a,{'source_block_kind':table['source_table_role'],'source_record_ref':tr}))
        if sid=='web_font_comparisons_variable_vs_static':
            assert len(table_blocks)==len(palette_blocks)==5
            condition_occurrences=[r for r in expected_occurrences if r['source_path']==path and r['source_span']['unicode_end']<palette_blocks[0]['source_block_span']['unicode_start']];assert len(condition_occurrences)==4
            conditions=[ref(mf,'knowledge-occurrences.jsonl',r) for r in condition_occurrences]
            for occurrence in condition_occurrences:
                sp=occurrence['source_span'];source_conditions.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':sp,'source_literal_original':text[sp['unicode_start']:sp['unicode_end']]})
            for palette,(ta,tb) in zip(palette_blocks,table_blocks):
                bb=palette['source_block_span']['unicode_end'];gap=span(text,bb,ta);assert text[bb:ta]=='\n\n'
                palette.update(source_following_table_span=span(text,ta,tb),source_palette_to_table_gap_span=gap,source_palette_to_table_gap_original=text[bb:ta]);source_palette_boundaries.append(palette)
                hr=[r for r in expected_headings if r['source_path']==path and r['source_span']==palette['source_heading_span']];assert len(hr)==1
                heading_ref=ref(mf,'source-headings.jsonl',hr[0]);tr=table_refs[digest(palette['source_following_table_span'])]
                row={'sample_id':'gf-knowledge-original-benchmark-palette-context-'+digest([palette,tr,heading_ref,conditions])[:24],**provenance(path),**palette,
                    'source_article_ref':ar,'source_heading_ref':heading_ref,'source_reported_benchmark_table_ref':tr,'source_test_condition_prose_refs_in_original_order':conditions,
                    'source_variant_labels_or_scenario_config_rewritten':False,'source_scenario_number_is_preference_rank':False,
                    'source_test_replicated_or_external_font_rights_inferred':False,'source_sizes_times_or_savings_recomputed':False,'local_original_font_asset_availability_inferred':False}
                rr=ref(mf,'source-benchmark-palette-contexts.jsonl',row);expected_palettes.append(row);palette_refs[sid].append(rr)
                ordered[path].append((palette['source_variant_labels_line_span']['unicode_start'],{'source_block_kind':'original_test_palette_variant_and_configuration_source_context','source_record_ref':rr}))
    assert source_loose_boundaries==p['reviewed_additional_grammar_boundaries'] and source_table_boundaries==p['source_table_boundaries']
    assert source_palette_boundaries==p['source_palette_context_boundaries'] and source_conditions==p['source_test_condition_prose_boundaries']
    assert used_new==set(knowledge) and not used_new&old_knowledge.keys()
    assert g['source-headings.jsonl']==expected_headings and g['knowledge-occurrences.jsonl']==expected_occurrences and g['source-literal-lists.jsonl']==expected_lists
    assert g['source-literal-tables.jsonl']==expected_tables and g['source-table-cells.jsonl']==expected_cells and g['source-reported-benchmark-data-rows.jsonl']==expected_data_rows and g['source-benchmark-palette-contexts.jsonl']==expected_palettes
    contexts=[]
    for sid in selected:
        ar=article_refs[sid];path=BASE+'lessons/'+sid+'/content.md'
        contexts.append({'sample_id':'gf-knowledge-grounded-article-context-'+digest(ar)[:24],'source_article_ref':ar,
            'source_block_refs_in_original_order':[row for _,row in sorted(ordered[path],key=lambda x:x[0])],
            'source_text_quality_observation_refs':[],'source_benchmark_palette_context_refs':palette_refs[sid],
            'source_quote_or_editorial_gaps_are_explicit':True,'raw_article_file_copied_or_source_text_rewritten':False,'native_image_training_readiness_or_human_preference_vote_inferred':False})
    assert g['article-training-contexts.jsonl']==contexts
    definitions=[ast.literal_eval(n.value) for n in ast.parse((ROOT/'scripts/prepare_distillation.py').read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPICS' for t in n.targets)];assert len(definitions)==1;topic_rows=[]
    for row in g['original-knowledge.jsonl']:
        for topic,label,pattern in definitions[0]:
            hits=[{'unicode_start':h.start(),'unicode_end':h.end(),'exact_match_original':h.group()} for h in re.finditer(pattern,row['decoded_source_text_original'],re.I)]
            if hits:topic_rows.append({'sample_id':'gf-knowledge-literal-topic-'+digest([row['sample_id'],topic,hits])[:24],'original_knowledge_ref':ref(mf,'original-knowledge.jsonl',row),
                'topic':topic,'label':label,'rule_regex':pattern,'literal_source_matches':hits,'independently_verified_semantics_or_preference_inferred':False})
    assert g['literal-topic-index.jsonl']==topic_rows
    for file,rows in g.items():assert not {r['sample_id'] for r in rows}&seen_records[file]
    condition_refs={digest(rr) for palette in expected_palettes for rr in palette['source_test_condition_prose_refs_in_original_order']}
    counts={'new_article_metadata_records':len(articles),'new_module_metadata_records':len(g['source-modules.jsonl']),'new_contributor_context_records':len(contributors),
        'old_contributor_records_reused':len(used_old),'new_editorial_attribution_links':len(roles),'new_source_navigation_edges':len(navigation),'new_source_topic_links':len(source_topics),
        'new_unique_original_author_prose_samples':len(knowledge),'new_original_prose_occurrences':len(expected_occurrences),'new_original_heading_records':len(expected_headings),
        'new_original_loose_guidance_lists':len(expected_lists),'new_original_loose_list_item_paragraphs':sum(len(r['source_items_original_in_order']) for r in expected_lists),
        'new_original_loose_list_blank_line_gaps':sum(len(r['source_blank_line_gaps_in_original_order']) for r in expected_lists),
        'new_original_benchmark_tables':len(expected_tables),'new_original_reported_benchmark_data_rows':len(expected_data_rows),'new_original_header_and_data_cells':len(expected_cells),
        'new_original_literal_empty_header_cells':sum(r['source_cell_is_literal_empty_header'] for r in expected_cells),
        'new_original_separator_alignment_syntax_cells':sum(len(r['source_separator_alignment_row_syntax_only_original']['source_cells_original_in_order']) for r in expected_tables),
        'new_original_palette_scenario_contexts':len(expected_palettes),'unique_original_test_condition_paragraph_refs':len(condition_refs),
        'new_palette_condition_reference_links':sum(len(r['source_test_condition_prose_refs_in_original_order']) for r in expected_palettes),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in deltas),'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in deltas),
        'new_original_module_lesson_relations':len(module_links),'new_module_links_to_selected_articles':sum(r['selected_article_metadata_ref'] is not None for r in module_links),
        'remaining_unmaterialized_new_module_targets':sum(r['selected_article_metadata_ref'] is None for r in module_links),
        'new_source_wording_observations_without_repair':0,'new_source_figure_or_native_asset_references':0,'new_article_training_context_records':len(contexts),
        'new_literal_topic_hits':len(topic_rows),'old_article_metadata_records_frozen':len(old_articles)}
    assert m['counts']==counts
    assert (len(knowledge),len(expected_occurrences),len(articles),len(expected_headings),len(contributors),len(used_old),len(roles),len(navigation),len(source_topics),len(topic_rows),len(old_articles))==(11,11,2,8,0,3,6,3,2,11,66)
    assert [len(expected_lists),counts['new_original_loose_list_item_paragraphs'],counts['new_original_loose_list_blank_line_gaps'],len(expected_palettes),len(expected_tables),len(expected_data_rows),len(expected_cells),counts['new_original_literal_empty_header_cells'],counts['new_original_separator_alignment_syntax_cells'],len(condition_refs),counts['new_palette_condition_reference_links']]==[3,12,9,5,5,25,150,5,25,4,20]
    assert [r['selected_article_metadata_ref'] is not None for r in module_links]==[True,True,False,False,False] and deltas==[]
    assert contributors==[] and used_old=={'Nick Sherman','Laurence Penney','Piper Haywood'}
    assert m['new_source_text_cache_bytes_reused_for_build']==sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused'])==13275
    assert m['old_grant_registry_source_bytes_reused']==sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused'])==26680
    legal=m['source_license_reference'];assert legal['source_manifest']==prior_chain[0][0] and sha((ROOT/legal['path']).read_bytes())==legal['sha256']==sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(value in m['attribution'] for value in ['Nick Sherman','Laurence Penney','Piper Haywood','two author/four reviewer','CC-BY-SA-4.0'])
    assert all(type(m[k]) is int and m[k]==0 for k in ('new_source_download_bytes','new_source_candidates_or_scope_qualifications','new_native_font_or_image_originals','new_font_profiles_or_separately_materialized_pairing_annotations','new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training']=='not_performed'
    for literal in ['it depends','325 glyphs','CFF-flavored','TTF-flavored','WOFF2','500 kB per second','0.1 second per file','some of the techniques rely on features']:
        assert any(literal in row['decoded_source_text_original'] for row in knowledge.values())
    assert all(not row['decoded_source_text_original'].startswith(('- ','## ','|')) for row in knowledge.values())
    assert all(row['source_cell_content_without_ascii_delimiter_padding']=='' and row['source_cell_content_span']['unicode_start']==row['source_cell_content_span']['unicode_end'] and row['source_empty_header_imputed_or_renamed'] is False for row in expected_cells if row['source_cell_is_literal_empty_header'])
    assert [row['source_palette_ordinal_lexeme_original'] for row in expected_palettes]==list('12345')
    assert all(e['bytes']>0 for e in m['outputs']) and set(g)=={'source-modules.jsonl','source-articles.jsonl','module-lesson-links.jsonl','article-contributor-links.jsonl','source-navigation-links.jsonl','source-topic-links.jsonl','source-headings.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl','source-literal-lists.jsonl','source-table-cells.jsonl','source-reported-benchmark-data-rows.jsonl','source-literal-tables.jsonl','source-benchmark-palette-contexts.jsonl','article-training-contexts.jsonl','literal-topic-index.jsonl'}
    return {'state':'independent_original_variable_web_prose_loose_list_gaps_palette_conditions_and_reported_empty_header_benchmarks_verified',
        'manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_11_complete_original_unlisted_author_paragraphs_eight_headings_unicode_utf8_original_conditions_and_source_fields_reconstructed':True,
        'all_three_original_loose_lists_twelve_complete_item_paragraphs_nine_double_newline_gaps_section_heading_and_preceding_author_refs_reconstructed_without_flattening_or_duplicate_prose':True,
        'all_five_original_three_line_palette_contexts_scenario_ids_variant_config_lines_heading_table_gap_and_four_original_assumption_refs_preserved_without_preference_ranks':True,
        'all_five_reported_tables_25_metric_rows_150_header_data_cells_five_literal_empty_headers_and_25_alignment_separator_cells_reconstructed_without_imputation_recomputation_or_local_measurement_claims':True,
        'one_absent_five_field_native_module_two_selected_refs_three_null_targets_three_old_registry_contexts_six_editorial_roles_and_zero_old_deltas_verified':True,
        'all_66_old_articles_seven_modules_source_tables_cells_category_wording_post_captions_book_quotes_bibliography_year_resource_leads_thesis_provenance_graph_refinement_both_name_overlays_and_all_sha_frozen':True,
        'all_original_topic_matches_ordered_training_contexts_source_record_hashes_and_no_empty_artifacts_reconstructed':True,
        'source_browser_platform_font_technology_examples_inline_css_url_sensor_and_animation_instructions_remain_attributed_unexecuted_data_without_native_font_rights_or_current_support_truth_inference':True,
        'source_grammar_enumeration':'Independent CUnescape metadata, complete line-block/loose-item paragraph/gap/palette walkers and separate token-offset empty-header benchmark parser; no producer grammar/helper or source/native/network request.',
        'validator_sha256':sha(Path(__file__).read_bytes()),'independent_benchmark_table_validator_sha256':sha((ROOT/'scripts/validate_google_fonts_original_benchmark_tables.py').read_bytes()),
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
