"""Qualify a bounded exact-link scope from already delivered complete guide paragraphs."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import re
import shutil

from collect_source_font_metadata import checked as checked_source
from distill_google_fonts_glossary_axis_controls import frozen_native_history
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain
from distill_rico_annotation_metadata import sha
from google_fonts_glossary_ancestry import verified_glossary_parents
from google_fonts_guide_native_urls import PATTERN, paragraph_links
from google_fonts_knowledge_source import source_ref
from google_fonts_guide_source_receipts_line_endings import qualified_receipt
from validate_google_fonts_guide_native_urls import source_links
from google_fonts_guide_zero_native_links import zero_source_refs
from validate_google_fonts_guide_zero_native_links import checked_zero_source_refs

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
BASE = 'intake/discovery/20261101-google-fonts-knowledge-later-native-links-021-plan.json'
SCRIPTS = ['prepare_google_fonts_guide_native_links_plan_nonempty.py', 'google_fonts_guide_zero_native_links.py', 'validate_google_fonts_guide_zero_native_links.py', 'google_fonts_guide_source_receipts_line_endings.py',
           'collect_source_font_metadata.py', 'distill_google_fonts_glossary_axis_controls.py',
           'distill_google_fonts_knowledge_increment.py', 'distill_rico_annotation_metadata.py',
           'google_fonts_glossary_ancestry.py', 'google_fonts_guide_native_urls.py',
           'google_fonts_knowledge_source.py', 'validate_google_fonts_guide_native_urls.py']


def read(path):
    return json.loads(path.read_bytes())


def prepare(output, prior):
    output = output.resolve()
    relative = str(output.relative_to(ROOT))
    assert re.fullmatch(r'intake/discovery/20261101-google-fonts-knowledge-guide-native-links-[0-9]{3}-plan.json', relative)
    assert not output.exists(), 'Never replace an existing plan'
    base = read(ROOT / BASE)
    assert (base['source_repo'], base['source_revision'], base['data_license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    parents = base['frozen_original_glossary_manifests']
    guide_hashes = base['frozen_original_guide_knowledge_manifests']
    q = {**base, 'prepared_parent_glossary_manifest': base['prepared_parent_original_glossary_manifest'],
         'prepared_parent_glossary_manifest_sha256': base['prepared_parent_original_glossary_manifest_sha256']}
    old, _ = verified_glossary_parents({'prior_original_glossary_manifests': parents}, q, guide_hashes, {})
    assert (old['terms'], old['samples'], old['occurrences'], old['figures'], old['caption_font_links']) == (185, 505, 534, 192, 53)
    last, _ = checked_manifest(ROOT / base['prepared_parent_original_glossary_manifest'], base['prepared_parent_original_glossary_manifest_sha256'])
    last_plan = read(ROOT / last['plan'])
    guides = knowledge_chain(ROOT / last_plan['parent_original_guide_knowledge_manifest'], last_plan['parent_original_guide_knowledge_manifest_sha256'])
    assert {path: sha((ROOT / path).read_bytes()) for path, _, _ in guides} == guide_hashes and len(guides) == 26
    terms = {}
    for path, value in parents.items():
        _, groups = checked_manifest(ROOT / path, value)
        for term in groups['source-glossary-terms.jsonl']:
            native = term['term_id_original']
            assert native not in terms
            terms[native] = source_ref(path, 'source-glossary-terms.jsonl', term)
    inventory_path = ROOT / base['candidate_inventory']
    assert sha(inventory_path.read_bytes()) == base['candidate_inventory_sha256']
    inventory = read(inventory_path)
    assert inventory['revision'] == REV and set(terms) == {r['term_id_original'] for r in inventory['candidate_rows']}
    completed = {}
    completed_ids = set()
    for i in range(1, 22):
        path = f'catalog/distilled/google-fonts-knowledge/glossary-later-native-links-{i:03d}/manifest.json'
        value = sha((ROOT / path).read_bytes())
        manifest, _ = checked_manifest(ROOT / path, value)
        assert manifest['input_fingerprint']['prior_later_source_relation_manifests'] == completed
        assert manifest['input_fingerprint']['frozen_original_glossary_manifests'] == parents
        ids = manifest['source_native_term_ids_original']
        assert not set(ids) & completed_ids
        completed_ids.update(ids)
        completed[path] = value
    assert len(completed_ids) == 165 and not completed_ids & set(base['excluded_original_base_source_term_ids'])
    assert completed_ids | set(base['excluded_original_base_source_term_ids']) == set(terms)
    frozen_native_history(base, base)
    registry = {}
    articles = []
    occurrences = collections.defaultdict(list)
    source_plans = {}
    for path, m, groups in guides:
        source_plans[path] = (m['plan'], read(ROOT / m['plan']))
        for file in ('source-articles.jsonl', 'original-knowledge.jsonl', 'knowledge-occurrences.jsonl'):
            for row in groups[file]:
                rr = source_ref(path, file, row)
                key = (rr['path'], rr['record_id'])
                assert key not in registry
                registry[key] = row, rr
        for article in groups['source-articles.jsonl']:
            articles.append((article, source_ref(path, 'source-articles.jsonl', article)))
        for occurrence in groups['knowledge-occurrences.jsonl']:
            occurrences[occurrence['source_path']].append((occurrence, source_ref(path, 'knowledge-occurrences.jsonl', occurrence)))
    assert len(articles) == 85 and sum(map(len, occurrences.values())) == 1283
    assert len({article['lesson_id_original'] for article, _ in articles}) == 85
    assert sum(len(groups['original-knowledge.jsonl']) for _, _, groups in guides) == 1277
    prior_map = {}
    done = set()
    for i, path in enumerate(prior, 1):
        path = path.resolve()
        rel = str(path.relative_to(ROOT))
        assert rel == f'catalog/distilled/google-fonts-knowledge/guide-native-links-{i:03d}/manifest.json'
        value = sha(path.read_bytes())
        m, _ = checked_manifest(path, value)
        assert m['input_fingerprint']['prior_guide_native_link_manifests'] == prior_map
        assert m['input_fingerprint']['frozen_original_guide_knowledge_manifests'] == guide_hashes
        assert m['input_fingerprint']['frozen_original_glossary_manifests'] == parents
        ids = m['source_lesson_ids_original']
        assert not done & set(ids)
        done.update(ids)
        prior_map[rel] = value
    ordinal = len(prior_map) + 1
    assert relative.endswith(f'-{ordinal:03d}-plan.json')
    def resolve_original(rr):
        row, expected = registry[(rr['path'], rr['record_id'])]
        assert rr == expected
        return row
    zero_context = {'prior_guide_native_link_manifests': prior_map, 'frozen_original_guide_knowledge_manifests': guide_hashes, 'frozen_original_glossary_manifests': parents}
    article_refs = [rr for _, rr in articles]
    flat_occurrences = [item for rows in occurrences.values() for item in rows]
    excluded_refs, zero_proof = zero_source_refs(zero_context, article_refs, flat_occurrences, resolve_original, source_plans)
    assert (excluded_refs, zero_proof) == checked_zero_source_refs(zero_context, article_refs, flat_occurrences, resolve_original, source_plans)
    excluded_ids = {resolve_original(rr)['lesson_id_original'] for rr in excluded_refs}
    assert not excluded_ids & done
    remaining = [(row, rr) for row, rr in articles if row['lesson_id_original'] not in done and rr not in excluded_refs]
    if not remaining:
        assert done | excluded_ids == {row['lesson_id_original'] for row, _ in articles}
        result = {'state': 'existing_guide_paragraph_native_reference_scope_accounted_for_by_nonempty_outputs_and_separate_zero_source_evidence', 'new_empty_plan_created': False, 'materialized_source_article_scope': len(done), 'separately_verified_zero_only_existing_articles': len(excluded_ids), 'overall_task_complete': False, 'next_action': 'Select the next valuable independent existing annotation or metadata-field source scope; do not stop the continuous task at this scope milestone.'}
        print(json.dumps(result))
        return result
    selected_parent = remaining[0][1]['source_manifest']
    selected = [(row, rr) for row, rr in remaining if rr['source_manifest'] == selected_parent][:3]
    receipts = {}
    identity_bindings = {}
    links = []
    pairs = set()
    unmatched = set()
    paragraph_count = 0
    for article, article_ref in selected:
        source_plan_path, plan = source_plans[article_ref['source_manifest']]
        for path in (article['source_path'], article['source_body_path']):
            receipt, binding = qualified_receipt(source_plan_path, plan, article, article_ref, path)
            identity_bindings[path] = binding
            raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
            checked_source(raw, receipt)
            assert len(raw) <= 131072
            receipts[path] = receipt
            if path == article['source_path']:
                assert sha(raw) == article['source_file_sha256'] and receipt['git_blob_sha'] == article['source_git_blob_sha']
            else:
                assert sha(raw) == article['source_body_sha256']
                body = raw.decode()
        for occurrence, _ in occurrences[article['source_body_path']]:
            assert occurrence['source_article_ref'] == article_ref
            assert occurrence['source_file_sha256'] == article['source_body_sha256']
            ref = occurrence['original_knowledge_ref']
            paragraph, expected = registry[(ref['path'], ref['record_id'])]
            assert ref == expected
            original = paragraph['decoded_source_text_original']
            parsed = paragraph_links(original, body, occurrence['source_span'])
            assert parsed == source_links(original, body, occurrence['source_span'])
            paragraph_count += 1
            for link in parsed:
                target = link['source_link_native_term_id_original']
                links.append((article['lesson_id_original'], target))
                if target in terms:
                    pairs.add((article['lesson_id_original'], target))
                else:
                    unmatched.add(target)
    assert links and len(receipts) == 2 * len(selected) <= 6
    assert sum(r['bytes'] for r in receipts.values()) <= 262144
    grant_path = ROOT / base['existing_original_content_qualification']
    assert sha(grant_path.read_bytes()) == base['existing_original_content_qualification_sha256']
    grant = read(grant_path)
    grants = {}
    for path in ('cc-by-sa/README.md', 'cc-by-sa/LICENSE.txt', 'cc-by-sa/knowledge/README.md', 'cc-by-sa/knowledge/contributors.textproto'):
        receipt = grant['verified_files'][path]
        raw = (ROOT / grant['cache'] / receipt['git_blob_sha']).read_bytes()
        checked_source(raw, receipt)
        grants[path] = sha(raw)
        if path == 'cc-by-sa/README.md':
            assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'ShareAlike 4.0 International' in raw.decode()
    assert grants['cc-by-sa/README.md'] == base['explicit_grant_sha256']
    assert grants['cc-by-sa/LICENSE.txt'] == base['license_legal_text_sha256']
    assert shutil.disk_usage(ROOT).free >= 6442450944
    counts = {'selected_source_articles': len(selected), 'selected_complete_original_paragraph_occurrences': paragraph_count,
              'frozen_source_article_records': 85, 'frozen_target_native_term_records': 185,
              'original_native_paragraph_link_occurrences': len(links),
              'exact_native_target_link_occurrences': sum(target in terms for _, target in links),
              'unmatched_original_native_ID_link_occurrences': sum(target not in terms for _, target in links),
              'distinct_directed_article_term_pairs': len(pairs), 'unmatched_literal_native_IDs': len(unmatched)}
    result = {'state': 'bounded_existing_guide_original_paragraph_native_link_plan_requires_current_PR_main_readback_and_separate_adapter_independent_audit',
              'source_repo': 'google/fonts', 'source_revision': REV, 'data_license': 'CC-BY-SA-4.0',
              'qualification_anchor_plan': BASE, 'qualification_anchor_plan_sha256': sha((ROOT / BASE).read_bytes()),
              'frozen_original_glossary_manifests': parents, 'frozen_original_guide_knowledge_manifests': guide_hashes,
              'completed_later_glossary_native_link_manifests': completed, 'prior_guide_native_link_manifests': prior_map,
              'existing_zero_only_source_article_refs': excluded_refs, 'zero_source_qualification_proof': zero_proof,
              'frozen_glossary_scope': {'terms': 185, 'unique_original_paragraphs': 505, 'paragraph_occurrences': 534, 'figures': 192, 'caption_font_metadata_references': 53},
              'frozen_guide_scope': {'articles': 85, 'unique_original_paragraphs': 1277, 'paragraph_occurrences': 1283, 'modules': 10},
              'selected_source_article_refs_in_original_order': [rr for _, rr in selected],
              'selected_source_lesson_ids_in_original_order': [row['lesson_id_original'] for row, _ in selected],
              'source_small_text_receipts': receipts, 'source_small_text_identity_bindings': identity_bindings, 'source_small_text_members_reused_without_download': len(receipts),
              'source_small_text_bytes_reused_without_download': sum(r['bytes'] for r in receipts.values()),
              'explicit_source_grant_sha256': grants, 'exact_original_native_link_shape': PATTERN, 'literal_glossary_URI_qualification': 'intake/discovery/20261101-google-fonts-knowledge-guide-native-URI-shapes.json', 'literal_glossary_URI_qualification_sha256': sha((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-guide-native-URI-shapes.json').read_bytes()),
              'preflight_not_yet_materialized': counts, 'maximum_new_download_bytes': 0, 'maximum_new_payload_bytes': 524288,
              'maximum_source_text_member_bytes': 131072, 'maximum_selected_source_text_bytes': 262144,
              'minimum_free_bytes': 6442450944, 'pending_archive_limit_bytes': 8589934592,
              'preparer_script_fingerprints': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS},
              'output': f'catalog/distilled/google-fonts-knowledge/guide-native-links-{ordinal:03d}',
              'new_relations_already_materialized': 0, 'new_original_prose_native_assets_designs_or_human_votes': 0,
              'raw_material_counters_advanced': False, 'model_training': 'not_performed',
              'source_receipt_identity_scope': 'Exact original receipts and explicit parent-plan/article/data-grant bindings; absent identity fields and historic reused flags unchanged. Original CRLF counter presence/value remains original; compare declared counts against size-SHA-Gitblob-verified raw bytes, no line-ending rewriting or absent-counter filling.',
              'scope': 'Eight separately verified zero-native-URL source articles retain all original knowledge/metadata and are excluded only from empty new graph materialization; candidate/source/native/vote counters do not advance for this evidence. Only existing complete author paragraph occurrences in the selected guide articles. Exact literal native IDs target the frozen185 canonical glossary terms. All labels, URLs, repeats, source spans and canonical paragraph/article references remain original. Excerpts, navigation fields, figure/caption/list/API/CSS/endnote/resource contexts stay outside this distinct scope. No URL decoding, normalization, aliases, semantic equivalence, authorship or preference inference.',
              'next_actions': ['After the current task PR normal expected-head merge and main readback, re-read latest handoff/iteration and this exact plan; verify all frozen source/output/script/grant hashes, actual cache/process/global lock/free disk.',
                               'Implement a separate guide paragraph reference adapter and complete independent source/row/span/RR/target/index audit. Preserve original article authors/reviewers through article metadata references, without treating citations or glossary references as authors or voters.',
                               'Fail closed on any unreviewed source-link grammar; preserve the full existing paragraph and develop a separately qualified extension with meaningful tests before materializing affected links.',
                               'Verify unchanged fingerprints/output SHA on repeat, normal PR/main, and immediately select the next valuable bounded licensed source scope. No overall completion, empty plan, raw archive counter or model-weight claim.']}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'plan': relative, 'preflight': counts, 'new_source_download_bytes': 0}))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--prior', type=Path, nargs='*', default=[])
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        prepare(args.output, args.prior)
