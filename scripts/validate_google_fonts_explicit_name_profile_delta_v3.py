#!/usr/bin/env python3
"""Independent third original-link/profile delta: cumulative overlay ancestry and exact held-caption source boundaries."""
import argparse
import collections
import fcntl
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re

from validate_google_fonts_knowledge import ref
from validate_google_fonts_knowledge_increment import chain
from validate_uswds_font_metadata import digest, frozen, sha

ROOT = Path(__file__).resolve().parents[1]
REPO = 'google/fonts'
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
PREFIX = 'https://fonts.google.com/specimen/'


def original_links(text):
    """Walk Markdown delimiters and HTML events independently of the producer regexes."""
    result = []; cursor = 0
    while cursor < len(text):
        a = text.find('[', cursor)
        if a < 0: break
        cursor = a + 1
        if a and text[a - 1] == '!': continue
        b = text.find(']', a + 1)
        if b < 0 or b == a + 1 or '\n' in text[a + 1:b] or text[b:b + 2] != '](': continue
        u = b + 2; v = text.find(')', u)
        if v < 0: continue
        url = text[u:v]
        if not url.startswith(PREFIX) or len(url) == len(PREFIX) or any(c.isspace() or c in '()' for c in url): continue
        result.append(('markdown', (a + 1, b), (u, v), (a, v + 1)))
    class Anchors(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag != 'a': return
            line, col = self.getpos(); a = sum(len(x) for x in text.splitlines(keepends=True)[:line - 1]) + col
            raw = self.get_starttag_text()
            if not raw.startswith('<a href="') or not raw.endswith('\">') or len(attrs) != 1 or attrs[0][0] != 'href': return
            url = raw[9:-2]
            if not url.startswith(PREFIX) or len(url) == len(PREFIX) or any(c in '\"<>' for c in url): return
            start = a + len(raw); end = text.find('</a>', start)
            if end <= start or any(c in '<>' for c in text[start:end]): return
            result.append(('html_anchor', (start, end), (a + 9, a + len(raw) - 2), (a, end + 4)))
    Anchors(convert_charrefs=False).feed(text)
    return sorted(result, key=lambda r: r[1][0])


def global_span(text, original_base, interval):
    a, b = interval
    assert type(a) is int and type(b) is int and 0 <= a < b <= len(text)
    assert original_base['unicode_end'] - original_base['unicode_start'] == len(text)
    assert original_base['utf8_byte_end'] - original_base['utf8_byte_start'] == len(text.encode())
    assert original_base['exact_source_sha256'] == sha(text.encode())
    return {'unicode_start': original_base['unicode_start'] + a, 'unicode_end': original_base['unicode_start'] + b,
        'utf8_byte_start': original_base['utf8_byte_start'] + len(text[:a].encode()),
        'utf8_byte_end': original_base['utf8_byte_start'] + len(text[:b].encode()), 'exact_source_sha256': sha(text[a:b].encode())}


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, groups = frozen(output / 'manifest.json')
    p = json.loads((ROOT / m['plan']).read_bytes()); fp = m['input_fingerprint']
    assert sha((ROOT / m['plan']).read_bytes()) == fp['plan_sha256']
    assert (m['source_repo'], m['source_revision'], m['article_content_license']) == (p['source_repo'], p['source_revision'], p['article_content_license']) == (REPO, REV, 'CC-BY-SA-4.0')
    assert p['maximum_new_download_bytes'] == 0 and p['original_source_cache_or_native_downloads_required'] is False
    assert sha((ROOT / p['source_qualification']).read_bytes()) == p['source_qualification_sha256'] == fp['qualification_sha256']
    assert {f.name for f in output.iterdir()} == {'manifest.json'} | {e['path'] for e in m['outputs']}
    assert sum(f.stat().st_size for f in output.iterdir()) <= p['maximum_new_payload_bytes']
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    parents = chain(ROOT / p['parent_knowledge_manifest'], p['parent_knowledge_manifest_sha256'])
    assert fp['all_knowledge_parent_manifests'] == {path: sha((ROOT / path).read_bytes()) for path, _, _ in parents}
    old_paths=['catalog/distilled/google-fonts-knowledge/explicit-name-profiles-001/manifest.json','catalog/distilled/google-fonts-knowledge/explicit-name-profiles-002/manifest.json']
    assert list(p['frozen_prior_explicit_name_overlay_manifests'])==old_paths and fp['frozen_prior_explicit_name_overlay_manifests']==m['frozen_prior_explicit_name_overlay_manifests']==p['frozen_prior_explicit_name_overlay_manifests']
    assert m['latest_frozen_explicit_name_overlay_manifest']==p['latest_frozen_explicit_name_overlay_manifest']==old_paths[-1]
    artifact_names=('source-font-mentions.jsonl','mention-profile-reference-links.jsonl','scope-unresolved-font-mentions.jsonl','source-context-font-index-deltas.jsonl');prior_ids={name:set() for name in artifact_names};prior_totals={name:0 for name in artifact_names};previous_hash=None;previous_contexts=None
    for ordinal,path in enumerate(old_paths):
        h=p['frozen_prior_explicit_name_overlay_manifests'][path];assert sha((ROOT/path).read_bytes())==h;pm,pg=frozen(ROOT/path)
        assert (pm['source_repo'],pm['source_revision'],pm['article_content_license'])==(REPO,REV,'CC-BY-SA-4.0')
        for name,expected in pm['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/name).read_bytes())==expected
        contexts=pm['input_fingerprint']['all_knowledge_parent_manifests']
        if ordinal:
            assert pm['input_fingerprint']['frozen_prior_explicit_name_overlay_manifest_sha256']==previous_hash
            assert set(previous_contexts)<set(contexts) and all(contexts[path]==h for path,h in previous_contexts.items())
        assert tuple(len(pg[name]) for name in artifact_names)==((63,46,17,21) if ordinal==0 else (34,18,16,26))
        for name in artifact_names:
            ids=[r['sample_id'] for r in pg[name]];assert len(set(ids))==len(ids) and not set(ids)&prior_ids[name];prior_ids[name].update(ids);prior_totals[name]+=len(ids)
        previous_hash=h;previous_contexts=contexts
    excluded=previous_contexts;assert p['exclude_old_knowledge_context_manifests']==fp['exclude_old_knowledge_context_manifests']==excluded
    current={path:sha((ROOT/path).read_bytes()) for path,_,_ in parents};assert set(excluded)<set(current) and all(current[path]==h for path,h in excluded.items())
    new_manifests=set(current)-set(excluded);old_mention_ids=prior_ids['source-font-mentions.jsonl'];assert len(old_mention_ids)==97
    assert fp['source_held_caption_context_exclusion_boundaries']==p['source_held_caption_context_exclusion_boundaries']
    refinements={}
    for _,ancestor,_ in parents:
        if 'source_boundary_refinement' in ancestor:
            path=ancestor['source_boundary_refinement'];h=ancestor['input_fingerprint']['source_boundary_refinement_sha256'];assert sha((ROOT/path).read_bytes())==h;refinements[path]=h
    assert refinements==p['prior_source_boundary_refinement_sha256']==fp['prior_source_boundary_refinement_sha256']
    registry = {}; entries = collections.defaultdict(list)
    for path, pm, pg in parents:
        for file, rows in pg.items():
            for row in rows:
                rr = ref(path, file, row); k = (rr['path'], rr['record_id']); assert k not in registry
                registry[k] = (row, rr); entries[file].append((row, rr))
    def resolve(rr):
        row, expected = registry[(rr['path'], rr['record_id'])]; assert rr == expected; return row
    overlay = p['frozen_prior_pairing_profile_overlay_manifest']
    assert sha((ROOT / overlay).read_bytes()) == p['frozen_prior_pairing_profile_overlay_manifest_sha256'] == fp['frozen_pairing_profile_overlay_sha256']
    om, og = frozen(ROOT / overlay)
    for name, h in om['input_fingerprint']['scripts'].items(): assert sha((ROOT / 'scripts' / name).read_bytes()) == h
    old_spans = set()
    for pair, _ in entries['author-proposed-font-pairings.jsonl']:
        article = resolve(pair['source_article_ref'])
        for name in pair['source_names_and_urls_original']:
            ns, us = name['name_source_span'], name['url_source_span']
            old_spans.add((article['source_body_path'], article['source_body_sha256'], ns['unicode_start'], ns['unicode_end'], us['unicode_start'], us['unicode_end']))
    profile_index = collections.defaultdict(list); ids = set(); revisions = {}; historical = {}
    def add_profiles(path, expected, namespace, file):
        assert sha((ROOT / path).read_bytes()) == expected; pm, pg = frozen(ROOT / path); assert pm['source_repo'] == REPO
        if namespace == 'formal': assert pm['source_revision'] == REV and len(pg[file]) == 334
        else:
            assert all(type(pm[k]) is int and pm[k] == 0 for k in ('formal_font_profiles_promoted', 'native_fonts_downloaded'))
            historical[path] = {k: pm[k] for k in ('builder_sha256', 'parser_helper_sha256')}
            assert all(re.fullmatch('[0-9a-f]{64}', h) for h in historical[path].values()); revisions[path] = pm['source_revision']
        for row in pg[file]:
            pid = row['profile_id']; key = (namespace, pid); assert key not in ids; ids.add(key)
            assert pid.startswith('font-family-' if namespace == 'formal' else 'source-font-family-') and type(row['name']) is str
            if namespace == 'formal':
                identity = {'repo': pm['source_repo'], 'revision': pm['source_revision'], 'path': row['metadata_asset']['source_path'], 'sha256': row['metadata_asset']['source_sha256']}
            else:
                identity = {k: row['metadata_reference'][k] for k in ('repo', 'revision', 'path', 'sha256')}
                assert row['native_font_availability_rechecked'] is row['native_variant_or_visual_verification_performed'] is False
            assert (identity['repo'], identity['revision']) == (REPO, pm['source_revision'])
            assert not PurePosixPath(identity['path']).is_absolute() and '..' not in PurePosixPath(identity['path']).parts and re.fullmatch('[0-9a-f]{64}', identity['sha256'])
            profile_index[row['name']].append((namespace, pm['source_revision'], ref(path, file, row, 'profile_id'), identity))
    add_profiles(p['formal_font_manifest'], p['formal_font_manifest_sha256'], 'formal', 'font-families.jsonl')
    assert fp['formal_font_manifest_sha256'] == p['formal_font_manifest_sha256']
    assert list(p['accepted_source_only_parent_manifests']) == [f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1, 78)]
    assert fp['accepted_source_only_parent_manifests'] == p['accepted_source_only_parent_manifests']
    for path, h in p['accepted_source_only_parent_manifests'].items(): add_profiles(path, h, 'source_only', 'family-profiles.jsonl')
    assert m['historical_source_only_parent_revisions_preserved'] == revisions
    assert m['historical_accepted_builder_parser_fingerprints_preserved'] == historical
    contexts=[];old_contexts_excluded=0;held_contexts=[]
    for file, kind in [('knowledge-occurrences.jsonl', 'accepted_original_prose_occurrence'), ('figure-source-associations.jsonl', 'accepted_original_image_caption'), ('video-source-associations.jsonl', 'accepted_unquoted_video_caption')]:
        for row, rr in entries[file]:
            if file == 'knowledge-occurrences.jsonl':
                tr = row['original_knowledge_ref']; field = 'decoded_source_text_original'; text = resolve(tr)[field]; base = row['source_span']
            elif file == 'figure-source-associations.jsonl':
                text = row['source_caption_text_original']; base = row['source_caption_span']; tr = rr; field = 'source_caption_text_original'
                if text is None:assert base is None;continue
                matched=[(h,hr) for h,hr in entries['source-scope-holds.jsonl'] if h['source_path']==row['source_path'] and h['source_file_sha256']==row['source_file_sha256'] and h['source_span']==base]
                if matched:
                    assert len(matched)==1;hold,hr=matched[0];assert hold['scope'] in ('complete_inside_figure_external_thesis_attribution_caption_provenance_only','complete_inside_figure_external_letter_or_2021_text_attribution_caption_provenance_only')
                    assert hr['record_id']==hold['sample_id'] and hr['record_sha256']==digest(hold) and hold.get('source_caption_text_original',text)==text
                    if 'source_caption_is_external_provenance_held' in row:assert row['source_caption_is_external_provenance_held'] is True
                    if 'source_external_caption_hold_ref' in row:assert row['source_external_caption_hold_ref']==hr
                    held_contexts.append({'source_context_ref':rr,'source_caption_hold_ref':hr,'source_context_is_inside_caption_held_provenance_not_author_text':True});continue
                assert row.get('source_caption_is_external_provenance_held',False) is False and row.get('source_external_caption_hold_ref') is None
            else:
                if row['source_caption_status'] == 'present_external_attribution_text_held': assert row['source_caption_markup_original'] is None; continue
                assert row['source_caption_status'] == 'present_original_text_kept'
                text = row['source_caption_markup_original']; base = row['source_caption_block_span']; tr = rr; field = 'source_caption_markup_original'
            assert type(text) is str and (row['source_repo'], row['source_revision']) == (REPO, REV)
            article = resolve(row['source_article_ref']); assert (row['source_path'], row['source_file_sha256']) == (article['source_body_path'], article['source_body_sha256'])
            if rr['source_manifest'] in excluded:
                old_contexts_excluded+=1;continue
            assert rr['source_manifest'] in new_manifests
            contexts.append((kind, row, rr, text, base, tr, field))
    assert held_contexts==p['source_held_caption_context_exclusion_boundaries'] and len(held_contexts)==3
    expected_exclusions=[{'sample_id':'gf-original-held-caption-context-exclusion-'+digest(b)[:24],**b,'source_provenance_caption_promoted_into_original_author_mentions':False} for b in held_contexts]
    expected_mentions = []; expected_edges = []; expected_unresolved = []; indexes = {}; seen = set()
    for kind, row, rr, text, base, tr, field in contexts:
        for syntax, ni, ui, li in original_links(text):
            name, url = text[slice(*ni)], text[slice(*ui)]; ns, us, ls = [global_span(text, base, interval) for interval in (ni, ui, li)]
            identity = [REPO, REV, row['source_path'], row['source_file_sha256'], ns, us, name, url]; k = digest(identity)
            assert k not in seen and 'gf-knowledge-explicit-family-mention-'+k[:24] not in old_mention_ids; seen.add(k)
            shaped=name.startswith('fonts.google.com/specimen/') or name.startswith('https://fonts.google.com/specimen/')
            assert (row['source_path'], row['source_file_sha256'], ns['unicode_start'], ns['unicode_end'], us['unicode_start'], us['unicode_end']) not in old_spans
            mention = {'sample_id': 'gf-knowledge-explicit-family-mention-' + k[:24], 'source_link_display_label_kind':'url_shaped_literal_specimen_link_text' if shaped else 'literal_specimen_link_display_text',
                'source_display_label_is_url_shaped':shaped,'font_family_name_inferred_from_source_url_path':False,'source_display_label_independently_certified_as_font_family_name':False,'source_context_kind': kind, 'source_context_ref': rr,
                'original_text_record_ref': tr, 'original_text_field': field, 'source_article_ref': row['source_article_ref'],
                **{f: row[f] for f in ('source_repo', 'source_revision', 'source_path', 'source_file_sha256', 'source_git_blob_sha')},
                'source_name_original': name, 'source_url_original': url, 'source_link_syntax_original': syntax, 'source_name_span': ns, 'source_url_span': us, 'source_link_markup_span': ls,
                'source_content_license': 'CC-BY-SA-4.0', 'source_name_normalized_or_fuzzy_matched': False, 'source_markup_or_urls_executed': False, 'native_font_visual_truth_or_human_preference_inferred': False}
            expected_mentions.append(mention); mr = ref(mf, 'source-font-mentions.jsonl', mention)
            ix = indexes.setdefault(digest(rr), {'context': rr, 'mentions': [], 'edges': [], 'unresolved': []}); ix['mentions'].append(mr)
            candidates = [] if shaped else [p for p in profile_index[name] if p[1] == REV]
            assert all(sum(p[0] == ns for p in candidates) <= 1 for ns in ('formal', 'source_only'))
            if not candidates:
                ur = {'sample_id': 'gf-explicit-family-current-scope-unresolved-' + digest(mr)[:24], 'original_source_font_mention_ref': mr, 'source_name_original': name,
                    'scope_unresolved_reason':'url_shaped_source_display_label_no_family_name_inferred' if shaped else 'no_exact_same_revision_profile_in_declared_accepted_metadata_scope',
                    'checked_scope': 'exact_original_names_in_frozen_334_formal_profiles_and_77_accepted_source_only_manifests_at_the_article_revision',
                    'other_revision_exact_name_profile_refs': [p[2] for p in profile_index[name] if p[1] != REV], 'source_name_replaced_or_aliased': False, 'upstream_font_or_license_absence_inferred': False}
                expected_unresolved.append(ur); ix['unresolved'].append(ref(mf, 'scope-unresolved-font-mentions.jsonl', ur))
            for namespace, _, pr, metadata in candidates:
                er = {'sample_id': 'gf-explicit-family-typed-profile-link-' + digest([mr, namespace, pr])[:24], 'original_source_font_mention_ref': mr, 'source_name_original': name,
                    'profile_namespace': namespace, 'exact_existing_family_profile_ref': pr, 'source_profile_metadata_identity': metadata,
                    'association_type': 'exact_original_display_name_to_existing_same_revision_typed_metadata_only', 'old_context_or_profile_rewritten': False,
                    'native_material_reverified_in_this_iteration': False, 'font_permissions_current_app_support_visual_compatibility_or_preference_inferred': False, 'article_content_license_applied_to_font_files': False}
                expected_edges.append(er); ix['edges'].append(ref(mf, 'mention-profile-reference-links.jsonl', er))
    expected_indexes = []
    for ix in indexes.values():
        parts = {'mentions': ix['mentions'], 'links': ix['edges'], 'unresolved': ix['unresolved']}
        expected_indexes.append({'sample_id': 'gf-explicit-family-source-context-index-' + digest([ix['context'], parts])[:24], 'original_source_context_ref': ix['context'],
            'new_original_font_mention_refs_in_source_name_order': ix['mentions'], 'new_exact_typed_profile_link_refs_in_source_name_order': ix['edges'],
            'new_scoped_unresolved_mention_refs_in_source_name_order': ix['unresolved'], 'old_source_context_or_pairing_index_rewritten': False})
    expected_groups=dict(zip(('source-font-mentions.jsonl','mention-profile-reference-links.jsonl','scope-unresolved-font-mentions.jsonl','source-context-font-index-deltas.jsonl'),(expected_mentions,expected_edges,expected_unresolved,expected_indexes)));expected_groups['source-held-caption-context-exclusions.jsonl']=expected_exclusions
    assert groups==expected_groups
    for file,rows in expected_groups.items():assert not ({r['sample_id'] for r in rows}&prior_ids.get(file,set()))
    counts = {'new_original_source_font_mentions': len(expected_mentions), 'new_exact_same_revision_profile_links': len(expected_edges),
        'new_formal_profile_reference_links': sum(r['profile_namespace'] == 'formal' for r in expected_edges), 'new_source_only_profile_reference_links': sum(r['profile_namespace'] == 'source_only' for r in expected_edges),
        'new_scope_unresolved_mention_records': len(expected_unresolved), 'new_source_context_index_deltas': len(expected_indexes), 'distinct_original_display_names': len({r['source_name_original'] for r in expected_mentions}),
        'original_prose_occurrence_mentions': sum(r['source_context_kind'] == 'accepted_original_prose_occurrence' for r in expected_mentions),
        'original_image_caption_mentions': sum(r['source_context_kind'] == 'accepted_original_image_caption' for r in expected_mentions),
        'original_unquoted_video_caption_mentions': sum(r['source_context_kind'] == 'accepted_unquoted_video_caption' for r in expected_mentions),
        'accepted_original_source_text_contexts_scanned': len(contexts), 'accepted_source_only_parent_manifests_checked': len(revisions),
        'old_eligible_original_source_contexts_excluded':old_contexts_excluded,
        'old_explicit_source_mentions_frozen':prior_totals['source-font-mentions.jsonl'],
        'frozen_old_explicit_overlay_manifests':len(old_paths),'original_held_inside_caption_context_exclusions':len(held_contexts),
        'old_explicit_profile_reference_links_frozen':prior_totals['mention-profile-reference-links.jsonl'],
        'old_explicit_scoped_unresolved_mentions_frozen':prior_totals['scope-unresolved-font-mentions.jsonl'],
        'old_explicit_context_indexes_frozen':prior_totals['source-context-font-index-deltas.jsonl'],
        'new_original_articles_in_scope':sum(rr['source_manifest'] in new_manifests for _,rr in entries['source-articles.jsonl']),
        'old_original_articles_excluded':sum(rr['source_manifest'] in excluded for _,rr in entries['source-articles.jsonl']),
        'url_shaped_literal_display_label_occurrences':sum(r['source_display_label_is_url_shaped'] for r in expected_mentions),
        'frozen_old_heading_pairing_examples': len(entries['author-proposed-font-pairings.jsonl']), 'frozen_old_heading_pairing_profile_refs': om['counts']['new_exact_same_version_source_only_profile_refs'] + om['counts']['existing_formal_profile_refs_frozen']}
    assert counts == m['counts'] and list(counts.values()) == [8,3,1,2,5,8,6,1,7,0,605,77,919,97,2,3,64,33,47,35,50,0,6,10]
    assert m['unmatched_original_names_in_declared_scope'] == sorted({r['source_name_original'] for r in expected_unresolved}) == p['preflight_not_yet_materialized']['unmatched_original_display_names_in_declared_scope']
    assert m['source_license_reference'] == parents[-1][1]['source_license_reference']
    assert sha((ROOT / m['source_license_reference']['path']).read_bytes()) == m['source_license_reference']['sha256']
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_original_knowledge_samples', 'new_font_profiles', 'new_author_pairing_examples', 'new_human_preference_votes', 'new_native_font_image_or_video_originals', 'new_source_download_bytes', 'source_network_calls'))
    assert m['raw_material_counters_advanced'] is m['old_source_profile_or_pairing_records_rewritten_or_regenerated'] is False and m['model_training'] == 'not_performed'
    assert not any(r['source_display_label_is_url_shaped'] for r in expected_mentions)
    assert {r['source_name_original'] for r in expected_mentions}=={'Abril Fatface','Fira Sans','Fraunces','Newsreader','Recursive','Roboto Flex'}
    assert {r['source_name_original'] for r in expected_unresolved}=={'Fira Sans','Newsreader','Recursive','Roboto Flex'}
    assert all(r['scope_unresolved_reason']=='no_exact_same_revision_profile_in_declared_accepted_metadata_scope' for r in expected_unresolved)
    assert not ({digest(r['source_context_ref']) for r in expected_mentions}&{digest(b['source_context_ref']) for b in held_contexts})
    assert all(r['source_context_ref']['source_manifest'] in new_manifests for r in expected_mentions)
    assert len(entries['source-articles.jsonl'])==85 and len(entries['source-modules.jsonl'])==10
    assert all(r['font_family_name_inferred_from_source_url_path'] is r['source_display_label_independently_certified_as_font_family_name'] is False for r in expected_mentions)
    return {'state':'complete_independent_third_original_link_profile_cumulative_ancestry_held_caption_and_source_span_audit_passed','manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),
        'counts':counts,'old_knowledge_manifests_verified':len(parents),'all_rows_fields_and_references_reconstructed':True,
        'both_old_overlay_manifests_scripts_outputs_002_to_001_sha_context_map_97_mentions_64_edges_33_scoped_unresolved_47_indexes_frozen':True,
        'all_919_old_eligible_contexts_fifty_old_articles_excluded_by_complete_exact_latest_knowledge_manifest_hash_map':True,
        'all_three_exact_external_provenance_inside_caption_figure_hold_refs_and_explicit_original_boolean_or_absence_fields_reconstructed_without_author_text_promotion':True,
        'all_eight_new_literal_source_link_occurrences_three_exact_existing_profile_edges_five_scoped_unresolved_eight_context_indexes_and_composed_unicode_utf8_spans_reconstructed':True,
        'all_85_original_articles_ten_modules_tables_cells_groupings_endnote_bibliography_caption_provenance_graph_refinement_name_pairing_and_profile_source_script_output_sha_frozen':True,
        'all_334_formal_family_records_and_77_source_only_manifests_typed_metadata_identities_versions_historical_fingerprints_native_readiness_flags_and_namespace_ambiguity_guards_verified':True,
        'source_link_enumeration':'Independent Markdown delimiter walker and HTMLParser events, two-old-overlay record/hash/map ancestry traversal and exact source caption/hold interval joins; no producer extraction/eligibility/ancestry helper or source/native/network request.',
        'held_alt_heading_resource_code_contexts_excluded':True,'old_heading_pairing_span_overlap':0,'native_downloads_or_inferred_font_permissions':False,
        'validator_sha256':sha(Path(__file__).read_bytes())}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); parser.add_argument('--report', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); report = validate(args.output)
        if args.report.exists():
            assert json.loads(args.report.read_bytes()) == report
        else:
            args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(report, indent=2) + '\n')
        print(json.dumps(report))
