"""Verify the separate zero-link evidence without deleting prose or creating empty graph outputs."""
import collections
import json
from pathlib import Path

from collect_source_font_metadata import checked
from distill_rico_annotation_metadata import sha
from google_fonts_guide_native_urls import paragraph_links

ROOT = Path(__file__).resolve().parents[1]
QUALIFICATION = 'intake/discovery/20261101-google-fonts-knowledge-guide-zero-native-link-sources.json'


def zero_source_refs(plan, article_refs, occurrences, resolve, source_plans):
    raw = (ROOT / QUALIFICATION).read_bytes()
    q = json.loads(raw)
    assert (q['source_repo'], q['source_revision'], q['data_license']) == ('google/fonts', 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0', 'CC-BY-SA-4.0')
    assert q['state'] == 'exact_existing_complete_guide_paragraph_scope_zero_native_URL_evidence_not_new_graph_or_knowledge'
    assert q['frozen_original_guide_knowledge_manifests'] == plan['frozen_original_guide_knowledge_manifests']
    assert q['frozen_original_glossary_manifests'] == plan['frozen_original_glossary_manifests']
    assert list(plan['prior_guide_native_link_manifests'].items())[:23] == list(q['prepared_graph_prefix_before_exclusion'].items()) and len(q['prepared_graph_prefix_before_exclusion']) == 23
    for name, value in q['exact_two_URI_shape_helpers'].items():
        assert sha((ROOT / 'scripts' / name).read_bytes()) == value
    grouped = collections.defaultdict(list)
    for occurrence, rr in occurrences:
        grouped[occurrence['source_article_ref']['record_id']].append(occurrence)
    refs = []
    body_hashes = {}
    paragraph_count = 0
    for item in q['source_exclusions_qualified_after_current023_preparation']:
        rr = item['source_article_ref']
        assert rr in article_refs and rr not in refs and item['literal_native_link_occurrences'] == 0
        article = resolve(rr)
        assert article['lesson_id_original'] == item['lesson_id_original']
        assert article['source_body_path'] == item['source_body_path'] and article['source_body_sha256'] == item['source_body_sha256']
        _, parent = source_plans[rr['source_manifest']]
        files = parent.get('source_files', parent.get('files', {}))
        receipt = files[article['source_body_path']]
        raw_body = (ROOT / receipt.get('cache', parent.get('cache')) / receipt['git_blob_sha']).read_bytes()
        checked(raw_body, receipt)
        assert sha(raw_body) == article['source_body_sha256']
        body = raw_body.decode()
        original_occurrences = grouped[article['sample_id']]
        assert len(original_occurrences) == item['existing_complete_original_paragraph_occurrences']
        for occurrence in original_occurrences:
            original = resolve(occurrence['original_knowledge_ref'])['decoded_source_text_original']
            assert occurrence['source_path'] == article['source_body_path']
            assert paragraph_links(original, body, occurrence['source_span']) == []
        paragraph_count += len(original_occurrences)
        refs.append(rr)
        body_hashes[article['source_body_path']] = sha(raw_body)
    assert len(refs) == q['zero_only_existing_article_count'] == 8 and paragraph_count == q['zero_only_existing_complete_paragraph_occurrences'] == 64
    assert q['new_native_graph_edges_or_original_paragraphs_or_files_or_datasets_or_votes'] == q['new_source_download_bytes'] == 0 and q['raw_archive_counters_advanced'] is False
    return refs, {'qualification': QUALIFICATION, 'qualification_sha256': sha(raw), 'source_body_sha256_verified': body_hashes,
                  'existing_complete_paragraph_occurrences_verified_zero_native_links': paragraph_count,
                  'new_graph_outputs_original_knowledge_or_assets_materialized_by_zero_evidence': 0}
