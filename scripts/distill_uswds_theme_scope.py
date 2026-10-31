#!/usr/bin/env python3
"""Add original theme guidance and a separate documented-scope evidence overlay."""
import argparse
import collections
import contextlib
import fcntl
import io
import json
import re
import shutil
from pathlib import Path

from collect_rico_train_metadata import checked
from distill_uswds_colours import build as verify_parent
from distill_uswds_font_metadata import frozen
from distill_uswds_type_spacing import span
from distill_govuk_guidance import topics
from distill_rico_annotation_metadata import digest, encode, sha

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-uswds-theme-scope-overlay-plan.json'
SELECTION = ROOT / 'intake/discovery/20261031-uswds-theme-guidance-spans.json'
PATH = 'pages/design-tokens/color/theme-tokens.md'
SCRIPTS = ['distill_uswds_theme_scope.py', 'distill_uswds_colours.py',
           'distill_uswds_font_metadata.py', 'distill_uswds_type_spacing.py',
           'distill_govuk_guidance.py', 'distill_rico_annotation_metadata.py',
           'collect_rico_train_metadata.py', 'prepare_distillation.py']


def proportional_context(text):
    required = ('**Primary**, **secondary**, and **accent**', '60/30/10',
                'Note that these proportions are for non-base colors.',
                'the neutral base text color will be the predominant tone on your site.')
    if not all(s in text for s in required):
        raise ValueError('Proportion statement lacks its original applicability or exception')


def system_target(row, candidates):
    original = row['source_record_original']
    if row['source_group_path'] != ['theme'] or type(original.get('default')) is not str:
        raise ValueError('Only original theme string defaults have this scope evidence')
    targets = [r for r in candidates if len(r['source_group_path']) == 2
               and r['source_group_path'][0] == 'system'
               and r['source_record_original']['token'] == original['default']
               and 'value' in r['source_record_original']]
    if len(targets) != 1:
        raise ValueError('Documented system reference must identify one original definition')
    return targets[0]


def inputs():
    p = json.loads(PLAN.read_text()); selection = json.loads(SELECTION.read_text())
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (
            'uswds/uswds-site', 'af13d80f071c3d897bee422f51954d9d7d156474', 'CC0-1.0', 0):
        raise ValueError('Fixed original source identity, grant or offline scope differs')
    if p['parent_manifest'] != 'catalog/distilled/uswds/colour-metadata-001/manifest.json':
        raise ValueError('Unreviewed parent source context')
    if set(p['files']) != {PATH} or (p['files'][PATH]['git_blob_sha'], p['files'][PATH]['bytes']) != (
            '97b28a236e2b63feea6acc254a2df4e445f467e3', 10427):
        raise ValueError('Fixed theme text allowlist differs')
    if (selection['repo'], selection['revision'], selection['data_license']) != (
            p['repo'], p['revision'], p['data_license']):
        raise ValueError('Selected source scope differs')
    parent = ROOT / p['parent_manifest']
    with contextlib.redirect_stdout(io.StringIO()):
        verify_parent(parent.parent)
    pm, pg = frozen(parent)
    entry = p['files'][PATH]; raw = (ROOT / p['cache'] / entry['git_blob_sha']).read_bytes()
    checked(raw, entry['git_blob_sha'], entry['bytes'])
    if sha(raw) != entry['sha256']:
        raise ValueError('Original source SHA differs')
    return p, parent, pm, pg, raw.decode(), selection


