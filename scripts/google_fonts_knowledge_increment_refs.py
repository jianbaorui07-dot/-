"""Novel source article selection and immutable, previously unresolved document-edge deltas."""
from distill_rico_annotation_metadata import digest


def selected_new_lessons(native_order, prior_ids, selected, available_source_ids):
    if any(type(s) is not str for s in selected) or len(selected) != len(set(selected)) or not selected:
        raise ValueError('Select distinct original lesson IDs without coercion')
    if set(selected) != set(available_source_ids) or set(selected) & set(prior_ids):
        raise ValueError('Only new available article pairs may be selected; old articles remain frozen')
    if [s for s in native_order if s in set(selected)] != selected:
        raise ValueError('Preserve the original module lesson order and source IDs')
    return set(selected)


def resolution_delta(old, old_ref, kind, article_refs, existing_deltas):
    fields = {'module_lesson': ('lessons', 'selected_article_metadata_ref'),
              'navigation': (('prev_lessons', 'next_lessons'), 'selected_target_article_ref')}
    if kind not in fields:
        raise ValueError('Unreviewed source document relation kind')
    expected_field, target_key = fields[kind]; source = old['source_field_original']; name = source['source_field_original']
    valid_field = name in expected_field if isinstance(expected_field, tuple) else name == expected_field
    if not valid_field:
        raise ValueError('A delta must resolve the exact original source field')
    target_id = source['decoded_value_original']; target = article_refs.get(target_id); key = digest(old_ref)
    previous = existing_deltas.get(key); original = old[target_key]
    if original is not None:
        if previous is not None or original != target:
            raise ValueError('Do not override an originally resolved source edge')
        return None
    if previous is not None:
        if previous['original_source_relation_ref'] != old_ref or previous['new_selected_article_metadata_ref'] != target or previous['original_target_lesson_id'] != target_id:
            raise ValueError('Earlier source edge delta must stay identical')
        return None
    if target is None:
        return None
    return {'sample_id': 'gf-knowledge-source-relation-resolution-' + digest([old_ref, kind, target])[:24],
        'original_source_relation_ref': old_ref, 'source_relation_kind': kind, 'original_target_lesson_id': target_id,
        'new_selected_article_metadata_ref': target,
        'effective_target_resolution_scope': 'new_and_frozen_materialized_article_metadata_in_the_same_source_module',
        'previous_target_was_unresolved_in_original_record': True, 'original_source_edge_or_target_id_rewritten': False,
        'previously_resolved_target_replaced': False, 'upstream_absence_or_semantic_equivalence_inferred': False}
