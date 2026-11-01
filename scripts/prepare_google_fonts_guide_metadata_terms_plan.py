"""Qualify exact related_terms metadata fields without copying raw files or acquiring assets."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import shutil

from collect_source_font_metadata import checked
from distill_google_fonts_knowledge_increment import checked_manifest
from distill_rico_annotation_metadata import sha
from google_fonts_guide_source_receipts_line_endings import qualified_receipt
from google_fonts_knowledge_source import source_ref
from validate_google_fonts_guide_article_metadata import checked_article_metadata

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
FINAL = 'catalog/distilled/google-fonts-knowledge/guide-native-links-034/manifest.json'
PLAN = 'intake/discovery/20261101-google-fonts-knowledge-guide-metadata-terms-001-plan.json'
SCRIPTS = ['prepare_google_fonts_guide_metadata_terms_plan.py', 'collect_source_font_metadata.py',
           'distill_google_fonts_knowledge_increment.py', 'distill_rico_annotation_metadata.py',
           'google_fonts_guide_source_receipts_line_endings.py', 'google_fonts_knowledge_source.py',
           'validate_google_fonts_guide_article_metadata.py', 'validate_google_fonts_knowledge.py',
           'validate_uswds_font_metadata.py']


def read(path):
    return json.loads((ROOT / path).read_bytes())


def qualify():
    final_hash = sha((ROOT / FINAL).read_bytes())
    last, _ = checked_manifest(ROOT / FINAL, final_hash)
    parent_plan = read(last['plan'])
    assert (last['source_repo'], last['source_revision'], last['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    glossary = last['input_fingerprint']['frozen_original_glossary_manifests']
    guides = last['input_fingerprint']['frozen_original_guide_knowledge_manifests']
    assert (len(glossary), len(guides)) == (31, 26)
    assert glossary == parent_plan['frozen_original_glossary_manifests']
    assert guides == parent_plan['frozen_original_guide_knowledge_manifests']
    terms = {}
    reverse_pairs = set()
    for path, value in glossary.items():
        m, groups = checked_manifest(ROOT / path, value)
        assert (m['source_repo'], m['source_revision'], m['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
        for row in groups['source-glossary-terms.jsonl']:
            assert row['term_id_original'] not in terms
            terms[row['term_id_original']] = source_ref(path, 'source-glossary-terms.jsonl', row)
        for row in groups.get('term-existing-guide-relations.jsonl', []):
            reverse_pairs.add((row['related_lesson_id_original'], row['source_glossary_term_ref']['record_id']))
    assert len(terms) == 185
    prior = {}
    processed = set()
    paragraph_pairs = set()
    totals = collections.Counter()
    for ordinal in range(1, 35):
        path = f'catalog/distilled/google-fonts-knowledge/guide-native-links-{ordinal:03d}/manifest.json'
        value = sha((ROOT / path).read_bytes())
        m, groups = checked_manifest(ROOT / path, value)
        assert m['input_fingerprint']['prior_guide_native_link_manifests'] == prior
        assert m['input_fingerprint']['frozen_original_guide_knowledge_manifests'] == guides
        assert m['input_fingerprint']['frozen_original_glossary_manifests'] == glossary
        assert not processed.intersection(m['source_lesson_ids_original'])
        processed.update(m['source_lesson_ids_original'])
        for row in groups['source-native-link-occurrences.jsonl']:
            paragraph_pairs.add((row['source_lesson_id_original'], row['source_link_native_term_id_original']))
        totals.update(m['counts'])
        prior[path] = value
    assert (len(processed), totals['original_native_paragraph_link_occurrences'],
            totals['selected_complete_original_paragraph_occurrences']) == (77, 705, 1219)
    zero = last['input_fingerprint']['existing_zero_only_source_article_refs']
    assert len(zero) == 8
    zero_proof = last['input_fingerprint']['zero_source_qualification_proof']
    assert zero_proof['existing_complete_paragraph_occurrences_verified_zero_native_links'] == 64
    assert sha((ROOT / zero_proof['qualification']).read_bytes()) == zero_proof['qualification_sha256']
    receipts, bindings, selected, lesson_ids = {}, {}, [], []
    fields_count = 0
    pairs = set()
    metadata_comments = []
    for path, value in guides.items():
        m, groups = checked_manifest(ROOT / path, value)
        assert (m['source_repo'], m['source_revision'], m['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
        original_plan = read(m['plan'])
        for article in groups['source-articles.jsonl']:
            article_ref = source_ref(path, 'source-articles.jsonl', article)
            selected.append(article_ref)
            lesson = article['lesson_id_original']
            assert lesson not in lesson_ids
            lesson_ids.append(lesson)
            meta_path = article['source_path']
            receipt, binding = qualified_receipt(m['plan'], original_plan, article, article_ref, meta_path)
            raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
            checked(raw, receipt)
            assert receipt['sha256'] == article['source_file_sha256']
            assert receipt['git_blob_sha'] == article['source_git_blob_sha']
            fields, comments = checked_article_metadata(raw.decode(), article, article_ref, original_plan, groups)
            metadata_comments.extend(comments)
            related = [field for field in fields if field['source_field_original'] == 'related_terms']
            assert related, 'Only this observed nonempty exact metadata field scope is qualified'
            for field in related:
                native = field['decoded_value_original']
                assert native in terms, 'Never normalize an unknown native metadata ID'
                key = (lesson, native)
                assert key not in pairs, 'Preserve and separately qualify newly observed repetitions'
                pairs.add(key)
                fields_count += 1
            receipts[meta_path] = receipt
            bindings[meta_path] = binding
    assert len(selected) == len(receipts) == len(lesson_ids) == 85
    assert fields_count == len(pairs) == 288
    assert processed | {read_article_id(rr, guides) for rr in zero} == set(lesson_ids)
    assert sum(receipt['bytes'] for receipt in receipts.values()) == 48475
    assert len(metadata_comments) == 1
    qualification = 'intake/discovery/20261031-google-fonts-knowledge-qualification.json'
    grant = read(qualification)
    assert sha((ROOT / qualification).read_bytes()) == '66ccc9c477593f24ebcf2286f0c71a19051adeeaa2748028143e45dae46ccf2c'
    grant_hashes = {}
    for path in ('cc-by-sa/README.md', 'cc-by-sa/LICENSE.txt', 'cc-by-sa/knowledge/README.md'):
        receipt = grant['verified_files'][path]
        raw = (ROOT / grant['cache'] / receipt['git_blob_sha']).read_bytes()
        checked(raw, receipt)
        grant_hashes[path] = sha(raw)
        if path == 'cc-by-sa/README.md':
            assert 'Everything within this folder structure is covered by that license.' in raw.decode()
            assert 'ShareAlike 4.0 International' in raw.decode()
    return {'state': 'existing_exact_guide_related_terms_metadata_fields_qualified_not_yet_materialized',
            'source_repo': 'google/fonts', 'source_revision': REV, 'data_license': 'CC-BY-SA-4.0',
            'frozen_original_glossary_manifests': glossary, 'frozen_original_guide_knowledge_manifests': guides,
            'completed_guide_paragraph_native_link_manifests': prior,
            'parent_guide_native_manifest': FINAL, 'parent_guide_native_manifest_sha256': final_hash,
            'shared_zero_source_qualification_proof': zero_proof,
            'source_article_refs_in_original_order': selected, 'source_lesson_ids_original': lesson_ids,
            'source_metadata_receipts': receipts, 'source_metadata_identity_bindings': bindings,
            'inactive_source_comment_refs': metadata_comments,
            'existing_original_content_qualification': qualification,
            'existing_original_content_qualification_sha256': sha((ROOT / qualification).read_bytes()),
            'explicit_data_grant_source_sha256': grant_hashes,
            'preflight_not_yet_materialized': {'existing_source_articles': 85, 'canonical_glossary_terms': 185,
                'original_active_related_terms_field_occurrences': 288, 'exact_native_target_field_occurrences': 288,
                'unresolved_native_field_occurrences': 0, 'distinct_article_term_endpoint_pairs': 288,
                'endpoint_pairs_also_present_in_completed_paragraph_links': len(pairs & paragraph_pairs),
                'endpoint_pairs_also_present_in_reverse_glossary_related_lesson_fields':
                    sum((lesson, terms[native]['record_id']) in reverse_pairs for lesson, native in pairs)},
            'source_metadata_members_reused_without_download': 85, 'source_metadata_bytes_reused_without_download': 48475,
            'maximum_new_download_bytes': 0, 'maximum_new_payload_bytes': 2097152,
            'maximum_source_metadata_member_bytes': 131072, 'minimum_free_bytes': 6442450944,
            'pending_archive_limit_bytes': 8589934592,
            'preparer_script_fingerprints': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS},
            'output': 'catalog/distilled/google-fonts-knowledge/guide-metadata-terms-001',
            'new_original_knowledge_samples_assets_designs_or_human_votes': 0,
            'new_relations_already_materialized': 0, 'raw_material_counters_advanced': False,
            'continuous_task_completed': False,
            'scope': 'Append separately typed metadata related_terms field evidence and exact target record references. Preserve field position, ordinal, original lexeme, Unicode/UTF8 spans, original nulls and article authors/reviewers. Report endpoint overlap with paragraph-link and reverse glossary fields without adding overlapping endpoint pairs as independent designs or votes. Existing 77 article paragraph graph scopes plus 8 zero-only article evidence account for all 85 existing guides; no empty next paragraph graph or source regeneration. Metadata field association is not a paragraph quotation, semantic preference, author relationship, new font/native image permission or universal design rule. Build and independently validate offline, normal task PR/expected-head merge/main, then next useful licensed bounded work.'}


def read_article_id(reference, guides):
    _, groups = checked_manifest(ROOT / reference['source_manifest'], guides[reference['source_manifest']])
    article = next(row for row in groups['source-articles.jsonl'] if row['sample_id'] == reference['record_id'])
    assert source_ref(reference['source_manifest'], 'source-articles.jsonl', article) == reference
    return article['lesson_id_original']


def prepare(output):
    assert str(output.resolve().relative_to(ROOT)) == PLAN and not output.exists(), 'Never replace a plan'
    result = qualify()
    assert shutil.disk_usage(ROOT).free >= result['minimum_free_bytes']
    raw = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode()
    assert len(raw) <= 524288
    output.write_bytes(raw)
    print(json.dumps({'plan': PLAN, 'bytes': len(raw), 'preflight_not_materialized': result['preflight_not_yet_materialized'], 'new_download_bytes': 0}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--offline', action='store_true', required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        prepare(args.output)
