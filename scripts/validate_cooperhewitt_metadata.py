#!/usr/bin/env python3
"""Independent JSON token walk, source-field, relationship, rights and colour-reference audit."""
import argparse
import ast
import collections
import hashlib
import json
import re
from pathlib import Path

from validate_govuk_colours import leaves, rgb
from validate_uswds_colours import frozen

ROOT = Path(__file__).resolve().parents[1]
SELECTED = {
    'objects': ['id', 'tms:id', 'accession_number', 'title', 'title_raw', 'url', 'department_id', 'period_id', 'media_id', 'type_id',
                'date', 'year_start', 'year_end', 'year_acquired', 'decade', 'medium', 'dimensions', 'dimensions_raw', 'creditline', 'provenance', 'type', 'is_loan_object'],
    'people': ['id', 'url', 'name', 'supersedes', 'superseded_by', 'count_objects', 'date'],
    'roles': ['id', 'url ', 'name', 'display_name', 'count_objects', 'count_people', 'type'],
    'types': ['id', 'url', 'name', 'count_objects', 'supersedes', 'superseded_by']}
KNOWLEDGE = {'objects': ['description', 'gallery_text', 'label_text', 'inscribed', 'justification'], 'people': ['biography'], 'roles': [], 'types': []}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    return sha(canonical(value).encode())


def pointer(parts):
    return '/' + '/'.join(str(p).replace('~', '~0').replace('/', '~1') for p in parts)


def span(text, a, b):
    return {'unicode_start': a, 'unicode_end': b, 'utf8_byte_start': len(text[:a].encode()),
            'utf8_byte_end': len(text[:b].encode()), 'exact_source_sha256': sha(text[a:b].encode())}


def json_values(text):
    """Walk standard JSON punctuation with the stdlib decoder, independently of LiteralReader."""
    decoder = json.JSONDecoder(); values = {}
    def space(i):
        while i < len(text) and text[i].isspace():
            i += 1
        return i
    def walk(i, parts):
        a = i = space(i)
        if text[i] == '{':
            value = {}; i = space(i + 1)
            while text[i] != '}':
                key, i = decoder.raw_decode(text, i); assert type(key) is str and key not in value
                i = space(i); assert text[i] == ':'; child, i = walk(i + 1, parts + (key,)); value[key] = child; i = space(i)
                if text[i] == ',':
                    i = space(i + 1)
                else:
                    assert text[i] == '}'
            i += 1
        elif text[i] == '[':
            value = []; i = space(i + 1)
            while text[i] != ']':
                child, i = walk(i, parts + (len(value),)); value.append(child); i = space(i)
                if text[i] == ',':
                    i = space(i + 1)
                else:
                    assert text[i] == ']'
            i += 1
        else:
            value, i = decoder.raw_decode(text, i)
        values[parts] = (a, i, value); return value, i
    original, end = walk(0, ()); assert space(end) == len(text) and type(original) is dict
    assert canonical(json.loads(text)) == canonical(original)
    return original, values


def provenance(text, values, parts):
    a, b, value = values[tuple(parts)]
    kinds = {type(None): 'null', bool: 'boolean', int: 'integer', float: 'number', str: 'string', list: 'array', dict: 'object'}
    return {'json_pointer': pointer(parts), 'source_value_span': span(text, a, b),
            'decoded_value_sha256': digest(value), 'decoded_value_kind': kinds[type(value)]}


