"""Trace exact native glossary references inside existing complete guide paragraphs."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

from collect_source_font_metadata import checked as checked_source
from distill_google_fonts_glossary_axis_controls import frozen_native_history
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain
from distill_rico_annotation_metadata import digest, encode, sha
from google_fonts_glossary_ancestry import verified_glossary_parents
from google_fonts_guide_native_urls import PATTERN, paragraph_links
from google_fonts_guide_zero_native_links import zero_source_refs
from google_fonts_knowledge_source import source_ref
from google_fonts_guide_source_receipts_line_endings import qualified_receipt

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
SCRIPTS = ['distill_google_fonts_guide_native_links_nonempty.py', 'prepare_google_fonts_guide_native_links_plan_nonempty.py', 'google_fonts_guide_zero_native_links.py', 'google_fonts_guide_source_receipts_line_endings.py',
           'collect_source_font_metadata.py', 'distill_google_fonts_glossary_axis_controls.py',
           'distill_google_fonts_knowledge_increment.py', 'distill_rico_annotation_metadata.py',
           'distill_uswds_type_spacing.py', 'google_fonts_glossary_ancestry.py',
           'google_fonts_guide_native_urls.py', 'google_fonts_knowledge_source.py']


def read(path):
    return json.loads(path.read_bytes())


def build(plan_path, output):
    plan_path = plan_path.resolve()
    output = output.resolve()
    p = read(plan_path)
    assert str(plan_path.relative_to(ROOT)).startswith('intake/discovery/')
    assert (p['source_repo'], p['source_revision'], p['data_license'], p['maximum_new_download_bytes']) == ('google/fonts', REV, 'CC-BY-SA-4.0', 0)
    assert output == ROOT / p['output'] and re.fullmatch(r'catalog/distilled/google-fonts-knowledge/guide-native-links-[0-9]{3}', p['output'])
    assert (p['maximum_new_payload_bytes'], p['minimum_free_bytes'], p['pending_archive_limit_bytes'], p['maximum_source_text_member_bytes'], p['maximum_selected_source_text_bytes']) == (524288, 6442450944, 8589934592, 131072, 262144)
    assert p['exact_original_native_link_shape'] == PATTERN
    for name, value in p['preparer_script_fingerprints'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == value
    anchor_path = ROOT / p['qualification_anchor_plan']
    assert sha(anchor_path.read_bytes()) == p['qualification_anchor_plan_sha256']
    anchor = read(anchor_path)
    parents = p['frozen_original_glossary_manifests']
    guides_hash = p['frozen_original_guide_knowledge_manifests']
    assert parents == anchor['frozen_original_glossary_manifests'] and guides_hash == anchor['frozen_original_guide_knowledge_manifests']
    q = {**anchor, 'prepared_parent_glossary_manifest': anchor['prepared_parent_original_glossary_manifest'],
         'prepared_parent_glossary_manifest_sha256': anchor['prepared_parent_original_glossary_manifest_sha256']}
    old, _ = verified_glossary_parents({'prior_original_glossary_manifests': parents}, q, guides_hash, {})
    assert (old['terms'], old['samples'], old['occurrences'], old['figures'], old['caption_font_links']) == (185, 505, 534, 192, 53)
    first = read(ROOT / next(iter(parents)))
    first_plan = read(ROOT / first['plan'])
    guides = knowledge_chain(ROOT / first_plan['parent_original_guide_knowledge_manifest'], first_plan['parent_original_guide_knowledge_manifest_sha256'])
    assert len(guides) == 26 and {path: sha((ROOT / path).read_bytes()) for path, _, _ in guides} == guides_hash
    uri_qualification_path = ROOT / p['literal_glossary_URI_qualification']
    assert sha(uri_qualification_path.read_bytes()) == p['literal_glossary_URI_qualification_sha256']
    uri_q = read(uri_qualification_path)
    assert (uri_q['source_repo'], uri_q['source_revision'], uri_q['data_license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    assert uri_q['exact_literal_link_shape'] == p['exact_original_native_link_shape'] == PATTERN
    assert uri_q['frozen_original_glossary_manifests'] == parents and uri_q['frozen_original_guide_knowledge_manifests'] == guides_hash
    for script, value in uri_q['qualification_script_fingerprints'].items():
        assert sha((ROOT / 'scripts' / script).read_bytes()) == value
    registry = {}

    def register(path, file, rows):
        for row in rows:
            rr = source_ref(path, file, row)
            key = rr['path'], rr['record_id']
            assert key not in registry
            registry[key] = row, rr

    def resolve(rr):
        row, expected = registry[(rr['path'], rr['record_id'])]
        assert expected == rr
        return row

    terms = {}
    for path, value in parents.items():
        _, groups = checked_manifest(ROOT / path, value)
        register(path, 'source-glossary-terms.jsonl', groups['source-glossary-terms.jsonl'])
        for row in groups['source-glossary-terms.jsonl']:
            native = row['term_id_original']
            assert native not in terms
            terms[native] = source_ref(path, 'source-glossary-terms.jsonl', row)
    inventory_path = ROOT / anchor['candidate_inventory']
    assert sha(inventory_path.read_bytes()) == anchor['candidate_inventory_sha256']
    inventory = read(inventory_path)
    assert inventory['revision'] == REV
    trees = {row['term_id_original']: row['git_tree_sha'] for row in inventory['candidate_rows']}
    assert set(terms) == set(trees) and len(terms) == 185
    completed = {}
    completed_ids = set()
    for i, (path, value) in enumerate(p['completed_later_glossary_native_link_manifests'].items(), 1):
        assert path == f'catalog/distilled/google-fonts-knowledge/glossary-later-native-links-{i:03d}/manifest.json'
        m, _ = checked_manifest(ROOT / path, value)
        assert m['input_fingerprint']['prior_later_source_relation_manifests'] == completed
        assert m['input_fingerprint']['frozen_original_glossary_manifests'] == parents
        ids = m['source_native_term_ids_original']
        assert not set(ids) & completed_ids
        completed_ids.update(ids)
        completed[path] = value
    assert len(completed) == 21 and len(completed_ids) == 165
    assert completed_ids | set(anchor['excluded_original_base_source_term_ids']) == set(terms)
    history = frozen_native_history(anchor, anchor)
    grant_path = ROOT / anchor['existing_original_content_qualification']
    assert sha(grant_path.read_bytes()) == anchor['existing_original_content_qualification_sha256']
    grant = read(grant_path)
    grants = {}
    for path in ('cc-by-sa/README.md', 'cc-by-sa/LICENSE.txt', 'cc-by-sa/knowledge/README.md', 'cc-by-sa/knowledge/contributors.textproto'):
        receipt = grant['verified_files'][path]
        raw = (ROOT / grant['cache'] / receipt['git_blob_sha']).read_bytes()
        checked_source(raw, receipt)
        grants[path] = sha(raw)
        if path == 'cc-by-sa/README.md':
            assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'ShareAlike 4.0 International' in raw.decode()
    assert grants == p['explicit_source_grant_sha256']
    assert grants['cc-by-sa/README.md'] == anchor['explicit_grant_sha256'] and grants['cc-by-sa/LICENSE.txt'] == anchor['license_legal_text_sha256']
    articles = []
    occurrences = []
    plans = {}
    for path, m, groups in guides:
        plans[path] = (m['plan'], read(ROOT / m['plan']))
        for file in ('source-articles.jsonl', 'original-knowledge.jsonl', 'knowledge-occurrences.jsonl'):
            register(path, file, groups[file])
        articles.extend(source_ref(path, 'source-articles.jsonl', row) for row in groups['source-articles.jsonl'])
        occurrences.extend((row, source_ref(path, 'knowledge-occurrences.jsonl', row)) for row in groups['knowledge-occurrences.jsonl'])
    assert len(articles) == len({resolve(rr)['lesson_id_original'] for rr in articles}) == 85
    assert len(occurrences) == 1283 and sum(len(g['original-knowledge.jsonl']) for _, _, g in guides) == 1277
    prior = {}
    done = set()
    for i, (path, value) in enumerate(p['prior_guide_native_link_manifests'].items(), 1):
        assert path == f'catalog/distilled/google-fonts-knowledge/guide-native-links-{i:03d}/manifest.json'
        m, _ = checked_manifest(ROOT / path, value)
        assert m['input_fingerprint']['prior_guide_native_link_manifests'] == prior
        assert m['input_fingerprint']['frozen_original_guide_knowledge_manifests'] == guides_hash and m['input_fingerprint']['frozen_original_glossary_manifests'] == parents
        ids = m['source_lesson_ids_original']
        assert not set(ids) & done
        done.update(ids)
        prior[path] = value
    assert len(prior) == int(output.name.rsplit('-', 1)[1]) - 1
    selected = p['selected_source_article_refs_in_original_order']
    assert 0 < len(selected) <= 3
    excluded_refs, zero_proof = zero_source_refs(p, articles, occurrences, resolve, plans)
    assert excluded_refs == p['existing_zero_only_source_article_refs'] and zero_proof == p['zero_source_qualification_proof']
    assert not {resolve(rr)['lesson_id_original'] for rr in excluded_refs} & done
    remaining = [rr for rr in articles if resolve(rr)['lesson_id_original'] not in done and rr not in excluded_refs]
    assert remaining and selected == [rr for rr in remaining if rr['source_manifest'] == remaining[0]['source_manifest']][:3]
    selected_ids = [resolve(rr)['lesson_id_original'] for rr in selected]
    assert selected_ids == p['selected_source_lesson_ids_in_original_order']
    bodies = {}
    receipts = {}
    identity_bindings = {}
    for rr in selected:
        article = resolve(rr)
        source_plan_path, plan = plans[rr['source_manifest']]
        for path in (article['source_path'], article['source_body_path']):
            receipt, binding = qualified_receipt(source_plan_path, plan, article, rr, path)
            assert receipt == p['source_small_text_receipts'][path] and binding == p['source_small_text_identity_bindings'][path]
            identity_bindings[path] = binding
            raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
            checked_source(raw, receipt)
            assert len(raw) <= p['maximum_source_text_member_bytes']
            if path == article['source_path']:
                assert receipt['sha256'] == article['source_file_sha256'] and receipt['git_blob_sha'] == article['source_git_blob_sha']
            else:
                assert receipt['sha256'] == article['source_body_sha256']
                bodies[path] = raw.decode()
            receipts[path] = receipt
    assert identity_bindings == p['source_small_text_identity_bindings']
    assert receipts == p['source_small_text_receipts'] and len(receipts) == p['source_small_text_members_reused_without_download'] == 2 * len(selected)
    assert sum(r['bytes'] for r in receipts.values()) == p['source_small_text_bytes_reused_without_download'] <= p['maximum_selected_source_text_bytes']
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'literal_glossary_URI_qualification_sha256': sha(uri_qualification_path.read_bytes()), 'qualification_anchor_plan_sha256': sha(anchor_path.read_bytes()),
          'frozen_original_glossary_manifests': parents, 'frozen_original_guide_knowledge_manifests': guides_hash,
          'completed_later_glossary_native_link_manifests': completed, 'prior_guide_native_link_manifests': prior, 'zero_source_qualification_proof': zero_proof, 'existing_zero_only_source_article_refs': excluded_refs,
          'original_content_qualification_sha256': sha(grant_path.read_bytes()), 'original_grant_source_sha256': grants,
          'candidate_inventory_sha256': sha(inventory_path.read_bytes()),
          'original_source_small_text_sha256': {path: r['sha256'] for path, r in receipts.items()},
          'source_small_text_identity_bindings': identity_bindings,
          **history, 'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m, _ = checked_manifest(output / 'manifest.json', sha((output / 'manifest.json').read_bytes()))
        assert m['input_fingerprint'] == fp and {path.name for path in output.iterdir()} == {'manifest.json'} | {row['path'] for row in m['outputs']}
        print(json.dumps({'state': 'unchanged_after_source_plan_parent_script_reference_and_output_SHA_verification', 'counts': m['counts']}))
        return
    mf = str((output / 'manifest.json').relative_to(ROOT))
    generated = collections.defaultdict(list)
    pairs = collections.defaultdict(list)
    unknown = collections.defaultdict(list)
    paragraph_count = 0

    def add(file, row):
        assert all(old['sample_id'] != row['sample_id'] for old in generated[file])
        generated[file].append(row)
        return source_ref(mf, file + '.jsonl', row)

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
        for link in paragraph_links(original, bodies[occurrence['source_path']], occurrence['source_span']):
            target = link['source_link_native_term_id_original']
            rr = add('source-native-link-occurrences', {
                'sample_id': 'gf-guide-native-link-' + digest([occurrence_ref, link])[:24],
                'source_original_paragraph_occurrence_ref': occurrence_ref,
                'source_original_knowledge_ref': occurrence['original_knowledge_ref'],
                'source_article_ref': article_ref, 'source_lesson_id_original': lesson, **link,
                'target_existing_glossary_term_ref': terms.get(target),
                'target_state': 'exact_same_revision_canonical_native_id' if target in terms else 'unresolved_original_literal_native_ID_no_delivered_target',
                'source_native_link_or_instructions_executed': False,
                'native_id_normalized_URL_decoded_or_metadata_alias_redirected': False,
                'article_authors_reviewers_or_actual_voters_inferred_from_link': False,
                'source_reference_promoted_to_new_definition_native_asset_or_human_preference': False})
            if target in terms:
                pairs[(lesson, target)].append(rr)
            else:
                unknown[target].append(rr)
    article_by_lesson = {resolve(rr)['lesson_id_original']: rr for rr in selected}
    for (lesson, target), refs in sorted(pairs.items()):
        add('resolved-article-term-pair-index', {
            'sample_id': 'gf-guide-native-pair-' + digest([article_by_lesson[lesson], terms[target]])[:24],
            'source_lesson_id_original': lesson, 'target_native_term_id_original': target,
            'source_article_ref': article_by_lesson[lesson], 'target_existing_glossary_term_ref': terms[target],
            'source_link_occurrence_refs_in_original_order': refs, 'source_occurrence_count': len(refs),
            'association_type': 'literal_original_guide_paragraph_reference_not_metadata_navigation_semantic_equivalence_or_preference'})
    for target, refs in sorted(unknown.items()):
        add('unresolved-native-term-id-index', {
            'sample_id': 'gf-guide-unresolved-native-ID-' + digest([REV, target])[:24],
            'source_link_native_term_id_original': target, 'target_existing_glossary_term_ref': None,
            'fixed_candidate_directory_git_tree_sha': trees.get(target),
            'source_link_occurrence_refs_in_original_order': refs, 'source_occurrence_count': len(refs),
            'target_state': 'original_literal_native_ID_without_delivered_same_revision_target',
            'new_discovery_definition_or_crawl_request_inferred': False})
    links = generated['source-native-link-occurrences']
    counts = {'selected_source_articles': len(selected), 'selected_complete_original_paragraph_occurrences': paragraph_count,
              'frozen_source_article_records': 85, 'frozen_target_native_term_records': 185,
              'original_native_paragraph_link_occurrences': len(links),
              'exact_native_target_link_occurrences': sum(r['target_existing_glossary_term_ref'] is not None for r in links),
              'unmatched_original_native_ID_link_occurrences': sum(r['target_existing_glossary_term_ref'] is None for r in links),
              'distinct_directed_article_term_pairs': len(pairs), 'unmatched_literal_native_IDs': len(unknown)}
    assert links and counts == p['preflight_not_yet_materialized']
    files = {file + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for file, rows in generated.items() if rows}
    manifest = {'state': 'original_guide_paragraph_native_glossary_link_associations_prepared',
                'source_repo': 'google/fonts', 'source_revision': REV, 'license': 'CC-BY-SA-4.0',
                'plan': str(plan_path.relative_to(ROOT)), 'input_fingerprint': fp,
                'literal_glossary_URI_qualification': p['literal_glossary_URI_qualification'], 'source_lesson_ids_original': selected_ids, 'source_article_refs_in_original_order': selected,
                'counts': counts, 'existing_zero_only_source_evidence_article_count_shared_not_new': len(excluded_refs), 'zero_sources_materialized_as_empty_graph_batches': False, 'source_receipt_identity_scope': p['source_receipt_identity_scope'], 'source_small_text_bytes_reused': p['source_small_text_bytes_reused_without_download'],
                'new_source_download_bytes': 0, 'new_native_original_files': 0, 'new_original_knowledge_samples_or_occurrences': 0,
                'new_independent_source_candidates_or_datasets': 0, 'new_real_human_preference_votes': 0,
                'raw_material_counters_advanced': False, 'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
                'limitations': ['Only the selected existing complete guide author-paragraph occurrences. Original article metadata references retain source authors/reviewers; links do not attribute authorship or votes.',
                                'Exact literal native IDs target the fixed185 canonical glossary entries. Original paragraph/label/URL/markup/Unicode-UTF8 spans and every repeated occurrence retained; no casefold, URL decoding, metadata alias or inferred term identity.',
                                'Excerpts, navigation fields, figures/captions/lists/API/CSS/endnote/resource contexts remain outside this separate scope. Links are not semantic equivalence, preferences, acquisition instructions or proof of native assets/permissions.',
                                'Original31 glossary/26 guide outputs, fixed old127-link/72historical-null/72overlay scope and21 later-glossary graph manifests remain frozen. Continuous work remains open.'],
                'outputs': [{'path': file, 'rows': len(generated[file.removesuffix('.jsonl')]), 'bytes': len(raw), 'sha256': sha(raw)} for file, raw in files.items()]}
    files['manifest.json'] = (json.dumps(manifest, indent=2, ensure_ascii=False) + '\n').encode()
    size = sum(map(len, files.values()))
    assert size <= p['maximum_new_payload_bytes'] and shutil.disk_usage(ROOT).free >= p['minimum_free_bytes']
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.guide-native-links-', dir=output.parent) as temp:
        stage = Path(temp) / 'verified'
        stage.mkdir()
        for file, raw in files.items():
            (stage / file).write_bytes(raw)
        stage.rename(output)
    print(json.dumps({'state': manifest['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.plan, args.output)
