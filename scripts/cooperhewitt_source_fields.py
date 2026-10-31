"""Selected CC0 metadata fields with exact JSON value spans; image locators stay data only."""
from literal_design_tables import LiteralReader
from distill_rico_annotation_metadata import digest
from distill_uswds_type_spacing import span

FIELDS = {
    'objects': ['id', 'tms:id', 'accession_number', 'title', 'title_raw', 'url', 'department_id', 'period_id',
                'media_id', 'type_id', 'date', 'year_start', 'year_end', 'year_acquired', 'decade', 'medium',
                'dimensions', 'dimensions_raw', 'creditline', 'provenance', 'type', 'is_loan_object'],
    'people': ['id', 'url', 'name', 'supersedes', 'superseded_by', 'count_objects', 'date'],
    'roles': ['id', 'url ', 'name', 'display_name', 'count_objects', 'count_people', 'type'],
    'types': ['id', 'url', 'name', 'count_objects', 'supersedes', 'superseded_by']}
KNOWLEDGE_FIELDS = {'objects': ['description', 'gallery_text', 'label_text', 'inscribed', 'justification'],
                    'people': ['biography'], 'roles': [], 'types': []}


def pointer(parts):
    return '/' + '/'.join(str(p).replace('~', '~0').replace('/', '~1') for p in parts)


def parsed(text):
    reader = LiteralReader(text); root = reader.value(); reader.space()
    if reader.pos != len(text) or type(root.value) is not dict:
        raise ValueError('Expected one bounded original JSON metadata object')
    return root


def value_kind(value):
    return 'null' if value is None else 'boolean' if type(value) is bool else 'integer' if type(value) is int else 'number' if type(value) is float else 'string' if type(value) is str else 'array' if type(value) is list else 'object' if type(value) is dict else 'unreviewed'


def provenance(text, node, parts):
    return {'json_pointer': pointer(parts), 'source_value_span': span(text, node.start, node.end),
            'decoded_value_sha256': digest(node.value), 'decoded_value_kind': value_kind(node.value)}


def selected_metadata(text, root, kind):
    if kind not in FIELDS:
        raise ValueError('Unreviewed metadata entity kind')
    fields = {k: n.value for k, n in root.children.items() if k in FIELDS[kind]}
    if type(fields.get('id')) is not str or not fields['id'].isascii() or not fields['id'].isdigit():
        raise ValueError('Original source entity ID differs')
    return fields, [dict(provenance(text, root.children[k], [k]), source_field_name_original=k) for k in fields]


def image_locator(text, node, object_id, image_group_index, variant):
    original = node.value
    if type(original) is not dict or set(original) != {'url', 'width', 'height', 'is_primary', 'image_id'}:
        raise ValueError('Unreviewed original image-locator schema')
    if any(type(original[k]) is not str for k in ('url', 'is_primary', 'image_id')) or any(type(original[k]) is not int for k in ('width', 'height')):
        raise ValueError('Original image-locator field types differ')
    return {'object_id_original': object_id, 'source_image_group_index': image_group_index, 'source_variant_key_original': variant,
            'source_locator_original': original, 'source_provenance': provenance(text, node, ['images', image_group_index, variant]),
            'image_bytes_downloaded': False, 'image_pixels_or_equivalence_verified': False,
            'image_rights_granted_by_metadata_license': False, 'new_independent_design': False}
