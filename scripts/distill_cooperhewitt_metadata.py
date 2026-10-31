#!/usr/bin/env python3
"""Offline CC0 poster metadata, original museum knowledge and typed source relationships."""
import argparse
import collections
import fcntl
import json
import re
import shutil
from pathlib import Path

from collect_rico_train_metadata import checked
from cooperhewitt_source_fields import FIELDS, KNOWLEDGE_FIELDS, image_locator, parsed, provenance, selected_metadata
from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen
from distill_uswds_type_spacing import span
from distill_govuk_colours import prior_colors, rgb8
from distill_govuk_guidance import topics

ROOT = Path(__file__).resolve().parents[1]
PRIORS = ['radix-colors', 'auric-contrast/knowledge-001', 'colour-dictionary/metadata-001', 'colour-website/metadata-001',
          'govuk-guidance/colours-001', 'uswds/colour-metadata-001']
SCRIPTS = ['distill_cooperhewitt_metadata.py', 'cooperhewitt_source_fields.py', 'literal_design_tables.py',
           'distill_rico_annotation_metadata.py', 'distill_uswds_type_spacing.py', 'distill_uswds_font_metadata.py',
           'distill_govuk_colours.py', 'distill_govuk_guidance.py', 'prepare_distillation.py']


def inputs(plan_path):
    p = json.loads(plan_path.read_text())
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (
            'cooperhewitt/collection', '4272b8fa73697845507ff40cafeb19310218c896', 'CC0-1.0', 0):
        raise ValueError('Unreviewed fixed museum metadata scope or grant')
    if not 1 <= len(p['files']) <= 64 or sum(e['bytes'] for e in p['files'].values()) > 262144:
        raise ValueError('Reviewed metadata slice exceeds its bound')
    source = {}; roots = {}; identities = set()
    for path, e in p['files'].items():
        if path != 'README.md':
            kind = path.split('/')[0]; sid = Path(path).stem
            expected = kind + '/' + '/'.join(sid[i:i + 3] for i in range(0, len(sid), 3)) + '/' + sid + '.json'
            if kind not in FIELDS or not re.fullmatch(r'[0-9]{1,20}', sid) or path != expected or (kind, sid) in identities:
                raise ValueError('Unreviewed or repeated exact source path/ID')
            identities.add((kind, sid))
        raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
        if len(raw) > 32768 or sha(raw) != e['sha256']:
            raise ValueError('Original metadata source bound/SHA differs')
        source[path] = raw.decode()
        if path != 'README.md':
            roots[path] = parsed(source[path])
            if roots[path].value['id'] != Path(path).stem:
                raise ValueError('Source metadata ID differs from original path')
    notice = source['README.md']
    if 'licensed this release under a Creative Commons Zero (CC0) license' not in notice or 'these images themselves are not part of the dataset being released' not in notice:
        raise ValueError('Explicit metadata grant or image exclusion differs')
    if {sid for kind, sid in identities if kind == 'objects'} != set(p['selected_object_ids']):
        raise ValueError('Selected original object scope differs')
    for kind, key in [('people', 'selected_person_ids'), ('roles', 'selected_role_ids')]:
        if {sid for entity_kind, sid in identities if entity_kind == kind} != set(p[key]):
            raise ValueError('Selected original profile/role scope differs')
    if {sid for kind, sid in identities if kind == 'types'} != {p['selected_type_id']}:
        raise ValueError('Selected original type scope differs')
    prior_hashes = {}; refs = collections.defaultdict(list)
    for name in PRIORS:
        mf = ROOT / 'catalog/distilled' / name / 'manifest.json'; m, g = frozen(mf)
        prior_hashes[str(mf.relative_to(ROOT))] = sha(mf.read_bytes())
        if name == 'govuk-guidance/colours-001':
            values = (('source-colours.jsonl', r, r['occurrence_id'], '/source_record_original/colour', r['source_record_original']['colour']) for r in g['source-colours.jsonl'])
        elif name == 'uswds/colour-metadata-001':
            values = (('source-colours.jsonl', r, r['sample_id'], '/source_record_original/value', r['source_record_original']['value'])
                      for r in g['source-colours.jsonl'] if r['value_kind'] == 'opaque_hex_literal')
        else:
            values = prior_colors(name, g)
        for file, row, rid, ptr, value in values:
            refs[tuple(rgb8(value))].append({'path': str((mf.parent / file).relative_to(ROOT)), 'record_id': rid,
                'record_sha256': digest(row), 'value_json_pointer': ptr, 'hex_original': value,
                'source_manifest': str(mf.relative_to(ROOT)), 'source_license': m['license']})
    return p, source, roots, prior_hashes, refs


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve()
    p, source, roots, prior_hashes, prior_refs = inputs(plan_path)
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'source_file_sha256': {path: sha(t.encode()) for path, t in source.items()},
          'prior_colour_manifests': prior_hashes, 'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        m, _ = frozen(output / 'manifest.json')
        if m['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
            raise ValueError('Changed museum metadata requires a new output version')
        print(json.dumps({'state': 'unchanged_after_source_prior_script_and_output_sha_verification', 'counts': m['counts']}))
        return
    entities = []; by_id = {}; knowledge = {}; occurrences = []; topic_hits = []; source_pages = []
    for path, root in roots.items():
        kind = path.split('/')[0]; text = source[path]; original = root.value; sid = original['id']
        entity_id = 'cooperhewitt-source-entity-' + digest([p['repo'], p['revision'], path, sid, digest(original)])[:24]
        fields, field_spans = selected_metadata(text, root, kind); knowledge_refs = []
        for field in KNOWLEDGE_FIELDS[kind]:
            if field not in root.children:
                continue
            node = root.children[field]; value = node.value; prov = provenance(text, node, [field])
            if value is not None and type(value) is not str:
                raise ValueError('Unreviewed original knowledge field type')
            kid = None
            if value is not None and value != '':
                kid = 'cooperhewitt-original-knowledge-' + digest([p['repo'], p['revision'], sha(value.encode())])[:24]
                oid = 'cooperhewitt-knowledge-occurrence-' + digest([p['repo'], p['revision'], path, prov])[:24]
                occurrences.append({'occurrence_id': oid, 'knowledge_sample_id': kid, 'source_entity_id': entity_id,
                    'source_path': path, 'source_field_original': field, 'source_provenance': prov})
                if kid not in knowledge:
                    knowledge[kid] = {'sample_id': kid, 'decoded_source_text_original': value, 'exact_decoded_text_sha256': sha(value.encode()),
                        'source_occurrence_ids': [], 'knowledge_kind': 'original_attributed_museum_statement',
                        'original_text_rewritten': False, 'universal_aesthetic_rule': False,
                        'independent_human_authorship_or_visual_verification': False, 'human_preference_vote': False,
                        'source_instructions_executed': False}
                    for topic, label, pattern in topics():
                        matches = [{'unicode_start': m.start(), 'unicode_end': m.end(), 'exact_match_original': m.group()}
                                   for m in re.finditer(pattern, value, re.I)]
                        if matches:
                            topic_hits.append({'sample_id': kid, 'topic': topic, 'label': label, 'rule_regex': pattern,
                                'literal_decoded_source_matches': matches, 'classification_is_independently_verified_semantics': False})
                knowledge[kid]['source_occurrence_ids'].append(oid)
            knowledge_refs.append({'source_field_original': field, 'knowledge_sample_id': kid,
                'null_or_empty_value_original': value if value is None or value == '' else None,
                'source_provenance': prov})
        entity = {'sample_id': entity_id, 'source_entity_kind': kind, 'source_id_original': sid, 'source_path': path,
            'source_file_git_blob_sha': p['files'][path]['git_blob_sha'], 'source_file_sha256': sha(text.encode()),
            'source_full_record_sha256': digest(original), 'source_key_order_original': list(original),
            'selected_metadata_original': fields, 'selected_field_provenance': field_spans,
            'source_knowledge_field_refs': knowledge_refs,
            'source_metadata_not_projected_field_names': [k for k in original if k not in fields and k not in KNOWLEDGE_FIELDS[kind]],
            'metadata_license': 'CC0-1.0', 'image_rights_inferred_from_metadata_grant': False,
            'source_values_or_roles_rewritten': False, 'independent_physical_design_identity_or_visual_review': False}
        entities.append(entity); by_id[(kind, sid)] = entity
        source_pages.append({'source_path': path, 'source_entity_id': entity_id, 'source_id_original': sid,
            'source_git_blob_sha': p['files'][path]['git_blob_sha'], 'source_sha256': sha(text.encode()),
            'source_record_sha256': digest(original), 'selected_entity_kind': kind})
    object_type_links = []; participant_links = []; image_refs = []; colors = []; aliases = {}; counters = []
    for entity in entities:
        for key, value in entity['selected_metadata_original'].items():
            if key in ('count_objects', 'count_people'):
                counters.append({'source_entity_id': entity['sample_id'], 'counter_field_original': key, 'counter_value_original': value,
                    'scope': 'Original publisher snapshot counter; not observed corpus coverage, collected designs, votes or archived originals.'})
    for path, root in roots.items():
        if not path.startswith('objects/'):
            continue
        original = root.value; oid = original['id']; text = source[path]; entity = by_id[('objects', oid)]
        target = by_id.get(('types', original['type_id']))
        if target is None or original['type'] != target['selected_metadata_original']['name'] or original['type'] != 'poster':
            raise ValueError('Exact original poster type reference differs')
        object_type_links.append({'object_entity_id': entity['sample_id'], 'type_entity_id': target['sample_id'],
            'source_type_id_original': original['type_id'], 'association_type': 'exact_original_source_type_id',
            'independent_design_or_image_identity_inferred': False})
        for i, node in enumerate(root.children['participants'].children):
            raw = node.value
            if type(raw) is not dict or set(raw) != {'person_id', 'role_id', 'person_name', 'person_date', 'role_name', 'role_display_name', 'person_url', 'role_url'}:
                raise ValueError('Unreviewed source participant schema')
            person = by_id.get(('people', raw['person_id'])); role = by_id.get(('roles', raw['role_id']))
            participant_links.append({'relationship_id': 'cooperhewitt-participant-' + digest([p['repo'], p['revision'], path, i, digest(raw)])[:24],
                'object_entity_id': entity['sample_id'], 'source_participant_index': i, 'source_participant_original': raw,
                'source_provenance': provenance(text, node, ['participants', i]),
                'selected_person_entity_id': person['sample_id'] if person else None,
                'selected_role_entity_id': role['sample_id'] if role else None,
                'person_profile_exact_name_agrees': raw['person_name'] == person['selected_metadata_original']['name'] if person else None,
                'role_definition_exact_name_agrees': raw['role_name'] == role['selected_metadata_original']['name'] if role else None,
                'role_definition_display_label_agrees': raw['role_display_name'] == role['selected_metadata_original']['display_name'] if role else None,
                'profile_or_role_reference_not_resolved_in_selected_slice': person is None or role is None,
                'role_relabelled_or_independent_authorship_verified': False})
        for i, image_group in enumerate(root.children['images'].children):
            for variant, node in image_group.children.items():
                image_refs.append(dict(image_locator(text, node, oid, i, variant), source_entity_id=entity['sample_id'], source_path=path))
        for i, node in enumerate(root.children['colors'].children):
            raw = node.value
            if type(raw) is not dict or set(raw) != {'color', 'closest_crayola', 'closest_css3', 'closest_css4'}:
                raise ValueError('Unreviewed original palette observation schema')
            for value in raw.values():
                rgb8(value)
            channels = rgb8(raw['color']); aid = 'opaque-srgb8-' + digest(channels)[:24]
            cid = 'cooperhewitt-source-colour-' + digest([p['repo'], p['revision'], path, i, digest(raw)])[:24]
            colors.append({'sample_id': cid, 'source_entity_id': entity['sample_id'], 'source_color_list_index': i,
                'source_color_original': raw, 'source_provenance': provenance(text, node, ['colors', i]),
                'source_field_provenance': [dict(provenance(text, n, ['colors', i, key]), field_name_original=key) for key, n in node.children.items()],
                'own_observed_rgb8': channels, 'own_rgb_value_id': aid, 'source_nearest_named_colors_are_separate_fields': True,
                'nearest_color_method_independently_verified': False, 'palette_area_weights_or_harmony_rank_inferred': False, 'human_preference_vote': False})
            if aid not in aliases:
                aliases[aid] = {'rgb_value_id': aid, 'rgb8': channels, 'hex_lowercase': raw['color'].lower(),
                    'source_color_observation_ids': [], 'exact_prior_value_refs': prior_refs.get(tuple(channels), []),
                    'equality_scope': 'Opaque numeric 8-bit sRGB only; source role/licence, nearest-label values, image pixels, palette meaning and aesthetic preference are not equated.'}
            aliases[aid]['source_color_observation_ids'].append(cid)
    notice = source['README.md']; grant_a = notice.index('In order to reduce any uncertainty'); grant_b = notice.index('\n\nFollowing the lead', grant_a)
    image_a = notice.index('*Please be aware that images are not included.'); image_b = notice.index('\n\n', image_a)
    license_a = notice.index('# Creative Commons Legal Code')
    license_context = {'source_path': 'README.md', 'source_git_blob_sha': p['files']['README.md']['git_blob_sha'],
        'source_sha256': sha(notice.encode()), 'metadata_grant_span': span(notice, grant_a, grant_b),
        'image_exclusion_span': span(notice, image_a, image_b), 'cc0_legal_code_span': span(notice, license_a, len(notice)),
        'metadata_data_license': 'CC0-1.0', 'image_bytes_rights_reestablished': False, 'source_contact_or_download_instructions_executed': False}
    counts = {'selected_source_entities': len(entities), 'selected_metadata_fields': sum(len(r['selected_metadata_original']) for r in entities),
        'selected_object_metadata_records': sum(r['source_entity_kind'] == 'objects' for r in entities),
        'selected_person_profiles': sum(r['source_entity_kind'] == 'people' for r in entities),
        'selected_role_definitions': sum(r['source_entity_kind'] == 'roles' for r in entities),
        'selected_type_definitions': sum(r['source_entity_kind'] == 'types' for r in entities),
        'new_unique_original_knowledge_samples': len(knowledge), 'original_knowledge_field_occurrences': len(occurrences),
        'literal_topic_hit_records': len(topic_hits), 'exact_object_type_relationships': len(object_type_links),
        'source_participant_relationships': len(participant_links), 'image_size_variant_locator_records': len(image_refs),
        'publisher_image_ids_referenced': len({r['source_locator_original']['image_id'] for r in image_refs}),
        'source_own_colour_observations': len(colors), 'unique_own_opaque_rgb8_values': len(aliases),
        'source_nearest_name_value_fields': len(colors) * 3, 'exact_prior_own_rgb_value_refs': sum(len(r['exact_prior_value_refs']) for r in aliases.values()),
        'publisher_counter_fields_retained_without_corpus_inference': len(counters)}
    m = {'state': 'selected_cc0_poster_knowledge_and_original_metadata_relationships_prepared_offline',
        'source_repo': p['repo'], 'source_revision': p['revision'], 'plan': str(plan_path.relative_to(ROOT)),
        'input_fingerprint': fp, 'sources': p['files'], 'license': 'CC0-1.0', 'attribution': 'Cooper Hewitt, Smithsonian Design Museum',
        'counts': counts, 'publisher_scale_claims': p['publisher_scale_claims'], 'new_source_candidates': 0,
        'source_candidate_already_qualified_in_prior_iteration': True, 'new_download_bytes': 0,
        'new_original_images_archived': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': ['The 2017 fixed CC0 release covers metadata and explicitly excludes image bytes. Selected object references and publisher snapshot counters are separate from observed corpus designs or accepted raw originals.',
            'Original museum descriptions, gallery/label/inscription text and biography are attributed source statements, with raw JSON-token and decoded-value provenance. Authorship/visual accuracy and universal aesthetic rules are not independently certified.',
            'Display/raw dimensions, nulls, empty role labels, string counters and the role key url with a trailing space remain unchanged; no source repair or current-web substitution.',
            'Every participant role and list position stays separate. Unresolved references mean outside the selected slice, not absence from the museum. No Artist/Designer/Manufacturer/Donor role relabelling.',
            'Own source colours and closest-name fields stay separate. Source list positions carry no area weights or harmony ranking; numeric RGB equality carries no role/licence/pixel/design equivalence.',
            'Variant locators reference publisher image IDs without downloads, pixel equality, native rights recovery, raw queue advancement, new votes or model weights.']}
    groups = {'entity-metadata': entities, 'original-knowledge': list(knowledge.values()), 'knowledge-occurrences': occurrences,
              'participant-links': participant_links, 'object-type-links': object_type_links, 'image-locators': image_refs,
              'source-colours': colors, 'rgb-aliases': list(aliases.values()), 'publisher-counters': counters,
              'source-documents': source_pages, 'topic-index': topic_hits, 'license-context': [license_context]}
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in records).encode() for name, records in groups.items()}
    files['SOURCE_LICENSE.md'] = notice[license_a:].encode()
    files['ATTRIBUTION.txt'] = ('Cooper Hewitt, Smithsonian Design Museum\nCC0 collection metadata; image bytes explicitly excluded.\n' + p['repo'] + '@' + p['revision'] + '\n').encode()
    if any(len(b) > 2 * 1024**2 for b in files.values()):
        raise ValueError('Derived museum metadata requires bounded partitions')
    m['outputs'] = [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
        raise RuntimeError('Cloud disk reserve reached')
    output.mkdir(parents=True)
    for name, raw in files.items():
        (output / name).write_bytes(raw)
    print(json.dumps({'state': m['state'], 'counts': counts}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.plan, args.output)
