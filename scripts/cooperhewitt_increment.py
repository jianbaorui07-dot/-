"""Hash-bound reuse and field-specific scope holds for fixed museum metadata increments."""
from pathlib import Path

from cooperhewitt_source_fields import pointer
from distill_rico_annotation_metadata import digest, sha


def record_ref(manifest, file, row, key='sample_id'):
    path = Path(manifest)
    return {'source_manifest': str(path), 'path': str(path.parent / file), 'record_id': row[key],
            'record_sha256': digest(row)}


def unique_index(entries, key):
    result = {}
    for row, ref in entries:
        identity = key(row)
        if identity in result:
            raise ValueError('Repeated frozen source identity; do not silently select a prior version')
        result[identity] = (row, ref)
    return result


def knowledge_identity(repo, revision, value):
    if type(value) is not str or not value:
        raise ValueError('Knowledge identity needs nonempty original decoded text')
    return 'cooperhewitt-original-knowledge-' + digest([repo, revision, sha(value.encode())])[:24]


def matching_hold(path, field, value, holds):
    matches = [h for h in holds if (h['source_path'], h['json_pointer']) == (path, pointer([field]))]
    if len(matches) > 1:
        raise ValueError('Repeated field scope hold')
    if not matches:
        return None
    h = matches[0]
    if (type(value) is not str or not value or digest(value) != h['decoded_value_sha256']
            or h['minimal_origin_evidence'] not in value or h['source_text_or_original_field_rewritten'] is not False):
        raise ValueError('Exact held source value or attributed-origin evidence changed')
    return h


def endpoint_resolution(old, old_ref, field, target, target_ref):
    kinds = {'selected_person_entity_id': ('people', 'person_id'), 'selected_role_entity_id': ('roles', 'role_id')}
    if field not in kinds:
        raise ValueError('Unreviewed participant endpoint')
    kind, sid_field = kinds[field]
    if old[field] is not None or target['source_entity_kind'] != kind or type(old['source_participant_original'][sid_field]) is not str:
        raise ValueError('Do not overwrite or coerce an original endpoint')
    if old['source_participant_original'][sid_field] != target['source_id_original']:
        raise ValueError('Endpoint resolution requires exact original IDs, not names or nearby IDs')
    return {'resolution_id': 'cooperhewitt-endpoint-resolution-' + digest([old_ref, field, target_ref])[:24],
            'old_relationship_id': old['relationship_id'], 'old_relationship_ref': old_ref,
            'endpoint_field': field, 'resolved_entity_id': target['sample_id'], 'resolved_entity_ref': target_ref,
            'resolution_basis': 'exact_original_source_id_in_same_fixed_repo_revision',
            'old_record_or_original_role_rewritten': False, 'independent_authorship_verified': False}
