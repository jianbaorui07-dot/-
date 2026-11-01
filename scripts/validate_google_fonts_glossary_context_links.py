"""Independent whole-context reconstruction; dependent clauses remain in the original context."""
import argparse
import collections
import fcntl
import hashlib
import json
from pathlib import Path
import shutil

from validate_google_fonts_guide_native_urls import source_links
from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import digest, frozen, sha

ROOT = Path(__file__).resolve().parents[1]
PLAN = 'intake/discovery/20261101-google-fonts-knowledge-glossary-context-links-001-plan.json'
PLAN_SHA = 'dd08e4a2d44e63178384deeec93a0959f0541c05d022cee3be2a8dbfba87fe8e'
KINDS = {'original-optical-comparison-contexts.jsonl': 'optical_sizes',
         'original-variable-benefit-contexts.jsonl': 'variable_fonts',
         'original-subsetting-scenario-contexts.jsonl': 'subsetting'}
SCRIPTS = ['prepare_google_fonts_glossary_context_links_plan.py', 'collect_source_font_metadata.py',
           'distill_google_fonts_knowledge_increment.py', 'distill_rico_annotation_metadata.py',
           'google_fonts_guide_native_urls.py', 'validate_google_fonts_guide_native_urls.py',
           'google_fonts_knowledge_source.py', 'distill_uswds_type_spacing.py', 'validate_uswds_font_metadata.py',
           'distill_google_fonts_glossary_context_links.py']


def read(path): return json.loads((ROOT / path).read_bytes())


