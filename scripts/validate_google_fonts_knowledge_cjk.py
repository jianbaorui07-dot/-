#!/usr/bin/env python3
"""Independent original CJK source/module/post-figure caption/book provenance and cross-context width/Tsume audit."""
import argparse
from html.parser import HTMLParser
import ast
import collections
import fcntl
import json
from pathlib import Path, PurePosixPath
import re

from validate_google_fonts_knowledge import fields, heading_context, line_blocks, ref
from validate_uswds_font_metadata import digest, frozen, sha, span

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REVISION = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'cc-by-sa/knowledge/modules/type_in_china_japan_and_korea/'
CONTRIBUTORS = 'cc-by-sa/knowledge/contributors.textproto'


from validate_google_fonts_knowledge_increment import chain


class CJKFigures(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=False);self.text=text;self.lines=[0];self.figures=[];self.outside_captions=[];self.current=None;self.caption=None
        for match in re.finditer('\n',text):self.lines.append(match.end())
        self.feed(text);self.close();assert self.current is None and self.caption is None
    def absolute(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        assert not attrs and tag in ('figure','figcaption')
        if tag=='figure':
            assert self.current is None and self.caption is None;self.current={'start':self.absolute(),'caption':None}
        else:
            assert self.caption is None;self.caption={'start':self.absolute(),'text_start':self.absolute()+len(self.get_starttag_text()),'inside':self.current is not None}
    def handle_endtag(self,tag):
        if tag=='figure':
            assert self.current is not None and self.caption is None;self.current['end']=self.absolute()+len('</figure>');self.figures.append(self.current);self.current=None
        else:
            assert tag=='figcaption' and self.caption is not None;c=self.caption;c['text_end']=self.absolute();c['end']=self.absolute()+len('</figcaption>')
            if c['inside']:
                assert self.current is not None and self.current['caption'] is None;self.current['caption']=[c['text_start'],c['text_end']]
            else:self.outside_captions.append(c)
            self.caption=None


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
        if tree['sha'] == 'af984ef320fe62d038e112649511fe921d57848b':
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
    assert not source[module_path].endswith('\n') and module_fields[-1]['source_field_span']['unicode_end']==len(source[module_path])
    selected = p['selected_lesson_ids_in_original_module_order']; native = [x['decoded_value_original'] for x in module_fields if x['source_field_original'] == 'lessons']
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    assert len(selected) == len(set(selected)) and set(selected) == available and not (set(selected) & old_articles.keys())
    assert len(native) == len(set(native)) == 6 and native==selected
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
                'selected_article_metadata_ref':article_refs[field['decoded_value_original']],'target_resolution_scope':'all_six_original_new_module_article_metadata_records_only','unselected_article_body_materialized':False})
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
    assert selected == ['type_classification_in_cjk_chinese', 'type_classification_in_cjk_japanese', 'type_classification_in_cjk_korean', 'cjk_typesetting_rules', 'japanese_typography_basics', 'the_evolution_of_hangeul_type_design']
    assert len(roles) == 24 and len(p['source_text_quality_observations'])==2 and not p['source_table_boundaries']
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
    assert g.get('prior-source-relation-resolutions.jsonl',[]) == deltas == []
    expected_hold_intervals=[];extra_boundaries=[];complete_holds=[];post_boundaries=[]
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];events=CJKFigures(text);assert '\r' not in text and all(f['caption'] is None for f in events.figures)
        for caption in events.outside_captions:
            a,b,ta,tb=caption['start'],caption['end'],caption['text_start'],caption['text_end'];prior=[f for f in events.figures if f['end']<a];assert prior
            figure=prior[-1];assert text[figure['end']:a]=='\n' and text[a:ta]=='<figcaption>' and text[tb:b]=='</figcaption>' and sid=='the_evolution_of_hangeul_type_design'
            original=text[ta:tb];external='Ahn Graphics 2014.' in original
            post_boundaries.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_preceding_figure_span':span(text,figure['start'],figure['end']),
                'source_gap_span':span(text,figure['end'],a),'source_gap_lexeme_original':'\n','source_post_figure_caption_markup_span':span(text,a,b),'source_caption_text_span':span(text,ta,tb),
                'source_caption_markup_original':text[a:b],'source_caption_text_original':original,'source_caption_status':'external_book_attribution_provenance_only_native_scan_rights_unverified' if external else 'original_post_figure_caption_kept_as_metadata_not_moved_inside_figure',
                'source_caption_moved_into_original_figure_or_dom_rendered':False})
            if external:
                sp=span(text,a,b);scope='original_external_book_attribution_post_figure_caption_provenance_only';expected_hold_intervals.append((path,sp,scope));complete_holds.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':sp,'scope':scope,'attribution_original':original})
    assert len(post_boundaries)==2 and len(expected_hold_intervals)==1 and not p['reviewed_additional_grammar_boundaries']
    assert p['source_post_figure_caption_boundaries']==post_boundaries and p['source_scope_holds_and_exclusions']==complete_holds
    ordered = collections.defaultdict(list); holds = []
    for h in p['source_scope_holds_and_exclusions']:
        assert h['source_file_sha256'] == p['source_files'][h['source_path']]['sha256']
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(h)[:24], **h, 'source_text_copied_into_training_knowledge': False, 'source_instructions_executed': False}
        holds.append(row)
    assert g['source-scope-holds.jsonl'] == holds
    knowledge = {row['exact_text_sha256']: row for row in g['original-knowledge.jsonl']}; assert len(knowledge) == len(g['original-knowledge.jsonl'])
    used_new = set(); expected_headings = []; expected_occurrences = []; expected_figures = []; expected_lists = []
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; ar = article_refs[sid]; events=CJKFigures(text);figure_events = events.figures
        excluded = [(f['start'],f['end']) for f in figure_events]+[(c['start'],c['end']) for c in events.outside_captions]
        prose = []; headings = []; lists = []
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
                item=line.rstrip('\r\n');marker='- ' if lead is not None else str(ordinal+1)+'. '
                assert item.startswith(marker) and item[len(marker):].strip()
                items.append({'source_item_ordinal':ordinal,'source_item_markup_original':item,'source_item_text_original':item[len(marker):],
                    'source_indentation_spaces_original':0,'source_marker_lexeme_original':marker[:-1],'source_explicit_number_original':None if lead is not None else str(ordinal+1),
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
    assert g['figure-source-associations.jsonl'] == expected_figures and g.get('source-literal-lists.jsonl',[]) == expected_lists == []
    assert not g.get('source-resource-lists.jsonl')
    post_rows=[];post_refs=collections.defaultdict(list)
    for boundary in post_boundaries:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0]
        matches=[r for r in expected_figures if r['source_path']==path and r['source_figure_span']==boundary['source_preceding_figure_span']];assert len(matches)==1 and matches[0]['source_caption_text_original'] is matches[0]['source_caption_span'] is None
        fr=ref(mf,'figure-source-associations.jsonl',matches[0]);hs=[r for r in holds if r['source_path']==path and r['source_span']==boundary['source_post_figure_caption_markup_span']];external=boundary['source_caption_status']=='external_book_attribution_provenance_only_native_scan_rights_unverified';assert len(hs)==int(external)
        hr=ref(mf,'source-scope-holds.jsonl',hs[0]) if hs else None
        row={'sample_id':'gf-knowledge-post-figure-caption-'+digest([boundary,fr,hr])[:24],**provenance(path),**boundary,'source_article_ref':article_refs[sid],
            'source_preceding_figure_ref':fr,'external_source_caption_hold_ref':hr,'original_inside_figure_caption_absence_preserved':True,'source_caption_copied_into_author_prose':False,'native_book_scan_font_or_image_rights_inferred':False}
        post_rows.append(row);rr=ref(mf,'source-post-figure-caption-contexts.jsonl',row);post_refs[sid].append(rr);ordered[path].append((boundary['source_post_figure_caption_markup_span']['unicode_start'],{'source_block_kind':boundary['source_caption_status'],'source_record_ref':rr}))
    assert g['source-post-figure-caption-contexts.jsonl']==post_rows
    quality_rows=[];quality_refs=collections.defaultdict(list)
    paragraph_text={}
    for occurrence in expected_occurrences:
        path=occurrence['source_path'];sp=occurrence['source_span'];paragraph_text[path,source[path][sp['unicode_start']:sp['unicode_end']]]=sp
    def body(path,prefix):
        found=[raw for pp,raw in paragraph_text if pp==path and raw.startswith(prefix)];assert len(found)==1;return found[0]
    def original_binding(path,value,scope):
        text=source[path];assert text.count(value)==1;a=text.index(value);return {'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,a+len(value)),'source_literal_original':value,'scope':scope}
    kr=BASE+'lessons/type_classification_in_cjk_korean/content.md';rules=BASE+'lessons/cjk_typesetting_rules/content.md';evolution=BASE+'lessons/the_evolution_of_hangeul_type_design/content.md';jp=BASE+'lessons/japanese_typography_basics/content.md';jmeta=BASE+'lessons/japanese_typography_basics/lesson.textproto'
    excerpt=next(f['decoded_value_original'] for f in article_fields['japanese_typography_basics'] if f['source_field_original']=='excerpt')
    notes=[{'kind':'original_korean_width_ranges_850_970_and_850_950_across_three_contexts_preserved_without_metric_unification','source_values_repaired':False,'evidence_bindings':[
        original_binding(kr,body(kr,'Modern sans serifs, or any sans serifs'),'complete_original_cjk_author_prose_context'),original_binding(rules,body(rules,'Latin fonts are mostly proportional'),'complete_original_cjk_author_prose_context'),original_binding(evolution,body(evolution,'In this past decade'),'complete_original_cjk_author_prose_context')]},
        {'kind':'original_japanese_excerpt_calls_tsume_kerning_system_while_body_distinguishes_tsume_kerning_tracking','source_values_repaired':False,'evidence_bindings':[
        original_binding(jmeta,excerpt,'original_cjk_metadata_excerpt_field_context'),original_binding(jp,body(jp,'Although Japanese fonts are designed full-width'),'complete_original_cjk_author_prose_context'),original_binding(jp,body(jp,'Tsume enables the font to tighten'),'complete_original_cjk_author_prose_context')]}]
    assert p['source_text_quality_observations']==notes
    for note in notes:
        evidence=[];article_sequence=[];distinct=[];source_ids=[]
        for binding in note['evidence_bindings']:
            path=binding['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];ar=article_refs[sid];sp=binding['source_span'];a,b=sp['unicode_start'],sp['unicode_end'];article_sequence.append(ar)
            if ar not in distinct:distinct.append(ar);source_ids.append(sid)
            if path.endswith('/lesson.textproto'):
                fs=[f for f in article_fields[sid] if f['source_field_original']=='excerpt' and f['source_value_span']['unicode_start']<=a<=b<=f['source_value_span']['unicode_end']];assert len(fs)==1
                evidence.append({**binding,'source_context_ref':ar,'source_context_kind':'original_article_metadata_excerpt','source_field_original':fs[0]})
            else:
                occurrences=[r for r in expected_occurrences if r['source_path']==path and r['source_span']==sp];assert len(occurrences)==1
                evidence.append({**binding,'source_context_ref':ref(mf,'knowledge-occurrences.jsonl',occurrences[0]),'source_context_kind':'knowledge-occurrences'})
        row={'sample_id':'gf-knowledge-cross-context-wording-observation-'+digest([note,evidence])[:24],**note,'source_article_refs_in_original_evidence_order':article_sequence,
            'distinct_source_article_refs_in_first_evidence_order':distinct,'source_field_evidence_refs':evidence,'interpretation_scope':'original_cross_context_wording_only_no_metric_unification_or_correctness_judgment',
            'suggested_text_replacement':None,'source_values_or_contexts_unified_recomputed_or_rewritten':False,'native_font_linguistic_or_historical_truth_inferred':False}
        quality_rows.append(row);rr=ref(mf,'source-text-quality-observations.jsonl',row)
        for sid in source_ids:quality_refs[sid].append(rr)
    assert g['source-text-quality-observations.jsonl']==quality_rows
    contexts = []
    for sid in selected:
        ar = article_refs[sid]; path = BASE + 'lessons/' + sid + '/content.md'
        contexts.append({'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])], 'source_text_quality_observation_refs': quality_refs[sid],
            'source_post_figure_caption_context_refs':post_refs[sid], 'source_quote_or_editorial_gaps_are_explicit': True, 'raw_article_file_copied_or_source_text_rewritten': False,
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
    counts = {'new_article_metadata_records': len(articles), 'new_module_metadata_records':1, 'new_contributor_context_records': len(contributors),
        'old_contributor_records_reused': len(used_old), 'new_editorial_attribution_links': len(roles), 'new_source_navigation_edges': len(navigation),
        'new_source_topic_links': len(source_topics), 'new_unique_original_author_prose_samples': len(knowledge), 'new_original_prose_occurrences': len(expected_occurrences),
        'new_original_heading_records': len(expected_headings), 'new_source_figure_metadata_associations': len(expected_figures),
        'new_source_caption_annotations': sum(r['source_caption_text_original'] is not None for r in expected_figures), 'new_external_book_post_caption_provenance_hold_records': len(holds),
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
        'new_separate_post_figure_caption_contexts':len(post_rows),
        'new_post_figure_original_caption_metadata':sum(r['external_source_caption_hold_ref'] is None for r in post_rows),
        'new_post_figure_external_book_attribution_contexts':sum(r['external_source_caption_hold_ref'] is not None for r in post_rows),
        'new_exact_source_wording_evidence_bindings':sum(len(r['source_field_evidence_refs']) for r in quality_rows),
        'new_cross_article_width_source_contexts':len(quality_rows[0]['distinct_source_article_refs_in_first_evidence_order']),
        'new_original_author_field_occurrences':sum(f['source_field_original']=='authors' for fields in article_fields.values() for f in fields),
        'new_article_records_without_original_reviewer_fields':sum(not any(f['source_field_original']=='reviewers' for f in fields) for fields in article_fields.values()),
        'new_source_wording_observations_without_repair': len(quality_rows),
        'new_article_training_context_records': len(contexts),
        'new_literal_topic_hits': len(topic_rows), 'old_article_metadata_records_frozen': len(old_articles)}
    assert m['counts']==counts
    assert (len(knowledge),len(expected_occurrences),len(expected_figures),len(expected_lists),len(used_old),len(contributors),len(deltas),len(module_links))==(57,57,35,0,0,4,0,6)
    assert len(expected_headings)==18 and all(r['source_caption_text_original'] is r['source_caption_span'] is None for r in expected_figures)
    assert len(post_rows)==2 and len(holds)==1 and counts['new_exact_source_wording_evidence_bindings']==6 and counts['new_cross_article_width_source_contexts']==3
    assert counts['new_post_figure_original_caption_metadata']==counts['new_post_figure_external_book_attribution_contexts']==1
    assert counts['new_source_literal_list_items']==counts['new_source_list_nested_item_lines']==counts['new_source_list_lead_lines']==counts['remaining_unmaterialized_existing_module_targets']==0
    assert counts['new_original_author_field_occurrences']==6 and counts['new_article_records_without_original_reviewer_fields']==0 and counts['old_article_metadata_records_frozen']==50
    assert {r['source_name_original'] for r in contributors}=={'Lisa Huang','Min-Young Kim','Minjoo Ham','Shoko Mugikura'}
    assert m['new_source_text_cache_bytes_reused_for_build']==sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused'])==30639
    assert m['old_grant_registry_source_bytes_reused']==sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused'])==26680
    legal=m['source_license_reference'];assert legal['source_manifest']==prior_chain[0][0]
    assert sha((ROOT/legal['path']).read_bytes())==legal['sha256']==sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(value in m['attribution'] for value in ['Lisa Huang','Min-Young Kim','Minjoo Ham','Shoko Mugikura','six original author','eighteen reviewer','CC-BY-SA-4.0'])
    assert all(type(m[k]) is int and m[k]==0 for k in ('new_source_download_bytes','new_source_candidates_or_scope_qualifications','new_native_font_or_image_originals','new_font_profiles_or_separately_materialized_pairing_annotations','new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training']=='not_performed'
    assert counts['new_inert_svg_source_paths']==34 and counts['new_inert_jpg_source_paths']==1
    assert not g.get('prior-source-relation-resolutions.jsonl') and not g.get('source-literal-lists.jsonl') and all(e['bytes']>0 for e in m['outputs'])
    assert all(not r['decoded_source_text_original'].lstrip().startswith(('![','- ','* ','```','> ','[//]:','| ','<figcaption>')) for r in knowledge.values())
    for literal in ['850–970','850–950','Yuanti (圆体) is a sub-group of Heiti','transfered','san serif','a concept of a baseline','no italics']:
        assert any(literal in r['decoded_source_text_original'] for r in knowledge.values())
    assert any(r['decoded_source_text_original'].startswith(' Please read') for r in knowledge.values()) and any(r['decoded_source_text_original'].endswith(' ') for r in knowledge.values())
    assert any(r['title_markup_original']=='Tsume and Proportional Metrics (palt) ' for r in expected_headings)
    assert any('Ahn Graphics 2014.' in r['source_caption_text_original'] and r['external_source_caption_hold_ref'] is not None and r['native_book_scan_font_or_image_rights_inferred'] is False for r in post_rows)
    assert all('Ahn Graphics 2014.' not in r['decoded_source_text_original'] and 'Gungseo font in Mac system' not in r['decoded_source_text_original'] for r in knowledge.values())
    assert len(quality_rows[0]['distinct_source_article_refs_in_first_evidence_order'])==3 and len(quality_rows[1]['distinct_source_article_refs_in_first_evidence_order'])==1
    assert set(g)=={'source-modules.jsonl','source-contributors.jsonl','source-articles.jsonl','module-lesson-links.jsonl','article-contributor-links.jsonl','source-navigation-links.jsonl','source-topic-links.jsonl','source-scope-holds.jsonl','source-headings.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl','figure-source-associations.jsonl','source-post-figure-caption-contexts.jsonl','source-text-quality-observations.jsonl','article-training-contexts.jsonl','literal-topic-index.jsonl'}
    return {'state':'independent_all_original_cjk_classification_layout_history_source_post_captions_book_provenance_and_cross_context_wording_verified',
        'manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_57_complete_original_source_paragraphs_cjk_scope_hierarchy_source_claims_unicode_utf8_and_leading_trailing_spaces_verified':True,
        'new_exact_six_field_module_without_terminating_newline_six_native_body_refs_four_original_registry_contexts_and_24_editorial_roles_reconstructed':True,
        'all_35_wrapped_svg_jpg_refs_preserve_zero_inside_figure_captions_and_native_asset_unavailability':True,
        'two_literal_post_figure_captions_one_newline_gaps_exact_preceding_figure_refs_and_external_book_provenance_hold_reconstructed_without_dom_relocation_or_author_prose_leak':True,
        'cross_article_850_970_and_two_850_950_source_contexts_and_tsume_metadata_body_distinctions_keep_all_six_exact_typed_bindings_without_unification_or_recomputation':True,
        'all_50_old_articles_four_modules_both_name_overlays_table_cell_feature_opinion_graph_refinement_license_script_and_output_sha_frozen':True,
        'zero_old_target_deltas_no_empty_artifacts_original_topic_indexes_training_context_order_and_all_source_reference_hashes_verified':True,
        'source_html_event_enumeration':'Independent HTMLParser figure and outside-caption events plus line interval coverage; no producer structure helper, native image, source URL or browser call.',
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
