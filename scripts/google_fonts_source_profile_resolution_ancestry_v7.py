"""Extend the frozen seven-resolution ancestry with its exact immutable eighth descendant."""
import json
from pathlib import Path
from distill_rico_annotation_metadata import digest, sha
from google_fonts_source_profile_resolution_ancestry_v6 import verified_seven_resolution_ancestry



def verify_frozen_language_payload_boundary(manifest):
    root=Path(__file__).resolve().parents[1];path=manifest['derived_payload_boundary_refinement'];fp=manifest['input_fingerprint']
    expected='intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-008-payload-refinement.json'
    if path!=expected or sha((root/path).read_bytes())!=fp['current_derived_payload_boundary_refinement_sha256']:
        raise ValueError('Changed immutable original language payload boundary')
    boundary=json.loads((root/path).read_bytes())
    if boundary['plan']!=manifest['plan'] or boundary['plan']!='intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-008-plan.json' or boundary['plan_sha256']!=fp['plan_sha256'] or sha((root/boundary['plan']).read_bytes())!=fp['plan_sha256']:
        raise ValueError('Language payload boundary original plan SHA differs')
    if (boundary['source_repo'],boundary['source_revision'])!=(manifest['source_repo'],manifest['source_revision']) or boundary['source_original_sha256']!=fp['source_original_sha256']:
        raise ValueError('Language payload boundary original source scope differs')
    if boundary['source_scope_qualification_sha256']!=fp['qualification_sha256'] or sha((root/boundary['source_scope_qualification']).read_bytes())!=fp['qualification_sha256']:
        raise ValueError('Language payload boundary qualification SHA differs')
    if (boundary['previous_maximum_new_payload_bytes'],boundary['maximum_new_derived_payload_bytes_including_profile_manifest_and_outputs'],boundary['maximum_single_derived_file_bytes'],boundary['minimum_free_bytes'],boundary['pending_archive_limit_bytes'])!=(524288,1572864,1048576,6442450944,8589934592):
        raise ValueError('Frozen language-only derived/raw/reserve limits differ')
    if boundary['new_source_download_bytes_authorized']!=0 or boundary['new_native_original_files_authorized']!=0 or boundary['old_original_knowledge_or_profile_records_rewritten'] is not False or boundary['raw_material_counters_advanced'] is not False or boundary['model_training']!='not_performed':
        raise ValueError('Language-only payload cannot authorize native/raw/weights advancement')
    return path,fp['current_derived_payload_boundary_refinement_sha256']

def verified_eight_resolution_ancestry(entries,expected_hashes,knowledge_hashes,profile_hashes):
    paths=[f'catalog/distilled/google-fonts-knowledge/source-profile-resolutions-{i:03d}/manifest.json' for i in (1,2,3,4,5,6,7,8)]
    if list(expected_hashes)!=paths or [entry[0] for entry in entries]!=paths:
        raise ValueError('Require all eight ordered accepted resolution manifests')
    earlier={path:expected_hashes[path] for path in paths[:7]}
    result=verified_seven_resolution_ancestry(entries[:7],earlier,knowledge_hashes,profile_hashes)
    mf,actual_sha,m,g=entries[7];fp=m['input_fingerprint']
    verify_frozen_language_payload_boundary(m)
    if actual_sha!=expected_hashes[mf] or fp['frozen_prior_source_profile_resolution_manifests']!=earlier:
        raise ValueError('Preserve the exact eighth-to-first-seven resolution SHA ancestry')
    if (m['source_repo'],m['source_revision'])!=('google/fonts','e7db6ca603fd4862010383ff17ffd6cc4ffac1c0') or fp['all_knowledge_parent_manifests']!=knowledge_hashes:
        raise ValueError('Eighth resolution original-source ancestry differs')
    if fp['new_source_only_profile_manifest_sha256']!=profile_hashes.get(m['source_only_profile_manifest']) or any(profile_hashes.get(path)!=h for path,h in fp['accepted_prior_source_only_parent_manifests'].items()):
        raise ValueError('Eighth resolution immutable profile ancestry differs')
    if m['old_artifacts_rewritten'] is not False or m['raw_material_counters_advanced'] is not False or m['model_training']!='not_performed':
        raise ValueError('Eighth metadata resolution cannot rewrite originals or advance weights')
    for key in ('new_original_author_prose_samples','new_human_preference_votes','new_native_original_files','new_independent_designs_or_source_candidates','new_original_author_pairing_examples','new_author_pairing_profile_reference_edges'):
        if type(m[key]) is not int or m[key]!=0:raise ValueError('Eighth resolution metadata/original/example boundaries differ')
    if (len(g['original-unresolved-profile-resolution-overlays.jsonl']),len(g['original-context-resolution-index-deltas.jsonl']))!=(3,3):
        raise ValueError('Eighth resolution original mention/context scope differs')
    if any('pairing' in file for file in g):raise ValueError('No new or empty pairing artifact in the eighth resolution')
    old_ids={row['sample_id'] for _,_,_,parts in entries[:7] for rows in parts.values() for row in rows}
    for rows in g.values():
        for row in rows:
            if row['sample_id'] in old_ids:raise ValueError('Duplicate accepted eighth resolution record identity')
            old_ids.add(row['sample_id'])
    for row in g['original-unresolved-profile-resolution-overlays.jsonl']:
        a=digest(row['original_source_font_mention_ref']);b=digest(row['original_scoped_unresolved_ref'])
        if a in result['old_resolved_mention_identities'] or b in result['old_resolved_unresolved_record_identities']:
            raise ValueError('Repeated accepted eighth original-mention resolution identity')
        result['old_resolved_mention_identities'].add(a);result['old_resolved_unresolved_record_identities'].add(b)
        if row['old_scoped_unresolved_record_or_mention_rewritten'] is not False or row['native_font_availability_or_variant_resolved'] is not False:
            raise ValueError('Eighth resolution cannot promote old/native states')
    if (len(result['old_resolved_mention_identities']),len(result['old_resolved_unresolved_record_identities']))!=(33,33):
        raise ValueError('Complete cumulative accepted eighth resolution scope differs')
    result.update(old_resolution_manifest_count=8,old_mention_resolution_edges=33,old_context_resolution_indexes=30)
    return result
