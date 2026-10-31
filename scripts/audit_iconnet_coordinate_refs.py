"""Reverse-join semantic references to original icon boxes for an independent audit."""
import collections

from validate_rico_test_annotations import canonical, sha


def audit_coordinates(manifest, output_groups, raw, semantic_rows):
    original = {}
    by_box = collections.defaultdict(list)
    counts, first = collections.defaultdict(collections.Counter), {}
    repo = manifest['sources'][0]['repo']; revision = manifest['sources'][0]['revision']
    for split in ['val', 'test']:
        for i, screen in enumerate(raw[split]):
            for j, e in enumerate(screen['screen_elements']):
                key = (split, i, j)
                box = [e[k] for k in ['xmin', 'ymin', 'xmax', 'ymax']]
                ref = {'path': f'data/iconnet/{split}.json', 'source_row': i, 'source_element_index': j,
                       'rico_id': str(screen['screen_id']), 'source_element_sha256': sha(canonical(e))}
                original[key] = (e, box, ref)
                by_box[(str(screen['screen_id']), sha(canonical(box)))].append(key)
                counts[e['label']][split] += 1; first.setdefault(e['label'], ref)
    semantics = {r['sample_id']: r for r in semantic_rows}
    assert len(semantics) == len(semantic_rows)
    expected = set()
    candidates = collections.defaultdict(set)
    # Opposite direction to the producer: prior semantic annotations select source icon locators.
    for s in semantic_rows:
        for locator in by_box.get((s['rico_id'], sha(canonical(s['bbox_original_normalized_xyxy']))), []):
            expected.add((*locator, s['sample_id'])); candidates[locator].add(s['sample_id'])
    seen, ids = set(), set()
    associations_by_locator = collections.defaultdict(set)
    semantic_labels = collections.defaultdict(collections.Counter)
    for a in output_groups['coordinate-associations']:
        ref = a['source_iconnet_annotation_ref']
        split = ref['path'].removeprefix('data/iconnet/').removesuffix('.json')
        locator = (split, ref['source_row'], ref['source_element_index'])
        key = (*locator, a['prior_semantic_annotation_sample_id'])
        assert key in expected and key not in seen; seen.add(key)
        e, box, expected_ref = original[locator]; s = semantics[key[-1]]
        assert ref == expected_ref and a['iconnet_source_label_original'] == e['label']
        assert a['exact_original_bbox_values'] == box == s['bbox_original_normalized_xyxy']
        assert a['exact_canonical_bbox_sha256'] == sha(canonical(box))
        assert a['prior_semantic_element_sha256'] == s['source_element_sha256']
        assert a['semantic_source_label_original'] == s['source_element_original']['label']
        assert a['official_split_by_source'] == {'iconnet': split, 'semantics': s['official_source_split']}
        sid = 'rico-iconnet-bbox-association-' + sha(canonical([repo, revision, ref, s['sample_id']]))[:24]
        assert a['association_id'] == sid and sid not in ids; ids.add(sid)
        assert a['multiple_semantic_candidates_for_source_element'] == (len(candidates[locator]) > 1)
        assert a['source_explicit_cross_file_pair_id'] is None
        assert a['basis'] == 'same_exact_external_rico_id_and_canonical_original_bbox_values'
        assert not any(a[k] for k in ['source_annotation_identity_or_pixels_verified', 'semantic_function_inferred_from_icon_name', 'image_conditioned_training_ready', 'new_human_preference_vote'])
        associations_by_locator[locator].add(sid)
        semantic_labels[e['label']][s['source_element_original']['label']] += 1
    assert seen == expected
    matched_labels = collections.Counter(original[loc][0]['label'] for loc in candidates)
    labels = output_groups['source-labels']
    assert len(labels) == len(counts) and {r['source_label_original'] for r in labels} == set(counts)
    for r in labels:
        label = r['source_label_original']
        assert r['source_occurrence_counts_by_split'] == dict(counts[label])
        assert r['first_source_annotation_ref'] == first[label]
        assert r['source_elements_with_exact_bbox_semantic_candidates'] == matched_labels[label]
        assert r['context_specific_semantic_label_candidate_occurrences'] == dict(semantic_labels[label])
        assert not r['label_name_is_universal_function_mapping'] and not r['counts_are_preference_votes']
    selected_ids = set()
    for split in ['val', 'test']:
        for r in output_groups[split + '-contexts']:
            for index in r['source_element_index']:
                locator = (split, r['source_row'], index['source_list_index'])
                declared = index['exact_bbox_semantic_association_ids']
                assert len(declared) == len(set(declared)) and set(declared) == associations_by_locator[locator]
                selected_ids.update(declared)
    actual = {'exact_bbox_matched_source_elements': len(candidates), 'semantic_candidate_association_records': len(expected),
              'multiple_semantic_candidate_source_elements': sum(len(v) > 1 for v in candidates.values()), 'unique_literal_iconnet_labels': len(labels)}
    assert actual == manifest['coordinate_association_counts']
    return {**actual, 'selected_context_semantic_association_links_checked': len(selected_ids),
            'every_reverse_join_pair_and_source_label_count_verified': True}
