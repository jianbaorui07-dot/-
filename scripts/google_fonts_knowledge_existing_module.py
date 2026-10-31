"""Resolve one exact existing source module without recreating or overwriting its record."""
from distill_rico_annotation_metadata import digest


def exact_existing_module(expected, candidates):
    matches = [(row, ref) for row, ref in candidates if row['source_path'] == expected['source_path']]
    if len(matches) != 1:
        raise ValueError('Existing module source path must resolve to one immutable accepted record')
    row, ref = matches[0]
    if row != expected or ref['record_id'] != row['sample_id'] or ref['record_sha256'] != digest(row):
        raise ValueError('Existing module identity, revision, fields or exact record-SHA reference differs')
    return ref
