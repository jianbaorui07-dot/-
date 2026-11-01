#!/usr/bin/env python3
"""Trace original native term references without regenerating accepted knowledge."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import shutil
import tempfile

from collect_source_font_metadata import checked as checked_source
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain
from distill_rico_annotation_metadata import digest, encode, sha
from google_fonts_glossary_ancestry import verified_glossary_parents
from google_fonts_glossary_native_links import PATTERN, exact_native_target, paragraph_links
from google_fonts_knowledge_source import source_ref

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
SCRIPTS = ['distill_google_fonts_glossary_term_relations.py', 'google_fonts_glossary_native_links.py',
           'google_fonts_glossary_ancestry.py', 'distill_google_fonts_knowledge_increment.py',
           'google_fonts_knowledge_source.py', 'collect_source_font_metadata.py',
           'distill_rico_annotation_metadata.py', 'distill_uswds_type_spacing.py']


def read(path):
    return json.loads(path.read_bytes())


def build(plan_path, output):
    plan_path, output = plan_path.resolve(), output.resolve()
    p = read(plan_path)
    assert (p['source_repo'], p['source_revision'], p['maximum_new_download_bytes']) == ('google/fonts', REV, 0)
    assert output == ROOT / p['output'] == ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-term-relations-001'
    assert (p['maximum_new_payload_bytes'], p['minimum_free_bytes'], p['pending_archive_limit_bytes']) == (524288, 6442450944, 8589934592)
    qpath = ROOT / p['source_scope_qualification']
    assert sha(qpath.read_bytes()) == p['source_scope_qualification_sha256']
    q = read(qpath)
    assert (q['repo'], q['revision'], q['data_license'], q['original_native_link_shape']) == ('google/fonts', REV, 'CC-BY-SA-4.0', PATTERN)
    assert p['frozen_original_glossary_manifests'] == q['frozen_original_glossary_manifests']
    assert p['preflight_not_yet_materialized'] == q['preflight_not_yet_materialized']
    root_path = ROOT / q['existing_original_content_qualification']
    assert sha(root_path.read_bytes()) == q['existing_original_content_qualification_sha256']
    root = read(root_path); grants = {}
    for path in ['cc-by-sa/README.md', 'cc-by-sa/LICENSE.txt', 'cc-by-sa/knowledge/README.md', 'cc-by-sa/knowledge/contributors.textproto']:
        source = root['verified_files'][path]
        raw = (ROOT / root['cache'] / source['git_blob_sha']).read_bytes(); checked_source(raw, source)
        grants[path] = source['sha256']
        if path == 'cc-by-sa/README.md':
            assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'Attribution ShareAlike 4.0' in raw.decode()
    assert grants['cc-by-sa/README.md'] == q['explicit_grant_sha256'] and grants['cc-by-sa/LICENSE.txt'] == q['license_legal_text_sha256']
    parents = p['frozen_original_glossary_manifests']
    first = read(ROOT / next(iter(parents))); first_plan = read(ROOT / first['plan'])
    guides = knowledge_chain(ROOT / first_plan['parent_original_guide_knowledge_manifest'], first_plan['parent_original_guide_knowledge_manifest_sha256'])
    guide_hashes = {path: sha((ROOT / path).read_bytes()) for path, _, _ in guides}
    assert guide_hashes == first['input_fingerprint']['all_frozen_original_guide_knowledge_manifests'] and len(guides) == 26
    for _, manifest, _ in guides:
        if 'source_boundary_refinement' in manifest:
            assert sha((ROOT / manifest['source_boundary_refinement']).read_bytes()) == manifest['input_fingerprint']['source_boundary_refinement_sha256']
    known = {}
    counts_old, _ = verified_glossary_parents({'prior_original_glossary_manifests': parents}, q, guide_hashes, known)
    assert dict(counts_old) == {'samples': 56, 'occurrences': 57, 'terms': 20, 'figures': 21, 'caption_font_links': 1}
    assert sha((ROOT / p['candidate_inventory']).read_bytes()) == p['candidate_inventory_sha256'] == q['candidate_inventory_sha256']
    inventory = read(ROOT / p['candidate_inventory'])
    assert (inventory['repo'], inventory['revision'], inventory['observed_term_directory_candidates']) == ('google/fonts', REV, 185)
    candidate_trees = {row['term_id_original']: row['git_tree_sha'] for row in inventory['candidate_rows']}
    registry, terms, source_receipts, bodies = {}, {}, {}, {}
    groups = {}
    for path, h in parents.items():
        m, g = checked_manifest(ROOT / path, h); parent_plan = read(ROOT / m['plan'])
        groups[path] = g
        for file, rows in g.items():
            for row in rows:
                key = (str((Path(path).parent / file)), row['sample_id'])
                assert key not in registry
                registry[key] = (row, source_ref(path, file, row))
        for row in g['source-glossary-terms.jsonl']:
            assert row['term_id_original'] not in terms
            terms[row['term_id_original']] = source_ref(path, 'source-glossary-terms.jsonl', row)
        for source_path, source in parent_plan['sources'].items():
            receipt = {**source, 'cache': parent_plan['cache']}
            assert source_path not in source_receipts and receipt == q['source_small_text_receipts'][source_path]
            raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes(); checked_source(raw, source)
            source_receipts[source_path] = receipt
            if source_path.endswith('/content.md'):
                bodies[source_path] = raw.decode()
    assert source_receipts == q['source_small_text_receipts'] and len(source_receipts) == 40 and sum(row['bytes'] for row in source_receipts.values()) == 28077
    def resolve(rr):
        row, expected = registry[(rr['path'], rr['record_id'])]
        assert expected == rr
        return row
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'source_scope_qualification_sha256': sha(qpath.read_bytes()),
          'original_content_qualification_sha256': sha(root_path.read_bytes()), 'original_grant_source_sha256': grants,
          'frozen_original_glossary_manifests': parents, 'frozen_original_guide_manifests': guide_hashes,
          'candidate_inventory_sha256': p['candidate_inventory_sha256'],
          'original_small_text_sha256': {path: row['sha256'] for path, row in source_receipts.items()},
          'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m, _ = checked_manifest(output / 'manifest.json', sha((output / 'manifest.json').read_bytes()))
        assert m['input_fingerprint'] == fp
        assert {file.name for file in output.iterdir()} == {'manifest.json'} | {entry['path'] for entry in m['outputs']}
        print(json.dumps({'state': 'unchanged_after_source_parent_script_reference_and_output_SHA_verification', 'counts': m['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT)); generated = collections.defaultdict(list)
    pairs, unresolved = collections.defaultdict(list), collections.defaultdict(list)
    def add(file, row):
        assert all(old['sample_id'] != row['sample_id'] for old in generated[file])
        generated[file].append(row)
        return source_ref(mf, file + '.jsonl', row)
    for path, g in groups.items():
        for occurrence in g['knowledge-occurrences.jsonl']:
            occ_ref = source_ref(path, 'knowledge-occurrences.jsonl', occurrence)
            sample = resolve(occurrence['original_knowledge_ref']); term = resolve(occurrence['source_glossary_term_ref'])
            body = bodies[occurrence['source_path']]
            for parsed in paragraph_links(sample['decoded_source_text_original'], body, occurrence['source_span']):
                target_id = parsed['source_link_native_term_id_original']; target = exact_native_target(target_id, terms)
                row = {'sample_id': 'gf-glossary-native-link-occurrence-' + digest([occ_ref, parsed])[:24],
                       'source_original_paragraph_occurrence_ref': occ_ref, 'source_original_knowledge_ref': occurrence['original_knowledge_ref'],
                       'source_glossary_term_ref': occurrence['source_glossary_term_ref'], 'source_native_term_id_original': term['term_id_original'],
                       **parsed, 'target_existing_glossary_term_ref': target,
                       'target_state': 'exact_same_revision_canonical_native_id' if target else 'unresolved_original_native_id_no_delivered_target',
                       'source_native_link_or_instructions_executed': False, 'native_id_normalized_URL_decoded_or_metadata_alias_redirected': False,
                       'source_reference_promoted_to_new_definition_native_asset_or_human_preference': False}
                rr = add('source-native-link-occurrences', row)
                if target:
                    pairs[(term['term_id_original'], target_id)].append(rr)
                else:
                    assert target_id in candidate_trees
                    unresolved[target_id].append(rr)
    for (source_id, target_id), refs in sorted(pairs.items()):
        add('resolved-term-pair-index', {'sample_id': 'gf-glossary-native-term-pair-' + digest([terms[source_id], terms[target_id]])[:24],
            'source_native_term_id_original': source_id, 'target_native_term_id_original': target_id,
            'source_glossary_term_ref': terms[source_id], 'target_existing_glossary_term_ref': terms[target_id],
            'source_link_occurrence_refs_in_original_order': refs, 'source_occurrence_count': len(refs),
            'association_type': 'literal_original_paragraph_reference_not_semantic_equivalence_or_preference'})
    for target_id, refs in sorted(unresolved.items()):
        add('unresolved-native-term-id-index', {'sample_id': 'gf-glossary-unresolved-native-term-ID-' + digest([REV, target_id])[:24],
            'source_link_native_term_id_original': target_id, 'target_existing_glossary_term_ref': None,
            'fixed_candidate_directory_git_tree_sha': candidate_trees[target_id], 'source_link_occurrence_refs_in_original_order': refs,
            'source_occurrence_count': len(refs), 'target_state': 'known_directory_candidate_only_no_delivered_definition',
            'new_discovery_definition_or_crawl_request_inferred': False})
    links = generated['source-native-link-occurrences']
    counts = {'frozen_original_glossary_manifests': 5, 'frozen_native_term_metadata_records': len(terms),
              'frozen_unique_complete_original_paragraphs': counts_old['samples'], 'frozen_original_paragraph_occurrences': counts_old['occurrences'],
              'native_internal_link_source_occurrences': len(links), 'exact_existing_native_term_link_occurrences': sum(row['target_existing_glossary_term_ref'] is not None for row in links),
              'unmatched_native_term_link_occurrences': sum(row['target_existing_glossary_term_ref'] is None for row in links),
              'source_terms_with_original_links': len({row['source_native_term_id_original'] for row in links}),
              'existing_target_terms': len({row['source_link_native_term_id_original'] for row in links if row['target_existing_glossary_term_ref'] is not None}),
              'distinct_directed_existing_native_term_pairs': len(pairs), 'unmatched_literal_native_term_ids': len(unresolved),
              'self_link_occurrences': sum(row['source_native_term_id_original'] == row['source_link_native_term_id_original'] for row in links),
              'native_term_semantic_aliases_or_crawl_requests_inferred': 0, 'new_original_paragraphs_or_occurrences': 0, 'new_native_assets_or_preference_votes': 0}
    assert counts == p['preflight_not_yet_materialized']
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in generated.items()}
    m = {'state': 'original_glossary_native_link_associations_prepared', 'source_repo': 'google/fonts', 'source_revision': REV,
         'license': 'CC-BY-SA-4.0', 'plan': str(plan_path.relative_to(ROOT)), 'source_scope_qualification': p['source_scope_qualification'],
         'input_fingerprint': fp, 'counts': counts, 'attribution': 'Original Google Fonts Knowledge glossary paragraph references; no per-term authors invented.',
         'new_source_download_bytes': 0, 'new_native_original_files': 0, 'new_original_knowledge_samples_or_occurrences': 0,
         'new_independent_source_candidates_or_datasets': 0, 'new_real_human_preference_votes': 0,
         'old_records_rewritten_or_regenerated': False, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
         'limitations': ['Exact original paragraph links are source references, not semantic equivalence, recommendations, human votes, new term definitions or external acquisition instructions. All five accepted glossary and 26 guide histories stay frozen; source paragraph samples/occurrences are verified, not regenerated or newly counted.',
                         'Only exact canonical same-version native IDs among twenty existing terms resolve. Alternate-ID metadata, URL decoding, casefold and fuzzy matching are excluded; unmatched targets remain null and their 37 fixed directory candidates are not new discoveries or delivered definitions.',
                         'Original labels/markup/URL/native IDs and complete Unicode/UTF8 spans, source occurrences and repeated term-pair relations remain intact. Metadata excerpts, figure captions, code fences and promotional blocks are outside this paragraph-link scope. No native assets, link navigation, source execution, new source/design/preference, raw/Release cursor or model weights.'],
         'outputs': [{'path': name, 'rows': len(generated[name[:-6]]), 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode()
    size = sum(len(raw) for raw in files.values()); assert size <= p['maximum_new_payload_bytes']
    assert shutil.disk_usage(ROOT).free >= p['minimum_free_bytes'] + size
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.native-link-stage-', dir=output.parent) as temp:
        stage = Path(temp) / 'checked'; stage.mkdir()
        for name, raw in files.items(): (stage / name).write_bytes(raw)
        stage.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True); parser.add_argument('--output', type=Path, required=True); parser.add_argument('--offline', action='store_true'); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
