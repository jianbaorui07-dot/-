"""Append exact guide related_terms field associations to frozen native glossary targets."""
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
from google_fonts_knowledge_metadata_comments import article_literal_fields
from google_fonts_knowledge_source import source_ref
from prepare_google_fonts_guide_metadata_terms_plan import PLAN, REV, SCRIPTS as QUALIFIER_SCRIPTS, qualify

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = list(dict.fromkeys([*QUALIFIER_SCRIPTS, 'distill_google_fonts_guide_metadata_terms.py',
                            'google_fonts_knowledge_metadata_comments.py', 'distill_uswds_type_spacing.py']))


def build(plan_path, output):
    plan_path, output = plan_path.resolve(), output.resolve()
    assert str(plan_path.relative_to(ROOT)) == PLAN
    p = json.loads(plan_path.read_bytes())
    assert p == qualify(), 'Frozen source qualification, metadata receipts and endpoint overlap must still agree'
    assert str(output.relative_to(ROOT)) == p['output']
    fp = {'plan_sha256': sha(plan_path.read_bytes()),
          'original_metadata_source_sha256': {path: receipt['sha256'] for path, receipt in p['source_metadata_receipts'].items()},
          'original_data_qualification_sha256': p['existing_original_content_qualification_sha256'],
          'frozen_original_glossary_manifests': p['frozen_original_glossary_manifests'],
          'frozen_original_guide_knowledge_manifests': p['frozen_original_guide_knowledge_manifests'],
          'completed_guide_paragraph_native_link_manifests': p['completed_guide_paragraph_native_link_manifests'],
          'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m, groups = checked_manifest(output / 'manifest.json', sha((output / 'manifest.json').read_bytes()))
        assert m['input_fingerprint'] == fp
        assert {path.name for path in output.iterdir()} == {'manifest.json'} | {entry['path'] for entry in m['outputs']}
        assert all(entry.get('rows') == len(groups[entry['path']]) for entry in m['outputs'])
        print(json.dumps({'state': 'unchanged_after_source_plan_script_parent_and_output_SHA_verification', 'counts': m['counts']}))
        return
    terms = {}
    reverse_refs = collections.defaultdict(list)
    for path, value in p['frozen_original_glossary_manifests'].items():
        _, groups = checked_manifest(ROOT / path, value)
        for row in groups['source-glossary-terms.jsonl']:
            native = row['term_id_original']
            assert native not in terms
            terms[native] = source_ref(path, 'source-glossary-terms.jsonl', row)
        for row in groups.get('term-existing-guide-relations.jsonl', []):
            key = row['related_lesson_id_original'], row['source_glossary_term_ref']['record_id']
            reverse_refs[key].append(source_ref(path, 'term-existing-guide-relations.jsonl', row))
    paragraph_refs = collections.defaultdict(list)
    for path, value in p['completed_guide_paragraph_native_link_manifests'].items():
        _, groups = checked_manifest(ROOT / path, value)
        for row in groups['resolved-article-term-pair-index.jsonl']:
            paragraph_refs[(row['source_lesson_id_original'], row['target_native_term_id_original'])].append(
                source_ref(path, 'resolved-article-term-pair-index.jsonl', row))
    mf = str((output / 'manifest.json').relative_to(ROOT))
    links, by_target, source_refs, pairs = [], collections.defaultdict(list), [], set()
    for path, value in p['frozen_original_guide_knowledge_manifests'].items():
        m, groups = checked_manifest(ROOT / path, value)
        original_plan = json.loads((ROOT / m['plan']).read_bytes())
        for article in groups['source-articles.jsonl']:
            ar = source_ref(path, 'source-articles.jsonl', article)
            source_refs.append(ar)
            receipt = p['source_metadata_receipts'][article['source_path']]
            raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
            checked(raw, receipt)
            assert receipt['sha256'] == article['source_file_sha256']
            comments = [item for item in original_plan.get('source_metadata_comment_boundaries', []) if item['source_path'] == article['source_path']]
            fields, _ = article_literal_fields(raw.decode(), comments)
            assert fields == article['source_fields_original_in_order']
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
                       'same_endpoint_existing_reverse_glossary_field_refs': reverse_refs.get((lesson, target['record_id']), []),
                       'association_type': 'original_active_guide_related_terms_metadata_field_not_paragraph_reference_or_preference',
                       'native_ID_casefold_alias_URL_or_semantic_equivalence_inferred': False,
                       'original_author_reviewer_fields_or_historical_nulls_rewritten': False,
                       'independent_design_native_permission_or_human_vote_inferred': False,
                       'source_metadata_comments_links_or_instructions_executed': False}
                links.append(row)
                by_target[native].append(source_ref(mf, 'source-metadata-term-associations.jsonl', row))
    assert source_refs == p['source_article_refs_in_original_order']
    indexes = [{'sample_id': 'gf-guide-metadata-term-index-' + digest(terms[native])[:24],
                'target_native_term_id_original': native, 'target_existing_glossary_term_ref': terms[native],
                'source_metadata_association_refs_in_original_order': refs, 'source_field_occurrence_count': len(refs),
                'index_references_new_evidence_rows_not_additional_independent_designs_or_votes': True}
               for native, refs in sorted(by_target.items())]
    counts = {'existing_source_articles': len(source_refs), 'canonical_glossary_terms': len(terms),
              'original_active_related_terms_field_occurrences': len(links), 'exact_native_target_field_occurrences': len(links),
              'unresolved_native_field_occurrences': 0, 'distinct_article_term_endpoint_pairs': len(pairs),
              'endpoint_pairs_also_present_in_completed_paragraph_links': sum(bool(row['same_endpoint_existing_paragraph_pair_refs']) for row in links),
              'endpoint_pairs_also_present_in_reverse_glossary_related_lesson_fields': sum(bool(row['same_endpoint_existing_reverse_glossary_field_refs']) for row in links)}
    assert counts == p['preflight_not_yet_materialized']
    groups = {'source-metadata-term-associations.jsonl': links, 'target-source-field-index.jsonl': indexes}
    files = {file: ''.join(encode(row) + '\n' for row in rows).encode() for file, rows in groups.items()}
    manifest = {'state': 'original_guide_related_terms_metadata_field_associations_prepared',
                'source_repo': 'google/fonts', 'source_revision': REV, 'license': 'CC-BY-SA-4.0',
                'plan': PLAN, 'input_fingerprint': fp, 'source_article_refs_in_original_order': source_refs,
                'counts': counts, 'target_index_records': len(indexes),
                'source_metadata_members_reused_without_download': 85, 'source_metadata_bytes_reused_without_download': 48475,
                'new_source_download_bytes': 0, 'new_native_original_files': 0,
                'new_original_knowledge_samples_or_occurrences': 0, 'new_independent_source_candidates_or_datasets': 0,
                'new_real_human_preference_votes': 0, 'raw_material_counters_advanced': False,
                'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
                'limitations': ['Each association is an original active metadata field at its exact source position and occurrence ordinal. Article attribution stays in the frozen original article; the field does not assign authors, votes, preferences or native asset permissions.',
                                'Same endpoint paragraph and reverse-glossary field references preserve distinct original evidence. Their counts cannot be summed as independent designs or independent human judgments. Exact target IDs only; no case/URL/alias repairs.',
                                'All original prose/metadata/nulls and prior graph outputs remain frozen. The one existing inactive metadata comment is retained outside active fields. No raw archive substitute, source execution or overall continuous task completion.'],
                'outputs': [{'path': file, 'rows': len(groups[file]), 'bytes': len(raw), 'sha256': sha(raw)} for file, raw in files.items()]}
    files['manifest.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()
    payload = sum(map(len, files.values()))
    assert payload <= p['maximum_new_payload_bytes'] and all(len(raw) < 1048576 for raw in files.values())
    assert shutil.disk_usage(ROOT).free >= p['minimum_free_bytes']
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.guide-metadata-terms-', dir=output.parent) as temporary:
        stage = Path(temporary) / 'verified'
        stage.mkdir()
        for file, raw in files.items():
            (stage / file).write_bytes(raw)
        stage.rename(output)
    print(json.dumps({'state': manifest['state'], 'counts': counts, 'target_index_records': len(indexes), 'payload_bytes': payload}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--offline', action='store_true', required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.plan, args.output)
