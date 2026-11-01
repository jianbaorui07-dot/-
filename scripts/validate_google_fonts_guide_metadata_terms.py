"""Independently reconstruct metadata-field, native-target and cross-evidence associations."""
import argparse
import collections
import fcntl
import hashlib
import json
from pathlib import Path
import shutil

from validate_google_fonts_guide_article_metadata import checked_article_metadata
from validate_google_fonts_guide_source_receipts_line_endings import original_receipt_binding
from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import digest, frozen, sha

ROOT = Path(__file__).resolve().parents[1]
PIN = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
PLAN = 'intake/discovery/20261101-google-fonts-knowledge-guide-metadata-terms-001-plan.json'
PLAN_SHA = 'f4d5b52fd659245773c224ab19b8a98561db75277274b567959910329ef2573d'
BUILDER_SCRIPTS = ['prepare_google_fonts_guide_metadata_terms_plan.py', 'collect_source_font_metadata.py',
                   'distill_google_fonts_knowledge_increment.py', 'distill_rico_annotation_metadata.py',
                   'google_fonts_guide_source_receipts_line_endings.py', 'google_fonts_knowledge_source.py',
                   'validate_google_fonts_guide_article_metadata.py', 'validate_google_fonts_knowledge.py',
                   'validate_uswds_font_metadata.py', 'distill_google_fonts_guide_metadata_terms.py',
                   'google_fonts_knowledge_metadata_comments.py', 'distill_uswds_type_spacing.py']
HELPERS = ['validate_google_fonts_guide_article_metadata.py', 'validate_google_fonts_guide_source_receipts_line_endings.py',
           'validate_google_fonts_knowledge.py', 'validate_uswds_font_metadata.py']


def read(path):
    return json.loads((ROOT / path).read_bytes())


