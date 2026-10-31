#!/usr/bin/env python3
"""Independently reconstruct full original paragraphs and all parent evidence references."""
import argparse
import ast
import collections
import hashlib
import json
import re
from pathlib import Path

from validate_uswds_colours import frozen, validate as validate_parent

ROOT = Path(__file__).resolve().parents[1]
PATH = 'pages/design-tokens/color/theme-tokens.md'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def span(text, a, b):
    return {'unicode_start': a, 'unicode_end': b, 'utf8_byte_start': len(text[:a].encode()),
            'utf8_byte_end': len(text[:b].encode()), 'exact_source_sha256': sha(text[a:b].encode())}


def validate(output):
    m, g = frozen(output / 'manifest.json'); fp = m['input_fingerprint']
    pp, sp, parent = (ROOT / m[k] for k in ('plan', 'selection', 'parent_manifest'))
    assert sha(pp.read_bytes()) == fp['plan_sha256'] and sha(sp.read_bytes()) == fp['selection_sha256']
    assert sha(parent.read_bytes()) == fp['parent_manifest_sha256']
    p, selection = json.loads(pp.read_text()), json.loads(sp.read_text()); pm, pg = frozen(parent)
    assert validate_parent(parent.parent)['all_source_parent_prior_script_license_and_output_hashes_verified']
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'uswds/uswds-site', 'af13d80f071c3d897bee422f51954d9d7d156474', 'CC0-1.0')
    assert m['sources'] == p['files'] and set(p['files']) == {PATH} and p['maximum_new_download_bytes'] == 0
    entry = p['files'][PATH]; raw = (ROOT / p['cache'] / entry['git_blob_sha']).read_bytes()
    assert len(raw) == entry['bytes'] == 10427 and sha(raw) == entry['sha256'] == fp['source_text_sha256']
    assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == entry['git_blob_sha']
    text = raw.decode()
    # A line/paragraph scan independent of the selection file and materializer.
    lead = re.search(r'(?m)^lead: (.*)$', text)
    expected = [('frontmatter_lead_value', lead.start(1), lead.end(1))]
    paragraph_prefixes = [
        ('original_theme_system_scope', 'USWDS theme color tokens are designed'),
        ('original_role_family_scope', 'USWDS theme color tokens are divided'),
        ('original_neutral_base_context', '**Base** is'),
        ('original_non_base_proportion_condition', '**Primary**, **secondary**, and **accent**'),
        ('original_optional_grade_context', 'Each color family has seven possible')]
    for kind, prefix in paragraph_prefixes:
        lines = list(re.finditer(r'(?m)^.*(?:\n|$)', text))
        starts = [i for i, line in enumerate(lines) if line.group().startswith(prefix)]
        assert len(starts) == 1
        i = starts[0]; j = i
        while j + 1 < len(lines) and lines[j + 1].group().strip():
            j += 1
        expected.append((kind, lines[i].start(), lines[j].start() + len(lines[j].group().rstrip('\n'))))
    selected = [(s['kind'], s['start'], s['end']) for s in selection['source_spans']]
    assert selected == expected
    cid = 'uswds-theme-context-' + digest([p['repo'], p['revision'], sha(sp.read_bytes())])[:24]
    expected_occ = []; expected_knowledge = []; scope = []; by_kind = {}
    prior_ids = {r['sample_id'] for r in pg['guidance-knowledge.jsonl']}
    for s, (kind, a, b) in zip(selection['source_spans'], expected):
        content = text[a:b]; h = sha(content.encode()); by_kind[kind] = content
        assert s['source_path'] == PATH and s['exact_source_sha256'] == h
        sid = 'uswds-colour-original-knowledge-' + digest([p['repo'], p['revision'], h])[:24]
        oid = 'uswds-colour-guidance-occurrence-' + digest([p['repo'], p['revision'], PATH, a, b, h])[:24]
        assert sid not in prior_ids
        expected_occ.append({'occurrence_id': oid, 'knowledge_sample_id': sid, 'source_path': PATH,
                             'source_kind': kind, 'source_span': span(text, a, b), 'source_context_id': cid})
        expected_knowledge.append({'sample_id': sid, 'text_original': content, 'exact_text_sha256': h,
            'source_occurrence_ids': [oid], 'source_context_id': cid,
            'knowledge_kind': 'original_attributed_publisher_statement_or_claim', 'universal_aesthetic_rule': False,
            'independently_verified_accessibility_or_aesthetic_claim': False,
            'source_instructions_or_templates_executed': False, 'human_preference_vote': False})
        if kind == 'original_theme_system_scope':
            assert 'Each theme token is drawn from a [system color]' in content
            scope.append(oid)
    assert g['guidance-knowledge.jsonl'] == expected_knowledge and g['guidance-occurrences.jsonl'] == expected_occ
    assert len({r['sample_id'] for r in expected_knowledge}) == 6 and len(scope) == 1
    proportion = by_kind['original_non_base_proportion_condition']
    assert all(s in proportion for s in ('60/30/10', 'about 60%', 'about 30%', 'about 10%',
        'Note that these proportions are for non-base colors.',
        'In many cases, the neutral base text color will be the predominant tone on your site.'))
    assert 'typically some tint of gray' in by_kind['original_neutral_base_context']
    assert all(s in by_kind['original_optional_grade_context'] for s in ('not every family', '`false`', 'does not use every grade', '`vivid`'))
    rows = {r['sample_id']: r for r in pg['source-colours.jsonl']}
    defaults = {r['source_sample_id']: r for r in pg['default-source-links.jsonl']}
    theme = {sid: r for sid, r in rows.items() if r['source_group_path'] == ['theme']}
    targets = collections.defaultdict(list)
    for row in rows.values():
        if row['source_group_path'][0] == 'system' and 'value' in row['source_record_original']:
            targets[row['source_record_original']['token']].append(row)
    overlay = g['theme-scope-overlay.jsonl']
    assert len(overlay) == len(theme) == 30 and {r['source_sample_id'] for r in overlay} == set(theme)
    assert len({r['overlay_id'] for r in overlay}) == 30
    for o in overlay:
        row = theme[o['source_sample_id']]; original = row['source_record_original']; link = defaults[row['sample_id']]
        assert type(original['default']) is str and len(targets[original['default']]) == 1
        target = targets[original['default']][0]
        assert target['sample_id'] in link['all_exact_name_value_definition_candidate_ids']
        own = 'value' in original
        assert o == {'overlay_id': 'uswds-theme-scope-evidence-' + digest([row['sample_id'], digest(link), scope, target['sample_id']])[:24],
            'source_sample_id': row['sample_id'], 'source_record_sha256': digest(row),
            'parent_default_link_ref': {'path': str((parent.parent / 'default-source-links.jsonl').relative_to(ROOT)),
                                        'source_sample_id': row['sample_id'], 'record_sha256': digest(link)},
            'default_token_name_original': original['default'], 'documented_target_scope': 'system',
            'target_source_ref': {'path': str((parent.parent / 'source-colours.jsonl').relative_to(ROOT)),
                                  'sample_id': target['sample_id'], 'record_sha256': digest(target)},
            'documented_scope_evidence_occurrence_ids': scope, 'relation_kind': 'documented_theme_system_source_reference_only',
            'source_has_own_value': own, 'own_value_original': original.get('value'),
            'own_value_matches_documented_target_literal': original['value'] == target['source_record_original']['value'] if own else None,
            'all_parent_cross_scope_candidates_retained': True, 'source_values_rewritten': False,
            'runtime_resolution_or_precedence_verified': False, 'new_colour_value': False, 'human_preference_vote': False}
        assert link['documented_scope_reference_target_id'] is None
    # No new scope is silently assigned to old basic or state records.
    assert sum(rows[sid]['source_group_path'] == ['basic'] for sid in defaults) == 11
    assert sum(link['documented_target_scope'] == 'system' for link in defaults.values()) == 27
    assert g['guidance-context.jsonl'] == [{'context_id': cid, 'source_path': PATH,
        'source_git_blob_sha': entry['git_blob_sha'], 'source_sha256': sha(raw),
        'title_original': re.search(r'(?m)^title: (.*)$', text)[1],
        'published_page_url': 'https://designsystem.digital.gov' + re.search(r'(?m)^permalink: (.*)$', text)[1],
        'parent_manifest': m['parent_manifest'], 'guidance_occurrence_ids': [r['occurrence_id'] for r in expected_occ],
        'theme_system_scope_evidence_occurrence_ids': scope, 'parent_colour_records_and_rgb_aliases_frozen': True,
        'basic_default_scope_established': False, 'runtime_or_rendered_output_verified': False}]
    tree = ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text())
    rules = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets))
    hits = []
    for k in expected_knowledge:
        for topic, label, pattern in rules:
            matches = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()}
                       for h in re.finditer(pattern, k['text_original'], re.I)]
            if matches:
                hits.append({'sample_id': k['sample_id'], 'topic': topic, 'label': label, 'rule_regex': pattern,
                             'literal_source_matches': matches, 'classification_is_independently_verified_semantics': False})
    assert g['topic-index.jsonl'] == hits
    counts = {'new_documented_theme_source_scope_relationships': len(overlay), 'new_original_guidance_samples': 6,
        'selected_guidance_occurrences': 6, 'literal_topic_hit_records': len(hits),
        'theme_rows_with_own_value_and_default_preserved': sum(r['source_has_own_value'] for r in overlay),
        'theme_references_with_multiple_parent_scope_values': sum(len(defaults[sid]['distinct_cross_scope_candidate_values_original']) > 1 for sid in theme),
        'new_colour_rows': 0, 'new_rgb_values': 0, 'new_human_preference_votes': 0}
    assert counts == m['counts'] and counts['theme_references_with_multiple_parent_scope_values'] == 2
    assert m['attribution'] == pm['attribution'] and m['license'] == pm['license']
    for name in ('SOURCE_LICENSE.md', 'ATTRIBUTION.txt'):
        assert (output / name).read_bytes() == (parent.parent / name).read_bytes()
    assert m['new_download_bytes'] == m['new_source_candidates'] == m['new_independent_designs'] == 0
    assert not m['raw_material_counters_advanced'] and m['model_training'] == 'not_performed'
    assert all(e['bytes'] <= 2 * 1024**2 for e in m['outputs'])
    return {'counts_checked': counts, 'all_original_paragraphs_and_applicability_exceptions_reconstructed': True,
        'all_theme_references_and_frozen_parent_candidate_target_record_hashes_verified': True,
        'old_scoped_values_own_defaults_rgb_aliases_state_and_basic_records_frozen': True,
        'all_literal_topic_matches_and_source_parent_script_license_output_hashes_verified': True,
        'network_requests_performed': 0, 'source_instructions_or_templates_executed': False,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--report', required=True, type=Path); args = parser.parse_args()
    result = validate(args.output); args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2) + '\n'); print(json.dumps(result))