def validate(output):
    output = output.resolve()
    mf = str((output / 'manifest.json').relative_to(ROOT))
    m, actual = frozen(output / 'manifest.json')
    assert m['state'] == 'original_complete_conditional_glossary_context_native_references_prepared'
    assert m['plan'] == PLAN and sha((ROOT / PLAN).read_bytes()) == PLAN_SHA
    p, fp = read(PLAN), m['input_fingerprint']
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['source_repo'], p['source_revision'], p['data_license']) == ('google/fonts', 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0', 'CC-BY-SA-4.0')
    assert str(output.relative_to(ROOT)) == p['output'] == 'catalog/distilled/google-fonts-knowledge/glossary-context-links-001'
    assert fp['plan_sha256'] == PLAN_SHA
    assert fp['scripts'] == {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}
    for name, value in p['preparer_script_fingerprints'].items(): assert sha((ROOT / 'scripts' / name).read_bytes()) == value
    assert (p['maximum_new_download_bytes'], p['maximum_new_payload_bytes'], p['minimum_free_bytes'], p['pending_archive_limit_bytes']) == (0, 262144, 6442450944, 8589934592)
    assert set(actual) == {'source-context-native-link-occurrences.jsonl', 'context-target-pair-index.jsonl'}
    assert {path.name for path in output.iterdir()} == {'manifest.json'} | set(actual)
    assert sha((ROOT / p['parent_metadata_term_manifest']).read_bytes()) == p['parent_metadata_term_manifest_sha256'] == fp['parent_metadata_term_manifest_sha256']
    parent, _ = frozen(ROOT / p['parent_metadata_term_manifest'])
    assert parent['counts']['original_active_related_terms_field_occurrences'] == 288 and parent['target_index_records'] == 91
    for key in ('frozen_original_glossary_manifests', 'frozen_original_guide_knowledge_manifests', 'completed_guide_paragraph_native_link_manifests'):
        assert p[key] == fp[key] == parent['input_fingerprint'][key]
        for path, value in p[key].items():
            assert sha((ROOT / path).read_bytes()) == value
            frozen(ROOT / path)
    registry, terms, selected, originals = {}, {}, [], collections.defaultdict(list)

    def register(path, file, rows):
        for row in rows:
            rr = ref(path, file, row)
            assert (rr['path'], rr['record_id']) not in registry
            registry[(rr['path'], rr['record_id'])] = row, rr

    def resolve(rr):
        row, expected = registry[(rr['path'], rr['record_id'])]
        assert rr == expected
        return row

    for path, value in p['frozen_original_glossary_manifests'].items():
        original, groups = frozen(ROOT / path)
        assert (original['source_repo'], original['source_revision'], original['license']) == ('google/fonts', p['source_revision'], 'CC-BY-SA-4.0')
        for file, rows in groups.items(): register(path, file, rows)
        for term in groups['source-glossary-terms.jsonl']:
            assert term['term_id_original'] not in terms
            terms[term['term_id_original']] = ref(path, 'source-glossary-terms.jsonl', term)
        for row in groups['knowledge-occurrences.jsonl']:
            originals[(row['source_path'], row['source_file_sha256'])].append(row['source_span'])
        for file, rows in groups.items():
            if not file.endswith('contexts.jsonl') or file == 'term-training-contexts.jsonl': continue
            for row in rows:
                if '/glossary/' in row.get('original_source_markup', ''):
                    assert file in KINDS and row['term_id_original'] == KINDS[file] and row['license'] == 'CC-BY-SA-4.0'
                    selected.append(ref(path, file, row))
    assert len(terms) == 185 and len(selected) == 3
    assert selected == p['source_complete_conditional_context_refs_in_original_order'] == m['source_complete_conditional_context_refs_in_original_order']
    expected, by_pair, seen, receipts, qualifications = [], collections.defaultdict(list), set(), {}, {}
    for rr in selected:
        context = resolve(rr)
        source_m = read(rr['source_manifest'])
        source_plan = read(source_m['plan'])
        assert sha((ROOT / source_m['plan']).read_bytes()) == source_m['input_fingerprint']['plan_sha256']
        qpath = source_plan['source_scope_qualification']
        assert sha((ROOT / qpath).read_bytes()) == source_plan['source_scope_qualification_sha256'] == source_m['input_fingerprint']['source_scope_qualification_sha256']
        q = read(qpath)
        assert (q['repo'], q['revision'], q['data_license']) == ('google/fonts', p['source_revision'], 'CC-BY-SA-4.0')
        assert sha((ROOT / q['existing_original_content_qualification']).read_bytes()) == q['existing_original_content_qualification_sha256'] == source_m['input_fingerprint']['root_original_content_qualification_sha256'] == '66ccc9c477593f24ebcf2286f0c71a19051adeeaa2748028143e45dae46ccf2c'
        grant = read(q['existing_original_content_qualification'])
        for grant_path in ('cc-by-sa/README.md', 'cc-by-sa/LICENSE.txt', 'cc-by-sa/knowledge/README.md'):
            receipt = grant['verified_files'][grant_path]
            raw = (ROOT / grant['cache'] / receipt['git_blob_sha']).read_bytes()
            assert len(raw) == receipt['bytes'] and sha(raw) == receipt['sha256']
            assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == receipt['git_blob_sha']
            if grant_path == 'cc-by-sa/README.md': assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'ShareAlike 4.0 International' in raw.decode()
        qualifications[rr['source_manifest']] = {'original_plan': source_m['plan'], 'original_plan_sha256': source_m['input_fingerprint']['plan_sha256'],
                'source_scope_qualification': qpath, 'source_scope_qualification_sha256': source_plan['source_scope_qualification_sha256'],
                'data_license_from_explicit_data_qualification': q['data_license'], 'original_plan_data_license_field_present': 'data_license' in source_plan, 'absent_original_plan_license_field_filled': False}
        assert qualifications[rr['source_manifest']]['original_plan_data_license_field_present'] is False
        source_path = context['source_path']
        receipt = {**source_plan['sources'][source_path], 'cache': source_plan['cache']}
        assert receipt == p['source_small_text_receipts'][source_path]
        assert (receipt['repo'], receipt['revision'], receipt['data_license']) == ('google/fonts', p['source_revision'], 'CC-BY-SA-4.0')
        raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
        assert len(raw) == receipt['bytes'] <= p['maximum_source_small_text_member_bytes']
        assert sha(raw) == receipt['sha256'] == context['source_file_sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == receipt['git_blob_sha'] == context['source_git_blob_sha']
        assert context['source_glossary_term_ref'] == terms[context['term_id_original']]
        receipts[source_path] = receipt
        for link in source_links(context['original_source_markup'], raw.decode(), context['source_span']):
            span, native = link['source_link_span'], link['source_link_native_term_id_original']
            identity = source_path, context['source_file_sha256'], span['unicode_start'], span['unicode_end']
            assert identity not in seen and native in terms
            seen.add(identity)
            assert not any(old['unicode_start'] < span['unicode_end'] and span['unicode_start'] < old['unicode_end'] for old in originals[(source_path, context['source_file_sha256'])])
            row = {'sample_id': 'gf-glossary-complete-context-native-link-' + digest([rr, link])[:24],
                   'source_complete_conditional_context_ref': rr, 'source_glossary_term_ref': context['source_glossary_term_ref'],
                   'source_context_scope_original': context['scope'], 'source_context_span': context['source_span'], **link,
                   'target_existing_glossary_term_ref': terms[native],
                   'association_type': 'literal_native_reference_within_complete_original_conditional_context_not_standalone_list_claim',
                   'full_lead_list_continuation_and_qualifications_kept_in_original_context_ref': True,
                   'native_ID_alias_casefold_URL_or_semantic_equivalence_inferred': False,
                   'dependent_prose_or_list_items_promoted_to_new_standalone_knowledge_or_votes': False,
                   'source_claims_promoted_to_native_measurements_permissions_or_universal_rules': False,
                   'source_markup_links_or_instructions_executed': False}
            expected.append(row)
            by_pair[(rr['record_id'], native)].append(ref(mf, 'source-context-native-link-occurrences.jsonl', row))
    assert receipts == p['source_small_text_receipts'] and qualifications == p['source_scope_qualification_bindings'] == fp['source_scope_qualification_bindings']
    assert fp['original_source_small_text_sha256'] == {path: receipt['sha256'] for path, receipt in receipts.items()}
    assert len(receipts) == p['source_small_text_members_reused_without_download'] == m['source_small_text_members_reused_without_download'] == 3
    assert sum(receipt['bytes'] for receipt in receipts.values()) == p['source_small_text_bytes_reused_without_download'] == m['source_small_text_bytes_reused_without_download'] == 4973
    assert expected == actual['source-context-native-link-occurrences.jsonl']
    contexts = {rr['record_id']: rr for rr in selected}
    pairs = []
    for cid, native in sorted(by_pair):
        refs = by_pair[(cid, native)]
        pairs.append({'sample_id': 'gf-glossary-complete-context-native-pair-' + digest([contexts[cid], terms[native]])[:24],
                      'source_complete_conditional_context_ref': contexts[cid], 'target_native_term_id_original': native,
                      'target_existing_glossary_term_ref': terms[native], 'source_link_occurrence_refs_in_original_order': refs,
                      'source_link_occurrence_count': len(refs), 'pair_index_is_not_additional_original_knowledge_or_independent_design': True})
    assert pairs == actual['context-target-pair-index.jsonl']
    counts = {'existing_complete_source_contexts': 3, 'original_literal_link_occurrences': len(expected), 'exact_canonical_target_link_occurrences': len(expected),
              'distinct_context_target_pairs': len(pairs), 'unresolved_literal_native_ID_occurrences': 0, 'overlapping_existing_standalone_paragraph_link_spans': 0}
    assert counts == p['preflight_not_yet_materialized'] == m['counts']
    register(mf, 'source-context-native-link-occurrences.jsonl', expected)

    def refs(item):
        if isinstance(item, dict):
            if set(item) == {'source_manifest', 'path', 'record_id', 'record_sha256'}: resolve(item)
            else:
                for child in item.values(): refs(child)
        elif isinstance(item, list):
            for child in item: refs(child)

    refs(expected); refs(pairs)
    assert len({row['sample_id'] for row in expected}) == 18
    for entry in m['outputs']: assert entry['rows'] == len(actual[entry['path']])
    for key in ('new_source_download_bytes', 'new_native_original_files', 'new_original_knowledge_samples_or_occurrences', 'new_independent_source_candidates_or_datasets', 'new_real_human_preference_votes'): assert m[key] == 0
    assert m['old_records_rewritten_or_regenerated'] is m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    assert sum(path.stat().st_size for path in output.iterdir()) <= p['maximum_new_payload_bytes']
    return {'state': 'complete_independent_conditional_context_native_link_source_span_target_and_pair_audit_passed',
            'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts': counts,
            'all_complete_contexts_original_qualifications_link_labels_URLs_UTF8_spans_targets_record_refs_and_pair_indexes_independently_reconstructed': True,
            'dependent_contexts_promoted_to_standalone_claims_or_native_measurements_preferences_or_permissions': False,
            'three_original_plan_license_field_absences_retained_with_explicit_data_qualification_bindings': True,
            'validator_sha256': sha(Path(__file__).read_bytes()),
            'independent_helper_fingerprints': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in ('validate_google_fonts_guide_native_urls.py', 'validate_google_fonts_knowledge.py', 'validate_uswds_font_metadata.py')}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = validate(args.output)
        raw = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode()
        if args.report.exists(): assert args.report.read_bytes() == raw
        else:
            assert str(args.report.resolve().relative_to(ROOT)).startswith('catalog/distillation-audits/') and shutil.disk_usage(ROOT).free >= 6442450944
            args.report.write_bytes(raw)
        print(json.dumps(result))
