#!/usr/bin/env python3
"""Bounded source-typed design increments; original types, fields, holds and all old outputs stay frozen."""
import argparse
import collections
import fcntl
import json
import re
import shutil
import tempfile
from pathlib import Path

from collect_rico_train_metadata import checked
from cooperhewitt_increment import endpoint_resolution, knowledge_identity, matching_hold, record_ref, unique_index
from cooperhewitt_source_fields import FIELDS, KNOWLEDGE_FIELDS, image_locator, parsed, provenance, selected_metadata
from distill_cooperhewitt_metadata import SCRIPTS as BASE_SCRIPTS, inputs as base_inputs
from distill_govuk_colours import rgb8
from distill_govuk_guidance import topics
from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen

ROOT = Path(__file__).resolve().parents[1]
REPO = 'cooperhewitt/collection'
REVISION = '4272b8fa73697845507ff40cafeb19310218c896'
SCRIPTS = list(dict.fromkeys(['distill_cooperhewitt_typed_increment.py', 'cooperhewitt_increment.py',
    'collect_rico_train_metadata.py'] + BASE_SCRIPTS))


def ancestry(manifest_path, expected, seen=None):
    seen = set() if seen is None else seen
    path = manifest_path.resolve(); relative = str(path.relative_to(ROOT))
    if relative in seen or not relative.startswith('catalog/distilled/cooperhewitt/') or sha(path.read_bytes()) != expected:
        raise ValueError('Museum parent path, checksum or ancestry cycle differs')
    seen.add(relative); m, g = frozen(path); fp = m['input_fingerprint']
    if (m['source_repo'], m['source_revision'], m['license']) != (REPO, REVISION, 'CC0-1.0'):
        raise ValueError('Frozen museum identity/grant differs')
    if {x.name for x in path.parent.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
        raise ValueError('Unexpected frozen museum output')
    if sha((ROOT / m['plan']).read_bytes()) != fp['plan_sha256']:
        raise ValueError('Frozen parent plan differs')
    for name, h in fp['scripts'].items():
        if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != h:
            raise ValueError('Frozen parent producer/helper differs; do not regenerate it')
    result = []
    if 'parent_manifest' in m:
        result += ancestry(ROOT / m['parent_manifest'], fp['parent_manifest_sha256'], seen)
    result.append((relative, m, g))
    return result


def inputs(plan_path):
    p = json.loads(plan_path.read_text())
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (REPO, REVISION, 'CC0-1.0', 0):
        raise ValueError('Unreviewed museum increment scope')
    if not 1 <= len(p['files']) <= 64 or sum(e['bytes'] for e in p['files'].values()) > 262144:
        raise ValueError('Fixed museum increment exceeds its byte/file bound')
    parents = ancestry(ROOT / p['parent_manifest'], p['parent_manifest_sha256'])
    base_path, base_manifest, _ = parents[0]
    base_plan, base_source, _, priors, prior_rgb = base_inputs(ROOT / base_manifest['plan'])
    if base_manifest['input_fingerprint']['prior_colour_manifests'] != priors:
        raise ValueError('Frozen original colour prior manifests differ')
    base_fp = base_manifest['input_fingerprint']['source_file_sha256']
    if base_fp != {path: sha(t.encode()) for path, t in base_source.items()}:
        raise ValueError('Frozen base source bytes differ')
    if p['metadata_grant_source_git_blob_sha'] != base_plan['files']['README.md']['git_blob_sha']:
        raise ValueError('Metadata grant source differs')
    entities = []; knowledge = []; aliases = []; participants = []; resolved = set(); paths = set()
    for mf, m, g in parents:
        pp = json.loads((ROOT / m['plan']).read_text())
        for path, e in m['sources'].items():
            raw = (ROOT / pp['cache'] / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
            if sha(raw) != e['sha256'] or sha(raw) != m['input_fingerprint']['source_file_sha256'][path]:
                raise ValueError('An earlier museum source cache changed')
            if path != 'README.md':
                paths.add(path)
        for file, target, key in [('entity-metadata.jsonl', entities, 'sample_id'), ('original-knowledge.jsonl', knowledge, 'sample_id'),
                                  ('rgb-aliases.jsonl', aliases, 'rgb_value_id'), ('participant-links.jsonl', participants, 'relationship_id')]:
            target.extend((r, record_ref(mf, file, r, key)) for r in g[file])
        resolved.update((r['old_relationship_id'], r['endpoint_field']) for r in g.get('participant-endpoint-deltas.jsonl', []))
    entity_index = unique_index(entities, lambda r: (r['source_entity_kind'], r['source_id_original']))
    knowledge_index = unique_index(knowledge, lambda r: r['sample_id'])
    rgb_index = unique_index(aliases, lambda r: r['rgb_value_id'])
    for ref in p['reuse_parent_entity_refs']:
        row, _ = entity_index[(ref['source_entity_kind'], ref['source_id_original'])]
        if row['sample_id'] != ref['entity_id'] or digest(row) != ref['record_sha256']:
            raise ValueError('Reviewed reusable parent entity differs')
    source = {}; roots = {}; ids = set()
    for path, e in p['files'].items():
        kind = path.split('/')[0]; sid = Path(path).stem
        if kind not in FIELDS or not re.fullmatch(r'[0-9]{1,20}', sid) or path != kind + '/' + '/'.join(sid[i:i + 3] for i in range(0, len(sid), 3)) + '/' + sid + '.json':
            raise ValueError('Unreviewed original metadata source path')
        if path in paths or (kind, sid) in entity_index or (kind, sid) in ids:
            raise ValueError('Already materialized source entity cannot be recollected or counted again')
        ids.add((kind, sid)); raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
        if len(raw) > 32768 or sha(raw) != e['sha256']:
            raise ValueError('Fixed increment source SHA/bound differs')
        source[path] = raw.decode(); standard = json.loads(source[path]); roots[path] = parsed(source[path])
        if roots[path].value != standard or standard['id'] != sid:
            raise ValueError('Standard JSON entity identity differs')
    if len(p['selected_new_type_ids']) > 8 or len(set(p['selected_new_type_ids'])) != len(p['selected_new_type_ids']):
        raise ValueError('Repeated or out-of-bound newly selected source types')
    for kind, key in [('objects', 'selected_object_ids'), ('people', 'selected_person_ids'), ('roles', 'selected_new_role_ids'), ('types', 'selected_new_type_ids')]:
        if {sid for k, sid in ids if k == kind} != set(p[key]):
            raise ValueError('Reviewed selected metadata entities differ')
    if {k for k, _ in ids} - {'objects', 'people', 'roles', 'types'}:
        raise ValueError('Only reviewed original objects/people/roles/types may enter this version')
    if len({(h['source_path'], h['json_pointer']) for h in p['source_field_holds']}) != len(p['source_field_holds']):
        raise ValueError('Repeated field scope hold')
    return p, source, roots, parents, priors, prior_rgb, entity_index, knowledge_index, rgb_index, participants, resolved


def build(plan_path, output):
    plan_path = plan_path.resolve(); output = output.resolve()
    p, source, roots, parents, priors, prior_rgb, entity_index, old_knowledge, old_rgb, old_links, resolved = inputs(plan_path)
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'parent_manifest_sha256': p['parent_manifest_sha256'],
          'source_file_sha256': {path: sha(t.encode()) for path, t in source.items()},
          'frozen_ancestor_manifests': {path: sha((ROOT / path).read_bytes()) for path, _, _ in parents},
          'prior_colour_manifests': priors, 'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        m, _ = frozen(output / 'manifest.json')
        if m['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
            raise ValueError('Changed museum increment needs a new output version')
        print(json.dumps({'state': 'unchanged_after_source_ancestry_prior_script_and_output_sha_verification', 'counts': m['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT))
    entities = []; knowledge = {}; occurrences = []; holds = []; docs = []; hits = []; used_holds = set()
    for path, root in roots.items():
        kind = path.split('/')[0]; original = root.value; sid = original['id']; text = source[path]
        eid = 'cooperhewitt-source-entity-' + digest([REPO, REVISION, path, sid, digest(original)])[:24]
        fields, field_spans = selected_metadata(text, root, kind); refs = []
        for field in KNOWLEDGE_FIELDS[kind]:
            if field not in root.children:
                continue
            node = root.children[field]; value = node.value; prov = provenance(text, node, [field]); kid = None; hold_id = None
            if value is not None and type(value) is not str:
                raise ValueError('Unreviewed knowledge field type')
            held = matching_hold(path, field, value, p['source_field_holds'])
            if held:
                used_holds.add((path, prov['json_pointer'])); hold_id = 'cooperhewitt-field-hold-' + digest([REPO, REVISION, path, prov])[:24]
                holds.append({'hold_id': hold_id, 'source_entity_id': eid, 'source_path': path, 'source_field_original': field,
                    'source_provenance': prov, 'source_file_git_blob_sha': p['files'][path]['git_blob_sha'],
                    'minimal_origin_evidence': held['minimal_origin_evidence'], 'reason': held['reason'],
                    'full_field_text_materialized_as_training_knowledge': False, 'original_source_rewritten': False})
            elif value:
                kid = knowledge_identity(REPO, REVISION, value)
                oid = 'cooperhewitt-knowledge-occurrence-' + digest([REPO, REVISION, path, prov])[:24]
                occurrences.append({'occurrence_id': oid, 'knowledge_sample_id': kid, 'source_entity_id': eid,
                    'source_path': path, 'source_field_original': field, 'source_provenance': prov})
                if kid in old_knowledge:
                    if old_knowledge[kid][0]['decoded_source_text_original'] != value:
                        raise ValueError('Knowledge hash collision or wrong prior text')
                else:
                    if kid not in knowledge:
                        knowledge[kid] = {'sample_id': kid, 'decoded_source_text_original': value, 'exact_decoded_text_sha256': sha(value.encode()),
                            'source_occurrence_ids': [], 'knowledge_kind': 'original_attributed_museum_statement',
                            'original_text_rewritten': False, 'universal_aesthetic_rule': False,
                            'independent_human_authorship_or_visual_verification': False, 'human_preference_vote': False, 'source_instructions_executed': False}
                    knowledge[kid]['source_occurrence_ids'].append(oid)
            refs.append({'source_field_original': field, 'knowledge_sample_id': kid, 'field_scope_hold_id': hold_id,
                'null_or_empty_value_original': value if value is None or value == '' else None, 'source_provenance': prov})
        e = {'sample_id': eid, 'source_entity_kind': kind, 'source_id_original': sid, 'source_path': path,
            'source_file_git_blob_sha': p['files'][path]['git_blob_sha'], 'source_file_sha256': sha(text.encode()),
            'source_full_record_sha256': digest(original), 'source_key_order_original': list(original),
            'selected_metadata_original': fields, 'selected_field_provenance': field_spans, 'source_knowledge_field_refs': refs,
            'source_metadata_not_projected_field_names': [k for k in original if k not in fields and k not in KNOWLEDGE_FIELDS[kind]],
            'metadata_license': 'CC0-1.0', 'image_rights_inferred_from_metadata_grant': False,
            'source_values_or_roles_rewritten': False, 'independent_physical_design_identity_or_visual_review': False}
        entities.append(e); entity_index[(kind, sid)] = (e, record_ref(mf, 'entity-metadata.jsonl', e))
        docs.append({'source_path': path, 'source_entity_id': eid, 'source_id_original': sid, 'source_git_blob_sha': p['files'][path]['git_blob_sha'],
            'source_sha256': sha(text.encode()), 'source_record_sha256': digest(original), 'selected_entity_kind': kind})
    if used_holds != {(h['source_path'], h['json_pointer']) for h in p['source_field_holds']}:
        raise ValueError('Reviewed hold was not applied to its exact original field')
    knowledge_links = []
    for o in occurrences:
        kid = o['knowledge_sample_id']; prior = kid in old_knowledge
        ref = old_knowledge[kid][1] if prior else record_ref(mf, 'original-knowledge.jsonl', knowledge[kid])
        knowledge_links.append({'occurrence_id': o['occurrence_id'], 'knowledge_sample_id': kid, 'knowledge_record_ref': ref,
            'reused_frozen_knowledge': prior, 'previous_occurrence_list_rewritten': False})
    for k in knowledge.values():
        for topic, label, pattern in topics():
            matches = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()}
                       for h in re.finditer(pattern, k['decoded_source_text_original'], re.I)]
            if matches:
                hits.append({'sample_id': k['sample_id'], 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_decoded_source_matches': matches, 'classification_is_independently_verified_semantics': False})
    types = []; links = []; images = []; colors = []; aliases = {}; counters = []; endpoint_deltas = []
    for e in entities:
        for key, value in e['selected_metadata_original'].items():
            if key in ('count_objects', 'count_people'):
                counters.append({'source_entity_id': e['sample_id'], 'counter_field_original': key, 'counter_value_original': value,
                    'scope': 'Original publisher snapshot counter; not observed corpus coverage, collected designs, votes or archived originals.'})
    for path, root in roots.items():
        if not path.startswith('objects/'):
            continue
        original = root.value; oid = original['id']; text = source[path]; e, _ = entity_index[('objects', oid)]
        target, ref = entity_index[('types', original['type_id'])]
        if type(original['type']) is not str or not original['type'] or original['type'] != target['selected_metadata_original']['name']:
            raise ValueError('Exact original type ID/name join differs; never coerce another type to poster')
        types.append({'object_entity_id': e['sample_id'], 'type_entity_id': target['sample_id'], 'type_entity_ref': ref,
            'source_type_id_original': original['type_id'], 'association_type': 'exact_original_source_type_id',
            'independent_design_or_image_identity_inferred': False})
        for i, node in enumerate(root.children['participants'].children):
            r = node.value
            if type(r) is not dict or set(r) != {'person_id', 'role_id', 'person_name', 'person_date', 'role_name', 'role_display_name', 'person_url', 'role_url'}:
                raise ValueError('Unreviewed participant source schema')
            person, pr = entity_index.get(('people', r['person_id']), (None, None)); role, rr = entity_index.get(('roles', r['role_id']), (None, None))
            links.append({'relationship_id': 'cooperhewitt-participant-' + digest([REPO, REVISION, path, i, digest(r)])[:24],
                'object_entity_id': e['sample_id'], 'source_participant_index': i, 'source_participant_original': r,
                'source_provenance': provenance(text, node, ['participants', i]),
                'selected_person_entity_id': person['sample_id'] if person else None, 'person_entity_ref': pr,
                'selected_role_entity_id': role['sample_id'] if role else None, 'role_entity_ref': rr,
                'person_profile_exact_name_agrees': r['person_name'] == person['selected_metadata_original']['name'] if person else None,
                'role_definition_exact_name_agrees': r['role_name'] == role['selected_metadata_original']['name'] if role else None,
                'role_definition_display_label_agrees': r['role_display_name'] == role['selected_metadata_original']['display_name'] if role else None,
                'profile_or_role_reference_not_resolved_in_selected_slice': person is None or role is None,
                'role_relabelled_or_independent_authorship_verified': False})
        for i, image_group in enumerate(root.children['images'].children):
            for variant, node in image_group.children.items():
                images.append(dict(image_locator(text, node, oid, i, variant), source_entity_id=e['sample_id'], source_path=path))
        for i, node in enumerate(root.children['colors'].children):
            r = node.value
            if type(r) is not dict or set(r) != {'color', 'closest_crayola', 'closest_css3', 'closest_css4'}:
                raise ValueError('Unreviewed source colour schema')
            for v in r.values():
                rgb8(v)
            channels = rgb8(r['color']); aid = 'opaque-srgb8-' + digest(channels)[:24]
            cid = 'cooperhewitt-source-colour-' + digest([REPO, REVISION, path, i, digest(r)])[:24]
            colors.append({'sample_id': cid, 'source_entity_id': e['sample_id'], 'source_color_list_index': i,
                'source_color_original': r, 'source_provenance': provenance(text, node, ['colors', i]),
                'source_field_provenance': [dict(provenance(text, n, ['colors', i, key]), field_name_original=key) for key, n in node.children.items()],
                'own_observed_rgb8': channels, 'own_rgb_value_id': aid, 'source_nearest_named_colors_are_separate_fields': True,
                'nearest_color_method_independently_verified': False, 'palette_area_weights_or_harmony_rank_inferred': False, 'human_preference_vote': False})
            if aid not in old_rgb:
                if aid not in aliases:
                    aliases[aid] = {'rgb_value_id': aid, 'rgb8': channels, 'hex_lowercase': r['color'].lower(),
                        'source_color_observation_ids': [], 'exact_prior_value_refs': prior_rgb.get(tuple(channels), []),
                        'equality_scope': 'Opaque numeric 8-bit sRGB only; source role/licence, nearest-label values, image pixels, palette meaning and aesthetic preference are not equated.'}
                aliases[aid]['source_color_observation_ids'].append(cid)
    rgb_links = []
    for c in colors:
        aid = c['own_rgb_value_id']; prior = aid in old_rgb
        ref = old_rgb[aid][1] if prior else record_ref(mf, 'rgb-aliases.jsonl', aliases[aid], 'rgb_value_id')
        rgb_links.append({'source_colour_observation_id': c['sample_id'], 'rgb_value_id': aid, 'rgb_record_ref': ref,
            'reused_frozen_museum_rgb': prior, 'source_role_or_nearest_label_equated': False, 'previous_observation_list_rewritten': False})
    new_ids = {e['sample_id'] for e in entities}
    for old, ref in old_links:
        for field, kind, sid_field in [('selected_person_entity_id', 'people', 'person_id'), ('selected_role_entity_id', 'roles', 'role_id')]:
            target = entity_index.get((kind, old['source_participant_original'][sid_field]))
            if old[field] is None and (old['relationship_id'], field) not in resolved and target and target[0]['sample_id'] in new_ids:
                endpoint_deltas.append(endpoint_resolution(old, ref, field, *target))
    base_mf, _, base_groups = parents[0]; license_record = base_groups['license-context.jsonl'][0]
    license_ref = {'source_manifest': base_mf, 'path': str(Path(base_mf).parent / 'license-context.jsonl'),
        'record_sha256': digest(license_record), 'metadata_data_license': 'CC0-1.0', 'image_bytes_rights_reestablished': False,
        'held_fields_promoted_into_knowledge': False}
    counts = {'new_source_entities': len(entities), 'new_selected_metadata_fields': sum(len(e['selected_metadata_original']) for e in entities),
        'new_object_metadata_records': sum(e['source_entity_kind'] == 'objects' for e in entities),
        'new_person_profiles': sum(e['source_entity_kind'] == 'people' for e in entities),
        'new_role_definitions': sum(e['source_entity_kind'] == 'roles' for e in entities),
        'new_type_definitions': sum(e['source_entity_kind'] == 'types' for e in entities),
        'new_object_types_original_counts': dict(collections.Counter(e['selected_metadata_original']['type'] for e in entities if e['source_entity_kind'] == 'objects')),
        'new_unique_original_knowledge_samples': len(knowledge), 'new_original_knowledge_occurrences': len(occurrences),
        'reused_prior_knowledge_occurrences': sum(k['reused_frozen_knowledge'] for k in knowledge_links),
        'provenance_only_field_scope_holds': len(holds), 'new_literal_topic_hits': len(hits),
        'new_object_type_relationships': len(types), 'new_participant_relationships': len(links),
        'new_endpoint_references_resolving_frozen_relationships': len(endpoint_deltas),
        'new_image_variant_locators': len(images), 'publisher_image_ids_referenced': len({r['source_locator_original']['image_id'] for r in images}),
        'new_source_own_colour_observations': len(colors), 'new_museum_rgb_value_records': len(aliases),
        'own_colour_observations_reusing_museum_rgb': sum(r['reused_frozen_museum_rgb'] for r in rgb_links),
        'source_nearest_name_value_fields': len(colors) * 3, 'exact_prior_external_own_rgb_value_refs': sum(len(r['exact_prior_value_refs']) for r in aliases.values()),
        'new_publisher_counter_fields': len(counters)}
    m = {'state': 'fixed_cc0_design_metadata_increment_with_frozen_reuse_source_types_and_field_scope_holds', 'source_repo': REPO,
        'source_revision': REVISION, 'license': 'CC0-1.0', 'attribution': 'Cooper Hewitt, Smithsonian Design Museum',
        'plan': str(plan_path.relative_to(ROOT)), 'parent_manifest': p['parent_manifest'], 'input_fingerprint': fp, 'sources': p['files'],
        'counts': counts, 'publisher_scale_claims': parents[0][1]['publisher_scale_claims'],
        'historical_artifact_family_prefix_is_not_source_type_classification': p['historical_artifact_family_prefix_is_not_source_type_classification'],
        'new_source_candidates': 0, 'new_download_bytes': 0, 'new_original_images_archived': 0, 'new_independent_designs': 0,
        'new_human_preference_votes': 0, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': parents[0][1]['limitations'] + [
            'Only novel fixed source entities, exact original text occurrences and relationship/reference deltas are added. Frozen entities, text, RGB and prior participant endpoints are never overwritten or regenerated.',
            'Object type classification is the exact original source types ID/name join. The historical artifact folder prefix does not make Greeting card or booklet records posters; per-type counts remain separate. Publisher iterations and reproduced earlier projects do not become acquired independent designs.',
            'Explicit externally attributed source fields with unestablished passage rights stay provenance-only holds. Their exact value is hashed and retained in the ignored source cache without copying the held text into training knowledge.']}
    groups = {'entity-metadata': entities, 'original-knowledge': list(knowledge.values()), 'knowledge-occurrences': occurrences,
        'knowledge-value-links': knowledge_links, 'field-scope-holds': holds, 'object-type-links': types, 'participant-links': links,
        'participant-endpoint-deltas': endpoint_deltas, 'image-locators': images, 'source-colours': colors,
        'rgb-aliases': list(aliases.values()), 'rgb-value-links': rgb_links, 'publisher-counters': counters,
        'source-documents': docs, 'topic-index': hits, 'license-context-ref': [license_ref]}
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in rows).encode() for name, rows in groups.items()}
    if any(len(b) > 2 * 1024**2 for b in files.values()):
        raise ValueError('Museum increment needs reviewed bounded partitions')
    m['outputs'] = [{'path': n, 'bytes': len(b), 'sha256': sha(b)} for n, b in files.items()]
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
        raise RuntimeError('Cloud disk reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.' + output.name + '-', dir=output.parent) as folder:
        temporary = Path(folder) / 'verified'; temporary.mkdir()
        for name, raw in files.items():
            (temporary / name).write_bytes(raw)
        temporary.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
