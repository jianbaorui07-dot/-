#!/usr/bin/env python3
"""Independently audit original responsive paragraphs, lexical source evidence and all old-row links."""
import argparse
import ast
import hashlib
import json
import re
from pathlib import Path

from validate_uswds_layout_grid import validate as validate_parent
from validate_uswds_colours import frozen

ROOT = Path(__file__).resolve().parents[1]
PATH = '_includes/utilities/responsive-variants.html'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def span(text, a, b):
    return {'unicode_start': a, 'unicode_end': b, 'utf8_byte_start': len(text[:a].encode()),
            'utf8_byte_end': len(text[:b].encode()), 'exact_source_sha256': sha(text[a:b].encode())}


def validate(output):
    m, g = frozen(output / 'manifest.json'); fp = m['input_fingerprint']
    pp, sp, parent, tokens = (ROOT / m[k] for k in ('plan', 'selection', 'parent_manifest', 'existing_spacing_manifest'))
    assert sha(pp.read_bytes()) == fp['plan_sha256'] and sha(sp.read_bytes()) == fp['selection_sha256']
    assert sha(parent.read_bytes()) == fp['parent_manifest_sha256'] and sha(tokens.read_bytes()) == fp['spacing_manifest_sha256']
    assert validate_parent(parent.parent)['prior_exact_text_dedup_and_all_source_parent_script_license_output_sha_verified']
    pm, _ = frozen(parent); tm, tg = frozen(tokens); p = json.loads(pp.read_text()); selection = json.loads(sp.read_text())
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'uswds/uswds-site', 'af13d80f071c3d897bee422f51954d9d7d156474', 'CC0-1.0')
    assert m['sources'] == p['files'] and set(p['files']) == {PATH} and p['maximum_new_download_bytes'] == 0
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    old_texts = set()
    assert set(fp['prior_guidance_manifests']) == {f'catalog/distilled/uswds/{n}/manifest.json' for n in ('type-spacing-001', 'colour-metadata-001', 'theme-scope-001', 'layout-grid-001')}
    for name, h in fp['prior_guidance_manifests'].items():
        path = ROOT / name; assert sha(path.read_bytes()) == h; _, groups = frozen(path)
        old_texts.update(r['exact_text_sha256'] for r in groups['guidance-knowledge.jsonl'])
    entry = p['files'][PATH]; raw = (ROOT / p['cache'] / entry['git_blob_sha']).read_bytes(); text = raw.decode()
    assert len(raw) == entry['bytes'] == 4573 and sha(raw) == entry['sha256'] == fp['source_sha256']
    assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == entry['git_blob_sha']
    cid = 'uswds-responsive-context-' + digest([p['repo'], p['revision'], sha(sp.read_bytes())])[:24]
    # Independently inspect the three complete, fixed original directive fragments as data.
    tags = list(re.finditer(r'\{%[\s\S]*?%\}', text)); fragments = []
    keys = ['positive_spacing_reference', 'three_group_references', 'output_breakpoint_literal']
    expected_bodies = ['assign breakpoint = site.data.tokens.spacing.positive',
        'assign all-breakpoints = breakpoint.large | concat: breakpoint.larger | concat: breakpoint.largest',
        'assign output-breakpoints = "mobile-lg,tablet,desktop" | split: \',\'']
    for key, body, s in zip(keys, expected_bodies, selection['scope_evidence']):
        matches = [t for t in tags if ' '.join(t[0][2:-2].split()) == body]; assert len(matches) == 1
        t = matches[0]; assert (t.start(), t.end()) == (s['start'], s['end']) and s['source_path'] == PATH
        assert sha(t[0].encode()) == s['exact_source_sha256']
        fragments.append({'evidence_id': 'uswds-responsive-documentary-evidence-' + digest([p['repo'], p['revision'], key, sha(t[0].encode())])[:24],
            'evidence_kind': key, 'text_original': t[0], 'source_span': span(text, t.start(), t.end()),
            'source_context_id': cid, 'source_directive_evaluated': False})
    assert len(selection['scope_evidence']) == len(fragments) == 3 and fragments == g['scope-evidence.jsonl']
    names = expected_bodies[-1].split('"')[1].split(','); groups = [['positive', name] for name in ('large', 'larger', 'largest')]
    assert names == ['mobile-lg', 'tablet', 'desktop'] and groups == p['evidence']['documented_input_group_paths']
    guards = [t for t in tags if t[0][2:-2].strip() == 'if page.utilities']; assert len(guards) == 1
    guard = guards[0]; closing = [t for t in tags if t[0][2:-2].strip() == 'endif'][-1]
    guard_spec = selection['conditional_wrapper']
    assert guard_spec == {'source_path': PATH, 'kind': 'original_page_utilities_conditional_wrapper',
        'start': guard.start(), 'end': closing.end(), 'exact_source_sha256': sha(text[guard.start():closing.end()].encode())}
    inside_tags = [t[0][2:-2].strip() for t in tags if guard.start() <= t.start() < closing.end()]
    assert sum(s.startswith('if ') for s in inside_tags) == inside_tags.count('endif') == 2
    paragraphs = [r for r in re.finditer(r'<p\b([^>]*)>([\s\S]*?)</p>', text) if 'utility-text' in r[1]]
    assert len(paragraphs) == len(selection['source_spans']) == 3
    kinds = ['original_mobile_first_minimum_width_condition', 'original_available_breakpoint_configuration', 'original_conditional_utility_map_defaults']
    knowledge = []; occurrences = []
    for i, (paragraph, s) in enumerate(zip(paragraphs, selection['source_spans'])):
        a, b = paragraph.start(2), paragraph.end(2); content = paragraph[2]; h = sha(content.encode()); assert h not in old_texts
        assert s == {'source_path': PATH, 'kind': kinds[i], 'start': a, 'end': b, 'exact_source_sha256': h}
        sid = 'uswds-layout-original-knowledge-' + digest([p['repo'], p['revision'], h])[:24]
        oid = 'uswds-responsive-source-occurrence-' + digest([p['repo'], p['revision'], PATH, a, b, h])[:24]
        conditional = None
        if i == 2:
            assert guard.end() < a < b < closing.start() and 'undefined map elements will keep their default values.' in content
            conditional = {'condition_original': 'page.utilities', 'opening_source_span': span(text, guard.start(), guard.end()),
                           'wrapper_source_span': span(text, guard.start(), closing.end())}
        else:
            assert b < guard.start()
        occurrences.append({'occurrence_id': oid, 'knowledge_sample_id': sid, 'source_path': PATH, 'source_kind': kinds[i],
            'source_span': span(text, a, b), 'source_context_id': cid, 'original_conditional_guard': conditional, 'condition_evaluated': False})
        knowledge.append({'sample_id': sid, 'text_original': content, 'exact_text_sha256': h, 'source_occurrence_ids': [oid],
            'source_context_id': cid, 'knowledge_kind': 'original_attributed_responsive_configuration_guidance',
            'source_text_or_markup_rewritten': False, 'source_instructions_templates_or_css_executed': False,
            'runtime_or_visual_behavior_verified': False, 'universal_layout_rule': False, 'human_preference_vote': False})
    assert occurrences == g['guidance-occurrences.jsonl'] and knowledge == g['guidance-knowledge.jsonl']
    assert len({r['sample_id'] for r in knowledge}) == 3 and 'breakpoint and higher' in knowledge[0]['text_original']
    old_rows = [r for r in tg['token-samples.jsonl'] if r['source_path'] == '_data/tokens/spacing.yml' and r['source_group_path'] in groups]
    links = []
    for row in old_rows:
        d = row['source_record_original']; token, width = d['token'], d['value']; assert type(token) is type(width) is str
        fields = {f['name']: f['source_lexeme'] for f in row['source_fields']}; position = names.index(token) if token in names else None
        links.append({'relation_id': 'uswds-responsive-spacing-reference-' + digest([p['repo'], p['revision'], row['sample_id'], [r['evidence_id'] for r in fragments]])[:24],
            'relation_kind': 'documentary_group_reference_and_original_literal_list_membership_only',
            'target_record_ref': {'path': str((tokens.parent / 'token-samples.jsonl').relative_to(ROOT)), 'sample_id': row['sample_id'], 'record_sha256': digest(row)},
            'source_token_original': token, 'source_width_original': width, 'source_group_path_original': row['source_group_path'],
            'source_token_lexeme': fields['token'], 'source_width_lexeme': fields['value'], 'literal_output_list_member': position is not None,
            'literal_list_member_position': position, 'documentary_scope_evidence_ids': [r['evidence_id'] for r in fragments],
            'actual_runtime_enabled': None, 'actual_rendered_width_verified': False, 'source_values_rewritten': False,
            'old_spacing_row_regenerated': False, 'new_width_value': False, 'human_preference_vote': False})
    assert len(links) == len({r['relation_id'] for r in links}) == 9 and sum(r['literal_output_list_member'] for r in links) == 3
    assert links == g['spacing-scope-links.jsonl']
    exclusions = []
    for tag, key, kind in [('table', 'dynamic_table_exclusions', 'dynamic_liquid_table_not_rendered'),
                            ('pre', 'source_code_example_exclusions', 'illustrative_code_not_executed')]:
        matches = list(re.finditer(r'<' + tag + r'\b[^>]*>[\s\S]*?</' + tag + '>', text))
        assert len(matches) == len(selection[key]) == 2
        for match, s in zip(matches, selection[key]):
            assert s == {'source_path': PATH, 'kind': kind, 'start': match.start(), 'end': match.end(), 'exact_source_sha256': sha(match[0].encode())}
            exclusions.append({'source_path': PATH, 'source_kind': kind, 'source_span': span(text, match.start(), match.end()), 'rendered_or_executed': False})
    assert exclusions == g['source-exclusions.jsonl']
    assert g['source-context.jsonl'] == [{'context_id': cid, 'source_path': PATH, 'source_git_blob_sha': entry['git_blob_sha'],
        'source_sha256': sha(raw), 'original_source_heading': 'Responsive variants',
        'source_scope': 'Original shared documentation partial; page.utilities guards the final guidance. Source list membership is not actual runtime availability.',
        'evidence_ids': [r['evidence_id'] for r in fragments], 'prose_occurrence_ids': [r['occurrence_id'] for r in occurrences],
        'parent_spacing_values_frozen': True, 'dynamic_tables_rendered': False, 'source_templates_or_css_executed': False}]
    assert re.search(r'<h3\b[^>]*>Responsive variants</h3>', text)
    tree = ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text())
    rules = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets)); hits = []
    for k in knowledge:
        for topic, label, pattern in rules:
            matches = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()}
                       for h in re.finditer(pattern, k['text_original'], re.I)]
            if matches:
                hits.append({'sample_id': k['sample_id'], 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_source_matches': matches, 'classification_is_independently_verified_semantics': False})
    assert hits == g['topic-index.jsonl']
    counts = {'new_original_guidance_samples': 3, 'selected_source_prose_occurrences': 3, 'documentary_scope_evidence_fragments': 3,
        'existing_spacing_reference_relationships': 9, 'original_literal_output_list_members': 3, 'conditional_original_guidance_paragraphs': 1,
        'unrendered_dynamic_table_locators': 2, 'unexecuted_illustrative_code_locators': 2, 'literal_topic_hit_records': len(hits),
        'new_spacing_rows': 0, 'new_width_values': 0}
    assert counts == m['counts'] and m['license'] == pm['license'] == tm['license'] and m['attribution'] == pm['attribution']
    for name in ('SOURCE_LICENSE.md', 'ATTRIBUTION.txt'):
        assert (output / name).read_bytes() == (parent.parent / name).read_bytes()
    assert m['new_download_bytes'] == m['new_source_candidates'] == m['new_independent_designs'] == m['new_human_preference_votes'] == 0
    assert not m['raw_material_counters_advanced'] and m['model_training'] == 'not_performed'
    return {'counts_checked': counts, 'all_original_paragraphs_literal_groups_output_list_and_conditional_guard_verified': True,
        'all_nine_existing_target_record_hashes_types_and_width_lexemes_verified': True,
        'source_list_membership_separated_from_unknown_actual_runtime_availability': True,
        'all_dynamic_table_and_code_exclusion_spans_verified_without_execution': True,
        'all_prior_exact_text_dedup_source_parent_script_license_and_output_sha_verified': True,
        'network_requests_performed': 0, 'raw_material_counters_advanced': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); result = validate(args.output)
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
