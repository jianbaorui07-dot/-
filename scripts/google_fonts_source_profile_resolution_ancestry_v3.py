"""Extend the frozen three-resolution ancestry with its exact immutable fourth descendant."""
from distill_rico_annotation_metadata import digest
from google_fonts_source_profile_resolution_ancestry_v2 import verified_three_resolution_ancestry


def verified_four_resolution_ancestry(entries,expected_hashes,knowledge_hashes,profile_hashes):
    paths=[f'catalog/distilled/google-fonts-knowledge/source-profile-resolutions-{i:03d}/manifest.json' for i in (1,2,3,4)]
    if list(expected_hashes)!=paths or [entry[0] for entry in entries]!=paths:
        raise ValueError('Require all four ordered accepted resolution manifests')
    earlier={path:expected_hashes[path] for path in paths[:3]}
    result=verified_three_resolution_ancestry(entries[:3],earlier,knowledge_hashes,profile_hashes)
    mf,actual_sha,m,g=entries[3];fp=m['input_fingerprint']
    if actual_sha!=expected_hashes[mf] or fp['frozen_prior_source_profile_resolution_manifests']!=earlier:
        raise ValueError('Preserve the exact fourth-to-first-three resolution SHA ancestry')
    if (m['source_repo'],m['source_revision'])!=('google/fonts','e7db6ca603fd4862010383ff17ffd6cc4ffac1c0') or fp['all_knowledge_parent_manifests']!=knowledge_hashes:
        raise ValueError('Fourth resolution original-source ancestry differs')
    if fp['new_source_only_profile_manifest_sha256']!=profile_hashes.get(m['source_only_profile_manifest']) or any(profile_hashes.get(path)!=h for path,h in fp['accepted_prior_source_only_parent_manifests'].items()):
        raise ValueError('Fourth resolution immutable profile ancestry differs')
    if m['old_artifacts_rewritten'] is not False or m['raw_material_counters_advanced'] is not False or m['model_training']!='not_performed':
        raise ValueError('Fourth metadata resolution cannot rewrite originals or advance weights')
    for key in ('new_original_author_prose_samples','new_human_preference_votes','new_native_original_files','new_independent_designs_or_source_candidates','new_original_author_pairing_examples','new_author_pairing_profile_reference_edges'):
        if type(m[key]) is not int or m[key]!=0:raise ValueError('Fourth resolution metadata/original/example boundaries differ')
    if (len(g['original-unresolved-profile-resolution-overlays.jsonl']),len(g['original-context-resolution-index-deltas.jsonl']))!=(3,3):
        raise ValueError('Fourth resolution original mention/context scope differs')
    if any('pairing' in file for file in g):raise ValueError('No new or empty pairing artifact in the fourth resolution')
    old_ids={row['sample_id'] for _,_,_,parts in entries[:3] for rows in parts.values() for row in rows}
    for rows in g.values():
        for row in rows:
            if row['sample_id'] in old_ids:raise ValueError('Duplicate accepted fourth resolution record identity')
            old_ids.add(row['sample_id'])
    for row in g['original-unresolved-profile-resolution-overlays.jsonl']:
        a=digest(row['original_source_font_mention_ref']);b=digest(row['original_scoped_unresolved_ref'])
        if a in result['old_resolved_mention_identities'] or b in result['old_resolved_unresolved_record_identities']:
            raise ValueError('Repeated accepted fourth original-mention resolution identity')
        result['old_resolved_mention_identities'].add(a);result['old_resolved_unresolved_record_identities'].add(b)
        if row['old_scoped_unresolved_record_or_mention_rewritten'] is not False or row['native_font_availability_or_variant_resolved'] is not False:
            raise ValueError('Fourth resolution cannot promote old/native states')
    if (len(result['old_resolved_mention_identities']),len(result['old_resolved_unresolved_record_identities']))!=(21,21):
        raise ValueError('Complete cumulative accepted fourth resolution scope differs')
    result.update(old_resolution_manifest_count=4,old_mention_resolution_edges=21,old_context_resolution_indexes=21)
    return result
