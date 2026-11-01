#!/usr/bin/env python3
"""Reconstruct every native-link row and index from frozen original source bytes."""
import argparse
import collections
import fcntl
import hashlib
import json
from pathlib import Path

from validate_google_fonts_glossary_native_links import source_links
from validate_google_fonts_knowledge import ref
from validate_google_fonts_knowledge_increment import chain
from validate_uswds_font_metadata import digest, frozen, sha

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def read(path): return json.loads(path.read_bytes())


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, actual = frozen(output / 'manifest.json')
    p = read(ROOT / m['plan']); fp = m['input_fingerprint']
    assert (m['source_repo'], m['source_revision'], m['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    assert m['state'] == 'original_glossary_native_link_associations_prepared'
    assert sha((ROOT / m['plan']).read_bytes()) == fp['plan_sha256'] and p['maximum_new_download_bytes'] == 0
    assert output == ROOT / p['output'] == ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-term-relations-001'
    assert {file.name for file in output.iterdir()} == {'manifest.json'} | {entry['path'] for entry in m['outputs']}
    for script, value in fp['scripts'].items(): assert sha((ROOT / 'scripts' / script).read_bytes()) == value
    assert sha((ROOT / p['source_scope_qualification']).read_bytes()) == fp['source_scope_qualification_sha256'] == p['source_scope_qualification_sha256']
    q = read(ROOT / p['source_scope_qualification'])
    assert (q['repo'], q['revision'], q['data_license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    root_path = ROOT / q['existing_original_content_qualification']
    assert sha(root_path.read_bytes()) == q['existing_original_content_qualification_sha256'] == fp['original_content_qualification_sha256']
    root = read(root_path)
    def source_bytes(cache, source):
        raw = (cache / source['git_blob_sha']).read_bytes()
        assert len(raw) == source['bytes'] and sha(raw) == source['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == source['git_blob_sha']
        return raw
    grants = {}
    for path in ['cc-by-sa/README.md', 'cc-by-sa/LICENSE.txt', 'cc-by-sa/knowledge/README.md', 'cc-by-sa/knowledge/contributors.textproto']:
        source = root['verified_files'][path]; raw = source_bytes(ROOT / root['cache'], source); grants[path] = source['sha256']
        if path == 'cc-by-sa/README.md':
            assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'Attribution ShareAlike 4.0' in raw.decode()
    assert grants == fp['original_grant_source_sha256'] and grants['cc-by-sa/README.md'] == q['explicit_grant_sha256'] and grants['cc-by-sa/LICENSE.txt'] == q['license_legal_text_sha256']
    paths = p['frozen_original_glossary_manifests']; assert paths == q['frozen_original_glossary_manifests'] == fp['frozen_original_glossary_manifests']
    assert list(paths) == [f'catalog/distilled/google-fonts-knowledge/glossary-original-{i:03d}/manifest.json' for i in range(1, 6)]
    assert q['prepared_parent_glossary_manifest'] == p['prepared_parent_glossary_manifest'] == list(paths)[-1]
    assert q['prepared_parent_glossary_manifest_sha256'] == p['prepared_parent_glossary_manifest_sha256'] == paths[list(paths)[-1]]
    first = read(ROOT / next(iter(paths))); first_plan = read(ROOT / first['plan'])
    guides = chain(ROOT / first_plan['parent_original_guide_knowledge_manifest'], first_plan['parent_original_guide_knowledge_manifest_sha256'])
    hashes = {path: sha((ROOT / path).read_bytes()) for path, _, _ in guides}
    assert hashes == fp['frozen_original_guide_manifests'] == first['input_fingerprint']['all_frozen_original_guide_knowledge_manifests'] and len(guides) == 26
    for _, manifest, _ in guides:
        if 'source_boundary_refinement' in manifest:
            assert sha((ROOT / manifest['source_boundary_refinement']).read_bytes()) == manifest['input_fingerprint']['source_boundary_refinement_sha256']
    registry, terms, parent_groups, receipts, bodies, seen, sample_hashes = {}, {}, {}, {}, {}, {}, set()
    sample_count = occurrence_count = figure_count = caption_font_count = 0
    def register(path, groups):
        for file, rows in groups.items():
            for row in rows:
                rr = ref(path, file, row); key = (rr['path'], rr['record_id']); assert key not in registry; registry[key] = (row, rr)
    def resolve(rr):
        row, expected = registry[(rr['path'], rr['record_id'])]; assert rr == expected; return row
    for path, h in paths.items():
        assert sha((ROOT / path).read_bytes()) == h
        old, groups = frozen(ROOT / path); parent_groups[path] = groups; register(path, groups)
        assert (old['source_repo'], old['source_revision'], old['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
        assert old['old_records_rewritten_or_regenerated'] is old['raw_material_counters_advanced'] is False and old['model_training'] == 'not_performed'
        old_fp = old['input_fingerprint']; assert old_fp.get('prior_original_glossary_manifests', {}) == seen and old_fp['all_frozen_original_guide_knowledge_manifests'] == hashes
        assert sha((ROOT / old['plan']).read_bytes()) == old_fp['plan_sha256']
        old_plan = read(ROOT / old['plan']); assert sha((ROOT / old_plan['source_scope_qualification']).read_bytes()) == old_plan['source_scope_qualification_sha256'] == old_fp['source_scope_qualification_sha256']
        for name, value in old_fp['scripts'].items(): assert sha((ROOT / 'scripts' / name).read_bytes()) == value
        for receipt_path, receipt in old_fp['candidate_tree_metadata_receipts'].items():
            raw = (ROOT / receipt_path).read_bytes(); assert (len(raw), sha(raw)) == (receipt['bytes'], receipt['sha256'])
        for source_path, source in old_plan['sources'].items():
            receipt = {**source, 'cache': old_plan['cache']}; assert source_path not in receipts and receipt == q['source_small_text_receipts'][source_path]
            assert (source['repo'], source['revision']) == ('google/fonts', REV)
            raw = source_bytes(ROOT / receipt['cache'], source); receipts[source_path] = receipt
            if source_path.endswith('/content.md'): bodies[source_path] = raw.decode()
        for term in groups['source-glossary-terms.jsonl']:
            assert term['term_id_original'] not in terms
            terms[term['term_id_original']] = ref(path, 'source-glossary-terms.jsonl', term)
        for sample in groups['original-knowledge.jsonl']:
            value = sha(sample['decoded_source_text_original'].encode()); assert value == sample['exact_text_sha256'] and value not in sample_hashes; sample_hashes.add(value)
        sample_count += len(groups['original-knowledge.jsonl']); occurrence_count += len(groups['knowledge-occurrences.jsonl'])
        figure_count += len(groups['figure-source-associations.jsonl']); caption_font_count += len(groups.get('caption-font-metadata-reference-links.jsonl', [])); seen[path] = h
    assert receipts == q['source_small_text_receipts'] and (len(receipts), sum(row['bytes'] for row in receipts.values())) == (40, 28077)
    assert fp['original_small_text_sha256'] == {path: row['sha256'] for path, row in receipts.items()}
    assert (len(terms), sample_count, occurrence_count, figure_count, caption_font_count) == (20, 56, 57, 21, 1)
    assert sha((ROOT / p['candidate_inventory']).read_bytes()) == fp['candidate_inventory_sha256'] == p['candidate_inventory_sha256'] == q['candidate_inventory_sha256']
    inventory = read(ROOT / p['candidate_inventory']); assert (inventory['repo'], inventory['revision'], inventory['observed_term_directory_candidates']) == ('google/fonts', REV, 185)
    candidate_trees = {row['term_id_original']: row['git_tree_sha'] for row in inventory['candidate_rows']}
    expected = collections.defaultdict(list); pair_links = collections.defaultdict(list); absent_links = collections.defaultdict(list)
    def append(file, row):
        assert all(prior['sample_id'] != row['sample_id'] for prior in expected[file]); expected[file].append(row); return ref(mf, file + '.jsonl', row)
    for path, groups in parent_groups.items():
        for occurrence in groups['knowledge-occurrences.jsonl']:
            occ_ref = ref(path, 'knowledge-occurrences.jsonl', occurrence)
            original = resolve(occurrence['original_knowledge_ref'])['decoded_source_text_original']; term_id = resolve(occurrence['source_glossary_term_ref'])['term_id_original']
            for link in source_links(original, bodies[occurrence['source_path']], occurrence['source_span']):
                native_id = link['source_link_native_term_id_original']; target = terms[native_id] if native_id in terms else None
                rr = append('source-native-link-occurrences', {'sample_id': 'gf-glossary-native-link-occurrence-' + digest([occ_ref, link])[:24],
                    'source_original_paragraph_occurrence_ref': occ_ref, 'source_original_knowledge_ref': occurrence['original_knowledge_ref'],
                    'source_glossary_term_ref': occurrence['source_glossary_term_ref'], 'source_native_term_id_original': term_id, **link,
                    'target_existing_glossary_term_ref': target,
                    'target_state': 'exact_same_revision_canonical_native_id' if target else 'unresolved_original_native_id_no_delivered_target',
                    'source_native_link_or_instructions_executed': False, 'native_id_normalized_URL_decoded_or_metadata_alias_redirected': False,
                    'source_reference_promoted_to_new_definition_native_asset_or_human_preference': False})
                if target is None:
                    assert native_id in candidate_trees; absent_links[native_id].append(rr)
                else: pair_links[(term_id, native_id)].append(rr)
    for (a, b), rr in sorted(pair_links.items()):
        append('resolved-term-pair-index', {'sample_id': 'gf-glossary-native-term-pair-' + digest([terms[a], terms[b]])[:24],
            'source_native_term_id_original': a, 'target_native_term_id_original': b,
            'source_glossary_term_ref': terms[a], 'target_existing_glossary_term_ref': terms[b],
            'source_link_occurrence_refs_in_original_order': rr, 'source_occurrence_count': len(rr),
            'association_type': 'literal_original_paragraph_reference_not_semantic_equivalence_or_preference'})
    for native_id, rr in sorted(absent_links.items()):
        append('unresolved-native-term-id-index', {'sample_id': 'gf-glossary-unresolved-native-term-ID-' + digest([REV, native_id])[:24],
            'source_link_native_term_id_original': native_id, 'target_existing_glossary_term_ref': None,
            'fixed_candidate_directory_git_tree_sha': candidate_trees[native_id], 'source_link_occurrence_refs_in_original_order': rr,
            'source_occurrence_count': len(rr), 'target_state': 'known_directory_candidate_only_no_delivered_definition',
            'new_discovery_definition_or_crawl_request_inferred': False})
    assert set(actual) == {name + '.jsonl' for name in expected}
    for name, rows in expected.items(): assert rows == actual[name + '.jsonl'], name
    register(mf, actual)
    def references(value):
        if isinstance(value, dict):
            if set(value) == {'source_manifest', 'path', 'record_id', 'record_sha256'}: resolve(value)
            for child in value.values(): references(child)
        elif isinstance(value, list):
            for child in value: references(child)
    for rows in actual.values():
        for row in rows: references(row)
    links = expected['source-native-link-occurrences']
    counts = {'frozen_original_glossary_manifests': len(paths), 'frozen_native_term_metadata_records': len(terms),
              'frozen_unique_complete_original_paragraphs': sample_count, 'frozen_original_paragraph_occurrences': occurrence_count,
              'native_internal_link_source_occurrences': len(links), 'exact_existing_native_term_link_occurrences': sum(row['target_existing_glossary_term_ref'] is not None for row in links),
              'unmatched_native_term_link_occurrences': sum(row['target_existing_glossary_term_ref'] is None for row in links),
              'source_terms_with_original_links': len({row['source_native_term_id_original'] for row in links}),
              'existing_target_terms': len({row['source_link_native_term_id_original'] for row in links if row['target_existing_glossary_term_ref'] is not None}),
              'distinct_directed_existing_native_term_pairs': len(pair_links), 'unmatched_literal_native_term_ids': len(absent_links),
              'self_link_occurrences': sum(row['source_native_term_id_original'] == row['source_link_native_term_id_original'] for row in links),
              'native_term_semantic_aliases_or_crawl_requests_inferred': 0, 'new_original_paragraphs_or_occurrences': 0, 'new_native_assets_or_preference_votes': 0}
    assert counts == m['counts'] == p['preflight_not_yet_materialized'] == q['preflight_not_yet_materialized']
    assert (len(links), len(pair_links), len(absent_links)) == (127, 54, 37)
    assert sum(file.stat().st_size for file in output.iterdir()) <= p['maximum_new_payload_bytes'] == 524288
    assert p['minimum_free_bytes'] == 6442450944 and p['pending_archive_limit_bytes'] == 8589934592
    assert all(m[key] == 0 for key in ['new_source_download_bytes', 'new_native_original_files', 'new_original_knowledge_samples_or_occurrences', 'new_independent_source_candidates_or_datasets', 'new_real_human_preference_votes'])
    assert m['old_records_rewritten_or_regenerated'] is m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    return {'state': 'complete_independent_original_native_link_occurrence_target_null_pair_index_and_source_span_reference_audit_passed',
            'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts': counts,
            'all_127_source_links_54_pair_indexes_37_unresolved_ID_indexes_and_references_independently_reconstructed': True,
            'all_original_labels_markup_URLs_native_IDs_absolute_Unicode_UTF8_spans_repeats_and_null_targets_preserved': True,
            'all_40_original_small_text_members_grants_five_glossary_and_26_guide_parents_plans_scripts_outputs_and_candidate_grain_verified_without_regeneration': True,
            'source_link_execution_alias_redirect_candidate_promotion_native_preference_or_model_training_inferred': False,
            'validator_sha256': sha(Path(__file__).read_bytes()),
            'validator_source_helper_sha256': sha((ROOT / 'scripts/validate_google_fonts_glossary_native_links.py').read_bytes())}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); parser.add_argument('--report', type=Path); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output)
        if args.report:
            raw = (json.dumps(result, indent=2) + '\n').encode()
            if args.report.exists(): assert args.report.read_bytes() == raw
            else: args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_bytes(raw)
        print(json.dumps(result))
