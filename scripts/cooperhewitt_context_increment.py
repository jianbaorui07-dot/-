"""Only novel museum training-reference views; frozen earlier views are not rebuilt."""
from cooperhewitt_reference_rules import source_ref
from distill_rico_annotation_metadata import digest


def reviewed_new_ids(all_ids, prior_ids, selected, maximum):
    if len(set(selected)) != len(selected) or not 0 < len(selected) <= maximum:
        raise ValueError('Repeated or out-of-bound new context selection')
    if set(selected) != set(all_ids) - set(prior_ids) or not set(prior_ids) <= set(all_ids):
        raise ValueError('Do not drop old contexts or regenerate an already frozen object')
    return set(selected)


def role_context(row, ref, entities, bindings, holds, deltas):
    raw = row['source_participant_original']; endpoints = {}
    for field, kind, sid, label in [('selected_person_entity_id', 'people', 'person_id', 'person_name'),
                                    ('selected_role_entity_id', 'roles', 'role_id', 'role_name')]:
        target, tr = entities.get((kind, raw[sid]), (None, None)); delta = deltas.get((row['relationship_id'], field))
        if row[field] is not None:
            if target is None or row[field] != target['sample_id'] or delta is not None:
                raise ValueError('Frozen original endpoint conflicts with the registry')
        elif target:
            if delta is None or delta[0]['old_relationship_ref'] != ref or delta[0]['resolved_entity_ref'] != tr:
                raise ValueError('An unresolved endpoint needs its separate exact-ID source delta')
        elif delta:
            raise ValueError('Endpoint delta points outside the checked registry')
        endpoints[kind] = {'original_selected_entity_id': row[field], 'effective_entity_ref': tr,
            'separate_endpoint_delta_ref': delta[1] if delta else None,
            'exact_source_name_agrees': raw[label] == target['selected_metadata_original']['name'] if target else None,
            'source_role_or_name_rewritten': False}
    person = entities.get(('people', raw['person_id'])); role = entities.get(('roles', raw['role_id']))
    return {'context_id': 'cooperhewitt-role-context-' + digest(ref)[:24], 'object_entity_id': row['object_entity_id'],
        'original_participant_ref': ref, 'source_person_id_original': raw['person_id'], 'source_role_id_original': raw['role_id'],
        'source_role_name_original': raw['role_name'], 'source_role_display_name_original': raw['role_display_name'], 'endpoints': endpoints,
        'role_definition_display_label_agrees': raw['role_display_name'] == role[0]['selected_metadata_original']['display_name'] if role else None,
        'profile_original_knowledge_binding_refs': bindings[person[0]['sample_id']] if person else [],
        'profile_provenance_only_field_hold_refs': [hr for h, hr in holds if person and h['source_entity_id'] == person[0]['sample_id']],
        'independent_human_authorship_or_role_equivalence_verified': False}


def endpoint_overlay(old, old_ref, kind, target_ref, source_delta_ref, name_agrees, knowledge_refs, hold_refs):
    if kind not in ('people', 'roles') or old['endpoints'][kind]['effective_entity_ref'] is not None or target_ref is None or source_delta_ref is None:
        raise ValueError('Only an earlier unresolved context endpoint may gain a separate overlay')
    return {'overlay_id': 'cooperhewitt-context-endpoint-' + digest([old_ref, kind, target_ref, source_delta_ref])[:24],
        'old_role_context_ref': old_ref, 'endpoint_kind': kind, 'new_effective_entity_ref': target_ref,
        'separate_source_endpoint_delta_ref': source_delta_ref, 'exact_source_name_agrees': name_agrees,
        'profile_original_knowledge_binding_refs': knowledge_refs, 'profile_provenance_only_field_hold_refs': hold_refs,
        'old_context_record_rewritten': False, 'source_role_or_authorship_reinterpreted': False}
