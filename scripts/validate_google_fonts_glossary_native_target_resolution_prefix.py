#!/usr/bin/env python3
"""Independently rebuild source null-target availability overlays and pair deltas."""
import argparse
import collections
import fcntl
import hashlib
import json
from pathlib import Path

from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import digest, frozen, sha

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def read(path): return json.loads(path.read_bytes())


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, actual = frozen(output / 'manifest.json')
    p = read(ROOT / m['plan']); fp = m['input_fingerprint']
    assert (m['source_repo'], m['source_revision'], m['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    assert sha((ROOT / m['plan']).read_bytes()) == fp['plan_sha256'] and p['maximum_new_download_bytes'] == 0
    assert output==ROOT/p['output'] and p['output']==f"catalog/distilled/google-fonts-knowledge/glossary-native-target-resolutions-{len(p['frozen_prior_native_target_resolution_manifests'])+1:03d}"
    assert {file.name for file in output.iterdir()} == {'manifest.json'} | {entry['path'] for entry in m['outputs']}
    for name, value in fp['scripts'].items(): assert sha((ROOT / 'scripts' / name).read_bytes()) == value
    assert sha((ROOT / p['source_scope_qualification']).read_bytes()) == p['source_scope_qualification_sha256'] == fp['source_scope_qualification_sha256']
    q = read(ROOT / p['source_scope_qualification']); assert (q['repo'], q['revision'], q['data_license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
    root_path = ROOT / q['existing_original_content_qualification']; assert sha(root_path.read_bytes()) == q['existing_original_content_qualification_sha256'] == fp['original_content_qualification_sha256']; root = read(root_path)
    def source_bytes(cache, source):
        raw = (cache / source['git_blob_sha']).read_bytes(); assert len(raw) == source['bytes'] and sha(raw) == source['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == source['git_blob_sha']; return raw
    grants = {}
    for path in ['cc-by-sa/README.md', 'cc-by-sa/LICENSE.txt', 'cc-by-sa/knowledge/README.md', 'cc-by-sa/knowledge/contributors.textproto']:
        source = root['verified_files'][path]; raw = source_bytes(ROOT / root['cache'], source); grants[path] = source['sha256']
        if path == 'cc-by-sa/README.md': assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'Attribution ShareAlike 4.0' in raw.decode()
    assert grants == fp['original_grant_source_sha256'] and grants['cc-by-sa/README.md'] == q['explicit_grant_sha256'] and grants['cc-by-sa/LICENSE.txt'] == q['license_legal_text_sha256']
    registry = {}
    def register(path, groups):
        for name, rows in groups.items():
            for row in rows:
                rr = ref(path, name, row); key = (rr['path'], rr['record_id'])
                if key in registry:assert registry[key]==(row,rr)
                else:registry[key]=(row,rr)
    def resolve(rr):
        row, expected = registry[(rr['path'], rr['record_id'])]; assert rr == expected; return row
    def checked_parent(path, expected):
        assert sha((ROOT / path).read_bytes()) == expected
        old, groups = frozen(ROOT / path)
        assert (old['source_repo'], old['source_revision'], old['license']) == ('google/fonts', REV, 'CC-BY-SA-4.0')
        assert sha((ROOT / old['plan']).read_bytes()) == old['input_fingerprint']['plan_sha256']
        op = read(ROOT / old['plan']); assert sha((ROOT / op['source_scope_qualification']).read_bytes()) == op['source_scope_qualification_sha256'] == old['input_fingerprint']['source_scope_qualification_sha256']
        for name, value in old['input_fingerprint']['scripts'].items(): assert sha((ROOT / 'scripts' / name).read_bytes()) == value
        register(path, groups); return old, groups
    base_path = p['frozen_base_native_link_manifest']; target_path = p['prepared_new_target_original_glossary_manifest']
    assert base_path == q['frozen_base_native_link_manifest'] and target_path == q['prepared_new_target_original_glossary_manifest']
    assert p['frozen_base_native_link_manifest_sha256'] == q['frozen_base_native_link_manifest_sha256'] == fp['frozen_base_native_link_manifest_sha256']
    assert p['prepared_new_target_original_glossary_manifest_sha256'] == q['prepared_new_target_original_glossary_manifest_sha256'] == fp['accepted_target_original_glossary_manifest_sha256']
    base, bg = checked_parent(base_path, p['frozen_base_native_link_manifest_sha256'])
    target, tg = checked_parent(target_path, p['prepared_new_target_original_glossary_manifest_sha256'])
    prior=p['frozen_prior_original_glossary_manifests'];assert prior==fp['frozen_prior_original_glossary_manifests']==target['input_fingerprint']['prior_original_glossary_manifests']
    original_base=base['input_fingerprint']['frozen_original_glossary_manifests'];assert original_base==dict(list(prior.items())[:len(original_base)])
    for path, value in prior.items(): checked_parent(path, value)
    tp = read(ROOT / target['plan'])
    for source in tp['sources'].values(): source_bytes(ROOT / tp['cache'], source)
    terms = {row['term_id_original']: row for row in tg['source-glossary-terms.jsonl']}; assert len(terms) == len(tg['source-glossary-terms.jsonl']) == 4 and list(terms) == q['prepared_target_term_ids_in_source_order']
    previous=p['frozen_prior_native_target_resolution_manifests'];assert previous==q['frozen_prior_native_target_resolution_manifests']==fp['prior_native_target_resolution_manifests']
    assert list(previous)==[f'catalog/distilled/google-fonts-knowledge/glossary-native-target-resolutions-{i:03d}/manifest.json' for i in range(1,len(previous)+1)] and previous
    prior_resolved=set();prefix={};base_links={row['sample_id']:row for row in bg['source-native-link-occurrences.jsonl']}
    for path,value in previous.items():
        old,og=checked_parent(path,value);ofp=old['input_fingerprint']
        assert ofp['frozen_base_native_link_manifest_sha256']==p['frozen_base_native_link_manifest_sha256'] and ofp.get('prior_native_target_resolution_manifests',{})==prefix
        assert old['historical_null_target_records_or_indexes_rewritten'] is old['raw_material_counters_advanced'] is False and old['model_training']=='not_performed'
        op=read(ROOT/old['plan']);assert op['frozen_base_native_link_manifest']==base_path
        old_target=op['prepared_new_target_original_glossary_manifest'];old_target_sha=prior[old_target]
        assert old_target_sha==op['prepared_new_target_original_glossary_manifest_sha256']==ofp['accepted_target_original_glossary_manifest_sha256']
        _,otg=checked_parent(old_target,old_target_sha);old_terms={row['term_id_original']:row for row in otg['source-glossary-terms.jsonl']};before=len(prior_resolved);old_edge_refs={}
        for edge in og['native-target-resolution-overlays.jsonl']:
            rr=edge['original_unresolved_source_link_ref'];link=base_links[rr['record_id']]
            assert rr==ref(base_path,'source-native-link-occurrences.jsonl',link) and link['sample_id'] not in prior_resolved
            assert link['target_existing_glossary_term_ref'] is edge['original_base_target_ref'] is None and link['target_state']=='unresolved_original_native_id_no_delivered_target'
            native_id=link['source_link_native_term_id_original'];assert link['source_link_URL_original']=='/glossary/'+native_id
            t=old_terms[native_id];assert (t['source_repo'],t['source_revision'],t['license'],t['term_id_original'],t['source_path'])==('google/fonts',REV,'CC-BY-SA-4.0',native_id,'cc-by-sa/knowledge/glossary/terms/'+native_id+'/term.textproto')
            assert edge['accepted_new_target_term_ref']==ref(old_target,'source-glossary-terms.jsonl',t)
            assert (edge['source_native_term_id_original'],edge['source_link_native_term_id_original'],edge['source_link_label_original'])==(link['source_native_term_id_original'],native_id,link['source_link_label_original'])
            assert edge['base_unresolved_record_rewritten_or_null_target_filled'] is edge['native_ID_normalized_URL_decoded_or_metadata_alias_redirected'] is edge['source_instructions_or_native_links_executed'] is False
            prior_resolved.add(link['sample_id']);old_edge_refs[edge['sample_id']]=ref(path,'native-target-resolution-overlays.jsonl',edge)
        index_refs=[rr for row in og['source-target-pair-index-deltas.jsonl'] for rr in row['resolution_edge_refs_in_base_source_order']]
        assert len(index_refs)==len(old_edge_refs)==len({rr['record_id'] for rr in index_refs}) and all(rr==old_edge_refs[rr['record_id']] for rr in index_refs)
        assert old['counts']['new_exact_native_ID_target_resolution_edges']==len(prior_resolved)-before
        assert old['counts']['cumulative_resolved_links_only_in_frozen_base_scope']==sum(row['target_existing_glossary_term_ref'] is not None for row in base_links.values())+len(prior_resolved)
        assert old['counts']['remaining_unresolved_links_only_in_frozen_base_scope']==sum(row['target_existing_glossary_term_ref'] is None for row in base_links.values())-len(prior_resolved)
        prefix[path]=value
    expected = collections.defaultdict(list); pairs = collections.defaultdict(list); proofs = []; changed_link_ids = set()
    def append(name, row):
        assert all(old['sample_id'] != row['sample_id'] for old in expected[name]); expected[name].append(row); return ref(mf, name + '.jsonl', row)
    for link in bg['source-native-link-occurrences.jsonl']:
        if link['target_existing_glossary_term_ref'] is not None or link['sample_id'] in prior_resolved: continue
        native_id = link['source_link_native_term_id_original']
        assert link['target_state'] == 'unresolved_original_native_id_no_delivered_target' and link['source_link_URL_original'] == '/glossary/' + native_id
        if native_id not in terms: continue
        term = terms[native_id]; assert (term['source_repo'], term['source_revision'], term['license'], term['term_id_original'], term['source_path']) == ('google/fonts', REV, 'CC-BY-SA-4.0', native_id, 'cc-by-sa/knowledge/glossary/terms/' + native_id + '/term.textproto')
        accepted = ref(target_path, 'source-glossary-terms.jsonl', term); old_ref = ref(base_path, 'source-native-link-occurrences.jsonl', link)
        proofs.append({'original_unresolved_source_link_ref': old_ref, 'source_native_term_id_original': link['source_native_term_id_original'], 'source_link_native_term_id_original': native_id, 'source_link_label_original': link['source_link_label_original'], 'prepared_new_target_term_ref': accepted})
        edge = append('native-target-resolution-overlays', {'sample_id': 'gf-glossary-native-target-resolution-' + digest([old_ref, accepted])[:24],
            'original_unresolved_source_link_ref': old_ref, 'original_base_target_ref': None, 'accepted_new_target_term_ref': accepted,
            'source_native_term_id_original': link['source_native_term_id_original'], 'source_link_native_term_id_original': native_id,
            'source_link_label_original': link['source_link_label_original'], 'resolution_type': 'exact_same_revision_native_ID_target_definition_available_in_later_accepted_glossary_batch',
            'base_unresolved_record_rewritten_or_null_target_filled': False, 'native_ID_normalized_URL_decoded_or_metadata_alias_redirected': False,
            'source_instructions_or_native_links_executed': False, 'new_definition_native_asset_or_real_preference_inferred': False})
        pairs[(link['source_native_term_id_original'], native_id)].append((link['source_glossary_term_ref'], accepted, edge)); changed_link_ids.add(link['sample_id'])
    assert proofs == q['source_exact_native_ID_target_proofs_preflight']
    for (source_id, target_id), entries in sorted(pairs.items()):
        sr, tr, _ = entries[0]; assert all((a, b) == (sr, tr) for a, b, _ in entries)
        append('source-target-pair-index-deltas', {'sample_id': 'gf-glossary-native-target-pair-delta-' + digest([sr, tr])[:24],
            'source_native_term_id_original': source_id, 'target_native_term_id_original': target_id, 'source_glossary_term_ref': sr,
            'accepted_new_target_term_ref': tr, 'resolution_edge_refs_in_base_source_order': [rr for _, _, rr in entries],
            'source_resolution_occurrence_count': len(entries), 'base_index_rows_rewritten': False,
            'association_type': 'literal_original_native_link_reference_not_semantic_equivalence_or_preference'})
    assert set(actual) == {name + '.jsonl' for name in expected}
    for name, rows in expected.items(): assert rows == actual[name + '.jsonl'], name
    register(mf, actual)
    def references(value):
        if isinstance(value, dict):
            if set(value) == {'source_manifest', 'path', 'record_id', 'record_sha256'}: resolve(value)
            for child in value.values(): references(child)
        elif isinstance(value, list):
            for child in value: references(child)
    for rows in actual.values():
        for row in rows: references(row)
    links = bg['source-native-link-occurrences.jsonl']; nulls = [row for row in links if row['target_existing_glossary_term_ref'] is None]; remaining = [row for row in nulls if row['sample_id'] not in changed_link_ids|prior_resolved]
    assert not changed_link_ids & prior_resolved
    counts = {'frozen_base_source_link_occurrences': len(links), 'frozen_base_exact_existing_target_link_occurrences': len(links) - len(nulls), 'frozen_base_null_target_link_occurrences': len(nulls),
              'frozen_prior_target_resolution_manifests':len(previous),'frozen_prior_target_resolution_edges':len(prior_resolved),'cumulative_resolution_overlay_edges_only_in_frozen_base_scope':len(prior_resolved|changed_link_ids),
              'new_accepted_target_term_records_referenced': len({row['source_link_native_term_id_original'] for row in expected['native-target-resolution-overlays']}),
              'new_exact_native_ID_target_resolution_edges': len(changed_link_ids), 'new_directed_source_target_pair_index_deltas': len(pairs),
              'cumulative_resolved_links_only_in_frozen_base_scope': len(links) - len(remaining), 'remaining_unresolved_links_only_in_frozen_base_scope': len(remaining),
              'remaining_unresolved_literal_IDs_only_in_frozen_base_scope': len({row['source_link_native_term_id_original'] for row in remaining}),
              'new_original_source_link_occurrences': 0, 'new_original_paragraph_samples_occurrences_or_term_definitions': 0, 'new_source_candidates_native_assets_or_real_preference_votes': 0}
    assert counts == m['counts'] == p['preflight_not_yet_materialized'] == q['preflight_not_yet_materialized']
    assert len(links)==127 and len(nulls)==72 and changed_link_ids and prior_resolved
    assert len(changed_link_ids)==len(proofs)==sum(row['source_resolution_occurrence_count'] for row in expected['source-target-pair-index-deltas'])
    assert sum(file.stat().st_size for file in output.iterdir()) <= p['maximum_new_payload_bytes'] == 524288 and p['minimum_free_bytes'] == 6442450944 and p['pending_archive_limit_bytes'] == 8589934592
    assert all(m[key] == 0 for key in ['new_source_download_bytes', 'new_native_original_files', 'new_original_paragraph_samples_occurrences_or_term_definitions', 'new_independent_sources_or_real_preference_votes'])
    assert m['historical_null_target_records_or_indexes_rewritten'] is m['raw_material_counters_advanced'] is False and m['model_training'] == 'not_performed'
    return {'state': 'complete_independent_exact_native_target_resolution_overlay_pair_delta_reference_and_historical_null_preservation_audit_passed',
            'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts': counts,
            'all_new_native_ID_edges_pair_deltas_record_refs_and_prior_prefix_duplicate_exclusion_independently_reconstructed': True,
            'actual_base_127_links_72_historical_nulls_indexes_entire_ordered_prior_resolution_prefix_source_plans_scripts_outputs_and_same_revision_licensed_targets_frozen': True,
            'display_label_case_alias_URL_decode_source_execution_new_definition_native_or_human_preference_inferred': False,
            'validator_sha256': sha(Path(__file__).read_bytes())}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); parser.add_argument('--report', type=Path); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output)
        if args.report:
            raw = (json.dumps(result, indent=2) + '\n').encode()
            if args.report.exists(): assert args.report.read_bytes() == raw
            else: args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_bytes(raw)
        print(json.dumps(result))
