"""Retain complete conditional contexts while linking their literal native glossary references."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import shutil
import tempfile

from collect_source_font_metadata import checked
from distill_google_fonts_knowledge_increment import checked_manifest
from distill_rico_annotation_metadata import digest, encode, sha
from google_fonts_guide_native_urls import paragraph_links
from google_fonts_knowledge_source import source_ref
from prepare_google_fonts_glossary_context_links_plan import OUTPUT as PLAN, SCRIPTS as QUALIFIER_SCRIPTS, qualify

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = [*QUALIFIER_SCRIPTS, 'distill_google_fonts_glossary_context_links.py']


def build(plan_path, output):
    plan_path, output = plan_path.resolve(), output.resolve()
    assert str(plan_path.relative_to(ROOT)) == PLAN
    p = json.loads(plan_path.read_bytes())
    assert p == qualify()
    assert str(output.relative_to(ROOT)) == p['output']
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'parent_metadata_term_manifest_sha256': p['parent_metadata_term_manifest_sha256'],
          'frozen_original_glossary_manifests': p['frozen_original_glossary_manifests'],
          'frozen_original_guide_knowledge_manifests': p['frozen_original_guide_knowledge_manifests'],
          'completed_guide_paragraph_native_link_manifests': p['completed_guide_paragraph_native_link_manifests'],
          'source_scope_qualification_bindings': p['source_scope_qualification_bindings'],
          'original_source_small_text_sha256': {path: row['sha256'] for path, row in p['source_small_text_receipts'].items()},
          'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m, groups = checked_manifest(output / 'manifest.json', sha((output / 'manifest.json').read_bytes()))
        assert m['input_fingerprint'] == fp
        assert {path.name for path in output.iterdir()} == {'manifest.json'} | {row['path'] for row in m['outputs']}
        assert all(row['rows'] == len(groups[row['path']]) for row in m['outputs'])
        print(json.dumps({'state': 'unchanged_after_complete_context_source_plan_parent_script_and_output_SHA_verification', 'counts': m['counts']}))
        return
    registry, terms = {}, {}
    for path, value in p['frozen_original_glossary_manifests'].items():
        _, groups = checked_manifest(ROOT / path, value)
        for file, rows in groups.items():
            for row in rows:
                rr = source_ref(path, file, row)
                assert (rr['path'], rr['record_id']) not in registry
                registry[(rr['path'], rr['record_id'])] = row, rr
                if file == 'source-glossary-terms.jsonl':
                    assert row['term_id_original'] not in terms
                    terms[row['term_id_original']] = rr
    assert len(terms) == 185
    mf = str((output / 'manifest.json').relative_to(ROOT))
    links, by_pair, seen = [], collections.defaultdict(list), set()
    for context_ref in p['source_complete_conditional_context_refs_in_original_order']:
        context, expected_ref = registry[(context_ref['path'], context_ref['record_id'])]
        assert context_ref == expected_ref
        receipt = p['source_small_text_receipts'][context['source_path']]
        raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
        checked(raw, receipt)
        for link in paragraph_links(context['original_source_markup'], raw.decode(), context['source_span']):
            target = link['source_link_native_term_id_original']
            assert target in terms
            span = link['source_link_span']
            key = context['source_path'], context['source_file_sha256'], span['unicode_start'], span['unicode_end']
            assert key not in seen
            seen.add(key)
            row = {'sample_id': 'gf-glossary-complete-context-native-link-' + digest([context_ref, link])[:24],
                   'source_complete_conditional_context_ref': context_ref,
                   'source_glossary_term_ref': context['source_glossary_term_ref'],
                   'source_context_scope_original': context['scope'], 'source_context_span': context['source_span'],
                   **link, 'target_existing_glossary_term_ref': terms[target],
                   'association_type': 'literal_native_reference_within_complete_original_conditional_context_not_standalone_list_claim',
                   'full_lead_list_continuation_and_qualifications_kept_in_original_context_ref': True,
                   'native_ID_alias_casefold_URL_or_semantic_equivalence_inferred': False,
                   'dependent_prose_or_list_items_promoted_to_new_standalone_knowledge_or_votes': False,
                   'source_claims_promoted_to_native_measurements_permissions_or_universal_rules': False,
                   'source_markup_links_or_instructions_executed': False}
            links.append(row)
            by_pair[(context_ref['record_id'], target)].append(source_ref(mf, 'source-context-native-link-occurrences.jsonl', row))
    context_refs = {rr['record_id']: rr for rr in p['source_complete_conditional_context_refs_in_original_order']}
    pairs = [{'sample_id': 'gf-glossary-complete-context-native-pair-' + digest([context_refs[cid], terms[native]])[:24],
              'source_complete_conditional_context_ref': context_refs[cid], 'target_native_term_id_original': native,
              'target_existing_glossary_term_ref': terms[native], 'source_link_occurrence_refs_in_original_order': refs,
              'source_link_occurrence_count': len(refs), 'pair_index_is_not_additional_original_knowledge_or_independent_design': True}
             for (cid, native), refs in sorted(by_pair.items())]
    counts = {'existing_complete_source_contexts': len(context_refs), 'original_literal_link_occurrences': len(links),
              'exact_canonical_target_link_occurrences': len(links), 'distinct_context_target_pairs': len(pairs),
              'unresolved_literal_native_ID_occurrences': 0, 'overlapping_existing_standalone_paragraph_link_spans': 0}
    assert counts == p['preflight_not_yet_materialized']
    groups = {'source-context-native-link-occurrences.jsonl': links, 'context-target-pair-index.jsonl': pairs}
    files = {name: ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items()}
    m = {'state': 'original_complete_conditional_glossary_context_native_references_prepared',
         'source_repo': 'google/fonts', 'source_revision': p['source_revision'], 'license': 'CC-BY-SA-4.0',
         'plan': PLAN, 'input_fingerprint': fp, 'counts': counts,
         'source_complete_conditional_context_refs_in_original_order': p['source_complete_conditional_context_refs_in_original_order'],
         'new_source_download_bytes': 0, 'new_native_original_files': 0, 'new_original_knowledge_samples_or_occurrences': 0,
         'new_independent_source_candidates_or_datasets': 0, 'new_real_human_preference_votes': 0,
         'raw_material_counters_advanced': False, 'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
         'source_small_text_members_reused_without_download': 3, 'source_small_text_bytes_reused_without_download': p['source_small_text_bytes_reused_without_download'],
         'limitations': ['Complete original optical-size comparison, variable-font benefits and subsetting scenario contexts stay intact through their existing record references. Dependent leads/list items/continuations are not additional standalone paragraph targets or actual preference votes.',
                         'Only exact literal native IDs and original label/URL/markup/Unicode-UTF8 spans. No normalization, semantic equivalence, URL execution, current compression/visual/default/native-asset permission inference or source regeneration.',
                         'Three original plans lack a data_license field. Their absence stays absent; separate exact source-data qualifications and explicit folder grant establish this original text scope. Prior paragraph graphs and raw archive counters remain frozen; continuous work remains open.'],
         'outputs': [{'path': name, 'rows': len(groups[name]), 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, ensure_ascii=False, indent=2) + '\n').encode()
    size = sum(map(len, files.values()))
    assert size <= p['maximum_new_payload_bytes'] and shutil.disk_usage(ROOT).free >= p['minimum_free_bytes']
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.glossary-context-links-', dir=output.parent) as temporary:
        stage = Path(temporary) / 'verified'
        stage.mkdir()
        for name, raw in files.items(): (stage / name).write_bytes(raw)
        stage.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--offline', action='store_true', required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.plan, args.output)
