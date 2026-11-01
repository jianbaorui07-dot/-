"""Verify the immutable resolution prefix and reject repeated original link records."""
import json
from pathlib import Path

from distill_google_fonts_knowledge_increment import checked_manifest
from distill_rico_annotation_metadata import sha
from google_fonts_glossary_target_resolution_source import exact_new_target
from google_fonts_knowledge_source import source_ref

ROOT = Path(__file__).resolve().parents[1]


def checked_prior_edge(edge, base_path, base_links, targets, seen, revision):
    rr = edge['original_unresolved_source_link_ref']; link = base_links[rr['record_id']]
    assert rr == source_ref(base_path, 'source-native-link-occurrences.jsonl', link)
    assert link['sample_id'] not in seen and edge['original_base_target_ref'] is None
    assert exact_new_target(link, targets, revision) == edge['accepted_new_target_term_ref'] is not None
    assert (edge['source_native_term_id_original'], edge['source_link_native_term_id_original'], edge['source_link_label_original']) == (link['source_native_term_id_original'], link['source_link_native_term_id_original'], link['source_link_label_original'])
    assert edge['base_unresolved_record_rewritten_or_null_target_filled'] is edge['native_ID_normalized_URL_decoded_or_metadata_alias_redirected'] is edge['source_instructions_or_native_links_executed'] is False
    seen.add(link['sample_id'])


def verified_resolution_history(plan, base_groups):
    prior = plan['frozen_prior_native_target_resolution_manifests']; paths = list(prior)
    assert paths and paths == [f'catalog/distilled/google-fonts-knowledge/glossary-native-target-resolutions-{i:03d}/manifest.json' for i in range(1, len(paths) + 1)]
    assert plan['output'] == f'catalog/distilled/google-fonts-knowledge/glossary-native-target-resolutions-{len(paths) + 1:03d}'
    base_path = plan['frozen_base_native_link_manifest']; links = {row['sample_id']: row for row in base_groups['source-native-link-occurrences.jsonl']}
    seen, prefix = set(), {}
    for path, value in prior.items():
        old, groups = checked_manifest(ROOT / path, value); fp = old['input_fingerprint']
        assert (old['source_repo'], old['source_revision'], old['license']) == ('google/fonts', plan['source_revision'], 'CC-BY-SA-4.0')
        assert old['historical_null_target_records_or_indexes_rewritten'] is old['raw_material_counters_advanced'] is False and old['model_training'] == 'not_performed'
        assert fp['frozen_base_native_link_manifest_sha256'] == plan['frozen_base_native_link_manifest_sha256'] and fp.get('prior_native_target_resolution_manifests', {}) == prefix
        assert sha((ROOT / old['plan']).read_bytes()) == fp['plan_sha256']; op = json.loads((ROOT / old['plan']).read_bytes())
        assert op['frozen_base_native_link_manifest'] == base_path and sha((ROOT / op['source_scope_qualification']).read_bytes()) == op['source_scope_qualification_sha256'] == fp['source_scope_qualification_sha256']
        target_path = op['prepared_new_target_original_glossary_manifest']; target_sha = plan['frozen_prior_original_glossary_manifests'][target_path]
        assert target_sha == op['prepared_new_target_original_glossary_manifest_sha256'] == fp['accepted_target_original_glossary_manifest_sha256']
        target, tg = checked_manifest(ROOT / target_path, target_sha)
        assert (target['source_repo'], target['source_revision'], target['license']) == ('google/fonts', plan['source_revision'], 'CC-BY-SA-4.0')
        targets = {row['term_id_original']: (row, source_ref(target_path, 'source-glossary-terms.jsonl', row)) for row in tg['source-glossary-terms.jsonl']}
        before = len(seen)
        edge_refs = {}
        for edge in groups['native-target-resolution-overlays.jsonl']:
            checked_prior_edge(edge, base_path, links, targets, seen, plan['source_revision'])
            edge_refs[edge['sample_id']] = source_ref(path, 'native-target-resolution-overlays.jsonl', edge)
        all_index_refs = [rr for row in groups['source-target-pair-index-deltas.jsonl'] for rr in row['resolution_edge_refs_in_base_source_order']]
        assert len(all_index_refs) == len(edge_refs) == len({rr['record_id'] for rr in all_index_refs})
        assert all(rr == edge_refs[rr['record_id']] for rr in all_index_refs)
        assert old['counts']['new_exact_native_ID_target_resolution_edges'] == len(seen) - before
        assert old['counts']['cumulative_resolved_links_only_in_frozen_base_scope'] == sum(row['target_existing_glossary_term_ref'] is not None for row in links.values()) + len(seen)
        assert old['counts']['remaining_unresolved_links_only_in_frozen_base_scope'] == sum(row['target_existing_glossary_term_ref'] is None for row in links.values()) - len(seen)
        prefix[path] = value
    return seen
