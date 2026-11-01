#!/usr/bin/env python3
"""Independent remaining Syllabics source fields, exact old summary/citation references, whole endnotes and immutable module deltas."""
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
    assert len(matches)==1 and matches[0][0]==expected_module==p['parent_module_metadata_record'] and not g.get('source-modules.jsonl')
    mr=matches[0][1];assert mr==p['parent_module_metadata_ref'] and digest(expected_module)==p['parent_module_metadata_record_sha256']==fp['parent_module_metadata_record_sha256']
    assert source[module_path].endswith('\n') and module_fields[-1]['source_field_span']['unicode_end']==len(source[module_path])-1
    selected = p['selected_lesson_ids_in_original_module_order']; native = [x['decoded_value_original'] for x in module_fields if x['source_field_original'] == 'lessons']
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    assert len(selected) == len(set(selected)) and set(selected) == available and not (set(selected) & old_articles.keys())
    assert native==['an_introduction_to_syllabics_typography','algonquian_syllabics','inuktut_syllabics','dene_syllabics','dakelh_carrier_syllabics'] and selected==native[1:]
    assert set(native)=={path[len(BASE+'lessons/'):].split('/')[0] for path in assets if path.endswith('/lesson.textproto')} and native[0] in old_articles and not set(selected)&old_articles.keys()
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
    module_links=[];assert not g.get('module-lesson-links.jsonl')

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
    assert selected==['algonquian_syllabics','inuktut_syllabics','dene_syllabics','dakelh_carrier_syllabics'] and len(roles)==12 and not p['source_text_quality_observations'] and not p['source_table_boundaries']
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
    assert g['prior-source-relation-resolutions.jsonl']==deltas and len(deltas)==5
    assert collections.Counter(r['source_relation_kind'] for r in deltas)=={'module_lesson':4,'navigation':1}
    assert {r['original_target_lesson_id'] for r in deltas if r['source_relation_kind']=='module_lesson'}==set(selected)
    assert [r['original_target_lesson_id'] for r in deltas if r['source_relation_kind']=='navigation']==['algonquian_syllabics']
    assert not contributors and used_old=={'Kevin King','Elliot Jay Stocks','Peter Biľak'} and len(old_articles)==81
    old_works=collections.defaultdict(list)
    for row,rr in entries['source-works-sourced-paragraphs.jsonl']:old_works[row['source_entry_text_original']].append((row,rr))
    assert len(old_works)==18 and all(len(v)==1 for v in old_works.values())
    author=collections.defaultdict(list);heads=collections.defaultdict(list);figures=collections.defaultdict(list);compounds=[];works=[];holds=[];footnotes=[];maps=[]
    def provenance_boundary(path,a,b,kind,**kw):return {'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(source[path],a,b),'kind':kind,**kw}
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];events=Figures(text);blocks=line_blocks(text);endnote=text.index('## Endnotes');works_at=text.index('Works sourced');local_holds=[]
        for f in events.figures:
            a,b=f['start'],f['end'];raw=text[a:b];op=raw.index('![');br=raw.index('](',op);cl=raw.index(')',br+2);assert raw.count('![')==1;aa,ab=a+op+2,a+br;pa,pb=a+br+2,a+cl;relative=text[pa:pb];assert re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:svg|png)',relative);cap=f['caption'];assert cap is not None
            original={'source_figure_span':span(text,a,b),'source_reference_syntax_original':'html_figure','image_path_original':relative,'image_path_source_span':span(text,pa,pb),'source_alt_text_original':text[aa:ab],'source_alt_span':span(text,aa,ab),'source_caption_text_original':text[cap[0]:cap[1]],'source_caption_span':span(text,cap[0],cap[1])};figures[path].append(original)
            if relative.endswith('_png.png'):maps.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_figure_span':span(text,a,b),'source_relative_map_path_original':relative,'scope':'inert_original_map_with_separate_existing_freepik_credit_text_reference_no_native_grant_or_geography_inferred'})
        for a,b in blocks:
            raw=text[a:b]
            if any(a<f['end'] and f['start']<b for f in events.figures):
                remaining=''.join(text[pos] for pos in range(a,b) if not any(f['start']<=pos<f['end'] for f in events.figures));assert not remaining.strip();continue
            if raw.startswith('#'):
                first=raw.splitlines(keepends=True)[0];h=first.rstrip('\r\n');match=re.fullmatch(r'(#{2,3}) ([^\r\n]+)',h);assert match;he=a+len(h);heads[path].append({'level':len(match[1]),'title_markup_original':match[2],'source_span':span(text,a,he)})
                if he<b:
                    ba=a+len(first);assert text[he:ba]=='\n' and '\n' not in text[ba:b]
                    compounds.append(provenance_boundary(path,a,b,'original_unblanked_heading_and_complete_following_author_paragraph',source_heading_span=span(text,a,he),source_heading_markup_original=h,source_gap_span=span(text,he,ba),source_gap_lexeme_original='\n',source_author_paragraph_span=span(text,ba,b)));author[path].append((ba,b,text[ba:b]))
            elif a>works_at:
                match=old_works[raw];assert len(match)==1;oldrow,oldref=match[0]
                works.append(provenance_boundary(path,a,b,'original_works_sourced_exact_text_reference_occurrence',source_entry_exact_text_sha256=sha(raw.encode()),reuse_exact_existing_works_sourced_paragraph_ref=oldref,source_entry_is_provenance_only_not_author_prose=True))
            elif a>endnote:
                label='\\[1\\]' if raw.startswith('\\[1\\]') else '\\[2\\]' if raw.startswith('\\[2\\]') else None;prior=None
                if label is None:
                    assert raw.startswith('Dennis Cumberland and Francois Prince;') and local_holds;previous=local_holds[-1]['source_span'];assert text[previous['unicode_end']:a]=='\n\n'
                    prior={'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':previous,'source_gap_span':span(text,previous['unicode_end'],a),'source_gap_lexeme_original':'\n\n','scope':'original_adjacent_unnumbered_endnote_paragraph_context_only_not_a_merged_vote_or_identity'}
                hold={'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,b),'scope':'complete_original_external_email_pdf_or_interview_endnote_paragraph_provenance_only','source_endnote_label_lexeme_original':label,'source_prior_endnote_paragraph_context':prior,'external_contact_resource_download_or_actual_preference_vote_inferred':False};holds.append(hold);local_holds.append(hold)
            else:
                assert not raw.lstrip(' \t').startswith(('<','>','|','[//]:','```','![','- ','* '));author[path].append((a,b,raw))
        for a,b,raw in author[path]:
            for label in ['\\[1\\]','\\[2\\]']:
                if label not in raw:continue
                assert raw.count(label)==1;ma=text.index(label,a,b);target=[h for h in local_holds if h['source_endnote_label_lexeme_original']==label];assert len(target)==1
                footnotes.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_author_paragraph_span':span(text,a,b),'source_marker_span':span(text,ma,ma+len(label)),'source_marker_lexeme_original':label,'source_endnote_hold_span':target[0]['source_span'],'external_contact_or_endnote_promoted_into_author_training':False})
    assert len(compounds)==2 and len(works)==27 and len(holds)==5 and len(footnotes)==4 and len(maps)==2
    assert p['reviewed_additional_grammar_boundaries']==compounds and p['source_works_sourced_exact_reference_boundaries']==works and p['source_scope_holds_and_exclusions']==holds and p['source_escaped_endnote_context_boundaries']==footnotes and p['source_inert_map_credit_context_boundaries']==maps
    expected=collections.defaultdict(list);ordered=collections.defaultdict(list)
    for file,rows in [('source-articles.jsonl',articles),('article-contributor-links.jsonl',roles),('source-navigation-links.jsonl',navigation),('source-topic-links.jsonl',source_topics),('prior-source-relation-resolutions.jsonl',deltas)]:expected[file]=rows
    def add(file,row):expected[file].append(row);return ref(mf,file,row)
    hold_refs={}
    for h in holds:
        row={'sample_id':'gf-knowledge-source-hold-'+digest(h)[:24],**h,'source_text_copied_into_training_knowledge':False,'source_instructions_executed':False};rr=add('source-scope-holds.jsonl',row);hold_refs[digest(h)]=rr;ordered[h['source_path']].append((h['source_span']['unicode_start'],{'source_block_kind':h['scope'],'source_record_ref':rr}))
    h_refs={};occ_refs={};figure_refs={};knowledge_refs=dict(old_knowledge);reused_author=[]
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];ar=article_refs[sid]
        for h in heads[path]:
            row={'sample_id':'gf-knowledge-heading-'+digest([path,p['source_files'][path]['sha256'],h])[:24],**provenance(path),'source_article_ref':ar,**h,'source_markup_rendered':False};rr=add('source-headings.jsonl',row);h_refs[path,digest(h['source_span'])]=rr;ordered[path].append((h['source_span']['unicode_start'],{'source_block_kind':'original_heading','source_record_ref':rr}))
        for a,b,raw in author[path]:
            h=sha(raw.encode());sp=span(text,a,b)
            if h not in knowledge_refs:
                row={'sample_id':'gf-original-typography-knowledge-'+digest([REPO,REVISION,h])[:24],'decoded_source_text_original':raw,'exact_text_sha256':h,'license':'CC-BY-SA-4.0','original_text_rewritten':False,'universal_aesthetic_or_independently_measured_truth':False,'source_instructions_executed':False};knowledge_refs[h]=add('original-knowledge.jsonl',row)
            kr=knowledge_refs[h]
            if h in old_knowledge:reused_author.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':sp,'exact_text_sha256':h,'existing_original_knowledge_ref':kr})
            row={'sample_id':'gf-typography-knowledge-occurrence-'+digest([path,p['source_files'][path]['sha256'],sp])[:24],**provenance(path),'source_article_ref':ar,'source_span':sp,'source_heading_context_original':heading_context(heads[path],a),'original_knowledge_ref':kr,'attribution_is_from_original_article_metadata':True,'source_qualifications_rewritten_or_generalized':False};rr=add('knowledge-occurrences.jsonl',row);occ_refs[path,digest(sp)]=rr;ordered[path].append((a,{'source_block_kind':'complete_original_author_prose','source_record_ref':rr}))
        for original in figures[path]:
            pos=original['source_figure_span']['unicode_start'];full=str(PurePosixPath(path).parent/original['image_path_original']);asset=assets.get(full);assert asset
            row={'sample_id':'gf-knowledge-figure-reference-'+digest([REPO,REVISION,path,original])[:24],**provenance(path),'source_article_ref':ar,**original,'source_asset_path_in_repository':full,'source_heading_context_original':heading_context(heads[path],pos),'upstream_git_tree_asset_metadata_only':{'git_blob_sha':asset['sha'],'publisher_size_bytes':asset['size']},'native_image_asset_bytes_available_or_checksum_verified':False,'source_alt_caption_independently_visually_verified':False,'source_asset_or_markup_executed':False,'native_font_permission_or_independent_design_inferred':False};rr=add('figure-source-associations.jsonl',row);figure_refs[path,original['image_path_original']]=rr;ordered[path].append((pos,{'source_block_kind':'inert_html_figure_alt_and_caption','source_record_ref':rr}))
    assert reused_author==p['source_reused_original_author_prose_boundaries'] and len(reused_author)==4 and len({r['exact_text_sha256'] for r in reused_author})==1
    assert all(source[r['source_path']][r['source_span']['unicode_start']:r['source_span']['unicode_end']].startswith('The typography of the Syllabics may lack') for r in reused_author)
    works_refs={};works_by_path=collections.defaultdict(list);compound_refs=collections.defaultdict(list);endnote_refs=collections.defaultdict(list);unnumbered_refs=collections.defaultdict(list);map_refs=collections.defaultdict(list)
    for boundary in works:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];row={'sample_id':'gf-knowledge-original-citation-reference-occurrence-'+digest(boundary)[:24],**boundary,'source_article_ref':article_refs[sid],'original_citation_text_reused_without_fuzzy_work_identity_matching':True,'cited_work_downloaded_or_native_grant_inferred':False,'source_reference_paragraph_promoted_to_author_training':False};rr=add('source-works-sourced-reference-occurrences.jsonl',row);works_refs[digest(boundary)]=rr;works_by_path[path].append((boundary,rr));ordered[path].append((boundary['source_span']['unicode_start'],{'source_block_kind':'original_works_sourced_exact_existing_text_reference_occurrence','source_record_ref':rr}))
    for boundary in compounds:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];refs=[h_refs[path,digest(boundary['source_heading_span'])],occ_refs[path,digest(boundary['source_author_paragraph_span'])]];row={'sample_id':'gf-knowledge-original-unblanked-heading-prose-'+digest([boundary,refs])[:24],**boundary,'source_heading_ref':refs[0],'source_complete_author_occurrence_ref':refs[1],'source_heading_or_prose_rewritten_dropped_duplicated_or_regenerated':False};compound_refs[sid].append(add('source-unblanked-heading-prose-contexts.jsonl',row))
    for boundary in footnotes:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];target=[h for h in holds if h['source_path']==path and h['source_span']==boundary['source_endnote_hold_span'] and h['source_endnote_label_lexeme_original']==boundary['source_marker_lexeme_original']];assert len(target)==1;refs=[occ_refs[path,digest(boundary['source_author_paragraph_span'])],hold_refs[digest(target[0])]]
        row={'sample_id':'gf-knowledge-original-escaped-local-endnote-context-'+digest([boundary,refs])[:24],**boundary,'source_author_occurrence_ref':refs[0],'source_external_endnote_hold_ref':refs[1],'source_endnote_text_copied_into_author_prose_or_source_contacted':False};endnote_refs[sid].append(add('source-escaped-endnote-contexts.jsonl',row))
    for hold in holds:
        prior=hold['source_prior_endnote_paragraph_context']
        if prior is None:continue
        path=hold['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];previous=[h for h in holds if h['source_path']==path and h['source_span']==prior['source_span']];assert len(previous)==1;refs=[hold_refs[digest(previous[0])],hold_refs[digest(hold)]]
        row={'sample_id':'gf-knowledge-original-unnumbered-endnote-context-'+digest([hold,prior,refs])[:24],'source_prior_endnote_context_original':prior,'source_prior_labelled_endnote_hold_ref':refs[0],'source_unnumbered_endnote_hold_ref':refs[1],'original_unnumbered_paragraph_relabelled_merged_or_attributed_to_independent_voter':False};unnumbered_refs[sid].append(add('source-unnumbered-endnote-contexts.jsonl',row))
    for boundary in maps:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];text=source[path];credits=[(b,rr) for b,rr in works_by_path[path] if text[b['source_span']['unicode_start']:b['source_span']['unicode_end']].startswith('Base of map vector artwork designed by [Freepik]')];assert len(credits)==1;fr=figure_refs[path,boundary['source_relative_map_path_original']];credit,cr=credits[0];oldref=credit['reuse_exact_existing_works_sourced_paragraph_ref']
        row={'sample_id':'gf-knowledge-original-local-map-credit-context-'+digest([boundary,fr,cr,oldref])[:24],**boundary,'source_figure_ref':fr,'source_original_artwork_credit_occurrence_ref':cr,'source_existing_artwork_credit_text_ref':oldref,'source_credit_is_native_artwork_license_or_map_geography_verification':False,'source_credit_url_followed_or_map_downloaded':False};map_refs[sid].append(add('source-map-artwork-credit-contexts.jsonl',row))
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';ar=article_refs[sid]
        row={'sample_id':'gf-knowledge-grounded-article-context-'+digest(ar)[:24],'source_article_ref':ar,'source_block_refs_in_original_order':[r for _,r in sorted(ordered[path],key=lambda x:x[0])],'source_text_quality_observation_refs':[],'source_works_sourced_reference_occurrence_refs':[e[1] for e in works_by_path[path]],'source_unblanked_heading_prose_context_refs':compound_refs[sid],'source_escaped_endnote_context_refs':endnote_refs[sid],'source_unnumbered_endnote_context_refs':unnumbered_refs[sid],'source_map_artwork_credit_context_refs':map_refs[sid],'source_quote_or_editorial_gaps_are_explicit':True,'raw_article_file_copied_or_source_text_rewritten':False,'native_image_training_readiness_or_human_preference_vote_inferred':False};add('article-training-contexts.jsonl',row)
    definitions=[ast.literal_eval(n.value) for n in ast.parse((ROOT/'scripts/prepare_distillation.py').read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPICS' for t in n.targets)];assert len(definitions)==1
    for row in expected['original-knowledge.jsonl']:
        for topic,label,pattern in definitions[0]:
            hits=[{'unicode_start':h.start(),'unicode_end':h.end(),'exact_match_original':h.group()} for h in re.finditer(pattern,row['decoded_source_text_original'],re.I)]
            if hits:add('literal-topic-index.jsonl',{'sample_id':'gf-knowledge-literal-topic-'+digest([row['sample_id'],topic,hits])[:24],'original_knowledge_ref':ref(mf,'original-knowledge.jsonl',row),'topic':topic,'label':label,'rule_regex':pattern,'literal_source_matches':hits,'independently_verified_semantics_or_preference_inferred':False})
    assert set(g)=={k for k,rows in expected.items() if rows}
    for file,rows in expected.items():
        if rows:assert g[file]==rows,file
        assert not ({r['sample_id'] for r in rows}&seen_records[file]),'Do not re-emit an accepted original source/context record'
    assert len(expected['original-knowledge.jsonl'])==32 and len(expected['knowledge-occurrences.jsonl'])==36 and len(expected['literal-topic-index.jsonl'])==18
    assert sum(len(rows) for rows in heads.values())==23 and sum(len(rows) for rows in figures.values())==14
    assert sum(o['image_path_original'].endswith('.svg') for rows in figures.values() for o in rows)==12
    assert len({digest(b['reuse_exact_existing_works_sourced_paragraph_ref']) for b in works})==18
    assert not g.get('source-works-sourced-paragraphs.jsonl') and not g.get('source-contributors.jsonl') and not g.get('source-modules.jsonl') and not g.get('module-lesson-links.jsonl') and not g.get('source-text-quality-observations.jsonl')
    assert len(expected['source-unnumbered-endnote-contexts.jsonl'])==1 and len(expected['source-map-artwork-credit-contexts.jsonl'])==2
    alg=BASE+'lessons/algonquian_syllabics/content.md';inu=BASE+'lessons/inuktut_syllabics/content.md';dene=BASE+'lessons/dene_syllabics/content.md';dak=BASE+'lessons/dakelh_carrier_syllabics/content.md'
    assert any(raw.startswith('\u200b'*4) for a,b,raw in author[alg]) and any(raw.startswith('\u200b'*2) for a,b,raw in author[inu])
    assert [h['title_markup_original'] for h in heads[dene] if h['title_markup_original'].startswith('Endnotes')]==['Endnotes:','Endnotes']
    assert any('syllabic_variation.pdf )' in source[h['source_path']][h['source_span']['unicode_start']:h['source_span']['unicode_end']] for h in holds)
    assert any('might of also made errors' in source[h['source_path']][h['source_span']['unicode_start']:h['source_span']['unicode_end']] for h in holds)
    assert any('Comparision' in o['source_alt_text_original'] for o in figures[dak])
    assert any('Google’s Noto Sans Canadian Aboriginal Syllabics' in o['source_caption_text_original'] and 'November Syllabics' in o['source_caption_text_original'] for o in figures[dak])
    assert all('The typography of the Syllabics may lack' not in row['decoded_source_text_original'] for row in expected['original-knowledge.jsonl'])
    assert m['new_source_text_cache_bytes_reused_for_build']==35624 and m['old_grant_registry_module_source_bytes_reused']==27452
    assert all(v in m['attribution'] for v in ['Kevin King','Elliot Jay Stocks','Peter Biľak','Four original author','eight reviewer','CC-BY-SA-4.0'])
    legal=m['source_license_reference'];assert legal['source_manifest']==prior_chain[0][0] and sha((ROOT/legal['path']).read_bytes())==legal['sha256']==sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(type(m[k]) is int and m[k]==0 for k in ('new_source_download_bytes','new_source_candidates_or_scope_qualifications','new_native_font_or_image_originals','new_font_profiles_or_separately_materialized_pairing_annotations','new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training']=='not_performed'
    counts={'new_article_metadata_records':4,'new_module_metadata_records':0,'new_contributor_context_records':0,'old_contributor_records_reused':3,'new_editorial_attribution_links':12,'new_source_navigation_edges':7,'new_source_topic_links':8,'new_unique_original_author_prose_samples':32,'new_original_prose_occurrences':36,'new_occurrences_reusing_prior_original_knowledge':4,'new_original_heading_records':23,'new_source_figure_metadata_associations':14,'new_source_caption_annotations':14,'new_inert_svg_source_paths':12,'new_inert_png_source_paths':2,'new_original_unblanked_heading_prose_contexts':2,'new_complete_external_endnote_paragraph_holds':5,'new_original_unnumbered_endnote_contexts':1,'new_original_escaped_body_endnote_context_links':4,'new_original_works_sourced_reference_occurrences':27,'new_unique_works_sourced_texts':0,'old_works_sourced_paragraph_records_reused':18,'new_map_artwork_credit_provenance_contexts':2,'new_old_module_lesson_reference_resolutions':4,'new_old_navigation_reference_resolutions':1,'new_original_module_lesson_relations':0,'remaining_unmaterialized_existing_module_targets':0,'new_article_training_context_records':4,'new_literal_topic_hits':18,'old_article_metadata_records_frozen':81}
    assert m['counts']==counts and all(e['bytes']>0 for e in m['outputs'])
    return {'state':'independent_all_remaining_local_syllabics_exact_summary_citation_reuse_endnote_map_contexts_and_immutable_targets_verified','manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_32_novel_original_author_texts_36_new_occurrences_and_four_exact_existing_summary_refs_23_headings_two_unblanked_heading_single_newline_prose_contexts_original_fields_unicode_utf8_and_leading_invisible_characters_reconstructed':True,
        'all_27_source_bibliography_reference_occurrences_reuse_18_exact_old_record_refs_and_original_text_sha_without_cited_text_regeneration_accent_dedup_or_external_work_identity_matching':True,
        'five_complete_external_email_pdf_interview_endnote_paragraphs_four_escaped_markers_and_one_separate_labelled_gap_unnumbered_context_preserved_without_number_speaker_or_preference_vote_invention':True,
        'all_14_inert_svg_png_figures_original_captions_tree_metadata_two_map_own_credit_occurrence_and_old_freepik_credit_refs_reconstructed_without_native_grant_geography_glyph_rendering_or_visual_truth_inference':True,
        'exact_old_five_field_module_four_module_one_navigation_immutable_deltas_three_reused_registry_contexts_twelve_editorial_fields_and_all_81_old_articles_ten_modules_refinements_graphs_tables_groupings_provenance_both_name_overlays_source_profile_script_output_sha_frozen':True,
        'all_original_ordered_training_contexts_topic_indexes_references_hashes_and_absence_of_duplicate_or_empty_artifacts_reconstructed':True,
        'source_grammar_enumeration':'Independent complete line-block/heading/body/endnote/footer classification, exact old citation text/ref lookup, HTMLParser figure/caption events, literal marker/adjacent context walker and CUnescape metadata fields; no producer grammar/structure helper or source/native/network request.',
        'validator_sha256':sha(Path(__file__).read_bytes()),'source_network_calls':0,'new_native_fonts_images_videos_or_votes':0}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);result=validate(args.output);raw=(json.dumps(result,indent=2)+'\n').encode()
        if args.report.exists():assert args.report.read_bytes()==raw,'Preserve a different existing independent audit'
        else:args.report.write_bytes(raw)
        print(json.dumps(result))
