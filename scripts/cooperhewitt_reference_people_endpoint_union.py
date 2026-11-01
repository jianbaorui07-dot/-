"""Add source-null biography people endpoints without changing accepted role-only grammar."""
import collections

from cooperhewitt_reference_rules import source_ref
from distill_rico_annotation_metadata import digest


def require_original_null_profile(target):
    """Only the observed null biography overlay scope is qualified in this version."""
    if target['source_entity_kind'] != 'people':
        raise ValueError('A profile must retain the original people namespace')
    fields = target['source_knowledge_field_refs']
    if len(fields) != 1:
        raise ValueError('Missing or additional profile knowledge fields need separate qualification')
    field = fields[0]; provenance = field['source_provenance']
    if (field['source_field_original'] != 'biography' or field['knowledge_sample_id'] is not None
            or field['field_scope_hold_id'] is not None or field['null_or_empty_value_original'] is not None
            or provenance['json_pointer'] != '/biography' or provenance['decoded_value_kind'] != 'null'
            or provenance['decoded_value_sha256'] != digest(None)
            or provenance['source_value_span']['exact_source_sha256'] != digest(None)):
        raise ValueError('Keep null/empty/nonempty/held profiles distinct; only source nulls are qualified')


def reference_union(views, resolve):
    objects, roles, indexes, mentions, state = {}, {}, collections.defaultdict(list), {}, {}
    seen_views = set()
    for mf, groups in views:
        if mf in seen_views or groups.get('literal-accession-deltas.jsonl'):
            raise ValueError('Repeated view or unqualified nonempty literal-accession overlay state')
        previous_views = set(seen_views)
        seen_views.add(mf)
        for row in groups.get('object-training-contexts.jsonl', []):
            sid = row['object_id_original']
            if type(sid) is not str or sid in objects:
                raise ValueError('Repeated or coerced original object context')
            objects[sid] = row, source_ref(mf, 'object-training-contexts.jsonl', row)
        for row in groups.get('role-contexts.jsonl', []):
            cid = row['context_id']
            if cid in roles: raise ValueError('Repeated original role context')
            rr = source_ref(mf, 'role-contexts.jsonl', row)
            roles[cid] = row, rr
            original = resolve(row['original_participant_ref'])
            for kind, sid, field in [('people', 'person_id', 'selected_person_entity_id'), ('roles', 'role_id', 'selected_role_entity_id')]:
                endpoint = row['endpoints'][kind]
                if endpoint['original_selected_entity_id'] != original[field]:
                    raise ValueError('Original selected endpoint or historical null changed')
                target_ref = endpoint['effective_entity_ref']
                delta_ref = endpoint['separate_endpoint_delta_ref']
                if target_ref is not None:
                    target = resolve(target_ref)
                    if (target['source_entity_kind'], target['source_id_original']) != (kind, original['source_participant_original'][sid]):
                        raise ValueError('Initial effective endpoint differs from exact source ID')
                    if original[field] is not None:
                        if original[field] != target['sample_id'] or delta_ref is not None:
                            raise ValueError('Original resolved endpoint conflicts with an overlay')
                    else:
                        if delta_ref is None: raise ValueError('Original null needs its source metadata delta')
                        delta = resolve(delta_ref)
                        if delta['old_relationship_ref'] != row['original_participant_ref'] or delta['resolved_entity_ref'] != target_ref or delta['endpoint_field'] != field:
                            raise ValueError('Initial source delta differs')
                elif original[field] is not None or delta_ref is not None:
                    raise ValueError('A selected endpoint cannot become unresolved')
                state[(cid, kind)] = {'effective_entity_ref': target_ref, 'applied_context_overlay_refs_in_order': []}
        for file in ('role-index.jsonl', 'role-index-deltas.jsonl'):
            for row in groups.get(file, []):
                key = tuple(row['source_role_' + part + '_original'] for part in ('id', 'name', 'display_name'))
                if any(type(value) is not str for value in key): raise ValueError('Do not coerce role-index source fields')
                indexes[key].append(source_ref(mf, file, row))
        for row in groups.get('literal-accession-references.jsonl', []):
            if row['relationship_id'] in mentions: raise ValueError('Repeated literal accession mention')
            mentions[row['relationship_id']] = row, source_ref(mf, 'literal-accession-references.jsonl', row)
        for overlay in groups.get('prior-context-endpoint-deltas.jsonl', []):
            old_ref, kind = overlay['old_role_context_ref'], overlay['endpoint_kind']
            if old_ref['source_manifest'] not in previous_views or kind not in ('people', 'roles'):
                raise ValueError('Only original people/role endpoint overlays from earlier views are qualified')
            old, expected = roles[old_ref['record_id']]
            if old_ref != expected or resolve(old_ref) != old:
                raise ValueError('Overlay original context hash differs')
            current = state[(old['context_id'], kind)]
            if current['effective_entity_ref'] is not None or current['applied_context_overlay_refs_in_order']:
                raise ValueError('Duplicate overlay or replacement of an already resolved endpoint')
            participant = resolve(old['original_participant_ref'])
            raw = participant['source_participant_original']
            target_ref = overlay['new_effective_entity_ref']
            target = resolve(target_ref)
            delta_ref = overlay['separate_source_endpoint_delta_ref']
            delta = resolve(delta_ref)
            field, sid, label = ('selected_person_entity_id', 'person_id', 'person_name') if kind == 'people' else ('selected_role_entity_id', 'role_id', 'role_name')
            if participant[field] is not None or old['endpoints'][kind]['effective_entity_ref'] is not None:
                raise ValueError('Original endpoint must remain null')
            if (target['source_entity_kind'], target['source_id_original']) != (kind, raw[sid]):
                raise ValueError('Typed endpoint target requires exact original source ID')
            if kind == 'people': require_original_null_profile(target)
            if delta['old_relationship_ref'] != old['original_participant_ref'] or delta['resolved_entity_ref'] != target_ref or delta['endpoint_field'] != field:
                raise ValueError('Overlay is not bound to its exact original metadata delta')
            expected_overlay = {'overlay_id': 'cooperhewitt-context-endpoint-' + digest([old_ref, kind, target_ref, delta_ref])[:24],
                'old_role_context_ref': old_ref, 'endpoint_kind': kind, 'new_effective_entity_ref': target_ref,
                'separate_source_endpoint_delta_ref': delta_ref,
                'exact_source_name_agrees': raw[label] == target['selected_metadata_original']['name'],
                'profile_original_knowledge_binding_refs': [], 'profile_provenance_only_field_hold_refs': [],
                'old_context_record_rewritten': False, 'source_role_or_authorship_reinterpreted': False}
            if (overlay != expected_overlay or type(overlay['exact_source_name_agrees']) is not bool
                    or overlay['old_context_record_rewritten'] is not False
                    or overlay['source_role_or_authorship_reinterpreted'] is not False):
                raise ValueError('Unreviewed overlay value, source role interpretation or profile binding')
            current['effective_entity_ref'] = target_ref
            current['applied_context_overlay_refs_in_order'].append(source_ref(mf, 'prior-context-endpoint-deltas.jsonl', overlay))
    return objects, roles, indexes, mentions, state


