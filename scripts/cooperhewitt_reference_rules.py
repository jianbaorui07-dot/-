"""Literal source-reference rules, without title/name-based design identity inference."""
import re
from pathlib import Path
from distill_rico_annotation_metadata import digest
from distill_uswds_type_spacing import span


def source_ref(manifest, file, row):
    keys = ('sample_id', 'relationship_id', 'occurrence_id', 'resolution_id', 'hold_id', 'context_id')
    return {'source_manifest': manifest, 'path': str(Path(manifest).parent / file),
            'record_id': next((row[k] for k in keys if k in row), None), 'record_sha256': digest(row)}


def role_key(participant):
    keys = ('role_id', 'role_name', 'role_display_name')
    if any(type(participant[k]) is not str for k in keys):
        raise ValueError('Do not coerce original role IDs or labels')
    return tuple(participant[k] for k in keys)


def accession_matches(text, values):
    if type(text) is not str or any(type(v) is not str or not v for v in values):
        raise ValueError('Accession matching requires exact original strings')
    matches = []
    for value in sorted(set(values)):
        pattern = r'(?<![\w/-])' + re.escape(value) + r'(?![\w/-]|\.\w)'
        for m in re.finditer(pattern, text):
            matches.append({'accession_original': value, 'decoded_text_match_span': span(text, m.start(), m.end())})
    return sorted(matches, key=lambda r: (r['decoded_text_match_span']['unicode_start'], r['accession_original']))
