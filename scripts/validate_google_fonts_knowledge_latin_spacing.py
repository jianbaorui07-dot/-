#!/usr/bin/env python3
"""Independent remaining spacing-history source paragraphs, whole quote/prior contexts, mixed media, original wording and immutable module deltas."""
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
BASE = 'cc-by-sa/knowledge/modules/history_of_type/'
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
        if tree['sha'] == 'bf06a9799f6a5fbe495431eb3f651d8a35d0e960':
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
    assert len(native)==len(set(native))==9 and native==['the_invention_of_type','what_have_the_romans_ever_done_for_us','transitional_faces','modern_type','display_type','from_metal_to_digital','fitting_the_line','justification_hyphenation','the_tight_not_touching_style'] and selected==native[6:]
    assert set(native)=={path[len(BASE+'lessons/'):].split('/')[0] for path in assets if path.endswith('/lesson.textproto')} and set(native[:6])<=old_articles.keys() and not set(native[6:])&old_articles.keys()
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
    assert selected == ['fitting_the_line', 'justification_hyphenation', 'the_tight_not_touching_style']
    assert len(roles)==6 and len(p['source_text_quality_observations'])==2 and not p['source_table_boundaries']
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
    assert g['prior-source-relation-resolutions.jsonl']==deltas and len(deltas)==4
    assert collections.Counter(r['source_relation_kind'] for r in deltas)=={'module_lesson':3,'navigation':1}
    assert {r['original_target_lesson_id'] for r in deltas if r['source_relation_kind']=='module_lesson'}==set(selected)
    assert [r['original_target_lesson_id'] for r in deltas if r['source_relation_kind']=='navigation']==['fitting_the_line']
    extra_boundaries=[];complete_holds=[]
    reviewed_prefix_rules={'fitting_the_line': [('The letterforms we use today', 'what Adrian Frutiger calls a “standard outline”', ['Adrian Frutiger'], None), ('But as Peter Burnhill points out', 'If Aldus hoped, as it is commonly said that he did', ['Peter Burnhill', 'Harry Carter'], None), ('In his “Manuel typographique,”', 'dans le goût Hollandois', ['Pierre Simon Fournier'], None), ('In “Fournier on Typefounding;', 'gives a face near the ordinary and with open counters', ['Fournier'], None), ('The result was a coherent system:', 'For the first time in the history of letterpress printing', ['Emil Ruder'], None), ('While not planned out with the rigor', 'really blossomed.', ['Alexander Lawson'], None), ('Called “The Helvetica of its time”', 'with the eyes of a 70’s designer', ['Charles Bigelow', 'Upper and Lower Case'], None), ('“In most wood type specimens', 'all of the primary, and several of the secondary faces', ['Rob Roy Kelly'], None), ('But the pantograph’s utility', 'change the form of the pencil tracing in such a manner', ['Benton'], None), ('Miller and Lupton see this as', 'The programmatic shifts in scale enabled by the pantograph', ['Miller and Lupton'], None), ('In the phototypesetting era,', 'essential, archetypal structures.', [], 'Miller and Lupton see this as'), ('The problem with this sort', 'Instead of torturing a letterform', ['Ellen Lupton'], None)], 'justification_hyphenation': [('Of the two, which is more readable?', 'the elasticity of the typographic system', ['Ellen Lupton'], None), ('A Linotype operator could watch', 'the first application of counting logic to the typesetting industry.', ['John W. Seybold'], None), ('[TeX]', 'The job of adjusting spaces so that left and right margins', ['Donald Knuth'], None), ('The hz-program was a suite', 'the master achieved this perfection', ['Hermann Zapf'], None), ('hz-program modules included', 'should be approached very carefully', ['URW'], None), ('[InDesign]', 'considers a network of breakpoints for an entire paragraph', ['Michael M. Stone'], None), ('On the other hand, in “The Elements', 'microscopic adjustments to all the spaces in the line', ['Robert Bringhurst'], None)], 'the_tight_not_touching_style': [('When you change the font size', 'Optical is not the most appropriate term here', ['Tim Ahrens'], None), ('This entire process happened', 'It is clear to anyone who can examine enlargements', ['Harry Carter'], None), ('Before the pantograph,', 'Now that punches [were] cut under industrial conditions', ['Raph Levien', 'Harry Carter'], None), ('“In practice, though the manufacturers', 'It is not possible to use the same [pattern]', ['Walter Tracy'], None), ('Linn Boyd Benton had a more interesting solution:', 'All regular type sizes', ['Linn Boyd Benton'], None), ('The original engraving factor tables', 'It is possible today to analyze and reconstruct', ['Raph Levien'], None), ('According to Charles Bigelow', 'The manufacturers of typesetting machines', ['Charles Bigelow'], None), ('The user did sometimes have the option', 'using three type masters rather than one', [], 'According to Charles Bigelow'), ('For the most part, though, digital fonts', 'original sin', ['Ladislas Mandel', 'Yannis Haralambous'], None), ('But relying on linear scaling', 'Inevitably impairs all faces to some degree.', ['Walter Tracy'], None), ('In 1991, Adobe introduced', 'some of us were most excited about enabling designs', ['David Lemon'], None), ('Does all of this sound complicated?', 'Users were forced to generate instances', ['Tamye Riggs'], None), ('We’ve already touched upon letter spacing', 'In the amount of side-bearing lies the artistry', ['Joseph Blumenthal'], None), ('The “tight not touching” phenomenon', 'a completely visible developing chamber develops each letter', ['a company brochure from the time'], None), ('The vogue for tight spacing became', 'The Americans, Madison Avenue, invented sexy spacing', ['Allan Haley', 'Hermann Zapf'], None)]}
    for sid in selected:
        path=BASE+'lessons/'+sid+'/content.md';text=source[path];assert '\r' not in text;blocks=line_blocks(text)
        for prefix,marker,names,prior_prefix in reviewed_prefix_rules[sid]:
            matches=[(a,b) for a,b in blocks if text[a:b].startswith(prefix)];assert len(matches)==1;a,b=matches[0];raw=text[a:b]
            assert marker in raw and all(name in raw for name in names);prior=None
            if prior_prefix is not None:
                matches=[(aa,bb) for aa,bb in blocks if text[aa:bb].startswith(prior_prefix)];assert len(matches)==1;aa,bb=matches[0];assert bb<a
                prior={'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,aa,bb),'scope':'literal_earlier_quotation_attribution_context_only_not_inferred_current_paragraph_attribution'}
            complete_holds.append({'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,b),
                'scope':'complete_original_paragraph_with_inline_external_typographic_quotation_provenance_only','source_quotation_evidence_marker_original':marker,
                'source_attribution_lexemes_present_in_paragraph_original':names,'source_prior_quotation_attribution_context':prior,
                'external_work_downloaded_or_independent_attribution_inferred':False})
    assert len(complete_holds)==34 and p['source_scope_holds_and_exclusions']==complete_holds and p['reviewed_additional_grammar_boundaries']==[]
    for hold in complete_holds:
        prior=hold['source_prior_quotation_attribution_context'];names=hold['source_attribution_lexemes_present_in_paragraph_original']
        if prior:
            assert names==[];earlier=[r for r in complete_holds if r['source_path']==prior['source_path'] and r['source_span']==prior['source_span']]
            assert len(earlier)==1 and earlier[0]['source_attribution_lexemes_present_in_paragraph_original']
        else:assert names
    ordered = collections.defaultdict(list); holds = []
    for h in p['source_scope_holds_and_exclusions']:
        assert h['source_file_sha256'] == p['source_files'][h['source_path']]['sha256']
        row = {'sample_id': 'gf-knowledge-source-hold-' + digest(h)[:24], **h, 'source_text_copied_into_training_knowledge': False, 'source_instructions_executed': False}
        holds.append(row);ordered[h['source_path']].append((h['source_span']['unicode_start'],{'source_block_kind':'held_inline_external_typographic_quotation_paragraph_provenance_only','source_record_ref':ref(mf,'source-scope-holds.jsonl',row)}))
    assert g['source-scope-holds.jsonl'] == holds
    knowledge = {row['exact_text_sha256']: row for row in g['original-knowledge.jsonl']}; assert len(knowledge) == len(g['original-knowledge.jsonl'])
    used_new = set(); expected_headings = []; expected_occurrences = []; expected_figures = []; expected_lists = []
    for sid in selected:
        path = BASE + 'lessons/' + sid + '/content.md'; text = source[path]; ar = article_refs[sid]; events=Figures(text);figure_events=events.figures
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
            assert re.fullmatch(r'images/[a-zA-Z0-9._-]+\.(?:svg|jpg|gif)', relative); caption=f['caption']
            original = {'source_figure_span': span(text, a, b), 'source_reference_syntax_original': f['syntax'], 'image_path_original': relative, 'image_path_source_span': span(text, pa, pb),
                'source_alt_text_original': text[aa:ab], 'source_alt_span': span(text, aa, ab),
                'source_caption_text_original': text[caption[0]:caption[1]] if caption else None, 'source_caption_span': span(text, caption[0], caption[1]) if caption else None}
            full = str(PurePosixPath(path).parent / relative); asset = assets.get(full)
            row = {'sample_id': 'gf-knowledge-figure-reference-' + digest([REPO, REVISION, path, original])[:24], **provenance(path), 'source_article_ref': ar, **original,
                'source_asset_path_in_repository': full, 'source_heading_context_original': heading_context(headings, a),
                'upstream_git_tree_asset_metadata_only': {'git_blob_sha': asset['sha'], 'publisher_size_bytes': asset['size']} if asset else None,
                'native_image_asset_bytes_available_or_checksum_verified': False, 'source_alt_caption_independently_visually_verified': False,
                'source_asset_or_markup_executed': False, 'native_font_permission_or_independent_design_inferred': False,
                'native_gif_animation_frames_downloaded_decoded_or_equivalence_verified':False}
            expected_figures.append(row); rr = ref(mf, 'figure-source-associations.jsonl', row)
            ordered[path].append((a, {'source_block_kind': 'inert_' + f['syntax'] + '_alt_and_caption', 'source_record_ref': rr}))
    assert used_new == set(knowledge) and not (used_new & old_knowledge.keys())
    assert g['source-headings.jsonl'] == expected_headings and g['knowledge-occurrences.jsonl'] == expected_occurrences
    assert g['figure-source-associations.jsonl']==expected_figures and not g.get('source-resource-lists.jsonl')
    assert not g.get('source-literal-lists.jsonl') and not g.get('source-post-figure-caption-contexts.jsonl')
    quality_rows=[];quality_refs=collections.defaultdict(list)
    paragraph_text={}
    for occurrence in expected_occurrences:
        path=occurrence['source_path'];sp=occurrence['source_span'];paragraph_text[path,source[path][sp['unicode_start']:sp['unicode_end']]]=sp
    def body(path,prefix):
        found=[raw for pp,raw in paragraph_text if pp==path and raw.startswith(prefix)];assert len(found)==1;return found[0]
    def original_binding(path,value,scope):
        text=source[path];assert text.count(value)==1;a=text.index(value);return {'source_path':path,'source_file_sha256':p['source_files'][path]['sha256'],'source_span':span(text,a,a+len(value)),'source_literal_original':value,'scope':scope}
    citation_path=BASE+'lessons/fitting_the_line/content.md';figures=[r for r in expected_figures if r['source_path']==citation_path and r['image_path_original']=='images/fitting_the_line_7.jpg'];assert len(figures)==1
    f=figures[0];assert 'four widths of the Cheltenham' in f['source_alt_text_original'] and f['source_caption_text_original'].startswith('Five widths of Cheltenham')
    notes=[{'kind':'original_cheltenham_four_width_alt_and_five_width_caption_preserved_without_count_or_visual_repair','source_values_repaired':False,'evidence_bindings':[
        original_binding(citation_path,f['source_alt_text_original'],'original_spacing_history_figure_alt_context'),original_binding(citation_path,f['source_caption_text_original'],'original_spacing_history_figure_caption_context')]}]
    axis=body(citation_path,'Today, designers still use spacing and width');tool=body(citation_path,'A couple tools that help');assert '[wght axis]' in axis and 'weight and width axes' in tool and 'Wakamai Fondu is' in tool
    notes.append({'kind':'original_fitting_line_wght_axis_and_following_weight_width_tool_contexts_preserved_without_axis_unification_or_capability_test','source_values_repaired':False,'evidence_bindings':[
        original_binding(citation_path,axis,'complete_original_spacing_history_author_prose_context'),original_binding(citation_path,tool,'complete_original_spacing_history_author_prose_context')]})
    assert p['source_text_quality_observations']==notes
    for note in notes:
        evidence=[];article_sequence=[];distinct=[];source_ids=[]
        for binding in note['evidence_bindings']:
            path=binding['source_path'];sid=path[len(BASE+'lessons/'):].split('/')[0];ar=article_refs[sid];sp=binding['source_span'];a,b=sp['unicode_start'],sp['unicode_end'];article_sequence.append(ar)
            if ar not in distinct:distinct.append(ar);source_ids.append(sid)
            if binding['scope']=='complete_original_spacing_history_author_prose_context':
                occurrences=[r for r in expected_occurrences if r['source_path']==path and r['source_span']==sp];assert len(occurrences)==1
                evidence.append({**binding,'source_context_ref':ref(mf,'knowledge-occurrences.jsonl',occurrences[0]),'source_context_kind':'knowledge-occurrences'})
            else:
                assert binding['scope'] in ('original_spacing_history_figure_alt_context','original_spacing_history_figure_caption_context')
                caption=binding['scope']=='original_spacing_history_figure_caption_context';span_key='source_caption_span' if caption else 'source_alt_span';text_key='source_caption_text_original' if caption else 'source_alt_text_original'
                figures=[r for r in expected_figures if r['source_path']==path and r[span_key]==sp and r[text_key]==binding['source_literal_original']];assert len(figures)==1
                evidence.append({**binding,'source_context_ref':ref(mf,'figure-source-associations.jsonl',figures[0]),'source_context_kind':'source_figure_caption_annotation_context' if caption else 'source_figure_alt_annotation_context'})
        row={'sample_id':'gf-knowledge-cross-context-wording-observation-'+digest([note,evidence])[:24],**note,'source_article_refs_in_original_evidence_order':article_sequence,
            'distinct_source_article_refs_in_first_evidence_order':distinct,'source_field_evidence_refs':evidence,'interpretation_scope':'original_spacing_history_count_or_axis_wording_contexts_only_no_repair_visual_or_capability_judgment',
            'suggested_text_replacement':None,'source_values_or_contexts_unified_recomputed_or_rewritten':False,'native_font_linguistic_or_historical_truth_inferred':False}
        quality_rows.append(row);rr=ref(mf,'source-text-quality-observations.jsonl',row)
        for sid in source_ids:quality_refs[sid].append(rr)
    assert g['source-text-quality-observations.jsonl']==quality_rows
    contexts = []
    for sid in selected:
        ar = article_refs[sid]; path = BASE + 'lessons/' + sid + '/content.md'
        contexts.append({'sample_id': 'gf-knowledge-grounded-article-context-' + digest(ar)[:24], 'source_article_ref': ar,
            'source_block_refs_in_original_order': [row for _, row in sorted(ordered[path], key=lambda x: x[0])], 'source_text_quality_observation_refs': quality_refs[sid],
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
    counts={'new_article_metadata_records':len(articles),'new_module_metadata_records':len(g.get('source-modules.jsonl',[])),
        'new_contributor_context_records':len(contributors),'old_contributor_records_reused':len(used_old),
        'new_editorial_attribution_links':len(roles),'new_source_navigation_edges':len(navigation),'new_source_topic_links':len(source_topics),
        'new_unique_original_author_prose_samples':len(knowledge),'new_original_prose_occurrences':len(expected_occurrences),
        'new_original_heading_records':len(expected_headings),'new_source_figure_metadata_associations':len(expected_figures),
        'new_source_caption_annotations':sum(r['source_caption_text_original'] is not None for r in expected_figures),
        'new_source_figures_with_original_caption_absence':sum(r['source_caption_text_original'] is None for r in expected_figures),
        'new_complete_inline_external_typographic_quote_provenance_holds':len(holds),
        'new_quote_gaps_with_literal_prior_context_and_empty_in_paragraph_attribution':sum(r['source_prior_quotation_attribution_context'] is not None and r['source_attribution_lexemes_present_in_paragraph_original']==[] for r in holds),
        'new_old_module_lesson_reference_resolutions':sum(r['source_relation_kind']=='module_lesson' for r in deltas),
        'new_old_navigation_reference_resolutions':sum(r['source_relation_kind']=='navigation' for r in deltas),
        'new_inert_svg_source_paths':sum(r['image_path_original'].endswith('.svg') for r in expected_figures),
        'new_inert_jpg_source_paths':sum(r['image_path_original'].endswith('.jpg') for r in expected_figures),
        'new_inert_gif_source_paths':sum(r['image_path_original'].endswith('.gif') for r in expected_figures),
        'new_original_module_lesson_relations':len(module_links),'remaining_unmaterialized_existing_module_targets':sum(sid not in article_refs for sid in native),
        'new_source_wording_observations_without_repair':len(quality_rows),'new_exact_source_wording_evidence_bindings':sum(len(r['source_field_evidence_refs']) for r in quality_rows),
        'new_original_author_field_occurrences':sum(f['source_field_original']=='authors' for fs in article_fields.values() for f in fs),
        'new_article_records_without_original_reviewer_fields':sum(not any(f['source_field_original']=='reviewers' for f in fs) for fs in article_fields.values()),
        'new_article_training_context_records':len(contexts),'new_literal_topic_hits':len(topic_rows),'old_article_metadata_records_frozen':len(old_articles)}
    assert m['counts']==counts
    assert (len(knowledge),len(expected_occurrences),len(articles),len(expected_headings),len(expected_figures),len(contributors),len(used_old),len(roles),len(navigation),len(source_topics),len(topic_rows),len(old_articles))==(67,67,3,28,30,0,2,6,4,3,37,77)
    assert len(holds)==34 and len(quality_rows)==2 and counts['new_exact_source_wording_evidence_bindings']==4
    assert counts['new_quote_gaps_with_literal_prior_context_and_empty_in_paragraph_attribution']==2
    assert counts['new_old_module_lesson_reference_resolutions']==3 and counts['new_old_navigation_reference_resolutions']==1 and not module_links and counts['remaining_unmaterialized_existing_module_targets']==0
    assert not contributors and used_old=={'Micah Rich','Thomas Jockin'}
    assert all(not any(f['source_field_original']=='reviewers' for f in fs) for fs in article_fields.values())
    assert m['new_source_text_cache_bytes_reused_for_build']==sum(e['bytes'] for e in p['source_files'].values() if not e['already_verified_source_reused'])==70397
    assert m['old_grant_registry_module_source_bytes_reused']==sum(e['bytes'] for e in p['source_files'].values() if e['already_verified_source_reused'])==27407
    assert [e['source_context_kind'] for e in quality_rows[0]['source_field_evidence_refs']]==['source_figure_alt_annotation_context','source_figure_caption_annotation_context']
    assert [e['source_context_kind'] for e in quality_rows[1]['source_field_evidence_refs']]==['knowledge-occurrences','knowledge-occurrences']
    assert quality_rows[0]['source_field_evidence_refs'][0]['source_context_ref']==quality_rows[0]['source_field_evidence_refs'][1]['source_context_ref']
    assert quality_rows[1]['source_field_evidence_refs'][0]['source_context_ref']!=quality_rows[1]['source_field_evidence_refs'][1]['source_context_ref']
    legal=m['source_license_reference'];assert legal['source_manifest']==prior_chain[0][0] and sha((ROOT/legal['path']).read_bytes())==legal['sha256']==sha(source['cc-by-sa/LICENSE.txt'].encode())
    assert all(value in m['attribution'] for value in ['Micah Rich','Thomas Jockin','Six original author','reviewer fields are absent','CC-BY-SA-4.0'])
    assert all(type(m[k]) is int and m[k]==0 for k in ('new_source_download_bytes','new_source_candidates_or_scope_qualifications','new_native_font_or_image_originals','new_font_profiles_or_separately_materialized_pairing_annotations','new_human_preference_votes'))
    assert m['old_records_rewritten_or_regenerated'] is False and m['raw_material_counters_advanced'] is False and m['model_training']=='not_performed'
    for sid,rules in reviewed_prefix_rules.items():
        for prefix,marker,names,prior in rules:
            assert not any(marker in row['decoded_source_text_original'] for row in knowledge.values())
    miller=[h for h in complete_holds if source[h['source_path']][h['source_span']['unicode_start']:h['source_span']['unicode_end']].startswith('Miller and Lupton see this as')];assert len(miller)==1
    h=miller[0];assert source[h['source_path']][h['source_span']['unicode_start']:h['source_span']['unicode_end']].endswith('features…')
    assert sum(r['source_caption_text_original'] is None for r in expected_figures)==1
    assert (counts['new_inert_svg_source_paths'],counts['new_inert_jpg_source_paths'],counts['new_inert_gif_source_paths'])==(7,20,3)
    for literal in ['1/18 the width','[CRT](https://en.wikipedia.org/wiki/Offset_printing)','iOS 14','v16.2.1','Wakamai Fondu is']:
        assert any(literal in row['decoded_source_text_original'] for row in knowledge.values())
    for literal in ['scale1','Rudefr']:
        assert sum(literal in source[h['source_path']][h['source_span']['unicode_start']:h['source_span']['unicode_end']] for h in complete_holds)==1
    assert any('kernin between' in row['source_alt_text_original'] for row in expected_figures)
    assert all(r['native_gif_animation_frames_downloaded_decoded_or_equivalence_verified'] is False for r in expected_figures)
    assert all(not row['decoded_source_text_original'].lstrip().startswith(('- ','* ','```','> ','[//]:','| ','<figcaption>')) for row in knowledge.values())
    assert all(row['upstream_git_tree_asset_metadata_only'] is not None and row['native_image_asset_bytes_available_or_checksum_verified'] is False for row in expected_figures)
    assert all(e['bytes']>0 for e in m['outputs']) and set(g)=={'source-articles.jsonl','article-contributor-links.jsonl','source-navigation-links.jsonl','source-topic-links.jsonl','source-scope-holds.jsonl','source-headings.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl','figure-source-associations.jsonl','source-text-quality-observations.jsonl','prior-source-relation-resolutions.jsonl','article-training-contexts.jsonl','literal-topic-index.jsonl'}
    return {'state':'independent_all_original_remaining_spacing_history_whole_quote_gaps_prior_contexts_mixed_figures_wording_and_old_targets_verified',
        'manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts_checked':counts,
        'all_67_complete_original_author_paragraphs_28_headings_three_last_native_articles_unicode_utf8_fields_and_absent_reviewer_fields_independently_reconstructed':True,
        'all_34_complete_external_quotation_paragraph_gaps_original_markers_in_paragraph_attribution_lists_and_two_exact_earlier_held_contexts_with_empty_current_attribution_preserved_without_fragmentation_or_speaker_invention':True,
        'original_unclosed_miller_lupton_quote_is_unclosed_and_no_external_quote_markers_leak_into_author_training_prose':True,
        'all_30_inert_svg_jpg_gif_figures_29_inside_captions_one_absence_html_anchors_and_exact_fixed_tree_metadata_reconstructed_without_native_download_rendering_frame_or_visual_truth_inference':True,
        'two_original_width_count_and_wght_weight_width_wording_notes_four_exact_typed_evidence_bindings_keep_counts_axis_labels_and_tool_typos_without_repair_or_current_capability_tests':True,
        'exact_old_nine_native_field_module_ref_hash_three_module_one_navigation_immutable_deltas_two_reused_registry_contexts_six_author_fields_and_no_duplicate_module_links_or_contributors_verified':True,
        'all_77_prior_articles_nine_modules_graphs_tables_cells_conditions_post_captions_dated_contexts_quote_provenance_refinement_both_name_overlays_and_original_source_profile_script_output_sha_frozen':True,
        'all_original_ordered_training_contexts_topic_indexes_references_hashes_and_no_empty_artifacts_reconstructed':True,
        'source_grammar_enumeration':'Independent complete line-block/quotation-prefix/earlier-context reconstruction, HTMLParser mixed-format figure/caption events, CUnescape metadata fields and exact count/axis source spans; no producer grammar/structure helper or source/native/network calls.',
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
