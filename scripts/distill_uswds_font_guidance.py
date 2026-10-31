#!/usr/bin/env python3
"""Original CC0 font-role/weight prose and inert template-to-frozen-metadata relationships."""
import argparse
import collections
import fcntl
import json
import re
import shutil
import tempfile
from pathlib import Path

from collect_rico_train_metadata import checked
from distill_govuk_guidance import topics
from distill_rico_annotation_metadata import digest, encode, sha
from distill_uswds_font_metadata import frozen
from distill_uswds_layout_grid import headings, heading_context
from uswds_font_guidance_evidence import checked_slice, literal_group, original_paragraph

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-uswds-font-guidance-plan.json'
SCRIPTS = ['distill_uswds_font_guidance.py', 'uswds_font_guidance_evidence.py', 'distill_uswds_layout_grid.py',
    'distill_uswds_type_spacing.py', 'distill_uswds_font_metadata.py', 'collect_rico_train_metadata.py',
    'distill_govuk_guidance.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def record_ref(mf, file, row):
    return {'source_manifest': mf, 'path': str(Path(mf).parent / file), 'record_id': row['sample_id'], 'record_sha256': digest(row)}


def checked_manifest(path, expected):
    if sha(path.read_bytes()) != expected:
        raise ValueError('Frozen source/metadata/knowledge manifest differs')
    m, groups = frozen(path)
    if (m['source_repo'], m['source_revision'], m['license']) != ('uswds/uswds-site', 'af13d80f071c3d897bee422f51954d9d7d156474', 'CC0-1.0'):
        raise ValueError('Frozen documentation identity/CC0 differs')
    if {x.name for x in path.parent.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
        raise ValueError('Unexpected frozen metadata output files')
    for name, h in m['input_fingerprint']['scripts'].items():
        if Path(name).name != name or sha((ROOT / 'scripts' / name).read_bytes()) != h:
            raise ValueError('Frozen earlier source adapter/helper differs')
    if sha((ROOT / m['plan']).read_bytes()) != m['input_fingerprint']['plan_sha256']:
        raise ValueError('Frozen earlier metadata selection plan differs')
    return m, groups


def build(output):
    output = output.resolve(); p = json.loads(PLAN.read_text())
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (
            'uswds/uswds-site', 'af13d80f071c3d897bee422f51954d9d7d156474', 'CC0-1.0', 0):
        raise ValueError('Unreviewed fixed source scope/grant or offline boundary')
    selection_path = ROOT / p['selection']; selection = json.loads(selection_path.read_text())
    if sha(selection_path.read_bytes()) != p['selection_sha256']:
        raise ValueError('Reviewed original prose/template selection differs')
    grant = p['license_scope_evidence']; raw = (ROOT / grant['cache'] / grant['git_blob_sha']).read_bytes(); checked(raw, grant['git_blob_sha'], grant['bytes'])
    if sha(raw) != grant['sha256'] or b'waive copyright and related rights in the work\nworldwide through the CC0' not in raw:
        raise ValueError('Explicit documentation grant differs; font files remain separately licensed')
    source = {}
    for path, e in p['files'].items():
        raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
        if sha(raw) != e['sha256']:
            raise ValueError('Fixed original font documentation SHA differs')
        source[path] = raw.decode()
    parent_path = ROOT / p['font_metadata_parent_manifest']; pm, pg = checked_manifest(parent_path, p['font_metadata_parent_manifest_sha256'])
    oldplan = json.loads((ROOT / pm['plan']).read_text())
    for e in pm['sources'].values():
        raw = (ROOT / oldplan['cache'] / e['git_blob_sha']).read_bytes(); checked(raw, e['git_blob_sha'], e['bytes'])
        if sha(raw) != e['sha256']:
            raise ValueError('Old raw metadata source differs')
    priors = {}
    for path, h in p['prior_guidance_manifests'].items():
        _, groups = checked_manifest(ROOT / path, h)
        for row in groups['guidance-knowledge.jsonl']:
            key = row['exact_text_sha256']
            if key in priors:
                raise ValueError('Repeated immutable prior guidance text identity')
            priors[key] = record_ref(path, 'guidance-knowledge.jsonl', row)
    fp = {'plan_sha256': sha(PLAN.read_bytes()), 'selection_sha256': p['selection_sha256'],
        'font_metadata_parent_manifest_sha256': p['font_metadata_parent_manifest_sha256'], 'prior_guidance_manifests': p['prior_guidance_manifests'],
        'source_file_sha256': {path: e['sha256'] for path, e in p['files'].items()}, 'grant_sha256': grant['sha256'],
        'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json')
        if old['input_fingerprint'] != fp or {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Changed inputs need a new version; preserve accepted output')
        print(json.dumps({'state': 'unchanged_after_original_source_parent_scripts_and_output_sha_verification', 'counts': old['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT)); knowledge = []; occurrences = []; fragments = []; links = []; exclusions = []; topic_rows = []
    for selected in selection['paragraphs']:
        path = selected['source_path']; text = source[path]; original = original_paragraph(text, selected); h = sha(original.encode())
        kr = priors.get(h)
        if kr is None:
            row = {'sample_id': 'uswds-original-font-guidance-' + digest([p['repo'], p['revision'], h])[:24],
                'decoded_source_text_original': original, 'exact_text_sha256': h, 'license': 'CC0-1.0',
                'original_text_rewritten': False, 'template_instructions_executed': False, 'universal_aesthetic_rule': False,
                'source_statement_independently_measured_or_font_license_inferred': False}
            knowledge.append(row); kr = record_ref(mf, 'guidance-knowledge.jsonl', row); priors[h] = kr
        context = heading_context(headings(text), selected['source_span']['unicode_start'])
        row = {'sample_id': 'uswds-font-guidance-occurrence-' + digest([path, p['files'][path]['sha256'], selected['source_span']])[:24],
            'source_repo': p['repo'], 'source_revision': p['revision'], 'source_path': path, 'source_file_sha256': p['files'][path]['sha256'],
            'source_span': selected['source_span'], 'source_prose_kind': selected['kind'], 'original_heading_context': context,
            'knowledge_sample_ref': kr, 'source_markdown_and_template_expressions_are_inert_original_text': True,
            'native_font_or_runtime_configuration_verified': False}
        occurrences.append(row)
    seen_symbols = set(); seen_targets = set()
    for selected in selection['inert_source_table_fragments']:
        path = selected['source_path']; targets, assignment = literal_group(source[path], selected, pg['source-metadata.jsonl'])
        symbol = selected['symbolic_group_expression_original']
        if symbol in seen_symbols:
            raise ValueError('Repeated source table group selection')
        seen_symbols.add(symbol)
        row = {'sample_id': 'uswds-font-template-scope-' + digest([path, p['files'][path]['sha256'], selected])[:24],
            'source_repo': p['repo'], 'source_revision': p['revision'], 'source_path': path, 'source_file_sha256': p['files'][path]['sha256'],
            'source_table_span': selected['source_table_span'], 'loop_lexeme_original': selected['loop_lexeme_original'], 'loop_span': selected['loop_span'], **assignment,
            'symbolic_group_expression_original': symbol, 'target_source_metadata_path': selected['source_metadata_path'],
            'target_source_group_path_original': selected['source_metadata_group_path_original'],
            'source_original_heading_context': heading_context(headings(source[path]), selected['source_table_span']['unicode_start']),
            'template_rendered_or_source_runtime_values_inferred': False, 'native_font_or_external_file_license_inferred': False}
        fragments.append(row); fr = record_ref(mf, 'literal-template-scope.jsonl', row)
        for target in targets:
            if target['sample_id'] in seen_targets:
                raise ValueError('Do not count or associate an old metadata row twice')
            seen_targets.add(target['sample_id']); tr = record_ref(p['font_metadata_parent_manifest'], 'source-metadata.jsonl', target)
            links.append({'sample_id': 'uswds-font-document-group-link-' + digest([fr, tr])[:24], 'literal_source_table_scope_ref': fr,
                'old_source_metadata_row_ref': tr, 'source_metadata_group_path_original': target['source_group_path'],
                'association_type': 'literal_template_source_array_group_to_frozen_original_metadata_only',
                'runtime_settings_or_font_files_available': False, 'source_token_or_prose_alias_names_rewritten': False,
                'new_font_token_metadata_row': False})
    for selected in selection['excluded_source_scopes']:
        checked_slice(source[selected['source_path']], selected['source_span']); exclusions.append({**selected, 'source_scope_executed_or_rendered': False})
    for row in knowledge:
        for topic, label, pattern in topics():
            matches = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()} for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if matches:
                topic_rows.append({'sample_id': 'uswds-font-guidance-topic-' + digest([row['sample_id'], topic, matches])[:24],
                    'knowledge_sample_ref': record_ref(mf, 'guidance-knowledge.jsonl', row), 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_original_matches': matches, 'semantic_quality_or_human_preference_inferred': False})
    counts = {'new_unique_original_guidance_samples': len(knowledge), 'new_original_prose_occurrences': len(occurrences),
        'new_literal_template_source_fragments': len(fragments), 'existing_font_metadata_row_refs': len(links),
        'new_literal_topic_hits': len(topic_rows), 'excluded_source_scope_records': len(exclusions), 'new_font_metadata_rows': 0}
    if (len(occurrences), len(fragments), len(links)) != (14, 5, 37):
        raise ValueError('Reviewed prose and original group association scope differs')
    groups = {'guidance-knowledge': knowledge, 'guidance-occurrences': occurrences, 'literal-template-scope': fragments,
        'existing-metadata-group-links': links, 'excluded-source-scopes': exclusions, 'topic-index': topic_rows}
    files = {name + '.jsonl': ''.join(encode(row) + '\n' for row in rows).encode() for name, rows in groups.items()}
    for name in ('SOURCE_LICENSE.md', 'ATTRIBUTION.txt'):
        files[name] = (parent_path.parent / name).read_bytes()
    m = {'state': 'original_cc0_font_family_weight_prose_and_literal_metadata_group_refs_prepared', 'source_repo': p['repo'], 'source_revision': p['revision'],
        'license': 'CC0-1.0', 'attribution': pm['attribution'], 'plan': str(PLAN.relative_to(ROOT)), 'input_fingerprint': fp, 'counts': counts,
        'source_text_bytes_reused': sum(e['bytes'] for e in p['files'].values()), 'new_source_download_bytes': 0, 'new_source_candidates': 0,
        'new_original_images_archived': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'formal_font_profiles_promoted': False, 'template_or_font_installation_instructions_executed': False, 'model_training': 'not_performed',
        'limitations': ['Only the fourteen reviewed original prose/lead spans are guidance samples; every source heading/UTF8 span and literal link/code expression stays original and inert.',
            'Five source dynamic tables link to thirty-seven existing native metadata array rows; no table is rendered, token default executed or font/JS/CSS installed.',
            'Prose alternate and original token alt are not silently equated or rewritten. First/Then order, unused-type false condition and original 2-4 projects/nine system-token guidance remain source-attributed.',
            'The original CC0 documentation grant does not license external font files/services, imply government endorsement, certify independent font metrics or prove visual training readiness.',
            'Old metadata rows and guidance remain immutable hash-bound references; no new native fonts, images, source candidates, raw archive cursors, human votes or student-model weights.'],
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, indent=2) + '\n').encode(); size = sum(map(len, files.values()))
    if size > p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free < p['minimum_free_bytes'] + size:
        raise ValueError('Guidance payload or cloud reserve reached')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.' + output.name + '-', dir=output.parent) as folder:
        temp = Path(folder) / 'verified'; temp.mkdir()
        for name, raw in files.items():
            (temp / name).write_bytes(raw)
        temp.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.output)
