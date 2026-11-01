#!/usr/bin/env python3
"""Independent remaining variable-web GIF/SVG/post-caption/loose-question/dated-context and immutable graph audit."""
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


class LayoutFigures(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=False);self.text=text;self.lines=[0];self.figures=[];self.outside=[];self.current=None;self.caption=None;self.link=False
        for match in re.finditer('\n',text):self.lines.append(match.end())
        self.feed(text);self.close();assert self.current is None and self.caption is None and not self.link
    def absolute(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        if tag=='figure':
            assert not attrs and self.current is None and self.caption is None and not self.link;self.current={'start':self.absolute(),'caption':None}
        elif tag=='figcaption':
            assert not attrs and self.caption is None and not self.link;self.caption={'start':self.absolute(),'text_start':self.absolute()+len(self.get_starttag_text()),'inside':self.current is not None}
        else:
            assert tag=='a' and self.caption is not None and not self.link and len(attrs)==1 and attrs[0][0]=='href';self.link=True
    def handle_endtag(self,tag):
        if tag=='a':assert self.caption is not None and self.link;self.link=False
        elif tag=='figcaption':
            assert self.caption is not None and not self.link;c=self.caption;c['text_end']=self.absolute();c['end']=self.absolute()+len('</figcaption>')
            if c['inside']:
                assert self.current is not None and self.current['caption'] is None;self.current['caption']=[c['text_start'],c['text_end']]
            else:self.outside.append(c)
            self.caption=None
        else:
            assert tag=='figure' and self.current is not None and self.caption is None and not self.link;self.current['end']=self.absolute()+len('</figure>');self.figures.append(self.current);self.current=None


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
    assert len(matches)==1 and matches[0][0]==expected_module==p['parent_module_metadata_record']
    mr=matches[0][1];assert mr==p['parent_module_metadata_ref'] and digest(expected_module)==p['parent_module_metadata_record_sha256']==fp['parent_module_metadata_record_sha256']
    assert not g.get('source-modules.jsonl')
    assert source[module_path].endswith('\n') and module_fields[-1]['source_field_span']['unicode_end']==len(source[module_path])-1
    selected = p['selected_lesson_ids_in_original_module_order']; native = [x['decoded_value_original'] for x in module_fields if x['source_field_original'] == 'lessons']
    available = {path[len(BASE + 'lessons/'):].split('/')[0] for path in source if path.startswith(BASE + 'lessons/') and path.endswith('/lesson.textproto')}
    assert len(selected) == len(set(selected)) and set(selected) == available and not (set(selected) & old_articles.keys())
    assert native==['variable_fonts_are_here','web_font_comparisons_variable_vs_static','optimizing_typographic_space_with_variable_fonts','interactive_animations_with_variable_fonts','factors_that_influence_the_efficiency_of_variable_web_fonts'] and selected==native[2:]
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
    assert selected==['optimizing_typographic_space_with_variable_fonts','interactive_animations_with_variable_fonts','factors_that_influence_the_efficiency_of_variable_web_fonts']
    assert len(roles)==9 and not p['source_text_quality_observations'] and not p['source_table_boundaries'] and len(p['source_post_figure_caption_boundaries'])==len(p['source_dated_context_boundaries'])==1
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
    ordered=collections.defaultdict(list);knowledge={r['exact_text_sha256']:r for r in g['original-knowledge.jsonl']};assert len(knowledge)==len(g['original-knowledge.jsonl'])
    used_new=set();expected_headings=[];expected_occurrences=[];expected_figures=[];expected_lists=[];source_post=[];source_loose=[];dated_boundaries=[]
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];ar=article_refs[sid];assert '\r' not in text and '```' not in text;events=LayoutFigures(text);figures=events.figures
        for caption in events.outside:
            a,b,ta,tb=caption['start'],caption['end'],caption['text_start'],caption['text_end'];preceding=[f for f in figures if f['end']<a];assert preceding;figure=preceding[-1]
            assert text[figure['end']:a]=='\n' and text[a:ta]=='<figcaption>' and text[tb:b]=='</figcaption>' and figure['caption'] is None
            source_post.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_preceding_figure_span':span(text,figure['start'],figure['end']),
                'source_gap_span':span(text,figure['end'],a),'source_gap_lexeme_original':'\n','source_post_figure_caption_markup_span':span(text,a,b),
                'source_caption_text_span':span(text,ta,tb),'source_caption_markup_original':text[a:b],'source_caption_text_original':text[ta:tb],
                'source_caption_status':'original_post_figure_caption_kept_as_metadata_not_moved_inside_figure','source_caption_moved_into_original_figure_or_dom_rendered':False})
        structural=[(f['start'],f['end']) for f in figures]+[(c['start'],c['end']) for c in events.outside];prose=[];headings=[];items=[]
        for a,b in line_blocks(text):
            raw=text[a:b]
            if any(a<hi and lo<b for lo,hi in structural):
                cursor=a
                for lo,hi in sorted(structural):
                    if hi<=cursor or lo>=b:continue
                    assert not text[cursor:max(cursor,lo)].strip();cursor=max(cursor,min(b,hi))
                assert not text[cursor:b].strip();continue
            match=re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)',raw)
            if match:headings.append({'level':len(match[1]),'title_markup_original':match[2],'source_span':span(text,a,b)})
            elif raw.startswith('- '):assert sid=='factors_that_influence_the_efficiency_of_variable_web_fonts' and raw.startswith('- **') and '\n' not in raw;items.append((a,b,raw))
            else:
                assert not raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) and not re.match(r'(?:[0-9]+\. |[-*] )',raw)
                prose.append((a,b,raw))
                if raw.startswith('(As of October 2022,'):
                    dated_boundaries.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,b),'source_literal_original':raw,'scope':'complete_original_dated_october_2022_css_support_context_not_current_capability_verification'})
        for h in headings:
            row={'sample_id':'gf-knowledge-heading-'+digest([path,p['source_files'][path]['sha256'],h])[:24],**provenance(path),'source_article_ref':ar,**h,'source_markup_rendered':False}
            expected_headings.append(row);ordered[path].append((h['source_span']['unicode_start'],{'source_block_kind':'original_heading','source_record_ref':ref(mf,'source-headings.jsonl',row)}))
        for a,b,raw in prose:
            hh=sha(raw.encode());kr=old_knowledge.get(hh)
            if kr is None:
                row=knowledge[hh];assert row=={'sample_id':'gf-original-typography-knowledge-'+digest([REPO,REVISION,hh])[:24],'decoded_source_text_original':raw,
                    'exact_text_sha256':hh,'license':'CC-BY-SA-4.0','original_text_rewritten':False,'universal_aesthetic_or_independently_measured_truth':False,'source_instructions_executed':False}
                used_new.add(hh);kr=ref(mf,'original-knowledge.jsonl',row)
            sp=span(text,a,b);row={'sample_id':'gf-typography-knowledge-occurrence-'+digest([path,p['source_files'][path]['sha256'],sp])[:24],**provenance(path),'source_article_ref':ar,
                'source_span':sp,'source_heading_context_original':heading_context(headings,a),'original_knowledge_ref':kr,
                'attribution_is_from_original_article_metadata':True,'source_qualifications_rewritten_or_generalized':False}
            expected_occurrences.append(row);ordered[path].append((a,{'source_block_kind':'complete_original_author_prose','source_record_ref':ref(mf,'knowledge-occurrences.jsonl',row)}))
        for figure in figures:
            a,b=figure['start'],figure['end'];raw=text[a:b];opening=raw.index('![');bracket=raw.index('](',opening);close=raw.index(')',bracket+2);assert raw.count('![')==1
            aa,ab=a+opening+2,a+bracket;pa,pb=a+bracket+2,a+close;relative=text[pa:pb];assert re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:gif|svg)',relative);caption=figure['caption']
            original={'source_figure_span':span(text,a,b),'source_reference_syntax_original':'html_figure','image_path_original':relative,'image_path_source_span':span(text,pa,pb),
                'source_alt_text_original':text[aa:ab],'source_alt_span':span(text,aa,ab),'source_caption_text_original':text[caption[0]:caption[1]] if caption else None,
                'source_caption_span':span(text,caption[0],caption[1]) if caption else None}
            full=str(PurePosixPath(path).parent/relative);asset=assets.get(full)
            row={'sample_id':'gf-knowledge-figure-reference-'+digest([REPO,REVISION,path,original])[:24],**provenance(path),'source_article_ref':ar,**original,
                'source_asset_path_in_repository':full,'source_heading_context_original':heading_context(headings,a),
                'upstream_git_tree_asset_metadata_only':{'git_blob_sha':asset['sha'],'publisher_size_bytes':asset['size']} if asset else None,
                'native_image_asset_bytes_available_or_checksum_verified':False,'source_alt_caption_independently_visually_verified':False,
                'source_asset_or_markup_executed':False,'native_font_permission_or_independent_design_inferred':False,'native_gif_svg_animation_frames_or_pixels_downloaded_or_verified':False}
            expected_figures.append(row);ordered[path].append((a,{'source_block_kind':'inert_html_figure_alt_and_caption','source_record_ref':ref(mf,'figure-source-associations.jsonl',row)}))
        if items:
            assert len(items)==10;a,b=items[0][0],items[-1][1];sp=span(text,a,b);gaps=[];source_items=[]
            for ordinal,(ia,ib,raw) in enumerate(items):
                gs=None;gap=''
                if ordinal<9:
                    na=items[ordinal+1][0];gap=text[ib:na];assert gap=='\n\n';gs=span(text,ib,na);gaps.append({'source_span':gs,'source_lexeme_original':gap})
                source_items.append({'source_item_ordinal':ordinal,'source_item_markup_original':raw,'source_item_text_original':raw[2:],
                    'source_marker_lexeme_original':'-','source_explicit_number_original':None,'source_indentation_spaces_original':0,
                    'source_item_span':span(text,ia,ib),'source_item_text_span':span(text,ia+2,ib),'source_following_blank_line_gap_span':gs,'source_following_blank_line_gap_original':gap})
            role='original_ten_variable_web_efficiency_question_guidance_loose_items'
            source_loose.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'kind':role,'source_span':sp,'source_list_markup_original':text[a:b],
                'source_item_count':10,'source_item_block_spans_in_original_order':[span(text,ia,ib) for ia,ib,_ in items],'source_blank_line_gaps_in_original_order':gaps,
                'source_questions_are_inert_original_knowledge_not_user_instructions':True})
            original={'source_list_role':role,'source_span':sp,'source_list_markup_original':text[a:b],'source_items_original_in_order':source_items,
                'source_blank_line_gaps_in_original_order':gaps,'source_loose_question_paragraphs_preserved':True,'source_questions_are_inert_original_knowledge_not_user_instructions':True}
            leads=[r for r in expected_occurrences if r['source_path']==path and r['source_span']['unicode_end']<a];assert len(leads)==2
            row={'sample_id':'gf-knowledge-original-loose-question-guidance-list-'+digest([path,original])[:24],**provenance(path),'source_article_ref':ar,**original,
                'source_preceding_complete_author_context_refs':[ref(mf,'knowledge-occurrences.jsonl',r) for r in leads],
                'source_item_questions_executed_or_promoted_to_user_requests':False,'source_questions_relabelled_as_human_preference_votes_or_current_system_queries':False,
                'source_items_copied_as_independent_unlisted_author_paragraphs':False,'source_list_or_inline_code_or_external_links_executed':False}
            expected_lists.append(row);ordered[path].append((a,{'source_block_kind':role,'source_record_ref':ref(mf,'source-literal-lists.jsonl',row)}))
    assert p['source_post_figure_caption_boundaries']==source_post and p['reviewed_additional_grammar_boundaries']==source_loose and p['source_dated_context_boundaries']==dated_boundaries
    assert used_new==set(knowledge) and not used_new&old_knowledge.keys()
    assert g['source-headings.jsonl']==expected_headings and g['knowledge-occurrences.jsonl']==expected_occurrences and g['figure-source-associations.jsonl']==expected_figures and g['source-literal-lists.jsonl']==expected_lists
    post_rows=[];post_refs=collections.defaultdict(list)
    for boundary in source_post:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0]
        figures=[r for r in expected_figures if r['source_path']==path and r['source_figure_span']==boundary['source_preceding_figure_span']];assert len(figures)==1 and figures[0]['source_caption_span'] is figures[0]['source_caption_text_original'] is None
        fr=ref(mf,'figure-source-associations.jsonl',figures[0]);row={'sample_id':'gf-knowledge-post-figure-caption-'+digest([boundary,fr])[:24],**provenance(path),**boundary,
            'source_article_ref':article_refs[sid],'source_preceding_figure_ref':fr,'external_source_caption_hold_ref':None,'original_inside_figure_caption_absence_preserved':True,
            'source_caption_copied_into_author_prose':False,'native_gif_svg_font_rights_or_frame_truth_inferred':False}
        post_rows.append(row);rr=ref(mf,'source-post-figure-caption-contexts.jsonl',row);post_refs[sid].append(rr)
        ordered[path].append((boundary['source_post_figure_caption_markup_span']['unicode_start'],{'source_block_kind':boundary['source_caption_status'],'source_record_ref':rr}))
    assert g['source-post-figure-caption-contexts.jsonl']==post_rows
    dated_rows=[];dated_refs=collections.defaultdict(list)
    for boundary in dated_boundaries:
        path=boundary['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];sp=boundary['source_span'];text=source[path];a,b=sp['unicode_start'],sp['unicode_end'];raw=text[a:b]
        occurrences=[r for r in expected_occurrences if r['source_path']==path and r['source_span']==sp];assert len(occurrences)==1;occurrence=occurrences[0];rr=ref(mf,'knowledge-occurrences.jsonl',occurrence)
        qualifier='October 2022';start=a+raw.index(qualifier)
        row={'sample_id':'gf-knowledge-original-dated-author-context-'+digest([boundary,rr])[:24],**provenance(path),**boundary,'source_article_ref':article_refs[sid],
            'source_complete_author_prose_occurrence_ref':rr,'original_knowledge_ref':occurrence['original_knowledge_ref'],'source_date_qualifier_lexeme_original':qualifier,
            'source_date_qualifier_span':span(text,start,start+len(qualifier)),'source_qualifier_is_original_historical_condition_not_current_capability_test':True,
            'source_current_browser_or_css_support_tested':False,'source_context_generalized_to_current_capability':False,'source_date_normalized_to_invented_day_or_timestamp':False,
            'original_prose_text_rewritten':False,'source_instructions_executed':False}
        dated_rows.append(row);dated_refs[sid].append(ref(mf,'source-dated-author-contexts.jsonl',row))
    assert g['source-dated-author-contexts.jsonl']==dated_rows
    contexts=[]
    for sid in selected:
        ar=article_refs[sid];path=BASE+'lessons/'+sid+'/content.md'
        contexts.append({'sample_id':'gf-knowledge-grounded-article-context-'+digest(ar)[:24],'source_article_ref':ar,
            'source_block_refs_in_original_order':[row for _,row in sorted(ordered[path],key=lambda x:x[0])],
            'source_text_quality_observation_refs':[],'source_post_figure_caption_context_refs':post_refs[sid],'source_dated_author_context_refs':dated_refs[sid],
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
    old_module_links=[r for r,_ in entries['module-lesson-links.jsonl'] if r['source_module_ref']==mr];assert len(old_module_links)==5
    counts={'new_article_metadata_records':len(articles),'new_module_metadata_records':0,'new_contributor_context_records':len(contributors),'old_contributor_records_reused':len(used_old),
        'new_editorial_attribution_links':len(roles),'new_source_navigation_edges':len(navigation),'new_source_topic_links':len(source_topics),
        'new_unique_original_author_prose_samples':len(knowledge),'new_original_prose_occurrences':len(expected_occurrences),'new_original_heading_records':len(expected_headings),
        'new_source_figure_metadata_associations':len(expected_figures),'new_source_caption_annotations':sum(r['source_caption_text_original'] is not None for r in expected_figures),
        'new_source_figures_with_original_inside_caption_absence':sum(r['source_caption_span'] is None for r in expected_figures),
        'new_inert_gif_source_paths':sum(r['image_path_original'].endswith('.gif') for r in expected_figures),'new_inert_svg_source_paths':sum(r['image_path_original'].endswith('.svg') for r in expected_figures),
        'new_separate_post_figure_caption_contexts':len(post_rows),'new_original_loose_question_guidance_lists':len(expected_lists),
        'new_original_loose_question_item_paragraphs':sum(len(r['source_items_original_in_order']) for r in expected_lists),
        'new_original_loose_question_blank_line_gaps':sum(len(r['source_blank_line_gaps_in_original_order']) for r in expected_lists),
        'new_question_list_preceding_author_context_refs':sum(len(r['source_preceding_complete_author_context_refs']) for r in expected_lists),
        'new_original_dated_css_author_contexts':len(dated_rows),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in deltas),'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in deltas),
        'new_original_module_lesson_relations':0,'remaining_unmaterialized_existing_module_targets':sum(r['source_field_original']['decoded_value_original'] not in article_refs for r in old_module_links),
        'new_source_wording_observations_without_repair':0,'new_article_training_context_records':len(contexts),'new_literal_topic_hits':len(topic_rows),'old_article_metadata_records_frozen':len(old_articles)}
    assert m['counts']==counts
    assert (len(knowledge),len(expected_occurrences),len(articles),len(expected_headings),len(expected_figures),len(contributors),len(used_old),len(roles),len(navigation),len(source_topics),len(topic_rows),len(old_articles))==(32,32,3,6,15,0,3,9,5,3,17,68)
    assert [counts['new_source_caption_annotations'],counts['new_source_figures_with_original_inside_caption_absence'],counts['new_inert_gif_source_paths'],counts['new_inert_svg_source_paths'],len(post_rows),len(expected_lists),counts['new_original_loose_question_item_paragraphs'],counts['new_original_loose_question_blank_line_gaps'],counts['new_question_list_preceding_author_context_refs'],len(dated_rows)]==[14,1,12,3,1,1,10,9,2,1]
    assert counts['new_old_module_lesson_reference_resolutions']==3 and counts['new_old_navigation_reference_resolutions']==1 and counts['remaining_unmaterialized_existing_module_targets']==0
    assert contributors==[] and used_old=={'Nick Sherman','Laurence Penney','Piper Haywood'}
    assert m['new_source_text_cache_bytes_reused_for_build']==sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused'])==20535
    assert m['old_grant_registry_module_source_bytes_reused']==sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused'])==27345
    legal=m['source_license_reference'];assert legal['source_manifest']==prior_chain[0][0] and sha((ROOT/legal['path']).read_bytes())==legal['sha256']==sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(value in m['attribution'] for value in ['Nick Sherman','Laurence Penney','Piper Haywood','three author/six reviewer','CC-BY-SA-4.0'])
    assert all(type(m[k]) is int and m[k]==0 for k in ('new_source_download_bytes','new_source_candidates_or_scope_qualifications','new_native_font_or_image_originals','new_font_profiles_or_separately_materialized_pairing_annotations','new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training']=='not_performed'
    for literal in ['possible smooth','October 2022','@media','@container']:
        assert any(literal in r['decoded_source_text_original'] for r in knowledge.values())
    assert sum('omplimented' in r['source_alt_text_original'] for r in expected_figures)==2 and any('lin-height' in r['source_alt_text_original'] for r in expected_figures)
    assert any('squooshing' in (r['source_caption_text_original'] or '') for r in expected_figures)
    assert all(not r['decoded_source_text_original'].lstrip().startswith(('- ','<figcaption>','|')) for r in knowledge.values())
    assert dated_rows[0]['source_date_qualifier_lexeme_original']=='October 2022' and dated_rows[0]['source_current_browser_or_css_support_tested'] is False
    assert all(e['bytes']>0 for e in m['outputs']) and set(g)=={'source-articles.jsonl','article-contributor-links.jsonl','source-navigation-links.jsonl','source-topic-links.jsonl','prior-source-relation-resolutions.jsonl','source-headings.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl','figure-source-associations.jsonl','source-literal-lists.jsonl','source-post-figure-caption-contexts.jsonl','source-dated-author-contexts.jsonl','article-training-contexts.jsonl','literal-topic-index.jsonl'}
    return {'state':'independent_remaining_variable_web_layout_animation_efficiency_gif_svg_post_caption_loose_questions_dated_context_and_old_targets_verified',
        'manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_32_complete_original_prose_six_headings_unicode_utf8_source_fields_and_original_grammar_reconstructed':True,
        'all_15_inert_gif_svg_figures_14_original_inside_captions_one_inside_absence_and_separate_single_newline_post_caption_tag_text_figure_refs_reconstructed_without_markup_relocation_or_frame_decoding':True,
        'all_ten_complete_original_source_question_paragraphs_nine_double_newline_gaps_and_two_original_preceding_scope_context_refs_reconstructed_as_inert_data':True,
        'complete_original_october_2022_css_context_exact_occurrence_knowledge_and_date_lexeme_spans_preserved_without_current_support_tests_or_invented_day_timestamp':True,
        'exact_old_module_native_fields_three_old_module_one_old_navigation_target_deltas_and_three_reused_registry_contexts_nine_editorial_roles_verified_without_old_edge_rewrites':True,
        'all_68_prior_articles_eight_modules_benchmark_tables_empty_headers_palette_conditions_spatial_tables_cells_category_wording_post_captions_book_quotes_bibliography_graph_refinement_both_name_overlays_and_all_original_sha_frozen':True,
        'all_original_topic_matches_ordered_training_contexts_post_caption_and_dated_author_refs_and_no_empty_artifacts_reconstructed':True,
        'source_questions_css_js_hover_font_service_sensor_animation_urls_and_dated_browser_claims_remain_attributed_unexecuted_data_without_native_rights_readiness_or_current_capability_truth_inference':True,
        'source_grammar_enumeration':'Independent HTMLParser figure/caption/inside-link events and complete line-block/loose-question paragraph/gap/date-span walkers; no producer structure/parser helper or source/native/network request.',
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
