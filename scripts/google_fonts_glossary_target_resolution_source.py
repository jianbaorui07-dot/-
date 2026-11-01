"""Exact canonical native-ID target availability; display labels never select targets."""
from distill_rico_annotation_metadata import digest


def exact_new_target(link, targets, revision):
    if link['target_existing_glossary_term_ref'] is not None or link['target_state'] != 'unresolved_original_native_id_no_delivered_target':
        raise ValueError('Resolution requires the immutable original null-target link')
    native_id = link['source_link_native_term_id_original']
    if link['source_link_URL_original'] != '/glossary/' + native_id:
        raise ValueError('Original native URL cannot be decoded or repaired')
    candidate = targets.get(native_id)
    if candidate is None:
        return None
    term, rr = candidate
    if (term['term_id_original'] != native_id or term['source_repo'] != 'google/fonts'
            or term['source_revision'] != revision or term['license'] != 'CC-BY-SA-4.0'
            or term['source_path'] != 'cc-by-sa/knowledge/glossary/terms/' + native_id + '/term.textproto'
            or term['sample_id'] != rr['record_id'] or digest(term) != rr['record_sha256']):
        raise ValueError('Target must be the exact same-revision canonical term record')
    return rr