def build(output):
    p, parent, pm, pg, text, selection = inputs()
    fp = {'plan_sha256': sha(PLAN.read_bytes()), 'selection_sha256': sha(SELECTION.read_bytes()),
          'parent_manifest_sha256': sha(parent.read_bytes()),
          'source_text_sha256': sha(text.encode()),
          'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json')
        if old['input_fingerprint'] != fp:
            raise ValueError('Changed source evidence requires a new output version')
        if {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Frozen output file set differs')
        print(json.dumps({'state': 'unchanged_after_source_parent_script_and_output_sha_verification', 'counts': old['counts']}))
        return
    context_id = 'uswds-theme-context-' + digest([p['repo'], p['revision'], sha(SELECTION.read_bytes())])[:24]
    prior_knowledge = {r['sample_id']: r for r in pg['guidance-knowledge.jsonl']}
    knowledge = {}; occurrences = []; hits = []; seen = set()
    for s in selection['source_spans']:
        a, b = s['start'], s['end']; original = text[a:b]
        if s['source_path'] != PATH or not 0 <= a < b <= len(text) or (a, b) in seen or sha(original.encode()) != s['exact_source_sha256']:
            raise ValueError('Original guidance locator differs or repeats')
        seen.add((a, b))
        if s['kind'] == 'original_non_base_proportion_condition':
            proportional_context(original)
        sid = 'uswds-colour-original-knowledge-' + digest([p['repo'], p['revision'], sha(original.encode())])[:24]
        oid = 'uswds-colour-guidance-occurrence-' + digest([p['repo'], p['revision'], PATH, a, b, sha(original.encode())])[:24]
        occurrences.append({'occurrence_id': oid, 'knowledge_sample_id': sid, 'source_path': PATH,
                            'source_kind': s['kind'], 'source_span': span(text, a, b), 'source_context_id': context_id})
        if sid in prior_knowledge:
            raise ValueError('Already materialized text must be referenced without new sample counting')
        if sid not in knowledge:
            knowledge[sid] = {'sample_id': sid, 'text_original': original, 'exact_text_sha256': sha(original.encode()),
                              'source_occurrence_ids': [], 'source_context_id': context_id,
                              'knowledge_kind': 'original_attributed_publisher_statement_or_claim',
                              'universal_aesthetic_rule': False, 'independently_verified_accessibility_or_aesthetic_claim': False,
                              'source_instructions_or_templates_executed': False, 'human_preference_vote': False}
            for topic, label, pattern in topics():
                matches = [{'unicode_start': m.start(), 'unicode_end': m.end(), 'exact_match_original': m.group()}
                           for m in re.finditer(pattern, original, re.I)]
                if matches:
                    hits.append({'sample_id': sid, 'topic': topic, 'label': label, 'rule_regex': pattern,
                                 'literal_source_matches': matches, 'classification_is_independently_verified_semantics': False})
        knowledge[sid]['source_occurrence_ids'].append(oid)
    scope = [r['occurrence_id'] for r in occurrences if r['source_kind'] == 'original_theme_system_scope'
             and 'Each theme token is drawn from a [system color]' in knowledge[r['knowledge_sample_id']]['text_original']]
    if len(scope) != 1 or len(occurrences) != 6:
        raise ValueError('Expected complete reviewed theme source context')
    rows = {r['sample_id']: r for r in pg['source-colours.jsonl']}
    overlays = []
    for link in pg['default-source-links.jsonl']:
        row = rows[link['source_sample_id']]
        if row['source_group_path'] != ['theme']:
            continue
        candidates = [rows[sid] for sid in link['all_exact_name_value_definition_candidate_ids']]
        target = system_target(row, candidates); original = row['source_record_original']; own = 'value' in original
        overlays.append({'overlay_id': 'uswds-theme-scope-evidence-' + digest([
            row['sample_id'], digest(link), scope, target['sample_id']])[:24],
            'source_sample_id': row['sample_id'], 'source_record_sha256': digest(row),
            'parent_default_link_ref': {'path': str((parent.parent / 'default-source-links.jsonl').relative_to(ROOT)),
                                        'source_sample_id': row['sample_id'], 'record_sha256': digest(link)},
            'default_token_name_original': original['default'], 'documented_target_scope': 'system',
            'target_source_ref': {'path': str((parent.parent / 'source-colours.jsonl').relative_to(ROOT)),
                                  'sample_id': target['sample_id'], 'record_sha256': digest(target)},
            'documented_scope_evidence_occurrence_ids': scope,
            'relation_kind': 'documented_theme_system_source_reference_only',
            'source_has_own_value': own, 'own_value_original': original.get('value'),
            'own_value_matches_documented_target_literal': original['value'] == target['source_record_original']['value'] if own else None,
            'all_parent_cross_scope_candidates_retained': True, 'source_values_rewritten': False,
            'runtime_resolution_or_precedence_verified': False, 'new_colour_value': False, 'human_preference_vote': False})
    if len(overlays) != 30 or len({r['source_sample_id'] for r in overlays}) != 30:
        raise ValueError('Theme reference coverage differs')
    context = {'context_id': context_id, 'source_path': PATH, 'source_git_blob_sha': p['files'][PATH]['git_blob_sha'],
               'source_sha256': sha(text.encode()), 'title_original': re.search(r'(?m)^title: (.*)$', text)[1],
               'published_page_url': 'https://designsystem.digital.gov' + re.search(r'(?m)^permalink: (.*)$', text)[1],
               'parent_manifest': p['parent_manifest'], 'guidance_occurrence_ids': [r['occurrence_id'] for r in occurrences],
               'theme_system_scope_evidence_occurrence_ids': scope, 'parent_colour_records_and_rgb_aliases_frozen': True,
               'basic_default_scope_established': False, 'runtime_or_rendered_output_verified': False}
    counts = {'new_documented_theme_source_scope_relationships': len(overlays), 'new_original_guidance_samples': len(knowledge),
              'selected_guidance_occurrences': len(occurrences), 'literal_topic_hit_records': len(hits),
              'theme_rows_with_own_value_and_default_preserved': sum(r['source_has_own_value'] for r in overlays),
              'theme_references_with_multiple_parent_scope_values': sum(len(r['distinct_cross_scope_candidate_values_original']) > 1
                   for r in pg['default-source-links.jsonl'] if rows[r['source_sample_id']]['source_group_path'] == ['theme']),
              'new_colour_rows': 0, 'new_rgb_values': 0, 'new_human_preference_votes': 0}
    manifest = {'state': 'documented_theme_scope_overlay_and_conditional_original_guidance_prepared_offline',
                'source_repo': p['repo'], 'source_revision': p['revision'], 'license': pm['license'], 'attribution': pm['attribution'],
                'plan': str(PLAN.relative_to(ROOT)), 'selection': str(SELECTION.relative_to(ROOT)), 'parent_manifest': p['parent_manifest'],
                'input_fingerprint': fp, 'sources': p['files'], 'counts': counts, 'new_download_bytes': 0, 'new_source_candidates': 0,
                'new_independent_designs': 0, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
                'limitations': ['Original non-base proportion, neutral-base exception, optional grades and false settings are retained in complete original paragraphs; source claims are not universal rules or independently certified.',
                    'Thirty theme defaults receive separate source-reference evidence. Frozen parent candidates, gray-90 scope differences, own values/defaults, RGB aliases and state/basic relationships remain unchanged.',
                    'This documentary scope does not verify Sass/runtime resolution, precedence, rendering, native font/image rights or human preference votes. No source instructions or templates are executed.']}
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in records).encode() for name, records in [
        ('guidance-knowledge', list(knowledge.values())), ('guidance-occurrences', occurrences),
        ('theme-scope-overlay', overlays), ('guidance-context', [context]), ('topic-index', hits)]}
    for name in ['SOURCE_LICENSE.md', 'ATTRIBUTION.txt']:
        files[name] = (parent.parent / name).read_bytes()
    if any(len(b) > 2 * 1024**2 for b in files.values()):
        raise ValueError('Metadata part exceeds its bound')
    manifest['outputs'] = [{'path': n, 'bytes': len(b), 'sha256': sha(b)} for n, b in files.items()]
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
        raise RuntimeError('Cloud disk reserve reached')
    output.mkdir(parents=True)
    for name, raw in files.items():
        (output / name).write_bytes(raw)
    print(json.dumps({'state': manifest['state'], 'counts': counts}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', required=True, type=Path); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.output)