def pending_endpoint_resolutions(old_roles, effective, entities, participants, deltas):
    """Return genuinely new exact-ID people/role resolutions; retain source-null profiles."""
    pending = []
    for old, old_ref in old_roles.values():
        original, original_ref = participants[old['original_participant_ref']['record_id']]
        if original_ref != old['original_participant_ref']: raise ValueError('Original participant reference changed')
        raw = original['source_participant_original']
        for kind, sid, field, label in [('people', 'person_id', 'selected_person_entity_id', 'person_name'), ('roles', 'role_id', 'selected_role_entity_id', 'role_name')]:
            target, target_ref = entities.get((kind, raw[sid]), (None, None))
            current = effective[(old['context_id'], kind)]['effective_entity_ref']
            if current is not None:
                if current != target_ref: raise ValueError('Do not replace or lose an effective endpoint')
                continue
            if target is None: continue
            if kind == 'people': require_original_null_profile(target)
            delta, dr = deltas[(original['relationship_id'], field)]
            if original[field] is not None or delta['old_relationship_ref'] != original_ref or delta['resolved_entity_ref'] != target_ref:
                raise ValueError('New resolution needs the unchanged null and exact-ID source delta')
            pending.append((old, old_ref, kind, target_ref, dr, raw[label] == target['selected_metadata_original']['name']))
    return pending


def endpoint_state_sha256(state):
    return digest([[cid, kind, value] for (cid, kind), value in sorted(state.items())])
