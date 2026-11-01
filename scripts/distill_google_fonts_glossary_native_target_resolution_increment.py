#!/usr/bin/env python3
"""Append exact target availability without rewriting historical source nulls."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import shutil
import tempfile

from collect_source_font_metadata import checked as checked_source
from distill_google_fonts_knowledge_increment import checked_manifest
from distill_rico_annotation_metadata import digest, encode, sha
from google_fonts_glossary_target_resolution_source import exact_new_target
from google_fonts_glossary_target_resolution_ancestry import verified_resolution_history
from google_fonts_knowledge_source import source_ref

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
SCRIPTS = ['distill_google_fonts_glossary_native_target_resolution_increment.py','google_fonts_glossary_target_resolution_ancestry.py', 'google_fonts_glossary_target_resolution_source.py',
           'distill_google_fonts_knowledge_increment.py', 'google_fonts_knowledge_source.py',
           'collect_source_font_metadata.py', 'distill_rico_annotation_metadata.py']


def read(path): return json.loads(path.read_bytes())


def build(plan_path, output):
    plan_path, output = plan_path.resolve(), output.resolve(); p = read(plan_path)
    assert (p['source_repo'], p['source_revision'], p['maximum_new_download_bytes']) == ('google/fonts', REV, 0)
    assert output == ROOT / p['output']
    assert p['output']==f"catalog/distilled/google-fonts-knowledge/glossary-native-target-resolutions-{len(p['frozen_prior_native_target_resolution_manifests'])+1:03d}"
    assert (p['maximum_new_payload_bytes'], p['minimum_free_bytes'], p['pending_archive_limit_bytes']) == (524288, 6442450944, 8589934592)
    qp = ROOT / p['source_scope_qualification']; assert sha(qp.read_bytes()) == p['source_scope_qualification_sha256']; q = read(qp)
    assert (q['repo'], q['revision'], q['data_license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    root_path = ROOT / q['existing_original_content_qualification']; assert sha(root_path.read_bytes()) == q['existing_original_content_qualification_sha256']; root = read(root_path)
    grants = {}
    for path in ['cc-by-sa/README.md', 'cc-by-sa/LICENSE.txt', 'cc-by-sa/knowledge/README.md', 'cc-by-sa/knowledge/contributors.textproto']:
        source = root['verified_files'][path]; raw = (ROOT / root['cache'] / source['git_blob_sha']).read_bytes(); checked_source(raw, source); grants[path] = source['sha256']
        if path == 'cc-by-sa/README.md': assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'Attribution ShareAlike 4.0' in raw.decode()
    assert grants['cc-by-sa/README.md'] == q['explicit_grant_sha256'] and grants['cc-by-sa/LICENSE.txt'] == q['license_legal_text_sha256']
    base_path = p['frozen_base_native_link_manifest']; target_path = p['prepared_new_target_original_glossary_manifest']
    assert (base_path, p['frozen_base_native_link_manifest_sha256']) == (q['frozen_base_native_link_manifest'], q['frozen_base_native_link_manifest_sha256'])
    assert (target_path, p['prepared_new_target_original_glossary_manifest_sha256']) == (q['prepared_new_target_original_glossary_manifest'], q['prepared_new_target_original_glossary_manifest_sha256'])
    base, bg = checked_manifest(ROOT / base_path, p['frozen_base_native_link_manifest_sha256'])
    target, tg = checked_manifest(ROOT / target_path, p['prepared_new_target_original_glossary_manifest_sha256'])
    for old in [base, target]:
        assert (old['source_repo'], old['source_revision'], old['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
        assert sha((ROOT / old['plan']).read_bytes()) == old['input_fingerprint']['plan_sha256']
        op = read(ROOT / old['plan']); assert sha((ROOT / op['source_scope_qualification']).read_bytes()) == op['source_scope_qualification_sha256'] == old['input_fingerprint']['source_scope_qualification_sha256']
    assert target['input_fingerprint']['prior_original_glossary_manifests']==p['frozen_prior_original_glossary_manifests']
    original_base=base['input_fingerprint']['frozen_original_glossary_manifests'];assert original_base==dict(list(p['frozen_prior_original_glossary_manifests'].items())[:len(original_base)])
    assert p['frozen_prior_native_target_resolution_manifests']==q['frozen_prior_native_target_resolution_manifests']
    prior_resolved=verified_resolution_history(p,bg)
    for path, h in p['frozen_prior_original_glossary_manifests'].items(): checked_manifest(ROOT / path, h)
    target_plan = read(ROOT / target['plan'])
    for source in target_plan['sources'].values(): checked_source((ROOT / target_plan['cache'] / source['git_blob_sha']).read_bytes(), source)
    targets = {}
    for row in tg['source-glossary-terms.jsonl']:
        assert row['term_id_original'] not in targets
        targets[row['term_id_original']] = (row, source_ref(target_path, 'source-glossary-terms.jsonl', row))
    assert list(targets) == q['prepared_target_term_ids_in_source_order'] and len(targets) == 4
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'source_scope_qualification_sha256': sha(qp.read_bytes()),
          'original_content_qualification_sha256': sha(root_path.read_bytes()), 'original_grant_source_sha256': grants,
          'frozen_base_native_link_manifest_sha256': p['frozen_base_native_link_manifest_sha256'],
          'accepted_target_original_glossary_manifest_sha256': p['prepared_new_target_original_glossary_manifest_sha256'],
          'frozen_prior_original_glossary_manifests': p['frozen_prior_original_glossary_manifests'],
          'prior_native_target_resolution_manifests':p['frozen_prior_native_target_resolution_manifests'],
          'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        old, _ = checked_manifest(output / 'manifest.json', sha((output / 'manifest.json').read_bytes()))
        assert old['input_fingerprint'] == fp and {file.name for file in output.iterdir()} == {'manifest.json'} | {entry['path'] for entry in old['outputs']}
        print(json.dumps({'state': 'unchanged_after_source_base_target_script_and_output_SHA_verification', 'counts': old['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT)); groups = collections.defaultdict(list); pairs = collections.defaultdict(list); proofs = []; resolved = set()
    def add(file, row):
        assert all(old['sample_id'] != row['sample_id'] for old in groups[file]); groups[file].append(row); return source_ref(mf, file + '.jsonl', row)
    for link in bg['source-native-link-occurrences.jsonl']:
        if link['target_existing_glossary_term_ref'] is not None or link['sample_id'] in prior_resolved: continue
        accepted = exact_new_target(link, targets, REV)
        if accepted is None: continue
        old_ref = source_ref(base_path, 'source-native-link-occurrences.jsonl', link); native_id = link['source_link_native_term_id_original']
        proofs.append({'original_unresolved_source_link_ref': old_ref, 'source_native_term_id_original': link['source_native_term_id_original'],
                       'source_link_native_term_id_original': native_id, 'source_link_label_original': link['source_link_label_original'], 'prepared_new_target_term_ref': accepted})
        rr = add('native-target-resolution-overlays', {'sample_id': 'gf-glossary-native-target-resolution-' + digest([old_ref, accepted])[:24],
            'original_unresolved_source_link_ref': old_ref, 'original_base_target_ref': None, 'accepted_new_target_term_ref': accepted,
            'source_native_term_id_original': link['source_native_term_id_original'], 'source_link_native_term_id_original': native_id,
            'source_link_label_original': link['source_link_label_original'], 'resolution_type': 'exact_same_revision_native_ID_target_definition_available_in_later_accepted_glossary_batch',
            'base_unresolved_record_rewritten_or_null_target_filled': False, 'native_ID_normalized_URL_decoded_or_metadata_alias_redirected': False,
            'source_instructions_or_native_links_executed': False, 'new_definition_native_asset_or_real_preference_inferred': False})
        pairs[(link['source_native_term_id_original'], native_id)].append((link['source_glossary_term_ref'], accepted, rr)); resolved.add(link['sample_id'])
    assert proofs == q['source_exact_native_ID_target_proofs_preflight']
    for (source_id, target_id), entries in sorted(pairs.items()):
        source_ref0, target_ref, _ = entries[0]; assert all((a, b) == (source_ref0, target_ref) for a, b, _ in entries)
        add('source-target-pair-index-deltas', {'sample_id': 'gf-glossary-native-target-pair-delta-' + digest([source_ref0, target_ref])[:24],
            'source_native_term_id_original': source_id, 'target_native_term_id_original': target_id, 'source_glossary_term_ref': source_ref0,
            'accepted_new_target_term_ref': target_ref, 'resolution_edge_refs_in_base_source_order': [rr for _, _, rr in entries],
            'source_resolution_occurrence_count': len(entries), 'base_index_rows_rewritten': False,
            'association_type': 'literal_original_native_link_reference_not_semantic_equivalence_or_preference'})
    links = bg['source-native-link-occurrences.jsonl']; old_null = [row for row in links if row['target_existing_glossary_term_ref'] is None]
    assert not resolved & prior_resolved
    remaining = [row for row in old_null if row['sample_id'] not in resolved | prior_resolved]
    counts = {'frozen_base_source_link_occurrences': len(links), 'frozen_base_exact_existing_target_link_occurrences': len(links) - len(old_null),
              'frozen_base_null_target_link_occurrences': len(old_null), 'frozen_prior_target_resolution_manifests':len(p['frozen_prior_native_target_resolution_manifests']),
              'frozen_prior_target_resolution_edges':len(prior_resolved),'cumulative_resolution_overlay_edges_only_in_frozen_base_scope':len(prior_resolved|resolved),'new_accepted_target_term_records_referenced': len({row['source_link_native_term_id_original'] for row in groups['native-target-resolution-overlays']}),
              'new_exact_native_ID_target_resolution_edges': len(resolved), 'new_directed_source_target_pair_index_deltas': len(pairs),
              'cumulative_resolved_links_only_in_frozen_base_scope': len(links) - len(remaining), 'remaining_unresolved_links_only_in_frozen_base_scope': len(remaining),
              'remaining_unresolved_literal_IDs_only_in_frozen_base_scope': len({row['source_link_native_term_id_original'] for row in remaining}),
              'new_original_source_link_occurrences': 0, 'new_original_paragraph_samples_occurrences_or_term_definitions': 0, 'new_source_candidates_native_assets_or_real_preference_votes': 0}
    assert counts == p['preflight_not_yet_materialized'] == q['preflight_not_yet_materialized']
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items()}
    m = {'state': 'exact_original_native_term_target_availability_overlay_prepared_without_historical_null_rewrite', 'source_repo': 'google/fonts', 'source_revision': REV, 'license': 'CC-BY-SA-4.0',
         'plan': str(plan_path.relative_to(ROOT)), 'source_scope_qualification': p['source_scope_qualification'], 'input_fingerprint': fp, 'counts': counts,
         'attribution': 'Original Google Fonts Knowledge paragraph references and accepted original term metadata; no authors or definitions invented.',
         'new_source_download_bytes': 0, 'new_native_original_files': 0, 'new_original_paragraph_samples_occurrences_or_term_definitions': 0,
         'new_independent_sources_or_real_preference_votes': 0, 'historical_null_target_records_or_indexes_rewritten': False, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
         'limitations': ['The actual ordered prior resolution prefix, source and target record SHA, pair references, counters and output/script fingerprints are verified; prior resolved source record IDs are excluded and duplicate original-link resolutions are rejected. All earlier overlays remain immutable.', 'Only exact same-revision canonical native IDs select newly accepted term targets; original display-label case, metadata alt IDs and decoded/fuzzy names do not. Old null source-link records, pair indexes and unresolved-ID indexes remain unchanged and are referenced by exact record SHA.',
                         'Cumulative resolved/unresolved counts are derived only in the fixed original 127-link scope. This overlay adds no new classification-body links, original paragraphs, term definitions, native materials, source discoveries/designs, human preferences or model weights; source instructions and URLs remain inert data.'],
         'outputs': [{'path': name, 'rows': len(groups[name[:-6]]), 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode(); size = sum(len(raw) for raw in files.values())
    assert size <= p['maximum_new_payload_bytes'] and shutil.disk_usage(ROOT).free >= p['minimum_free_bytes'] + size
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.native-target-stage-', dir=output.parent) as temp:
        stage = Path(temp) / 'checked'; stage.mkdir()
        for name, raw in files.items(): (stage / name).write_bytes(raw)
        stage.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True); parser.add_argument('--output', type=Path, required=True); parser.add_argument('--offline', action='store_true'); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
