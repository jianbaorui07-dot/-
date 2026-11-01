"""Verify an ordered, immutable prefix of previously accepted glossary batches."""
import collections
import json
from pathlib import Path

from distill_google_fonts_knowledge_increment import checked_manifest
from distill_rico_annotation_metadata import sha
from google_fonts_knowledge_source import source_ref

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def verified_glossary_parents(plan, qualification, guide_hashes, known):
    prior = plan['prior_original_glossary_manifests']
    paths = list(prior)
    assert paths and paths == [
        f'catalog/distilled/google-fonts-knowledge/glossary-original-{i:03d}/manifest.json'
        for i in range(1, len(paths) + 1)]
    assert qualification['prepared_parent_glossary_manifest'] == paths[-1]
    assert qualification['prepared_parent_glossary_manifest_sha256'] == prior[paths[-1]]
    if 'prior_original_glossary_manifests' in qualification:
        assert qualification['prior_original_glossary_manifests'] == prior
    counts, seen, terms = collections.Counter(), {}, set()
    for path, expected_sha in prior.items():
        manifest, groups = checked_manifest(ROOT / path, expected_sha)
        assert (manifest['source_repo'], manifest['source_revision'], manifest['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
        assert manifest['raw_material_counters_advanced'] is manifest['old_records_rewritten_or_regenerated'] is False
        assert manifest['new_author_pairing_examples_or_human_preference_votes'] == manifest['new_native_font_or_image_originals'] == 0
        assert manifest['model_training'] == 'not_performed'
        fp = manifest['input_fingerprint']
        assert fp['all_frozen_original_guide_knowledge_manifests'] == guide_hashes
        assert fp.get('prior_original_glossary_manifests', {}) == seen
        assert sha((ROOT / manifest['plan']).read_bytes()) == fp['plan_sha256']
        parent_plan = json.loads((ROOT / manifest['plan']).read_bytes())
        assert sha((ROOT / parent_plan['source_scope_qualification']).read_bytes()) == fp['source_scope_qualification_sha256'] == parent_plan['source_scope_qualification_sha256']
        for receipt_path, receipt in fp['candidate_tree_metadata_receipts'].items():
            raw = (ROOT / receipt_path).read_bytes()
            assert (len(raw), sha(raw)) == (receipt['bytes'], receipt['sha256'])
        for row in groups['source-glossary-terms.jsonl']:
            identity = (row['source_repo'], row['source_revision'], row['term_id_original'])
            assert identity not in terms
            terms.add(identity)
        for row in groups['original-knowledge.jsonl']:
            h = row['exact_text_sha256']
            assert h == sha(row['decoded_source_text_original'].encode()) and h not in known
            known[h] = source_ref(path, 'original-knowledge.jsonl', row)
        counts.update(samples=len(groups['original-knowledge.jsonl']),
                      occurrences=len(groups['knowledge-occurrences.jsonl']),
                      terms=len(groups['source-glossary-terms.jsonl']),
                      figures=len(groups['figure-source-associations.jsonl']),
                      caption_font_links=len(groups.get('caption-font-metadata-reference-links.jsonl', [])))
        seen[path] = expected_sha
    return counts, terms
