"""Qualify literal glossary references in three already retained complete conditional contexts."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import shutil

from collect_source_font_metadata import checked
from distill_google_fonts_knowledge_increment import checked_manifest
from distill_rico_annotation_metadata import sha
from google_fonts_guide_native_urls import paragraph_links
from google_fonts_knowledge_source import source_ref
from validate_google_fonts_guide_native_urls import source_links

ROOT = Path(__file__).resolve().parents[1]
PARENT = 'catalog/distilled/google-fonts-knowledge/guide-metadata-terms-001/manifest.json'
OUTPUT = 'intake/discovery/20261101-google-fonts-knowledge-glossary-context-links-001-plan.json'
SCRIPTS = ['prepare_google_fonts_glossary_context_links_plan.py', 'collect_source_font_metadata.py',
           'distill_google_fonts_knowledge_increment.py', 'distill_rico_annotation_metadata.py',
           'google_fonts_guide_native_urls.py', 'validate_google_fonts_guide_native_urls.py',
           'google_fonts_knowledge_source.py', 'distill_uswds_type_spacing.py', 'validate_uswds_font_metadata.py']
KINDS = {'original-optical-comparison-contexts.jsonl': 'optical_sizes',
         'original-variable-benefit-contexts.jsonl': 'variable_fonts',
         'original-subsetting-scenario-contexts.jsonl': 'subsetting'}


def qualify():
    parent_hash = sha((ROOT / PARENT).read_bytes())
    parent, _ = checked_manifest(ROOT / PARENT, parent_hash)
    assert (parent['source_repo'], parent['source_revision'], parent['license']) == ('google/fonts', 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0', 'CC-BY-SA-4.0')
    assert parent['counts']['original_active_related_terms_field_occurrences'] == 288
    bases = parent['input_fingerprint']['frozen_original_glossary_manifests']
    assert len(bases) == 31
    terms, contexts, originals = {}, [], collections.defaultdict(list)
    for path, value in bases.items():
        m, groups = checked_manifest(ROOT / path, value)
        for term in groups['source-glossary-terms.jsonl']:
            assert term['term_id_original'] not in terms
            terms[term['term_id_original']] = source_ref(path, 'source-glossary-terms.jsonl', term)
        for occurrence in groups['knowledge-occurrences.jsonl']:
            originals[(occurrence['source_path'], occurrence['source_file_sha256'])].append(occurrence['source_span'])
        for file, rows in groups.items():
            if not file.endswith('contexts.jsonl') or file == 'term-training-contexts.jsonl':
                continue
            for row in rows:
                text = row.get('original_source_markup', '')
                if '/glossary/' not in text:
                    continue
                assert file in KINDS and row['term_id_original'] == KINDS[file], 'Qualify a new complete source context separately'
                assert row['license'] == 'CC-BY-SA-4.0'
                contexts.append((path, m, file, row))
    assert len(terms) == 185 and len(contexts) == 3
    selected, receipts, qualifications, counts, pairs, seen = [], {}, {}, collections.Counter(), set(), set()
    for path, m, file, row in contexts:
        assert sha((ROOT / m['plan']).read_bytes()) == m['input_fingerprint']['plan_sha256']
        original_plan = json.loads((ROOT / m['plan']).read_bytes())
        assert (original_plan['source_repo'], original_plan['source_revision']) == ('google/fonts', parent['source_revision'])
        qualification_path = original_plan['source_scope_qualification']
        assert sha((ROOT / qualification_path).read_bytes()) == original_plan['source_scope_qualification_sha256'] == m['input_fingerprint']['source_scope_qualification_sha256']
        qualification = json.loads((ROOT / qualification_path).read_bytes())
        assert (qualification['repo'], qualification['revision'], qualification['data_license']) == ('google/fonts', parent['source_revision'], 'CC-BY-SA-4.0')
        assert qualification['existing_original_content_qualification_sha256'] == m['input_fingerprint']['root_original_content_qualification_sha256'] == '66ccc9c477593f24ebcf2286f0c71a19051adeeaa2748028143e45dae46ccf2c'
        assert sha((ROOT / qualification['existing_original_content_qualification']).read_bytes()) == qualification['existing_original_content_qualification_sha256']
        qualifications[path] = {'original_plan': m['plan'], 'original_plan_sha256': m['input_fingerprint']['plan_sha256'],
                                'source_scope_qualification': qualification_path, 'source_scope_qualification_sha256': original_plan['source_scope_qualification_sha256'],
                                'data_license_from_explicit_data_qualification': qualification['data_license'],
                                'original_plan_data_license_field_present': 'data_license' in original_plan,
                                'absent_original_plan_license_field_filled': False}
        source_path = row['source_path']
        original_receipt = original_plan['sources'][source_path]
        assert (original_receipt['repo'], original_receipt['revision'], original_receipt['data_license']) == ('google/fonts', parent['source_revision'], 'CC-BY-SA-4.0')
        receipt = {**original_receipt, 'cache': original_plan['cache']}
        raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
        checked(raw, receipt)
        assert (receipt['sha256'], receipt['git_blob_sha']) == (row['source_file_sha256'], row['source_git_blob_sha'])
        assert len(raw) <= 131072
        links = paragraph_links(row['original_source_markup'], raw.decode(), row['source_span'])
        assert links == source_links(row['original_source_markup'], raw.decode(), row['source_span'])
        rr = source_ref(path, file, row)
        assert row['source_glossary_term_ref'] == terms[row['term_id_original']]
        for link in links:
            native = link['source_link_native_term_id_original']
            assert native in terms
            span = link['source_link_span']
            identity = source_path, row['source_file_sha256'], span['unicode_start'], span['unicode_end']
            assert identity not in seen
            seen.add(identity)
            assert not any(item['unicode_start'] < span['unicode_end'] and span['unicode_start'] < item['unicode_end'] for item in originals[(source_path, row['source_file_sha256'])]), 'Do not recount an existing standalone paragraph link'
            pairs.add((rr['record_id'], native))
        counts['original_literal_link_occurrences'] += len(links)
        selected.append(rr)
        receipts[source_path] = receipt
    assert counts['original_literal_link_occurrences'] == 18 and len(receipts) == 3
    assert sum(item['bytes'] for item in receipts.values()) <= 65536
    return {'state': 'existing_complete_conditional_glossary_context_literal_links_qualified_not_yet_materialized',
            'source_repo': 'google/fonts', 'source_revision': parent['source_revision'], 'data_license': 'CC-BY-SA-4.0',
            'parent_metadata_term_manifest': PARENT, 'parent_metadata_term_manifest_sha256': parent_hash,
            'frozen_original_glossary_manifests': bases,
            'frozen_original_guide_knowledge_manifests': parent['input_fingerprint']['frozen_original_guide_knowledge_manifests'],
            'completed_guide_paragraph_native_link_manifests': parent['input_fingerprint']['completed_guide_paragraph_native_link_manifests'],
            'source_complete_conditional_context_refs_in_original_order': selected,
            'source_small_text_receipts': receipts,
            'source_scope_qualification_bindings': qualifications,
            'source_small_text_members_reused_without_download': 3,
            'source_small_text_bytes_reused_without_download': sum(item['bytes'] for item in receipts.values()),
            'preflight_not_yet_materialized': {'existing_complete_source_contexts': 3, 'original_literal_link_occurrences': 18,
                'exact_canonical_target_link_occurrences': 18, 'distinct_context_target_pairs': len(pairs),
                'unresolved_literal_native_ID_occurrences': 0, 'overlapping_existing_standalone_paragraph_link_spans': 0},
            'maximum_new_download_bytes': 0, 'maximum_new_payload_bytes': 262144,
            'maximum_source_small_text_member_bytes': 131072, 'minimum_free_bytes': 6442450944, 'pending_archive_limit_bytes': 8589934592,
            'preparer_script_fingerprints': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS},
            'new_links_already_materialized': 0, 'new_original_knowledge_samples_assets_designs_or_human_votes': 0,
            'raw_material_counters_advanced': False, 'continuous_task_completed': False,
            'output': 'catalog/distilled/google-fonts-knowledge/glossary-context-links-001',
            'scope': 'Only exact literal glossary links inside the three frozen original optical-size comparison, variable-font benefit list, and subsetting-scenario complete contexts. Keep full lead/list/continuation/example qualifications in original context record references. Do not split list claims or promote dependent text as standalone prose, actual preferences, compression measurements, native visual/permission/default guarantees. Exact native ID only; no aliases, URL execution or resource acquisition. Source spans are disjoint from all existing standalone glossary paragraph occurrences; do not recount the prior127/856 paragraph graphs. Independent full reconstruction, SHA repeat, meaningful new-code tests, normal task PR/expected-head merge/main, then next useful licensed bounded work.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--offline', action='store_true', required=True)
    args = parser.parse_args()
    assert str(args.output.resolve().relative_to(ROOT)) == OUTPUT and not args.output.exists()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        p = qualify()
        assert shutil.disk_usage(ROOT).free >= p['minimum_free_bytes']
        raw = (json.dumps(p, ensure_ascii=False, indent=2) + '\n').encode()
        assert len(raw) <= 131072
        args.output.write_bytes(raw)
        print(json.dumps({'plan': OUTPUT, 'preflight_not_materialized': p['preflight_not_yet_materialized'], 'source_bytes_reused': p['source_small_text_bytes_reused_without_download'], 'new_download_bytes': 0}))
