#!/usr/bin/env python3
"""Independent original Syllabics source fields, unblanked headings, map groupings, bibliography, endnote and caption provenance."""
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
BASE = 'cc-by-sa/knowledge/modules/the_canadian_syllabics/'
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
        if tree['sha'] == '18e54d8d30b90081a6cfb4dc4e84803a02d6779a':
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
    assert native==['an_introduction_to_syllabics_typography','algonquian_syllabics','inuktut_syllabics','dene_syllabics','dakelh_carrier_syllabics'] and selected==native[:1]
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
                'selected_article_metadata_ref':article_refs.get(field['decoded_value_original']),'target_resolution_scope':'five_native_fields_one_selected_original_article_ref_four_unmaterialized_targets','unselected_article_body_materialized':False})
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
    assert selected==['an_introduction_to_syllabics_typography'] and len(roles)==3 and len(p['source_text_quality_observations'])==2 and not p['source_table_boundaries']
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
    assert p['maximum_source_text_file_bytes']==65536
    path=BASE+'lessons/'+selected[0]+'/content.md';text=source[path];ar=article_refs[selected[0]];blocks=line_blocks(text);events=Figures(text)
    group_start=text.index('## Syllabics groupings, as per map');endnote_start=text.index('## Endnotes');works_start=text.index('### Works sourced')
    hs=[];author=[];compounds=[];groupings=[];bibliography=[];block_holds=[];caption_holds=[];pending=None;tradition=None
    def boundary(a,b,kind,**kw):return {'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,b),'kind':kind,**kw}
    def add_heading(a,b,raw):
        match=re.fullmatch(r'(#{2,4}) ([^\r\n]+)',raw);assert match
        hs.append({'level':len(match[1]),'title_markup_original':match[2],'source_span':span(text,a,b)})
    for a,b in blocks:
        raw=text[a:b]
        if any(a<f['end'] and f['start']<b for f in events.figures):
            remaining=''.join(text[pos] for pos in range(a,b) if not any(f['start']<=pos<f['end'] for f in events.figures));assert not remaining.strip();continue
        if raw.startswith('#'):
            line=raw.splitlines(keepends=True)[0];head=line.rstrip('\r\n');end=a+len(head);add_heading(a,end,head)
            if head.startswith('#### '):tradition=span(text,a,end)
            if end<b:
                ba=a+len(line);assert text[end:ba]=='\n' and '\n' not in text[ba:b] and a<group_start
                compounds.append(boundary(a,b,'original_unblanked_heading_and_complete_following_author_paragraph',source_heading_span=span(text,a,end),source_heading_markup_original=head,source_gap_span=span(text,end,ba),source_gap_lexeme_original='\n',source_author_paragraph_span=span(text,ba,b)))
                author.append((ba,b,text[ba:b]))
        elif a>works_start:
            bibliography.append(boundary(a,b,'complete_original_works_sourced_paragraph_provenance_only',source_entry_text_original=raw,native_cited_work_rights_or_independent_work_identity_inferred=False))
        elif a>endnote_start:
            if raw.startswith('\\[1\\] Bill Jancewicz'):
                assert 'email correspondence with the author' in raw and 'Much more difficulty has been experienced' in raw;scope='complete_original_endnote_with_external_email_quotation_provenance_only'
            else:assert raw.startswith('The author owes much gratitude');scope='complete_original_source_acknowledgements_provenance_only_not_independent_people_or_votes'
            block_holds.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,b),'scope':scope,'source_instructions_executed':False})
        elif group_start<a<endnote_start:
            lines=raw.splitlines(keepends=True);same=not lines[0].startswith('- ')
            if same:
                label=lines[0].rstrip('\r\n');pending=(span(text,a,a+len(label)),label)
                if len(lines)==1:continue
                item_lines=lines[1:]
            else:item_lines=lines
            assert pending is not None and tradition is not None and all(line.startswith('- ') for line in item_lines)
            ls,label=pending
            groupings.append(boundary(a,b,'original_map_grouping_literal_list',source_tradition_heading_span=tradition,source_group_label_span=ls,source_group_label_original=label,source_lead_in_same_block=same,source_list_markup_original=raw,source_item_count=len(item_lines),source_item_line_lexemes_original=[v.rstrip('\r\n') for v in item_lines],source_grouping_is_original_layout_only_not_verified_ontology=True));pending=None
        else:
            assert not raw.lstrip(' \t').startswith(('<','>','|','[//]:','```','![','- ','* ')) and '![' not in raw;author.append((a,b,raw))
    assert pending is None and len(author)==32 and len(hs)==26 and len(compounds)==4 and len(groupings)==8 and len(bibliography)==18 and len(block_holds)==2
    assert [g['source_item_count'] for g in groupings]==[5,7,4,17,1,4,8,4]
    assert p['reviewed_additional_grammar_boundaries']==compounds+groupings and p['source_works_sourced_paragraph_boundaries']==bibliography
    original_figures=[]
    for f in events.figures:
        a,b=f['start'],f['end'];raw=text[a:b];opening=raw.index('![');bracket=raw.index('](',opening);close=raw.index(')',bracket+2);assert raw.count('![')==1
        aa,ab=a+opening+2,a+bracket;pa,pb=a+bracket+2,a+close;relative=text[pa:pb];assert re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:svg|png)',relative);caption=f['caption'];assert caption is not None
        original={'source_figure_span':span(text,a,b),'source_reference_syntax_original':'html_figure','image_path_original':relative,'image_path_source_span':span(text,pa,pb),'source_alt_text_original':text[aa:ab],'source_alt_span':span(text,aa,ab),'source_caption_text_original':text[caption[0]:caption[1]],'source_caption_span':span(text,caption[0],caption[1])};original_figures.append(original)
        if relative in ('images/article_01_figure_14_png.png','images/article_01_figure_20.svg'):
            attribution='Tamalik, Letter of support to the Unicode Technical Committee, 3 September 2020.' if relative.endswith('14_png.png') else 'Francois Prince, 2021';assert attribution in original['source_caption_text_original']
            caption_holds.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':original['source_caption_span'],'scope':'complete_inside_figure_external_letter_or_2021_text_attribution_caption_provenance_only','source_figure_span':original['source_figure_span'],'source_caption_text_original':original['source_caption_text_original'],'attribution_original':attribution,'native_letter_text_or_image_rights_inferred':False})
    assert len(original_figures)==23 and len(caption_holds)==2 and p['source_scope_holds_and_exclusions']==block_holds+caption_holds
    expected=collections.defaultdict(list);ordered=[]
    for file,rows in [('source-modules.jsonl',[expected_module]),('source-contributors.jsonl',contributors),('source-articles.jsonl',articles),('module-lesson-links.jsonl',module_links),('article-contributor-links.jsonl',roles),('source-navigation-links.jsonl',navigation),('source-topic-links.jsonl',source_topics)]:expected[file]=rows
    def add(file,row):expected[file].append(row);return ref(mf,file,row)
    hold_refs={}
    for h in block_holds+caption_holds:
        row={'sample_id':'gf-knowledge-source-hold-'+digest(h)[:24],**h,'source_text_copied_into_training_knowledge':False,'source_instructions_executed':False};rr=add('source-scope-holds.jsonl',row);hold_refs[digest(h)]=rr
        if h in block_holds:ordered.append((h['source_span']['unicode_start'],{'source_block_kind':h['scope'],'source_record_ref':rr}))
    heading_refs={}
    for h in hs:
        row={'sample_id':'gf-knowledge-heading-'+digest([path,p['source_files'][path]['sha256'],h])[:24],**provenance(path),'source_article_ref':ar,**h,'source_markup_rendered':False};rr=add('source-headings.jsonl',row);heading_refs[digest(h['source_span'])]=rr;ordered.append((h['source_span']['unicode_start'],{'source_block_kind':'original_heading','source_record_ref':rr}))
    knowledge_refs=dict(old_knowledge);occ_refs={}
    for a,b,raw in author:
        h=sha(raw.encode());assert h not in old_knowledge
        if h not in knowledge_refs:
            row={'sample_id':'gf-original-typography-knowledge-'+digest([REPO,REVISION,h])[:24],'decoded_source_text_original':raw,'exact_text_sha256':h,'license':'CC-BY-SA-4.0','original_text_rewritten':False,'universal_aesthetic_or_independently_measured_truth':False,'source_instructions_executed':False};knowledge_refs[h]=add('original-knowledge.jsonl',row)
        sp=span(text,a,b);row={'sample_id':'gf-typography-knowledge-occurrence-'+digest([path,p['source_files'][path]['sha256'],sp])[:24],**provenance(path),'source_article_ref':ar,'source_span':sp,'source_heading_context_original':heading_context(hs,a),'original_knowledge_ref':knowledge_refs[h],'attribution_is_from_original_article_metadata':True,'source_qualifications_rewritten_or_generalized':False};rr=add('knowledge-occurrences.jsonl',row);occ_refs[digest(sp)]=rr;ordered.append((a,{'source_block_kind':'complete_original_author_prose','source_record_ref':rr}))
    figure_refs={}
    for original in original_figures:
        position=original['source_figure_span']['unicode_start'];full=str(PurePosixPath(path).parent/original['image_path_original']);asset=assets.get(full);assert asset
        held=[h for h in caption_holds if h['source_span']==original['source_caption_span']];assert len(held)<=1
        row={'sample_id':'gf-knowledge-figure-reference-'+digest([REPO,REVISION,path,original])[:24],**provenance(path),'source_article_ref':ar,**original,'source_asset_path_in_repository':full,'source_heading_context_original':heading_context(hs,position),'upstream_git_tree_asset_metadata_only':{'git_blob_sha':asset['sha'],'publisher_size_bytes':asset['size']},'native_image_asset_bytes_available_or_checksum_verified':False,'source_alt_caption_independently_visually_verified':False,'source_asset_or_markup_executed':False,'native_font_permission_or_independent_design_inferred':False,'source_caption_is_external_provenance_held':bool(held),'source_external_caption_hold_ref':hold_refs[digest(held[0])] if held else None};rr=add('figure-source-associations.jsonl',row);figure_refs[original['image_path_original']]=rr;ordered.append((position,{'source_block_kind':'inert_html_figure_alt_and_caption','source_record_ref':rr}))
    for boundary in groupings:
        a,b=boundary['source_span']['unicode_start'],boundary['source_span']['unicode_end'];raw=text[a:b];lines=raw.splitlines(keepends=True);same=boundary['source_lead_in_same_block'];cursor=a+len(lines[0]) if same else a;item_lines=lines[1:] if same else lines;first_item=cursor;items=[]
        for ordinal,line in enumerate(item_lines):
            value=line.rstrip('\r\n');assert value.startswith('- ');items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[2:],'source_marker_lexeme_original':'-','source_item_span':span(text,cursor,cursor+len(value)),'source_item_text_span':span(text,cursor+2,cursor+len(value)),'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
        assert cursor==b;ls=boundary['source_group_label_span'];gap=text[ls['unicode_end']:first_item];assert gap==('\n' if same else '\n\n')
        original={'source_span':boundary['source_span'],'source_list_markup_original':raw,'source_list_role':'original_map_grouping_literal_list','source_tradition_heading_span':boundary['source_tradition_heading_span'],'source_group_label_span':ls,'source_group_label_original':boundary['source_group_label_original'],'source_lead_in_same_block':same,'source_lead_to_items_gap_span':span(text,ls['unicode_end'],first_item),'source_lead_to_items_gap_lexeme_original':gap,'source_items_original_in_order':items,'source_grouping_is_original_layout_only_not_verified_ontology':True,'source_names_or_characters_normalized_merged_reparented_or_transliterated':False}
        row={'sample_id':'gf-knowledge-original-map-grouping-'+digest([path,original])[:24],**provenance(path),'source_article_ref':ar,**original,'source_tradition_heading_ref':heading_refs[digest(boundary['source_tradition_heading_span'])],'source_list_or_external_links_executed':False,'source_community_membership_linguistic_correctness_or_preference_votes_inferred':False};rr=add('source-map-grouping-lists.jsonl',row);ordered.append((ls['unicode_start'],{'source_block_kind':'original_map_group_lead_and_literal_item_list','source_record_ref':rr}))
    works_refs={}
    for boundary in bibliography:
        row={'sample_id':'gf-knowledge-original-works-sourced-paragraph-'+digest(boundary)[:24],**boundary,'source_article_ref':ar,'source_reference_is_provenance_only_not_author_training_prose':True,'source_urls_or_cited_works_downloaded':False};rr=add('source-works-sourced-paragraphs.jsonl',row);works_refs[digest(boundary)]=rr;ordered.append((boundary['source_span']['unicode_start'],{'source_block_kind':'original_works_sourced_complete_paragraph_provenance_only','source_record_ref':rr}))
    caption_refs=[]
    for boundary in caption_holds:
        matches=[o for o in original_figures if o['source_figure_span']==boundary['source_figure_span'] and o['source_caption_span']==boundary['source_span']];assert len(matches)==1;fr=figure_refs[matches[0]['image_path_original']];hr=hold_refs[digest(boundary)]
        row={'sample_id':'gf-knowledge-original-syllabics-caption-provenance-'+digest([boundary,fr,hr])[:24],**boundary,'source_figure_ref':fr,'source_caption_hold_ref':hr,'source_caption_moved_outside_original_figure':False,'external_person_or_work_identity_independently_matched':False};caption_refs.append(add('source-caption-provenance-contexts.jsonl',row))
    compound_refs=[]
    for boundary in compounds:
        refs=[heading_refs[digest(boundary['source_heading_span'])],occ_refs[digest(boundary['source_author_paragraph_span'])]];row={'sample_id':'gf-knowledge-original-unblanked-heading-prose-'+digest([boundary,refs])[:24],**boundary,'source_heading_ref':refs[0],'source_complete_author_occurrence_ref':refs[1],'source_heading_or_prose_rewritten_dropped_duplicated_or_regenerated':False};compound_refs.append(add('source-unblanked-heading-prose-contexts.jsonl',row))
    footb=[(a,b,raw) for a,b,raw in author if '\\[1\\]' in raw];assert len(footb)==1;a,b,raw=footb[0];marker='\\[1\\]';ma=text.index(marker,a,b)
    fb={'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_author_paragraph_span':span(text,a,b),'source_marker_span':span(text,ma,ma+len(marker)),'source_marker_lexeme_original':marker,'source_endnote_hold_span':block_holds[0]['source_span'],'external_email_contacted_or_content_relabelled_as_author_training':False};assert p['source_escaped_endnote_context_boundaries']==[fb]
    refs=[occ_refs[digest(fb['source_author_paragraph_span'])],hold_refs[digest(block_holds[0])]];row={'sample_id':'gf-knowledge-original-escaped-endnote-context-'+digest([fb,refs])[:24],**fb,'source_author_occurrence_ref':refs[0],'source_external_endnote_hold_ref':refs[1],'source_endnote_text_promoted_into_author_prose_or_external_email_contacted':False};endnote_refs=[add('source-escaped-endnote-contexts.jsonl',row)]
    credit=[b for b in bibliography if b['source_entry_text_original'].startswith('Base of map vector artwork designed by [Freepik]')];assert len(credit)==1
    fr=figure_refs['images/article_01_figure_01_png.png'];cr=works_refs[digest(credit[0])];row={'sample_id':'gf-knowledge-original-map-artwork-credit-context-'+digest([fr,cr])[:24],'source_figure_ref':fr,'source_original_artwork_credit_paragraph_ref':cr,'source_credit_is_native_artwork_license_or_map_geography_verification':False,'source_credit_url_followed_or_map_downloaded':False};map_refs=[add('source-map-artwork-credit-contexts.jsonl',row)]
    def body(prefix):
        found=[(a,b,raw) for a,b,raw in author if raw.startswith(prefix)];assert len(found)==1;return found[0]
    def binding(a,b,raw,scope):assert text[a:b]==raw;return {'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,b),'source_literal_original':raw,'scope':scope}
    bs='complete_original_syllabics_author_prose_context'
    notes=[{'kind':'original_syllabics_fe_fo_fa_fi_and_ve_vi_vo_va_example_contexts_preserved_without_phonetic_or_codepoint_repair','source_values_repaired':False,'evidence_bindings':[binding(*body('Syllabics represent the phonetic structure'),bs),binding(*body('A syllabic is a full- or medium-height'),bs)]},{'kind':'original_syllabics_ten_fifteen_percent_shorter_and_of_cap_height_wording_preserved_without_numeric_unification','source_values_repaired':False,'evidence_bindings':[binding(*body('As in any type system,'),bs),binding(*body('While it was noted above'),bs)]}]
    fig=next(o for o in original_figures if o['image_path_original']=='images/article_01_figure_11.svg');sp=fig['source_caption_span'];notes[1]['evidence_bindings'].append(binding(sp['unicode_start'],sp['unicode_end'],fig['source_caption_text_original'],'original_syllabics_figure_caption_context'));assert p['source_text_quality_observations']==notes
    quality_refs=[]
    for note in notes:
        evidence=[]
        for b in note['evidence_bindings']:
            sp=b['source_span']
            if b['scope']==bs:rr=occ_refs[digest(sp)];kind='knowledge-occurrences'
            else:
                found=[o for o in original_figures if o['source_caption_span']==sp and o['source_caption_text_original']==b['source_literal_original']];assert len(found)==1;rr=figure_refs[found[0]['image_path_original']];kind='source_figure_caption_annotation_context'
            evidence.append({**b,'source_context_ref':rr,'source_context_kind':kind})
        row={'sample_id':'gf-knowledge-cross-context-wording-observation-'+digest([note,evidence])[:24],**note,'source_article_refs_in_original_evidence_order':[ar]*len(evidence),'distinct_source_article_refs_in_first_evidence_order':[ar],'source_field_evidence_refs':evidence,'interpretation_scope':'original_syllabics_example_and_percentage_wording_only_no_phonetic_numeric_or_visual_correctness_judgment','suggested_text_replacement':None,'source_values_or_contexts_unified_recomputed_or_rewritten':False,'native_font_linguistic_or_historical_truth_inferred':False};quality_refs.append(add('source-text-quality-observations.jsonl',row))
    row={'sample_id':'gf-knowledge-grounded-article-context-'+digest(ar)[:24],'source_article_ref':ar,'source_block_refs_in_original_order':[r for _,r in sorted(ordered,key=lambda x:x[0])],'source_text_quality_observation_refs':quality_refs,'source_caption_provenance_context_refs':caption_refs,'source_unblanked_heading_prose_context_refs':compound_refs,'source_escaped_endnote_context_refs':endnote_refs,'source_map_artwork_credit_context_refs':map_refs,'source_quote_or_editorial_gaps_are_explicit':True,'raw_article_file_copied_or_source_text_rewritten':False,'native_image_training_readiness_or_human_preference_vote_inferred':False};add('article-training-contexts.jsonl',row)
    definitions=[ast.literal_eval(n.value) for n in ast.parse((ROOT/'scripts/prepare_distillation.py').read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPICS' for t in n.targets)];assert len(definitions)==1
    for row in expected['original-knowledge.jsonl']:
        for topic,label,pattern in definitions[0]:
            hits=[{'unicode_start':h.start(),'unicode_end':h.end(),'exact_match_original':h.group()} for h in re.finditer(pattern,row['decoded_source_text_original'],re.I)]
            if hits:add('literal-topic-index.jsonl',{'sample_id':'gf-knowledge-literal-topic-'+digest([row['sample_id'],topic,hits])[:24],'original_knowledge_ref':ref(mf,'original-knowledge.jsonl',row),'topic':topic,'label':label,'rule_regex':pattern,'literal_source_matches':hits,'independently_verified_semantics_or_preference_inferred':False})
    assert set(g)=={k for k,v in expected.items() if v}
    for file,rows in expected.items():
        if rows:assert g[file]==rows,file
        assert not ({r['sample_id'] for r in rows}&seen_records[file]),'Do not emit an old accepted record again'
    assert len(contributors)==2 and {r['source_name_original'] for r in contributors}=={'Kevin King','Peter Biľak'} and used_old=={'Elliot Jay Stocks'}
    assert len(module_links)==5 and [r['selected_article_metadata_ref'] is not None for r in module_links]==[True,False,False,False,False]
    assert len(expected['original-knowledge.jsonl'])==len(expected['knowledge-occurrences.jsonl'])==32 and len(expected['literal-topic-index.jsonl'])==32
    assert sum(len(r['source_items_original_in_order']) for r in expected['source-map-grouping-lists.jsonl'])==50
    assert sum(r['source_lead_in_same_block'] for r in expected['source-map-grouping-lists.jsonl'])==2
    assert len({digest(r['source_tradition_heading_ref']) for r in expected['source-map-grouping-lists.jsonl']})==4
    assert any(item['source_item_text_original'].endswith('\u2003') for r in expected['source-map-grouping-lists.jsonl'] for item in r['source_items_original_in_order'])
    assert sum('Louise Perrault' in r['source_entry_text_original'] for r in expected['source-works-sourced-paragraphs.jsonl'])==2
    assert sum('catéchisme' in r['source_entry_text_original'] for r in expected['source-works-sourced-paragraphs.jsonl'] if r['source_entry_text_original'].startswith('Louise Perrault'))==1
    assert 'ᕓ=fe' in notes[0]['evidence_bindings'][0]['source_literal_original'] and 'ᕓ=ve' in notes[0]['evidence_bindings'][1]['source_literal_original']
    assert '10–15% shorter' in notes[1]['evidence_bindings'][0]['source_literal_original'] and '10–15% of the cap height' in notes[1]['evidence_bindings'][1]['source_literal_original']
    assert 'Indigeonus' in next(o['source_alt_text_original'] for o in original_figures if o['image_path_original']=='images/article_01_figure_22.svg')
    assert 'requirments' in text[block_holds[1]['source_span']['unicode_start']:block_holds[1]['source_span']['unicode_end']]
    assert '𑪴' in text and len(text.encode())==37232 and len(old_articles)==80
    assert m['new_source_text_cache_bytes_reused_for_build']==38572 and m['old_grant_registry_source_bytes_reused']==26680
    assert all(v in m['attribution'] for v in ['Kevin King','Elliot Jay Stocks','Peter Biľak','One original author','two reviewer','CC-BY-SA-4.0'])
    legal=m['source_license_reference'];assert legal['source_manifest']==prior_chain[0][0] and sha((ROOT/legal['path']).read_bytes())==legal['sha256']==sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(type(m[k]) is int and m[k]==0 for k in ('new_source_download_bytes','new_source_candidates_or_scope_qualifications','new_native_font_or_image_originals','new_font_profiles_or_separately_materialized_pairing_annotations','new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training']=='not_performed'
    counts={'new_article_metadata_records': 1, 'new_module_metadata_records': 1, 'new_contributor_context_records': 2, 'old_contributor_records_reused': 1, 'new_editorial_attribution_links': 3, 'new_source_navigation_edges': 1, 'new_source_topic_links': 2, 'new_unique_original_author_prose_samples': 32, 'new_original_prose_occurrences': 32, 'new_original_heading_records': 26, 'new_source_figure_metadata_associations': 23, 'new_source_caption_annotations': 23, 'new_inert_svg_source_paths': 20, 'new_inert_png_source_paths': 3, 'new_original_unblanked_heading_prose_contexts': 4, 'new_original_map_grouping_lists': 8, 'new_original_map_grouping_item_lines': 50, 'new_original_map_group_labels': 8, 'new_same_block_group_leads': 2, 'new_separate_group_leads': 6, 'new_original_map_tradition_heading_contexts': 4, 'new_complete_external_email_endnote_holds': 1, 'new_complete_acknowledgement_metadata_holds': 1, 'new_complete_inside_caption_external_provenance_holds': 2, 'new_original_works_sourced_provenance_paragraphs': 18, 'new_original_escaped_body_endnote_context_links': 1, 'new_source_caption_provenance_contexts': 2, 'new_map_artwork_credit_provenance_contexts': 1, 'new_source_wording_observations_without_repair': 2, 'new_exact_source_wording_evidence_bindings': 5, 'new_old_module_lesson_reference_resolutions': 0, 'new_old_navigation_reference_resolutions': 0, 'new_original_module_lesson_relations': 5, 'remaining_unmaterialized_existing_module_targets': 4, 'new_article_training_context_records': 1, 'new_literal_topic_hits': 32, 'old_article_metadata_records_frozen': 80}
    assert m['counts']==counts
    assert all(e['bytes']>0 for e in m['outputs'])
    return {'state':'independent_original_syllabics_unblanked_heading_groupings_endnote_works_caption_provenance_and_wording_verified','manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_32_complete_original_author_paragraphs_26_headings_four_unblanked_heading_single_newline_prose_contexts_source_fields_and_unicode_utf8_boundaries_reconstructed':True,
        'all_eight_original_map_grouping_lists_50_unmodified_item_lines_eight_labels_four_traditions_two_same_block_six_separate_leads_gaps_and_trailing_unicode_spaces_reconstructed_without_ontology_repair':True,
        'all_23_inert_svg_png_inside_captions_two_external_letter_text_caption_holds_and_exact_native_tree_metadata_verified_without_native_rights_or_visual_truth_inference':True,
        'complete_email_endnote_acknowledgement_18_ordered_unbulleted_works_paragraphs_escaped_body_endnote_marker_and_freepik_artwork_credit_provenance_refs_reconstructed_without_contact_or_native_grant_inference':True,
        'two_original_f_v_and_percentage_wording_notes_five_complete_typed_source_contexts_preserved_without_numeric_phonetic_or_visual_correctness_judgment':True,
        'one_absent_five_native_field_module_one_article_four_null_targets_two_new_one_old_registry_contexts_three_editorial_roles_and_all_80_old_articles_nine_modules_refinements_graphs_tables_post_captions_quoted_provenance_both_name_overlays_source_profile_script_output_sha_frozen':True,
        'all_original_ordered_training_contexts_source_references_and_hashes_literal_topic_indexes_and_no_empty_artifacts_reconstructed':True,
        'source_grammar_enumeration':'Independent line-block heading/body partition, original map range/lead/item/Unicode line walker, unbulleted bibliography/endnote classifier, HTMLParser figure/caption events and CUnescape metadata fields; no producer grammar/structure helper or source/native/network request.',
        'validator_sha256':sha(Path(__file__).read_bytes()),'source_network_calls':0,'new_native_fonts_images_videos_or_votes':0}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);result=validate(args.output);raw=(json.dumps(result,indent=2)+'\n').encode()
        if args.report.exists():assert args.report.read_bytes()==raw,'Preserve a different independent audit'
        else:args.report.write_bytes(raw)
        print(json.dumps(result))
