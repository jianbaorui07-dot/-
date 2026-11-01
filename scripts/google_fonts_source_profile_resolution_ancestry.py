"""Validate accepted resolution ancestry without regenerating original mentions or metadata."""
from distill_rico_annotation_metadata import digest


def verified_resolution_ancestry(entries,expected_hashes,knowledge_hashes,profile_hashes):
    paths=[f'catalog/distilled/google-fonts-knowledge/source-profile-resolutions-{i:03d}/manifest.json' for i in (1,2)]
    if list(expected_hashes)!=paths or [entry[0] for entry in entries]!=paths:
        raise ValueError('Require both complete ordered accepted resolution manifests')
    mentions=set();unresolved=set();sample_ids=set();pair_positions=set();context_indexes=0
    for ordinal,(mf,actual_sha,m,g) in enumerate(entries):
        if actual_sha!=expected_hashes[mf]:raise ValueError('Changed accepted resolution manifest SHA')
        fp=m['input_fingerprint']
        if (m['source_repo'],m['source_revision'])!=('google/fonts','e7db6ca603fd4862010383ff17ffd6cc4ffac1c0') or fp['all_knowledge_parent_manifests']!=knowledge_hashes:
            raise ValueError('Accepted resolution original-source ancestry differs')
        if fp['new_source_only_profile_manifest_sha256']!=profile_hashes.get(m['source_only_profile_manifest']):
            raise ValueError('Accepted resolution typed source-profile parent differs')
        if any(profile_hashes.get(path)!=h for path,h in fp['accepted_prior_source_only_parent_manifests'].items()):
            raise ValueError('Accepted resolution earlier source-profile ancestry differs')
        previous=fp.get('frozen_prior_source_profile_resolution_manifests')
        if (ordinal==0 and previous is not None) or (ordinal==1 and previous!={paths[0]:expected_hashes[paths[0]]}):
            raise ValueError('Preserve first-schema absence and exact second-to-first resolution SHA')
        if m['old_artifacts_rewritten'] is not False or m['raw_material_counters_advanced'] is not False or m['model_training']!='not_performed':
            raise ValueError('Accepted resolution cannot rewrite old artifacts or advance originals/weights')
        for key in ('new_original_author_prose_samples','new_human_preference_votes','new_native_original_files','new_independent_designs_or_source_candidates'):
            if type(m[key]) is not int or m[key]!=0:raise ValueError('Accepted resolution metadata/original boundaries differ')
        links=g['original-unresolved-profile-resolution-overlays.jsonl'];indexes=g['original-context-resolution-index-deltas.jsonl']
        if (len(links),len(indexes))!=((6,6) if ordinal==0 else (9,9)):
            raise ValueError('Accepted original-mention/context resolution scope differs')
        for rows in g.values():
            for row in rows:
                if row['sample_id'] in sample_ids:raise ValueError('Repeated accepted resolution record identity')
                sample_ids.add(row['sample_id'])
        for row in links:
            a=digest(row['original_source_font_mention_ref']);b=digest(row['original_scoped_unresolved_ref'])
            if a in mentions or b in unresolved:raise ValueError('Duplicate accepted old mention or scoped-unresolved resolution identity')
            mentions.add(a);unresolved.add(b)
            if row['old_scoped_unresolved_record_or_mention_rewritten'] is not False or row['native_font_availability_or_variant_resolved'] is not False:
                raise ValueError('Keep accepted old resolution/native-readiness boundaries')
        context_indexes+=len(indexes)
        pairs=g.get('original-pairing-unresolved-profile-resolution-overlays.jsonl',[])
        if len(pairs)!=(0 if ordinal==0 else 2):raise ValueError('Accepted author-pairing resolution scope differs')
        for row in pairs:
            position=row['source_name_position_original'];key=(digest(row['original_pairing_example_ref']),position)
            if type(position) is not int or key in pair_positions:raise ValueError('Duplicate/changed accepted original pairing name position')
            pair_positions.add(key)
            if row['new_author_pairing_example_created'] is not False or row['human_vote_strict_preference_or_visual_compatibility_inferred'] is not False:
                raise ValueError('Accepted author-pairing refs cannot become new examples or human votes')
    if (len(mentions),len(unresolved),context_indexes,len(pair_positions))!=(15,15,15,2):
        raise ValueError('Complete cumulative accepted resolution scope differs')
    return {'old_resolved_mention_identities':mentions,'old_resolved_unresolved_record_identities':unresolved,
        'old_pairing_resolution_positions':pair_positions,'old_resolution_manifest_count':2,'old_mention_resolution_edges':15,
        'old_context_resolution_indexes':15,'old_author_pairing_profile_resolution_edges':2}
