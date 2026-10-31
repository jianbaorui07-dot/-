"""Disjoint accepted reference-view increments form a union, not a replacement snapshot."""
import collections
from cooperhewitt_reference_rules import source_ref


def reference_union(views):
    objects = {}; roles = {}; indexes = collections.defaultdict(list); mentions = {}
    for mf, groups in views:
        # The reviewed two existing views contain no endpoint or literal-addition overlays.
        # Fail closed rather than silently forgetting a future overlay's effective state.
        if groups.get('prior-context-endpoint-deltas.jsonl') or groups.get('literal-accession-deltas.jsonl'):
            raise ValueError('Nonempty earlier overlays require an explicitly reviewed cumulative reducer')
        for row in groups.get('object-training-contexts.jsonl', []):
            sid = row['object_id_original']
            if type(sid) is not str or sid in objects:
                raise ValueError('Repeated/coerced original object context across accepted views')
            objects[sid] = (row, source_ref(mf, 'object-training-contexts.jsonl', row))
        for row in groups.get('role-contexts.jsonl', []):
            sid = row['context_id']
            if sid in roles:
                raise ValueError('Repeated original participant context across accepted views')
            roles[sid] = (row, source_ref(mf, 'role-contexts.jsonl', row))
        for file in ('role-index.jsonl', 'role-index-deltas.jsonl'):
            for row in groups.get(file, []):
                key = tuple(row['source_role_' + k + '_original'] for k in ('id', 'name', 'display_name'))
                if any(type(v) is not str for v in key):
                    raise ValueError('Do not coerce original role-index identity/labels')
                indexes[key].append(source_ref(mf, file, row))
        for row in groups.get('literal-accession-references.jsonl', []):
            sid = row['relationship_id']
            if sid in mentions:
                raise ValueError('Repeated original accession mention across accepted views')
            mentions[sid] = (row, source_ref(mf, 'literal-accession-references.jsonl', row))
    return objects, roles, indexes, mentions
