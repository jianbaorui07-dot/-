"""Independent byte/span/RR and URL-cursor reconstruction of the eight zero-link source proofs."""
import hashlib
import json
from pathlib import Path

from validate_google_fonts_guide_native_urls import source_links
from validate_uswds_font_metadata import sha

ROOT = Path(__file__).resolve().parents[1]
QUALIFICATION = 'intake/discovery/20261101-google-fonts-knowledge-guide-zero-native-link-sources.json'


def checked_zero_source_refs(plan, all_articles, all_occurrences, resolve, source_plans):
    evidence = (ROOT / QUALIFICATION).read_bytes()
    q = json.loads(evidence)
    assert q['state'] == 'exact_existing_complete_guide_paragraph_scope_zero_native_URL_evidence_not_new_graph_or_knowledge'
    assert q['source_repo'] == 'google/fonts' and q['source_revision'] == 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0' and q['data_license'] == 'CC-BY-SA-4.0'
    for key in ('frozen_original_guide_knowledge_manifests', 'frozen_original_glossary_manifests'):
        assert q[key] == plan[key]
    assert len(q['prepared_graph_prefix_before_exclusion']) == 23
    assert list(q['prepared_graph_prefix_before_exclusion'].items()) == list(plan['prior_guide_native_link_manifests'].items())[:23]
    for script, value in q['exact_two_URI_shape_helpers'].items():
        assert sha((ROOT / 'scripts' / script).read_bytes()) == value
    refs = []
    source_sha = {}
    paragraphs = 0
    for item in q['source_exclusions_qualified_after_current023_preparation']:
        rr = item['source_article_ref']
        assert rr in all_articles and rr not in refs
        article = resolve(rr)
        assert item['lesson_id_original'] == article['lesson_id_original'] and item['literal_native_link_occurrences'] == 0
        path = article['source_body_path']
        assert path == item['source_body_path'] and article['source_body_sha256'] == item['source_body_sha256']
        _, parent = source_plans[rr['source_manifest']]
        files = parent['source_files'] if 'source_files' in parent else parent['files']
        receipt = files[path]
        raw = (ROOT / receipt.get('cache', parent.get('cache')) / receipt['git_blob_sha']).read_bytes()
        assert sha(raw) == receipt['sha256'] == article['source_body_sha256'] and len(raw) == receipt['bytes']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == receipt['git_blob_sha']
        body = raw.decode()
        occurrences = [row for row, _ in all_occurrences if row['source_article_ref'] == rr]
        assert len(occurrences) == item['existing_complete_original_paragraph_occurrences']
        for occurrence in occurrences:
            assert occurrence['source_path'] == path
            original = resolve(occurrence['original_knowledge_ref'])['decoded_source_text_original']
            assert source_links(original, body, occurrence['source_span']) == []
        paragraphs += len(occurrences)
        source_sha[path] = sha(raw)
        refs.append(rr)
    assert len(refs) == q['zero_only_existing_article_count'] == 8 and paragraphs == q['zero_only_existing_complete_paragraph_occurrences'] == 64
    assert q['new_source_download_bytes'] == q['new_native_graph_edges_or_original_paragraphs_or_files_or_datasets_or_votes'] == 0 and q['raw_archive_counters_advanced'] is False
    return refs, {'qualification': QUALIFICATION, 'qualification_sha256': sha(evidence), 'source_body_sha256_verified': source_sha,
                  'existing_complete_paragraph_occurrences_verified_zero_native_links': paragraphs,
                  'new_graph_outputs_original_knowledge_or_assets_materialized_by_zero_evidence': 0}