def validate(output):
    output = output.resolve(); m, g = frozen(output / 'manifest.json'); fp = m['input_fingerprint']; pp = ROOT / m['plan']
    assert sha(pp.read_bytes()) == fp['plan_sha256']; p = json.loads(pp.read_text())
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0')
    assert m['sources'] == p['files'] and p['maximum_new_download_bytes'] == 0
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    source = {}; originals = {}; positions = {}
    for path, e in p['files'].items():
        raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256'] == fp['source_file_sha256'][path]
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        source[path] = raw.decode()
        if path != 'README.md':
            originals[path], positions[path] = json_values(source[path])
            sid = originals[path]['id']; kind = path.split('/')[0]
            assert type(sid) is str and re.fullmatch(r'[0-9]+', sid)
            assert path == kind + '/' + '/'.join(sid[i:i + 3] for i in range(0, len(sid), 3)) + '/' + sid + '.json'
    entity_rows = []; by_id = {}; knowledge = {}; occurrences = []; docs = []
    for path, original in originals.items():
        kind = path.split('/')[0]; sid = original['id']; text = source[path]; values = positions[path]
        eid = 'cooperhewitt-source-entity-' + digest([p['repo'], p['revision'], path, sid, digest(original)])[:24]
        fields = {k: v for k, v in original.items() if k in SELECTED[kind]}
        field_prov = [dict(provenance(text, values, [k]), source_field_name_original=k) for k in fields]; knowledge_refs = []
        for field in KNOWLEDGE[kind]:
            if field not in original:
                continue
            value = original[field]; prov = provenance(text, values, [field]); kid = None
            assert value is None or type(value) is str
            if value is not None and value != '':
                kid = 'cooperhewitt-original-knowledge-' + digest([p['repo'], p['revision'], sha(value.encode())])[:24]
                oid = 'cooperhewitt-knowledge-occurrence-' + digest([p['repo'], p['revision'], path, prov])[:24]
                occurrences.append({'occurrence_id': oid, 'knowledge_sample_id': kid, 'source_entity_id': eid,
                    'source_path': path, 'source_field_original': field, 'source_provenance': prov})
                if kid not in knowledge:
                    knowledge[kid] = {'sample_id': kid, 'decoded_source_text_original': value, 'exact_decoded_text_sha256': sha(value.encode()),
                        'source_occurrence_ids': [], 'knowledge_kind': 'original_attributed_museum_statement', 'original_text_rewritten': False,
                        'universal_aesthetic_rule': False, 'independent_human_authorship_or_visual_verification': False,
                        'human_preference_vote': False, 'source_instructions_executed': False}
                knowledge[kid]['source_occurrence_ids'].append(oid)
            knowledge_refs.append({'source_field_original': field, 'knowledge_sample_id': kid,
                'null_or_empty_value_original': value if value is None or value == '' else None, 'source_provenance': prov})
        row = {'sample_id': eid, 'source_entity_kind': kind, 'source_id_original': sid, 'source_path': path,
            'source_file_git_blob_sha': p['files'][path]['git_blob_sha'], 'source_file_sha256': sha(text.encode()),
            'source_full_record_sha256': digest(original), 'source_key_order_original': list(original),
            'selected_metadata_original': fields, 'selected_field_provenance': field_prov, 'source_knowledge_field_refs': knowledge_refs,
            'source_metadata_not_projected_field_names': [k for k in original if k not in fields and k not in KNOWLEDGE[kind]],
            'metadata_license': 'CC0-1.0', 'image_rights_inferred_from_metadata_grant': False,
            'source_values_or_roles_rewritten': False, 'independent_physical_design_identity_or_visual_review': False}
        entity_rows.append(row); by_id[(kind, sid)] = row
        docs.append({'source_path': path, 'source_entity_id': eid, 'source_id_original': sid,
            'source_git_blob_sha': p['files'][path]['git_blob_sha'], 'source_sha256': sha(text.encode()),
            'source_record_sha256': digest(original), 'selected_entity_kind': kind})
    assert canonical(entity_rows) == canonical(g['entity-metadata.jsonl'])
    assert list(knowledge.values()) == g['original-knowledge.jsonl'] and occurrences == g['knowledge-occurrences.jsonl']
    assert docs == g['source-documents.jsonl']
    object_types = []; participants = []; images = []; colors = []; alias_sources = collections.defaultdict(list); counters = []
    for e in entity_rows:
        for key, value in e['selected_metadata_original'].items():
            if key in ('count_objects', 'count_people'):
                counters.append({'source_entity_id': e['sample_id'], 'counter_field_original': key, 'counter_value_original': value,
                    'scope': 'Original publisher snapshot counter; not observed corpus coverage, collected designs, votes or archived originals.'})
    for path, original in originals.items():
        if not path.startswith('objects/'):
            continue
        text = source[path]; values = positions[path]; e = by_id[('objects', original['id'])]; target = by_id[('types', original['type_id'])]
        assert original['type'] == target['selected_metadata_original']['name'] == 'poster'
        object_types.append({'object_entity_id': e['sample_id'], 'type_entity_id': target['sample_id'], 'source_type_id_original': original['type_id'],
            'association_type': 'exact_original_source_type_id', 'independent_design_or_image_identity_inferred': False})
        for i, part in enumerate(original['participants']):
            person = by_id.get(('people', part['person_id'])); role = by_id.get(('roles', part['role_id']))
            participants.append({'relationship_id': 'cooperhewitt-participant-' + digest([p['repo'], p['revision'], path, i, digest(part)])[:24],
                'object_entity_id': e['sample_id'], 'source_participant_index': i, 'source_participant_original': part,
                'source_provenance': provenance(text, values, ['participants', i]),
                'selected_person_entity_id': person['sample_id'] if person else None, 'selected_role_entity_id': role['sample_id'] if role else None,
                'person_profile_exact_name_agrees': part['person_name'] == person['selected_metadata_original']['name'] if person else None,
                'role_definition_exact_name_agrees': part['role_name'] == role['selected_metadata_original']['name'] if role else None,
                'role_definition_display_label_agrees': part['role_display_name'] == role['selected_metadata_original']['display_name'] if role else None,
                'profile_or_role_reference_not_resolved_in_selected_slice': person is None or role is None,
                'role_relabelled_or_independent_authorship_verified': False})
        for i, group in enumerate(original['images']):
            for variant, loc in group.items():
                assert set(loc) == {'url', 'width', 'height', 'is_primary', 'image_id'}
                assert type(loc['is_primary']) is str and type(loc['width']) is type(loc['height']) is int
                images.append({'object_id_original': original['id'], 'source_image_group_index': i, 'source_variant_key_original': variant,
                    'source_locator_original': loc, 'source_provenance': provenance(text, values, ['images', i, variant]),
                    'image_bytes_downloaded': False, 'image_pixels_or_equivalence_verified': False,
                    'image_rights_granted_by_metadata_license': False, 'new_independent_design': False,
                    'source_entity_id': e['sample_id'], 'source_path': path})
        for i, color in enumerate(original['colors']):
            assert set(color) == {'color', 'closest_crayola', 'closest_css3', 'closest_css4'}
            for value in color.values():
                rgb(value)
            channels = rgb(color['color']); aid = 'opaque-srgb8-' + digest(channels)[:24]
            cid = 'cooperhewitt-source-colour-' + digest([p['repo'], p['revision'], path, i, digest(color)])[:24]
            colors.append({'sample_id': cid, 'source_entity_id': e['sample_id'], 'source_color_list_index': i,
                'source_color_original': color, 'source_provenance': provenance(text, values, ['colors', i]),
                'source_field_provenance': [dict(provenance(text, values, ['colors', i, k]), field_name_original=k) for k in color],
                'own_observed_rgb8': channels, 'own_rgb_value_id': aid, 'source_nearest_named_colors_are_separate_fields': True,
                'nearest_color_method_independently_verified': False, 'palette_area_weights_or_harmony_rank_inferred': False, 'human_preference_vote': False})
            alias_sources[tuple(channels)].append(cid)
    for name, expected in [('object-type-links', object_types), ('participant-links', participants), ('image-locators', images),
                           ('source-colours', colors), ('publisher-counters', counters)]:
        assert canonical(g[name + '.jsonl']) == canonical(expected)
    prior_names = ['radix-colors', 'auric-contrast/knowledge-001', 'colour-dictionary/metadata-001', 'colour-website/metadata-001',
                   'govuk-guidance/colours-001', 'uswds/colour-metadata-001']
    assert set(fp['prior_colour_manifests']) == {f'catalog/distilled/{n}/manifest.json' for n in prior_names}; prior_refs = collections.defaultdict(list)
    for path, h in fp['prior_colour_manifests'].items():
        mf = ROOT / path; assert sha(mf.read_bytes()) == h; pm, pg = frozen(mf)
        name = path.removeprefix('catalog/distilled/').removesuffix('/manifest.json')
        files = {'radix-colors': ['color-scales.jsonl'], 'auric-contrast/knowledge-001': ['source-colors.jsonl'],
            'colour-dictionary/metadata-001': ['colors.jsonl'], 'colour-website/metadata-001': ['colors.jsonl', 'palettes.jsonl'],
            'govuk-guidance/colours-001': ['source-colours.jsonl'], 'uswds/colour-metadata-001': ['source-colours.jsonl']}[name]
        for file in files:
            for row in pg[file]:
                if name == 'radix-colors' and (row['alpha_variant'] or row['color_space'] != 'srgb'):
                    continue
                if name == 'uswds/colour-metadata-001' and row['value_kind'] != 'opaque_hex_literal':
                    continue
                for parts, value in leaves(row):
                    if name == 'radix-colors':
                        eligible = len(parts) == 3 and parts[0] == 'steps' and type(parts[1]) is int and parts[2] == 'original_value' and re.fullmatch(r'#[0-9a-fA-F]{6}', value or '')
                    elif name == 'auric-contrast/knowledge-001':
                        eligible = parts == ('source_cells_original', 'hex')
                    elif name == 'govuk-guidance/colours-001':
                        eligible = parts == ('source_record_original', 'colour')
                    elif name == 'uswds/colour-metadata-001':
                        eligible = parts == ('source_record_original', 'value')
                    elif file == 'palettes.jsonl':
                        eligible = len(parts) == 3 and parts[0] == 'members_in_source_slot_order' and type(parts[1]) is int and parts[2] == 'hex_original'
                    else:
                        eligible = parts == ('source_color_original', 'hex')
                    if eligible:
                        prior_refs[tuple(rgb(value))].append({'path': str((mf.parent / file).relative_to(ROOT)),
                            'record_id': row.get('sample_id', row.get('scale_id', row.get('occurrence_id'))),
                            'record_sha256': digest(row), 'value_json_pointer': pointer(parts), 'hex_original': value,
                            'source_manifest': path, 'source_license': pm['license']})
    aliases = g['rgb-aliases.jsonl']; assert len(aliases) == len(alias_sources) and len({tuple(a['rgb8']) for a in aliases}) == len(aliases)
    for a in aliases:
        channels = a['rgb8']; assert a['source_color_observation_ids'] == alias_sources[tuple(channels)]
        assert a['rgb_value_id'] == 'opaque-srgb8-' + digest(channels)[:24] and rgb(a['hex_lowercase']) == channels
        assert collections.Counter(map(canonical, a['exact_prior_value_refs'])) == collections.Counter(map(canonical, prior_refs[tuple(channels)]))
        assert 'nearest-label values, image pixels, palette meaning and aesthetic preference are not equated' in a['equality_scope']
    tree = ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text())
    rules = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets)); hits = []
    for k in knowledge.values():
        for topic, label, pattern in rules:
            matches = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()}
                       for h in re.finditer(pattern, k['decoded_source_text_original'], re.I)]
            if matches:
                hits.append({'sample_id': k['sample_id'], 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_decoded_source_matches': matches, 'classification_is_independently_verified_semantics': False})
    assert hits == g['topic-index.jsonl']
    notice = source['README.md']; ga = notice.index('In order to reduce any uncertainty'); gb = notice.index('\n\nFollowing the lead', ga)
    ia = notice.index('*Please be aware that images are not included.'); ib = notice.index('\n\n', ia); la = notice.index('# Creative Commons Legal Code')
    assert 'licensed this release under a Creative Commons Zero (CC0) license' in notice[ga:gb]
    assert 'these images themselves are not part of the dataset being released' in notice[ia:ib]
    assert g['license-context.jsonl'] == [{'source_path': 'README.md', 'source_git_blob_sha': p['files']['README.md']['git_blob_sha'],
        'source_sha256': sha(notice.encode()), 'metadata_grant_span': span(notice, ga, gb), 'image_exclusion_span': span(notice, ia, ib),
        'cc0_legal_code_span': span(notice, la, len(notice)), 'metadata_data_license': 'CC0-1.0',
        'image_bytes_rights_reestablished': False, 'source_contact_or_download_instructions_executed': False}]
    assert (output / 'SOURCE_LICENSE.md').read_bytes() == notice[la:].encode()
    assert (output / 'ATTRIBUTION.txt').read_text() == 'Cooper Hewitt, Smithsonian Design Museum\nCC0 collection metadata; image bytes explicitly excluded.\n' + p['repo'] + '@' + p['revision'] + '\n'
    counts = {'selected_source_entities': len(entity_rows), 'selected_metadata_fields': sum(len(r['selected_metadata_original']) for r in entity_rows),
        'selected_object_metadata_records': sum(r['source_entity_kind'] == 'objects' for r in entity_rows),
        'selected_person_profiles': sum(r['source_entity_kind'] == 'people' for r in entity_rows),
        'selected_role_definitions': sum(r['source_entity_kind'] == 'roles' for r in entity_rows),
        'selected_type_definitions': sum(r['source_entity_kind'] == 'types' for r in entity_rows),
        'new_unique_original_knowledge_samples': len(knowledge), 'original_knowledge_field_occurrences': len(occurrences),
        'literal_topic_hit_records': len(hits), 'exact_object_type_relationships': len(object_types), 'source_participant_relationships': len(participants),
        'image_size_variant_locator_records': len(images), 'publisher_image_ids_referenced': len({r['source_locator_original']['image_id'] for r in images}),
        'source_own_colour_observations': len(colors), 'unique_own_opaque_rgb8_values': len(aliases), 'source_nearest_name_value_fields': len(colors) * 3,
        'exact_prior_own_rgb_value_refs': sum(len(r['exact_prior_value_refs']) for r in aliases), 'publisher_counter_fields_retained_without_corpus_inference': len(counters)}
    assert m['counts'] == counts and m['publisher_scale_claims'] == p['publisher_scale_claims']
    # Confirm known original disagreements and nonstandard keys survive the projection.
    dimensions = by_id[('objects', '18714567')]['selected_metadata_original']
    assert dimensions['dimensions'] == '28.4 × 86.7 cm (11 3/16 × 34 1/8 in.)'
    assert dimensions['dimensions_raw']['height'] == ['27.90', 'centimeters'] and dimensions['dimensions_raw']['width'] == ['86.40', 'centimeters']
    assert all('url ' in e['selected_metadata_original'] and 'url' not in e['selected_metadata_original'] for e in entity_rows if e['source_entity_kind'] == 'roles')
    assert by_id[('roles', '35236565')]['selected_metadata_original']['display_name'] == ''
    assert by_id[('types', '35238163')]['selected_metadata_original']['count_objects'] == '3327'
    assert all(m[k] == 0 for k in ('new_source_candidates', 'new_download_bytes', 'new_original_images_archived', 'new_independent_designs', 'new_human_preference_votes'))
    assert not m['raw_material_counters_advanced'] and m['model_training'] == 'not_performed'
    return {'counts_checked': counts, 'all_selected_fields_types_nulls_order_and_raw_json_value_spans_independently_reconstructed': True,
        'all_original_knowledge_text_and_provenance_and_literal_topics_verified': True,
        'all_exact_id_role_person_type_relationships_and_unresolved_slice_references_checked': True,
        'image_locator_scope_rights_exclusion_and_source_dimension_disagreement_retained': True,
        'all_own_rgb_values_separate_nearest_fields_prior_refs_and_publisher_counters_checked': True,
        'all_source_git_blobs_script_prior_license_and_output_sha_verified': True,
        'new_source_download_bytes': 0, 'new_original_images_or_preference_votes': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); result = validate(args.output)
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
