"""Independent full reconstruction of guide paragraph native links and article-to-term indexes."""
import argparse
import collections
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil

from validate_google_fonts_guide_native_urls import source_links
from validate_google_fonts_guide_zero_native_links import checked_zero_source_refs
from validate_google_fonts_guide_source_receipts_line_endings import original_receipt_binding
from validate_google_fonts_knowledge import fields, ref
from validate_google_fonts_guide_article_metadata import checked_article_metadata
from validate_google_fonts_knowledge_increment import chain
from validate_uswds_font_metadata import digest, frozen, sha

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def read(path):
    return json.loads(path.read_bytes())


def validate(output):
    output = output.resolve()
    mf = str((output / 'manifest.json').relative_to(ROOT))
    m, actual = frozen(output / 'manifest.json')
    p = read(ROOT / m['plan'])
    fp = m['input_fingerprint']
    assert m['state'] == 'original_guide_paragraph_native_glossary_link_associations_prepared'
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['source_repo'], p['source_revision'], p['data_license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    assert output == ROOT / p['output'] and re.fullmatch(r'catalog/distilled/google-fonts-knowledge/guide-native-links-[0-9]{3}', p['output'])
    assert sha((ROOT / m['plan']).read_bytes()) == fp['plan_sha256']
    assert {x.name for x in output.iterdir()} == {'manifest.json'} | {x['path'] for x in m['outputs']}
    assert p['maximum_new_download_bytes'] == 0
    for fingerprints in (fp['scripts'], p['preparer_script_fingerprints']):
        for script, value in fingerprints.items():
            assert Path(script).name == script and sha((ROOT / 'scripts' / script).read_bytes()) == value
    anchor_path = ROOT / p['qualification_anchor_plan']
    assert sha(anchor_path.read_bytes()) == p['qualification_anchor_plan_sha256'] == fp['qualification_anchor_plan_sha256']
    anchor = read(anchor_path)
    parents = p['frozen_original_glossary_manifests']
    assert parents == fp['frozen_original_glossary_manifests'] == anchor['frozen_original_glossary_manifests']
    assert list(parents) == [f'catalog/distilled/google-fonts-knowledge/glossary-original-{i:03d}/manifest.json' for i in range(1, 32)]
    first = read(ROOT / list(parents)[0])
    first_plan = read(ROOT / first['plan'])
    guides = chain(ROOT / first_plan['parent_original_guide_knowledge_manifest'], first_plan['parent_original_guide_knowledge_manifest_sha256'])
    guides_hash = {path: sha((ROOT / path).read_bytes()) for path, _, _ in guides}
    assert len(guides) == 26 and guides_hash == p['frozen_original_guide_knowledge_manifests'] == fp['frozen_original_guide_knowledge_manifests'] == anchor['frozen_original_guide_knowledge_manifests']
    uri_path = ROOT / p['literal_glossary_URI_qualification']
    assert sha(uri_path.read_bytes()) == fp['literal_glossary_URI_qualification_sha256'] == p['literal_glossary_URI_qualification_sha256']
    uri_q = read(uri_path)
    assert uri_q['state'] == 'two_observed_literal_guide_glossary_URI_shapes_qualified_candidate_evidence_not_materialized_graph_edges'
    assert (uri_q['source_repo'], uri_q['source_revision'], uri_q['data_license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    assert uri_q['frozen_original_guide_knowledge_manifests'] == guides_hash and uri_q['frozen_original_glossary_manifests'] == parents
    assert m['literal_glossary_URI_qualification'] == p['literal_glossary_URI_qualification'] and uri_q['exact_literal_link_shape'] == p['exact_original_native_link_shape']
    for script, value in uri_q['qualification_script_fingerprints'].items():
        assert Path(script).name == script and sha((ROOT / 'scripts' / script).read_bytes()) == value
    registry = {}

    def register(path, file, rows):
        for row in rows:
            rr = ref(path, file, row)
            key = rr['path'], rr['record_id']
            assert key not in registry
            registry[key] = row, rr

    def resolve(rr):
        row, expected = registry[(rr['path'], rr['record_id'])]
        assert expected == rr
        return row

    terms = {}
    seen = {}
    totals = collections.Counter()
    text_hashes = set()
    for path, value in parents.items():
        assert sha((ROOT / path).read_bytes()) == value
        old, groups = frozen(ROOT / path)
        assert (old['source_repo'], old['source_revision'], old['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
        assert old['old_records_rewritten_or_regenerated'] is old['raw_material_counters_advanced'] is False
        oldfp = old['input_fingerprint']
        assert oldfp.get('prior_original_glossary_manifests', {}) == seen and oldfp['all_frozen_original_guide_knowledge_manifests'] == guides_hash
        assert sha((ROOT / old['plan']).read_bytes()) == oldfp['plan_sha256']
        plan = read(ROOT / old['plan'])
        assert sha((ROOT / plan['source_scope_qualification']).read_bytes()) == plan['source_scope_qualification_sha256'] == oldfp['source_scope_qualification_sha256']
        for script, h in oldfp['scripts'].items():
            assert sha((ROOT / 'scripts' / script).read_bytes()) == h
        for file, receipt in oldfp['candidate_tree_metadata_receipts'].items():
            raw = (ROOT / file).read_bytes()
            assert (len(raw), sha(raw)) == (receipt['bytes'], receipt['sha256'])
        register(path, 'source-glossary-terms.jsonl', groups['source-glossary-terms.jsonl'])
        for row in groups['source-glossary-terms.jsonl']:
            native = row['term_id_original']
            assert native not in terms
            terms[native] = ref(path, 'source-glossary-terms.jsonl', row)
        for row in groups['original-knowledge.jsonl']:
            value_hash = sha(row['decoded_source_text_original'].encode())
            assert value_hash == row['exact_text_sha256'] and value_hash not in text_hashes
            text_hashes.add(value_hash)
        totals.update(terms=len(groups['source-glossary-terms.jsonl']), samples=len(groups['original-knowledge.jsonl']),
                      occurrences=len(groups['knowledge-occurrences.jsonl']), figures=len(groups['figure-source-associations.jsonl']),
                      caption_links=len(groups.get('caption-font-metadata-reference-links.jsonl', [])))
        seen[path] = value
    assert (totals['terms'], totals['samples'], totals['occurrences'], totals['figures'], totals['caption_links']) == (185, 505, 534, 192, 53)
    assert p['frozen_glossary_scope'] == {'terms': 185, 'unique_original_paragraphs': 505, 'paragraph_occurrences': 534, 'figures': 192, 'caption_font_metadata_references': 53}
    inventory_path = ROOT / anchor['candidate_inventory']
    assert sha(inventory_path.read_bytes()) == anchor['candidate_inventory_sha256'] == fp['candidate_inventory_sha256']
    inventory = read(inventory_path)
    assert (inventory['repo'], inventory['revision'], inventory['observed_term_directory_candidates']) == ('google/fonts', REV, 185)
    trees = {row['term_id_original']: row['git_tree_sha'] for row in inventory['candidate_rows']}
    assert set(trees) == set(terms)
    base_path = ROOT / anchor['frozen_native_link_association_manifest']
    assert sha(base_path.read_bytes()) == anchor['frozen_native_link_association_manifest_sha256'] == fp['frozen_native_link_association_manifest_sha256']
    _, bg = frozen(base_path)
    assert len(bg['source-native-link-occurrences.jsonl']) == 127 and sum(r['target_existing_glossary_term_ref'] is None for r in bg['source-native-link-occurrences.jsonl']) == 72
    overlays = anchor['frozen_native_target_resolution_manifests']
    assert overlays == fp['frozen_native_target_resolution_manifests'] and len(overlays) == 10
    overlay_count = 0
    for path, value in overlays.items():
        assert sha((ROOT / path).read_bytes()) == value
        _, groups = frozen(ROOT / path)
        overlay_count += len(groups['native-target-resolution-overlays.jsonl'])
    assert overlay_count == 72
    completed = p['completed_later_glossary_native_link_manifests']
    assert completed == fp['completed_later_glossary_native_link_manifests'] and len(completed) == 21
    seen = {}
    completed_ids = set()
    later_totals = collections.Counter()
    for i, (path, value) in enumerate(completed.items(), 1):
        assert path == f'catalog/distilled/google-fonts-knowledge/glossary-later-native-links-{i:03d}/manifest.json' and sha((ROOT / path).read_bytes()) == value
        old, _ = frozen(ROOT / path)
        assert old['input_fingerprint']['prior_later_source_relation_manifests'] == seen
        assert old['input_fingerprint']['frozen_original_glossary_manifests'] == parents
        for script, h in old['input_fingerprint']['scripts'].items():
            assert sha((ROOT / 'scripts' / script).read_bytes()) == h
        ids = old['source_native_term_ids_original']
        assert not completed_ids & set(ids)
        completed_ids.update(ids)
        later_totals.update(old['counts'])
        seen[path] = value
    assert len(completed_ids) == 165 and not completed_ids & set(anchor['excluded_original_base_source_term_ids'])
    assert completed_ids | set(anchor['excluded_original_base_source_term_ids']) == set(terms)
    assert (later_totals['selected_complete_original_paragraph_occurrences'], later_totals['original_native_paragraph_link_occurrences'], later_totals['distinct_directed_native_term_pairs']) == (477, 856, 849)

    def source_bytes(cache, receipt):
        raw = (cache / receipt['git_blob_sha']).read_bytes()
        assert len(raw) == receipt['bytes'] and sha(raw) == receipt['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == receipt['git_blob_sha']
        return raw

    grant_path = ROOT / anchor['existing_original_content_qualification']
    assert sha(grant_path.read_bytes()) == anchor['existing_original_content_qualification_sha256'] == fp['original_content_qualification_sha256']
    grant = read(grant_path)
    grants = {}
    for path in ('cc-by-sa/README.md', 'cc-by-sa/LICENSE.txt', 'cc-by-sa/knowledge/README.md', 'cc-by-sa/knowledge/contributors.textproto'):
        raw = source_bytes(ROOT / grant['cache'], grant['verified_files'][path])
        grants[path] = sha(raw)
        if path == 'cc-by-sa/README.md':
            assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'ShareAlike 4.0 International' in raw.decode()
    assert grants == fp['original_grant_source_sha256'] == p['explicit_source_grant_sha256']
    assert grants['cc-by-sa/README.md'] == anchor['explicit_grant_sha256'] and grants['cc-by-sa/LICENSE.txt'] == anchor['license_legal_text_sha256']
    articles = []
    occurrences = []
    plans = {}
    unique_guide_hashes = set()
    for path, old, groups in guides:
        plans[path] = (old['plan'], read(ROOT / old['plan']))
        for file in ('source-articles.jsonl', 'original-knowledge.jsonl', 'knowledge-occurrences.jsonl'):
            register(path, file, groups[file])
        articles.extend(ref(path, 'source-articles.jsonl', row) for row in groups['source-articles.jsonl'])
        occurrences.extend((row, ref(path, 'knowledge-occurrences.jsonl', row)) for row in groups['knowledge-occurrences.jsonl'])
        for row in groups['original-knowledge.jsonl']:
            value = sha(row['decoded_source_text_original'].encode())
            assert value == row['exact_text_sha256'] and value not in unique_guide_hashes
            unique_guide_hashes.add(value)
    assert len(articles) == len({resolve(rr)['lesson_id_original'] for rr in articles}) == 85 and len(occurrences) == 1283 and len(unique_guide_hashes) == 1277
    assert p['frozen_guide_scope'] == {'articles': 85, 'unique_original_paragraphs': 1277, 'paragraph_occurrences': 1283, 'modules': 10}
    previous = p['prior_guide_native_link_manifests']
    assert previous == fp['prior_guide_native_link_manifests']
    seen = {}
    done = set()
    for i, (path, value) in enumerate(previous.items(), 1):
        assert path == f'catalog/distilled/google-fonts-knowledge/guide-native-links-{i:03d}/manifest.json' and sha((ROOT / path).read_bytes()) == value
        old, _ = frozen(ROOT / path)
        assert old['input_fingerprint']['prior_guide_native_link_manifests'] == seen
        assert old['input_fingerprint']['frozen_original_guide_knowledge_manifests'] == guides_hash and old['input_fingerprint']['frozen_original_glossary_manifests'] == parents
        for script, h in old['input_fingerprint']['scripts'].items():
            assert sha((ROOT / 'scripts' / script).read_bytes()) == h
        ids = old['source_lesson_ids_original']
        assert not done & set(ids)
        done.update(ids)
        seen[path] = value
    assert len(previous) == int(output.name.rsplit('-', 1)[1]) - 1
    selected = p['selected_source_article_refs_in_original_order']
    excluded_refs, zero_proof = checked_zero_source_refs(p, articles, occurrences, resolve, plans)
    assert excluded_refs == p['existing_zero_only_source_article_refs'] == fp['existing_zero_only_source_article_refs']
    assert zero_proof == p['zero_source_qualification_proof'] == fp['zero_source_qualification_proof']
    assert not {resolve(rr)['lesson_id_original'] for rr in excluded_refs} & done
    assert m['existing_zero_only_source_evidence_article_count_shared_not_new'] == len(excluded_refs) and m['zero_sources_materialized_as_empty_graph_batches'] is False
    remaining = [rr for rr in articles if resolve(rr)['lesson_id_original'] not in done and rr not in excluded_refs]
    assert 0 < len(selected) <= 3 and remaining and selected == [rr for rr in remaining if rr['source_manifest'] == remaining[0]['source_manifest']][:3]
    selected_ids = [resolve(rr)['lesson_id_original'] for rr in selected]
    assert selected_ids == p['selected_source_lesson_ids_in_original_order'] == m['source_lesson_ids_original'] and selected == m['source_article_refs_in_original_order']
    receipts = {}
    bodies = {}
    guide_groups = {path: groups for path, _, groups in guides}
    verified_inactive_comments = []
    identity_bindings = {}
    for article_ref in selected:
        article = resolve(article_ref)
        source_plan_path, plan = plans[article_ref['source_manifest']]
        for path in (article['source_path'], article['source_body_path']):
            receipt, binding = original_receipt_binding(source_plan_path, plan, article, article_ref, path)
            assert receipt == p['source_small_text_receipts'][path] and binding == p['source_small_text_identity_bindings'][path]
            identity_bindings[path] = binding
            raw = source_bytes(ROOT / receipt['cache'], receipt)
            assert len(raw) <= p['maximum_source_text_member_bytes'] == 131072
            if path == article['source_path']:
                assert sha(raw) == article['source_file_sha256'] and receipt['git_blob_sha'] == article['source_git_blob_sha']
                active_fields, comment_refs = checked_article_metadata(raw.decode(), article, article_ref, plan, guide_groups[article_ref['source_manifest']])
                assert active_fields == article['source_fields_original_in_order']
                verified_inactive_comments.extend(comment_refs)
            else:
                assert sha(raw) == article['source_body_sha256']
                bodies[path] = raw.decode()
            receipts[path] = receipt
    assert identity_bindings == p['source_small_text_identity_bindings'] == fp['source_small_text_identity_bindings']
    assert m['source_receipt_identity_scope'] == p['source_receipt_identity_scope']
    assert receipts == p['source_small_text_receipts'] and len(receipts) == p['source_small_text_members_reused_without_download'] == 2 * len(selected)
    assert sum(r['bytes'] for r in receipts.values()) == p['source_small_text_bytes_reused_without_download'] == m['source_small_text_bytes_reused'] <= p['maximum_selected_source_text_bytes'] == 262144
    assert {path: r['sha256'] for path, r in receipts.items()} == fp['original_source_small_text_sha256']

    # Reconstruct every new row using this auditor's URL cursor and independent record hashes.
    expected = collections.defaultdict(list)
    pairs = collections.defaultdict(list)
    unknown = collections.defaultdict(list)
    paragraph_count = 0

    def append(file, row):
        assert all(old['sample_id'] != row['sample_id'] for old in expected[file])
        expected[file].append(row)
        return ref(mf, file + '.jsonl', row)

    for occurrence, occurrence_ref in occurrences:
        article_ref = occurrence['source_article_ref']
        if article_ref not in selected:
            continue
        article = resolve(article_ref)
        lesson = article['lesson_id_original']
        assert occurrence['source_path'] == article['source_body_path'] and occurrence['source_file_sha256'] == article['source_body_sha256']
        assert occurrence['source_git_blob_sha'] == receipts[occurrence['source_path']]['git_blob_sha']
        paragraph_count += 1
        original = resolve(occurrence['original_knowledge_ref'])['decoded_source_text_original']
        for link in source_links(original, bodies[occurrence['source_path']], occurrence['source_span']):
            native = link['source_link_native_term_id_original']
            rr = append('source-native-link-occurrences', {
                'sample_id': 'gf-guide-native-link-' + digest([occurrence_ref, link])[:24],
                'source_original_paragraph_occurrence_ref': occurrence_ref,
                'source_original_knowledge_ref': occurrence['original_knowledge_ref'],
                'source_article_ref': article_ref, 'source_lesson_id_original': lesson, **link,
                'target_existing_glossary_term_ref': terms.get(native),
                'target_state': 'exact_same_revision_canonical_native_id' if native in terms else 'unresolved_original_literal_native_ID_no_delivered_target',
                'source_native_link_or_instructions_executed': False,
                'native_id_normalized_URL_decoded_or_metadata_alias_redirected': False,
                'article_authors_reviewers_or_actual_voters_inferred_from_link': False,
                'source_reference_promoted_to_new_definition_native_asset_or_human_preference': False})
            if native in terms:
                pairs[(lesson, native)].append(rr)
            else:
                unknown[native].append(rr)
    article_by_lesson = {resolve(rr)['lesson_id_original']: rr for rr in selected}
    for (lesson, native), refs in sorted(pairs.items()):
        append('resolved-article-term-pair-index', {
            'sample_id': 'gf-guide-native-pair-' + digest([article_by_lesson[lesson], terms[native]])[:24],
            'source_lesson_id_original': lesson, 'target_native_term_id_original': native,
            'source_article_ref': article_by_lesson[lesson], 'target_existing_glossary_term_ref': terms[native],
            'source_link_occurrence_refs_in_original_order': refs, 'source_occurrence_count': len(refs),
            'association_type': 'literal_original_guide_paragraph_reference_not_metadata_navigation_semantic_equivalence_or_preference'})
    for native, refs in sorted(unknown.items()):
        append('unresolved-native-term-id-index', {
            'sample_id': 'gf-guide-unresolved-native-ID-' + digest([REV, native])[:24],
            'source_link_native_term_id_original': native, 'target_existing_glossary_term_ref': None,
            'fixed_candidate_directory_git_tree_sha': trees.get(native),
            'source_link_occurrence_refs_in_original_order': refs, 'source_occurrence_count': len(refs),
            'target_state': 'original_literal_native_ID_without_delivered_same_revision_target',
            'new_discovery_definition_or_crawl_request_inferred': False})
    assert set(actual) == {file + '.jsonl' for file, rows in expected.items() if rows}
    for file, rows in expected.items():
        assert actual.get(file + '.jsonl', []) == rows, file
    for file, rows in actual.items():
        register(mf, file, rows)

    def references(value):
        if isinstance(value, dict):
            if set(value) == {'source_manifest', 'path', 'record_id', 'record_sha256'}:
                resolve(value)
            for child in value.values():
                references(child)
        elif isinstance(value, list):
            for child in value:
                references(child)

    for rows in actual.values():
        for row in rows:
            references(row)
    links = expected['source-native-link-occurrences']
    counts = {'selected_source_articles': len(selected), 'selected_complete_original_paragraph_occurrences': paragraph_count,
              'frozen_source_article_records': 85, 'frozen_target_native_term_records': 185,
              'original_native_paragraph_link_occurrences': len(links),
              'exact_native_target_link_occurrences': sum(row['target_existing_glossary_term_ref'] is not None for row in links),
              'unmatched_original_native_ID_link_occurrences': sum(row['target_existing_glossary_term_ref'] is None for row in links),
              'distinct_directed_article_term_pairs': len(pairs), 'unmatched_literal_native_IDs': len(unknown)}
    assert links and counts == m['counts'] == p['preflight_not_yet_materialized']
    assert sum(file.stat().st_size for file in output.iterdir()) <= p['maximum_new_payload_bytes'] == 524288
    assert p['minimum_free_bytes'] == 6442450944 and p['pending_archive_limit_bytes'] == 8589934592 and shutil.disk_usage(ROOT).free >= p['minimum_free_bytes']
    assert all(m[key] == 0 for key in ('new_source_download_bytes', 'new_native_original_files', 'new_original_knowledge_samples_or_occurrences', 'new_independent_source_candidates_or_datasets', 'new_real_human_preference_votes'))
    assert m['raw_material_counters_advanced'] is m['old_records_rewritten_or_regenerated'] is False and m['model_training'] == 'not_performed'
    return {'state': 'complete_independent_guide_original_paragraph_native_link_repeat_target_reference_and_pair_index_audit_passed',
            'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts': counts,
            'all_original_source_small_text_bytes_article_metadata_author_fields_paragraph_occurrences_labels_URLs_native_IDs_spans_repeats_targets_and_record_refs_independently_reconstructed': True,
            'frozen_85_article_26_guide_185_term_31_glossary_and_old127_72null_72overlay_later165_856link_scope_verified': True,
            'source_native_alias_crawl_asset_permission_authorship_preference_or_new_definition_inferred': False,
            'verified_existing_inactive_metadata_comment_refs': verified_inactive_comments,
            'commented_fields_or_targets_promoted_to_active_navigation_or_next_work': False,
            'shared_existing_zero_source_qualification_proof': zero_proof,
            'zero_sources_materialized_as_empty_graph_batches_or_original_knowledge_deleted': False,
            'validator_sha256': sha(Path(__file__).read_bytes()),
            'independent_helper_fingerprints': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in ('validate_google_fonts_guide_native_urls.py', 'validate_google_fonts_knowledge.py', 'validate_google_fonts_knowledge_increment.py', 'validate_uswds_font_metadata.py', 'validate_google_fonts_guide_source_receipts_line_endings.py', 'validate_google_fonts_guide_article_metadata.py', 'validate_google_fonts_guide_zero_native_links.py')}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = validate(args.output)
        raw = (json.dumps(result, indent=2) + '\n').encode()
        if args.report.exists():
            assert args.report.read_bytes() == raw
        else:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_bytes(raw)
        print(json.dumps(result))