def validate(output):
    output = output.resolve()
    mf = str((output / 'manifest.json').relative_to(ROOT))
    m, actual = frozen(output / 'manifest.json')
    assert m['state'] == 'original_guide_related_terms_metadata_field_associations_prepared'
    assert (m['source_repo'], m['source_revision'], m['license']) == ('google/fonts', PIN, 'CC-BY-SA-4.0')
    assert m['plan'] == PLAN and sha((ROOT / PLAN).read_bytes()) == PLAN_SHA
    p = read(PLAN)
    fp = m['input_fingerprint']
    assert str(output.relative_to(ROOT)) == p['output'] == 'catalog/distilled/google-fonts-knowledge/guide-metadata-terms-001'
    assert set(path.name for path in output.iterdir()) == {'manifest.json'} | {entry['path'] for entry in m['outputs']}
    assert set(actual) == {'source-metadata-term-associations.jsonl', 'target-source-field-index.jsonl'}
    assert fp['plan_sha256'] == PLAN_SHA
    assert (p['maximum_new_download_bytes'], p['maximum_new_payload_bytes'], p['minimum_free_bytes'], p['pending_archive_limit_bytes']) == (0, 2097152, 6442450944, 8589934592)
    assert fp['scripts'] == {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in BUILDER_SCRIPTS}
    for name, value in p['preparer_script_fingerprints'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == value
    glossary = p['frozen_original_glossary_manifests']
    guides = p['frozen_original_guide_knowledge_manifests']
    assert len(glossary) == 31 and len(guides) == 26
    assert fp['frozen_original_glossary_manifests'] == glossary and fp['frozen_original_guide_knowledge_manifests'] == guides
    registry = {}

    def register(path, file, rows):
        for row in rows:
            rr = ref(path, file, row)
            key = rr['path'], rr['record_id']
            assert key not in registry
            registry[key] = row, rr

    def resolve(rr):
        row, expected = registry[(rr['path'], rr['record_id'])]
        assert rr == expected
        return row

    terms, reverse, original_totals = {}, collections.defaultdict(list), collections.Counter()
    for ordinal, (path, value) in enumerate(glossary.items(), 1):
        assert path == f'catalog/distilled/google-fonts-knowledge/glossary-original-{ordinal:03d}/manifest.json'
        assert sha((ROOT / path).read_bytes()) == value
        original, groups = frozen(ROOT / path)
        assert (original['source_repo'], original['source_revision'], original['license']) == ('google/fonts', PIN, 'CC-BY-SA-4.0')
        assert original['old_records_rewritten_or_regenerated'] is original['raw_material_counters_advanced'] is False
        assert sha((ROOT / original['plan']).read_bytes()) == original['input_fingerprint']['plan_sha256']
        for file in ('source-glossary-terms.jsonl', 'term-existing-guide-relations.jsonl'):
            register(path, file, groups.get(file, []))
        for term in groups['source-glossary-terms.jsonl']:
            native = term['term_id_original']
            assert native not in terms
            assert (term['source_repo'], term['source_revision'], term['license']) == ('google/fonts', PIN, 'CC-BY-SA-4.0')
            assert term['source_path'] == 'cc-by-sa/knowledge/glossary/terms/' + native + '/term.textproto'
            terms[native] = ref(path, 'source-glossary-terms.jsonl', term)
        for row in groups.get('term-existing-guide-relations.jsonl', []):
            term = resolve(row['source_glossary_term_ref'])
            reverse[(row['related_lesson_id_original'], term['term_id_original'])].append(ref(path, 'term-existing-guide-relations.jsonl', row))
        original_totals.update(terms=len(groups['source-glossary-terms.jsonl']), paragraphs=len(groups['original-knowledge.jsonl']), occurrences=len(groups['knowledge-occurrences.jsonl']))
    assert dict(original_totals) == {'terms': 185, 'paragraphs': 505, 'occurrences': 534}
    final = p['parent_guide_native_manifest']
    assert sha((ROOT / final).read_bytes()) == p['parent_guide_native_manifest_sha256']
    last = read(final)
    assert last['input_fingerprint']['frozen_original_glossary_manifests'] == glossary
    assert last['input_fingerprint']['frozen_original_guide_knowledge_manifests'] == guides
    done, graph_prefix, paragraph_refs, graph_totals = set(), {}, collections.defaultdict(list), collections.Counter()
    for ordinal, (path, value) in enumerate(p['completed_guide_paragraph_native_link_manifests'].items(), 1):
        assert path == f'catalog/distilled/google-fonts-knowledge/guide-native-links-{ordinal:03d}/manifest.json'
        assert sha((ROOT / path).read_bytes()) == value
        graph, groups = frozen(ROOT / path)
        assert graph['input_fingerprint']['prior_guide_native_link_manifests'] == graph_prefix
        assert graph['input_fingerprint']['frozen_original_guide_knowledge_manifests'] == guides
        assert graph['input_fingerprint']['frozen_original_glossary_manifests'] == glossary
        assert not done.intersection(graph['source_lesson_ids_original'])
        done.update(graph['source_lesson_ids_original'])
        register(path, 'resolved-article-term-pair-index.jsonl', groups['resolved-article-term-pair-index.jsonl'])
        for row in groups['resolved-article-term-pair-index.jsonl']:
            assert row['target_existing_glossary_term_ref'] == terms[row['target_native_term_id_original']]
            paragraph_refs[(row['source_lesson_id_original'], row['target_native_term_id_original'])].append(ref(path, 'resolved-article-term-pair-index.jsonl', row))
        graph_totals.update(graph['counts'])
        graph_prefix[path] = value
    assert len(graph_prefix) == 34 and len(done) == 77
    assert (graph_totals['original_native_paragraph_link_occurrences'], graph_totals['selected_complete_original_paragraph_occurrences'], graph_totals['distinct_directed_article_term_pairs']) == (705, 1219, 664)
    assert fp['completed_guide_paragraph_native_link_manifests'] == graph_prefix
    assert graph_prefix == {**last['input_fingerprint']['prior_guide_native_link_manifests'], final: p['parent_guide_native_manifest_sha256']}
    source_articles, source_plan_bindings, receipts, original_guides = [], {}, {}, {}
    seen_articles = set()
    for path, value in guides.items():
        assert sha((ROOT / path).read_bytes()) == value
        original, groups = frozen(ROOT / path)
        assert (original['source_repo'], original['source_revision'], original['license']) == ('google/fonts', PIN, 'CC-BY-SA-4.0')
        assert sha((ROOT / original['plan']).read_bytes()) == original['input_fingerprint']['plan_sha256']
        original_guides[path] = original, groups, read(original['plan'])
        register(path, 'source-articles.jsonl', groups['source-articles.jsonl'])
        register(path, 'source-metadata-comment-contexts.jsonl', groups.get('source-metadata-comment-contexts.jsonl', []))
        for row in groups['source-articles.jsonl']:
            assert row['lesson_id_original'] not in seen_articles
            seen_articles.add(row['lesson_id_original'])
            source_articles.append(ref(path, 'source-articles.jsonl', row))
    assert len(source_articles) == len(seen_articles) == 85
    assert source_articles == p['source_article_refs_in_original_order'] == m['source_article_refs_in_original_order']
    assert [resolve(rr)['lesson_id_original'] for rr in source_articles] == p['source_lesson_ids_original']
    zero_refs = last['input_fingerprint']['existing_zero_only_source_article_refs']
    assert len(zero_refs) == 8 and done | {resolve(rr)['lesson_id_original'] for rr in zero_refs} == seen_articles
    zero_proof = last['input_fingerprint']['zero_source_qualification_proof']
    assert zero_proof == p['shared_zero_source_qualification_proof']
    assert sha((ROOT / zero_proof['qualification']).read_bytes()) == zero_proof['qualification_sha256']
    assert zero_proof['existing_complete_paragraph_occurrences_verified_zero_native_links'] == 64
    grant_path = p['existing_original_content_qualification']
    assert grant_path == 'intake/discovery/20261031-google-fonts-knowledge-qualification.json'
    assert sha((ROOT / grant_path).read_bytes()) == p['existing_original_content_qualification_sha256'] == fp['original_data_qualification_sha256'] == '66ccc9c477593f24ebcf2286f0c71a19051adeeaa2748028143e45dae46ccf2c'
    grant = read(grant_path)
    for path, value in p['explicit_data_grant_source_sha256'].items():
        receipt = grant['verified_files'][path]
        raw = (ROOT / grant['cache'] / receipt['git_blob_sha']).read_bytes()
        assert sha(raw) == receipt['sha256'] == value and len(raw) == receipt['bytes']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == receipt['git_blob_sha']
        if path == 'cc-by-sa/README.md':
            assert 'Everything within this folder structure is covered by that license.' in raw.decode()
            assert 'ShareAlike 4.0 International' in raw.decode()
    expected, by_target, pairs, comments = [], collections.defaultdict(list), set(), []
    for ar in source_articles:
        article = resolve(ar)
        original, groups, original_plan = original_guides[ar['source_manifest']]
        meta = article['source_path']
        receipt, binding = original_receipt_binding(original['plan'], original_plan, article, ar, meta)
        assert receipt == p['source_metadata_receipts'][meta]
        assert binding == p['source_metadata_identity_bindings'][meta]
        source_plan_bindings[meta], receipts[meta] = binding, receipt
        raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
        assert len(raw) <= p['maximum_source_metadata_member_bytes']
        assert sha(raw) == article['source_file_sha256'] and receipt['git_blob_sha'] == article['source_git_blob_sha']
        fields, comment_refs = checked_article_metadata(raw.decode(), article, ar, original_plan, groups)
        comments.extend(comment_refs)
        for position, field in enumerate(fields):
            if field['source_field_original'] != 'related_terms':
                continue
            native, lesson = field['decoded_value_original'], article['lesson_id_original']
            assert native in terms and (lesson, native) not in pairs
            pairs.add((lesson, native))
            target = terms[native]
            row = {'sample_id': 'gf-guide-metadata-related-term-' + digest([ar, position, field, target])[:24],
                   'source_article_ref': ar, 'source_lesson_id_original': lesson,
                   'source_metadata_path': article['source_path'], 'source_metadata_sha256': article['source_file_sha256'],
                   'source_metadata_git_blob_sha': article['source_git_blob_sha'],
                   'source_metadata_field_position': position, 'source_original_related_terms_field': field,
                   'target_native_term_id_original': native, 'target_existing_glossary_term_ref': target,
                   'same_endpoint_existing_paragraph_pair_refs': paragraph_refs.get((lesson, native), []),
                   'same_endpoint_existing_reverse_glossary_field_refs': reverse.get((lesson, native), []),
                   'association_type': 'original_active_guide_related_terms_metadata_field_not_paragraph_reference_or_preference',
                   'native_ID_casefold_alias_URL_or_semantic_equivalence_inferred': False,
                   'original_author_reviewer_fields_or_historical_nulls_rewritten': False,
                   'independent_design_native_permission_or_human_vote_inferred': False,
                   'source_metadata_comments_links_or_instructions_executed': False}
            expected.append(row)
            by_target[native].append(ref(mf, 'source-metadata-term-associations.jsonl', row))
    assert receipts == p['source_metadata_receipts'] and source_plan_bindings == p['source_metadata_identity_bindings']
    assert fp['original_metadata_source_sha256'] == {path: receipt['sha256'] for path, receipt in receipts.items()}
    assert len(receipts) == p['source_metadata_members_reused_without_download'] == m['source_metadata_members_reused_without_download'] == 85
    assert sum(receipt['bytes'] for receipt in receipts.values()) == p['source_metadata_bytes_reused_without_download'] == m['source_metadata_bytes_reused_without_download'] == 48475
    assert comments == p['inactive_source_comment_refs'] and len(comments) == 1
    assert expected == actual['source-metadata-term-associations.jsonl']
    indexes = []
    for native in sorted(by_target):
        refs = by_target[native]
        indexes.append({'sample_id': 'gf-guide-metadata-term-index-' + digest(terms[native])[:24],
                        'target_native_term_id_original': native, 'target_existing_glossary_term_ref': terms[native],
                        'source_metadata_association_refs_in_original_order': refs, 'source_field_occurrence_count': len(refs),
                        'index_references_new_evidence_rows_not_additional_independent_designs_or_votes': True})
    assert indexes == actual['target-source-field-index.jsonl'] and len(indexes) == m['target_index_records'] == 91
    counts = {'existing_source_articles': len(source_articles), 'canonical_glossary_terms': len(terms),
              'original_active_related_terms_field_occurrences': len(expected), 'exact_native_target_field_occurrences': len(expected),
              'unresolved_native_field_occurrences': 0, 'distinct_article_term_endpoint_pairs': len(pairs),
              'endpoint_pairs_also_present_in_completed_paragraph_links': sum(bool(row['same_endpoint_existing_paragraph_pair_refs']) for row in expected),
              'endpoint_pairs_also_present_in_reverse_glossary_related_lesson_fields': sum(bool(row['same_endpoint_existing_reverse_glossary_field_refs']) for row in expected)}
    assert counts == m['counts'] == p['preflight_not_yet_materialized']
    register(mf, 'source-metadata-term-associations.jsonl', expected)

    def all_refs(item):
        if isinstance(item, dict):
            if set(item) == {'source_manifest', 'path', 'record_id', 'record_sha256'}:
                resolve(item)
            else:
                for child in item.values(): all_refs(child)
        elif isinstance(item, list):
            for child in item: all_refs(child)

    all_refs(expected)
    all_refs(indexes)
    assert len({row['sample_id'] for row in expected}) == 288
    for entry in m['outputs']:
        assert entry['rows'] == len(actual[entry['path']])
    assert sum(path.stat().st_size for path in output.iterdir()) <= p['maximum_new_payload_bytes']
    for key in ('new_source_download_bytes', 'new_native_original_files', 'new_original_knowledge_samples_or_occurrences', 'new_independent_source_candidates_or_datasets', 'new_real_human_preference_votes'):
        assert m[key] == 0
    assert m['raw_material_counters_advanced'] is m['old_records_rewritten_or_regenerated'] is False
    assert m['model_training'] == 'not_performed'
    return {'state': 'complete_independent_guide_metadata_field_native_target_and_cross_evidence_index_audit_passed',
            'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts': counts,
            'target_index_records': len(indexes), 'all_original_active_metadata_fields_lexemes_positions_ordinals_spans_targets_cross_evidence_refs_and_index_rows_independently_reconstructed': True,
            'existing_inactive_metadata_comment_refs_verified_not_activated': comments,
            'original_source_identity_absences_and_source_line_endings_preserved': True,
            'old_source_paragraph_graphs_reverse_fields_raw_counters_authorship_and_human_votes_advanced': False,
            'validator_sha256': sha(Path(__file__).read_bytes()),
            'independent_helper_fingerprints': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in HELPERS}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        report = validate(args.output)
        raw = (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()
        if args.report.exists(): assert args.report.read_bytes() == raw
        else:
            assert str(args.report.resolve().relative_to(ROOT)).startswith('catalog/distillation-audits/')
            assert shutil.disk_usage(ROOT).free >= 6442450944
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_bytes(raw)
        print(json.dumps(report))
