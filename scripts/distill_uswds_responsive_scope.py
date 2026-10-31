#!/usr/bin/env python3
"""Preserve documentary responsive scope and link existing spacing records without runtime claims."""
import argparse
import contextlib
import fcntl
import io
import json
import re
from pathlib import Path

from collect_rico_train_metadata import checked
from distill_uswds_layout_grid import build as verify_parent
from distill_uswds_font_metadata import frozen
from distill_uswds_type_spacing import span
from distill_govuk_guidance import topics
from distill_govuk_tables import write
from distill_rico_annotation_metadata import digest, encode, sha
from uswds_responsive_evidence import evidence

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-uswds-responsive-scope-plan.json'
SELECTION = ROOT / 'intake/discovery/20261031-uswds-responsive-scope-spans.json'
PATH = '_includes/utilities/responsive-variants.html'
SCRIPTS = ['distill_uswds_responsive_scope.py', 'uswds_responsive_evidence.py', 'distill_uswds_layout_grid.py',
           'distill_uswds_font_metadata.py', 'distill_uswds_type_spacing.py', 'distill_govuk_tables.py',
           'distill_govuk_guidance.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def inputs():
    p = json.loads(PLAN.read_text()); selection = json.loads(SELECTION.read_text())
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (
            'uswds/uswds-site', 'af13d80f071c3d897bee422f51954d9d7d156474', 'CC0-1.0', 0):
        raise ValueError('Unreviewed responsive identity, data grant or offline scope')
    if (p['parent_manifest'], p['existing_spacing_manifest']) != (
            'catalog/distilled/uswds/layout-grid-001/manifest.json', 'catalog/distilled/uswds/type-spacing-001/manifest.json'):
        raise ValueError('Unreviewed frozen source parents')
    if set(p['files']) != {PATH} or (p['files'][PATH]['git_blob_sha'], p['files'][PATH]['bytes']) != (
            '5f0754db37e315cca938ff6fb3a3f724e4adb369', 4573):
        raise ValueError('Fixed responsive text allowlist differs')
    if (selection['repo'], selection['revision'], selection['data_license']) != (p['repo'], p['revision'], p['data_license']):
        raise ValueError('Selected responsive source identity differs')
    parent = ROOT / p['parent_manifest']; tokens = ROOT / p['existing_spacing_manifest']
    with contextlib.redirect_stdout(io.StringIO()):
        verify_parent(parent.parent)
    pm, pg = frozen(parent); tm, tg = frozen(tokens)
    prior_hashes = dict(pm['input_fingerprint']['prior_guidance_manifests'])
    prior_hashes[str(parent.relative_to(ROOT))] = sha(parent.read_bytes())
    prior_texts = set()
    for name, h in prior_hashes.items():
        path = ROOT / name
        if sha(path.read_bytes()) != h:
            raise ValueError('Frozen prior guidance manifest differs')
        _, groups = frozen(path)
        prior_texts.update(r['exact_text_sha256'] for r in groups['guidance-knowledge.jsonl'])
    if tm['license'] != pm['license'] or (tm['source_repo'], tm['source_revision']) != (p['repo'], p['revision']):
        raise ValueError('Existing spacing version or data grant differs')
    entry = p['files'][PATH]; raw = (ROOT / p['cache'] / entry['git_blob_sha']).read_bytes()
    checked(raw, entry['git_blob_sha'], entry['bytes'])
    if sha(raw) != entry['sha256']:
        raise ValueError('Original responsive SHA differs')
    return p, parent, pm, tokens, tg, raw.decode(), selection, prior_hashes, prior_texts


def build(output):
    p, parent, pm, tokens, tg, text, selection, prior_hashes, prior_texts = inputs()
    fp = {'plan_sha256': sha(PLAN.read_bytes()), 'selection_sha256': sha(SELECTION.read_bytes()),
          'parent_manifest_sha256': sha(parent.read_bytes()), 'spacing_manifest_sha256': sha(tokens.read_bytes()),
          'source_sha256': sha(text.encode()), 'prior_guidance_manifests': prior_hashes,
          'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json')
        if old['input_fingerprint'] != fp:
            raise ValueError('Changed source evidence requires a new output version')
        if {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Frozen responsive output file set differs')
        print(json.dumps({'state': 'unchanged_after_source_parent_script_and_output_sha_verification', 'counts': old['counts']}))
        return
    parsed = evidence(text); guard = parsed['page_utilities_guard']
    if parsed['spacing_group_paths'] != p['evidence']['documented_input_group_paths'] or ','.join(parsed['output_names_original_order']) != p['evidence']['original_output_breakpoints_literal']:
        raise ValueError('Reviewed literal source paths/list differ')
    def selected(s):
        a, b = s['start'], s['end']
        if s['source_path'] != PATH or not 0 <= a < b <= len(text) or sha(text[a:b].encode()) != s['exact_source_sha256']:
            raise ValueError('Responsive source locator differs')
        return text[a:b]
    guard_spec = selection['conditional_wrapper']; selected(guard_spec)
    if (guard_spec['start'], guard_spec['end']) != (guard['start'], guard['end']):
        raise ValueError('Original conditional wrapper differs')
    cid = 'uswds-responsive-context-' + digest([p['repo'], p['revision'], sha(SELECTION.read_bytes())])[:24]
    evidence_rows = []
    if len(selection['scope_evidence']) != 3:
        raise ValueError('Expected three reviewed source reference locators')
    for key, s in zip(parsed['source_evidence_spans'], selection['scope_evidence']):
        original = selected(s)
        if (s['start'], s['end']) != parsed['source_evidence_spans'][key]:
            raise ValueError('Documentary source reference locator differs')
        evidence_rows.append({'evidence_id': 'uswds-responsive-documentary-evidence-' + digest([p['repo'], p['revision'], key, sha(original.encode())])[:24],
            'evidence_kind': key, 'text_original': original, 'source_span': span(text, s['start'], s['end']),
            'source_context_id': cid, 'source_directive_evaluated': False})
    if len(evidence_rows) != 3:
        raise ValueError('Expected three fixed source reference fragments')
    knowledge = []; occurrences = []; hits = []
    for i, s in enumerate(selection['source_spans']):
        original = selected(s); h = sha(original.encode()); conditional = i == 2
        if h in prior_texts or conditional != (guard['opening_end'] <= s['start'] < s['end'] < guard['end']):
            raise ValueError('Old prose repetition or lost original guard scope')
        sid = 'uswds-layout-original-knowledge-' + digest([p['repo'], p['revision'], h])[:24]
        oid = 'uswds-responsive-source-occurrence-' + digest([p['repo'], p['revision'], PATH, s['start'], s['end'], h])[:24]
        occurrences.append({'occurrence_id': oid, 'knowledge_sample_id': sid, 'source_path': PATH, 'source_kind': s['kind'],
            'source_span': span(text, s['start'], s['end']), 'source_context_id': cid,
            'original_conditional_guard': {'condition_original': guard['condition_original'],
                'opening_source_span': span(text, guard['start'], guard['opening_end']),
                'wrapper_source_span': span(text, guard['start'], guard['end'])} if conditional else None,
            'condition_evaluated': False})
        knowledge.append({'sample_id': sid, 'text_original': original, 'exact_text_sha256': h,
            'source_occurrence_ids': [oid], 'source_context_id': cid,
            'knowledge_kind': 'original_attributed_responsive_configuration_guidance',
            'source_text_or_markup_rewritten': False, 'source_instructions_templates_or_css_executed': False,
            'runtime_or_visual_behavior_verified': False, 'universal_layout_rule': False, 'human_preference_vote': False})
        for topic, label, pattern in topics():
            matches = [{'unicode_start': m.start(), 'unicode_end': m.end(), 'exact_match_original': m.group()}
                       for m in re.finditer(pattern, original, re.I)]
            if matches:
                hits.append({'sample_id': sid, 'topic': topic, 'label': label, 'rule_regex': pattern,
                             'literal_source_matches': matches, 'classification_is_independently_verified_semantics': False})
    if len(knowledge) != 3 or len({r['sample_id'] for r in knowledge}) != 3:
        raise ValueError('Repeated original responsive prose')
    rows = [r for r in tg['token-samples.jsonl'] if r['source_path'] == '_data/tokens/spacing.yml'
            and r['source_group_path'] in parsed['spacing_group_paths']]
    links = []; seen = set()
    for row in rows:
        original = row['source_record_original']; name = original['token']; width = original['value']
        if type(name) is not str or type(width) is not str or name in seen:
            raise ValueError('Unreviewed typed documentary target or duplicate name')
        seen.add(name); position = parsed['output_names_original_order'].index(name) if name in parsed['output_names_original_order'] else None
        links.append({'relation_id': 'uswds-responsive-spacing-reference-' + digest([p['repo'], p['revision'], row['sample_id'], [r['evidence_id'] for r in evidence_rows]])[:24],
            'relation_kind': 'documentary_group_reference_and_original_literal_list_membership_only',
            'target_record_ref': {'path': str((tokens.parent / 'token-samples.jsonl').relative_to(ROOT)),
                                  'sample_id': row['sample_id'], 'record_sha256': digest(row)},
            'source_token_original': name, 'source_width_original': width, 'source_group_path_original': row['source_group_path'],
            'source_token_lexeme': next(f['source_lexeme'] for f in row['source_fields'] if f['name'] == 'token'),
            'source_width_lexeme': next(f['source_lexeme'] for f in row['source_fields'] if f['name'] == 'value'),
            'literal_output_list_member': position is not None, 'literal_list_member_position': position,
            'documentary_scope_evidence_ids': [r['evidence_id'] for r in evidence_rows],
            'actual_runtime_enabled': None, 'actual_rendered_width_verified': False, 'source_values_rewritten': False,
            'old_spacing_row_regenerated': False, 'new_width_value': False, 'human_preference_vote': False})
    if len(links) != 9 or sum(r['literal_output_list_member'] for r in links) != 3:
        raise ValueError('Documentary spacing scope coverage differs')
    exclusions = []
    for s in selection['dynamic_table_exclusions'] + selection['source_code_example_exclusions']:
        selected(s); exclusions.append({'source_path': PATH, 'source_kind': s['kind'], 'source_span': span(text, s['start'], s['end']),
                                       'rendered_or_executed': False})
    counts = {'new_original_guidance_samples': len(knowledge), 'selected_source_prose_occurrences': len(occurrences),
              'documentary_scope_evidence_fragments': len(evidence_rows), 'existing_spacing_reference_relationships': len(links),
              'original_literal_output_list_members': 3, 'conditional_original_guidance_paragraphs': 1,
              'unrendered_dynamic_table_locators': len(selection['dynamic_table_exclusions']),
              'unexecuted_illustrative_code_locators': len(selection['source_code_example_exclusions']),
              'literal_topic_hit_records': len(hits), 'new_spacing_rows': 0, 'new_width_values': 0}
    context = {'context_id': cid, 'source_path': PATH, 'source_git_blob_sha': p['files'][PATH]['git_blob_sha'],
        'source_sha256': sha(text.encode()), 'original_source_heading': 'Responsive variants',
        'source_scope': 'Original shared documentation partial; page.utilities guards the final guidance. Source list membership is not actual runtime availability.',
        'evidence_ids': [r['evidence_id'] for r in evidence_rows], 'prose_occurrence_ids': [r['occurrence_id'] for r in occurrences],
        'parent_spacing_values_frozen': True, 'dynamic_tables_rendered': False, 'source_templates_or_css_executed': False}
    m = {'state': 'original_responsive_conditions_and_documentary_spacing_scope_prepared_offline',
        'source_repo': p['repo'], 'source_revision': p['revision'], 'sources': p['files'], 'license': pm['license'], 'attribution': pm['attribution'],
        'plan': str(PLAN.relative_to(ROOT)), 'selection': str(SELECTION.relative_to(ROOT)), 'parent_manifest': p['parent_manifest'],
        'existing_spacing_manifest': p['existing_spacing_manifest'], 'input_fingerprint': fp, 'counts': counts,
        'new_download_bytes': 0, 'new_source_candidates': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': ['Complete original min-width/mobile-first, availability setting and conditional utility-map-default guidance is retained without execution or universal layout claims.',
            'Nine frozen spacing records receive documentary group/literal-list references only. Original width/token lexemes are retained; membership of the three-name source list does not establish runtime enabled/disabled status.',
            'The page.utilities guard, undefined map-element defaults, two dynamic table exclusions and two unexecuted code-example locators remain explicit. No source rendering, CSS/Sass/Liquid execution, new widths, native assets, votes or model weights.']}
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in records).encode() for name, records in [
        ('guidance-knowledge', knowledge), ('guidance-occurrences', occurrences), ('scope-evidence', evidence_rows),
        ('spacing-scope-links', links), ('source-exclusions', exclusions), ('source-context', [context]), ('topic-index', hits)]}
    for name in ('SOURCE_LICENSE.md', 'ATTRIBUTION.txt'):
        files[name] = (parent.parent / name).read_bytes()
    write(output, files, m); print(json.dumps({'state': m['state'], 'counts': counts}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.output)
