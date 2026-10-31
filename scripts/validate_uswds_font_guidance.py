#!/usr/bin/env python3
"""Independent original-prose intervals and exact five source-array-to-old-metadata audit."""
import argparse
import ast
import collections
import fcntl
import hashlib
import json
import re
from pathlib import Path

from validate_uswds_font_metadata import digest, frozen, sha, span, validate as validate_font_metadata

ROOT = Path(__file__).resolve().parents[1]
FAMILY = 'pages/design-tokens/typesetting/font-family.md'
WEIGHT = 'pages/design-tokens/typesetting/font-weight.md'


def ref(mf, file, row):
    return {'source_manifest': mf, 'path': str(Path(mf).parent / file), 'record_id': row['sample_id'], 'record_sha256': digest(row)}


def heading_context(text, position):
    stack = []
    for h in re.finditer(r'(?m)^(#{1,6})[ \t]+([^\n]+)', text):
        if h.start() >= position:
            break
        level = len(h[1])
        while stack and stack[-1]['level'] >= level:
            stack.pop()
        stack.append({'level': level, 'title_original': h[2], 'source_span': span(text, h.start(), h.end())})
    return stack


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, g = frozen(output / 'manifest.json')
    fp = m['input_fingerprint']; pp = ROOT / m['plan']; p = json.loads(pp.read_text()); assert sha(pp.read_bytes()) == fp['plan_sha256']
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'uswds/uswds-site', 'af13d80f071c3d897bee422f51954d9d7d156474', 'CC0-1.0')
    assert p['maximum_new_download_bytes'] == 0 and set(p['files']) == {FAMILY, WEIGHT}
    assert {x.name for x in output.iterdir()} == {'manifest.json'} | {e['path'] for e in m['outputs']}
    assert sum(x.stat().st_size for x in output.iterdir()) <= p['maximum_new_payload_bytes'] == 1024**2
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    selection_path = ROOT / p['selection']; selection = json.loads(selection_path.read_text())
    assert sha(selection_path.read_bytes()) == p['selection_sha256'] == fp['selection_sha256']
    source = {}
    for path, e in p['files'].items():
        raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes(); assert len(raw) == e['bytes']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        assert sha(raw) == e['sha256'] == fp['source_file_sha256'][path]; source[path] = raw.decode()
    grant = p['license_scope_evidence']; raw = (ROOT / grant['cache'] / grant['git_blob_sha']).read_bytes()
    assert len(raw) == grant['bytes'] and sha(raw) == grant['sha256'] == fp['grant_sha256']
    assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == grant['git_blob_sha']
    assert b'we waive copyright and related rights in the work\nworldwide through the CC0' in raw
    parent = ROOT / p['font_metadata_parent_manifest']; assert sha(parent.read_bytes()) == p['font_metadata_parent_manifest_sha256'] == fp['font_metadata_parent_manifest_sha256']
    pm, pg = frozen(parent)
    assert validate_font_metadata(parent.parent)['all_original_fields_scalar_types_quote_lexemes_absence_and_source_offsets_verified']
    for name in ('SOURCE_LICENSE.md', 'ATTRIBUTION.txt'):
        assert (output / name).read_bytes() == (parent.parent / name).read_bytes()
    prior_texts = {}; assert fp['prior_guidance_manifests'] == p['prior_guidance_manifests']
    for path, h in p['prior_guidance_manifests'].items():
        prior = ROOT / path; assert sha(prior.read_bytes()) == h; prior_m, prior_g = frozen(prior)
        assert prior_m['license'] == 'CC0-1.0' and prior_m['source_revision'] == p['revision']
        assert sha((ROOT / prior_m['plan']).read_bytes()) == prior_m['input_fingerprint']['plan_sha256']
        for script, value in prior_m['input_fingerprint']['scripts'].items():
            assert sha((ROOT / 'scripts' / script).read_bytes()) == value
        for row in prior_g['guidance-knowledge.jsonl']:
            assert row['exact_text_sha256'] not in prior_texts; prior_texts[row['exact_text_sha256']] = ref(path, 'guidance-knowledge.jsonl', row)
    # Independently locate the complete reviewed prose from source lines, not the producer's selector.
    starts = {FAMILY: ['Please see the [Typesetting]', 'The following fonts have normalization', 'Type based tokens set',
        'Role-based tokens set', 'Customize the values', '**First, use ', '**Then use ', 'Your context and coding style determine'],
        WEIGHT: ['Font weight theme tokens use common names.', 'Customize [theme]', 'Font weight system tokens use numbers',
                 'Your context and coding style determine']}
    expected_selection = []
    for path in p['files']:
        text = source[path]; lead = re.search(r'(?m)^lead: (.+)$', text[:text.index('\n---\n', 4)]); assert lead
        expected_selection.append({'source_path': path, 'kind': 'frontmatter_lead_original', 'source_span': span(text, lead.start(1), lead.end(1))})
        for prefix in starts[path]:
            matches = [h for h in re.finditer(r'(?m)^.*$', text) if h.group().startswith(prefix)]; assert len(matches) == 1
            h = matches[0]; assert text[h.end():h.end() + 2] == '\n\n'
            expected_selection.append({'source_path': path, 'kind': 'complete_original_markdown_paragraph', 'source_span': span(text, h.start(), h.end())})
    assert selection['paragraphs'] == expected_selection
    new_knowledge = {row['exact_text_sha256']: row for row in g['guidance-knowledge.jsonl']}; assert len(new_knowledge) == len(g['guidance-knowledge.jsonl'])
    assert len(g['guidance-occurrences.jsonl']) == len(expected_selection) == 14
    seen_new = set()
    for row, selected in zip(g['guidance-occurrences.jsonl'], expected_selection):
        path = selected['source_path']; text = source[path]; s = selected['source_span']; original = text[s['unicode_start']:s['unicode_end']]; h = sha(original.encode())
        assert row['sample_id'] == 'uswds-font-guidance-occurrence-' + digest([path, p['files'][path]['sha256'], s])[:24]
        assert (row['source_repo'], row['source_revision'], row['source_path'], row['source_file_sha256']) == (p['repo'], p['revision'], path, p['files'][path]['sha256'])
        assert row['source_span'] == s and row['source_prose_kind'] == selected['kind'] and row['original_heading_context'] == heading_context(text, s['unicode_start'])
        assert row['source_markdown_and_template_expressions_are_inert_original_text'] is True and row['native_font_or_runtime_configuration_verified'] is False
        if h in prior_texts:
            assert row['knowledge_sample_ref'] == prior_texts[h]
        else:
            k = new_knowledge[h]; assert k['decoded_source_text_original'] == original and k['license'] == 'CC0-1.0'
            assert k['sample_id'] == 'uswds-original-font-guidance-' + digest([p['repo'], p['revision'], h])[:24]
            assert row['knowledge_sample_ref'] == ref(mf, 'guidance-knowledge.jsonl', k); seen_new.add(h)
            assert all(k[field] is False for field in ('original_text_rewritten', 'template_instructions_executed', 'universal_aesthetic_rule',
                'source_statement_independently_measured_or_font_license_inferred'))
    assert seen_new == set(new_knowledge) and not (seen_new & set(prior_texts))
    expected_fragments = []; expected_links = []; selected_fragments = []; referenced = set()
    for path in p['files']:
        text = source[path]; namespace = 'site.data.tokens.typesetting' + ('.weight' if path == WEIGHT else '')
        assignments = list(re.finditer(r'{% assign tokens = ([a-z.]+) %}', text)); assert len(assignments) == 1 and assignments[0][1] == namespace
        assignment = assignments[0]
        for table in re.finditer(r'<table\b[^>]*>[\s\S]*?</table>', text):
            loops = list(re.finditer(r'{% for item in ([a-z.]+) %}', table.group()))
            if not loops:
                continue
            assert len(loops) == 1; loop = loops[0]; symbol = loop[1]
            expected_symbols = {'tokens.family.font', 'tokens.family.type', 'tokens.family.role'} if path == FAMILY else {'tokens.theme', 'tokens.system'}
            assert symbol in expected_symbols; group = [symbol.rsplit('.', 1)[1]]
            native_path = '_data/tokens/typesetting/' + ('family' if path == FAMILY else 'weight') + '.yml'
            targets = [r for r in pg['source-metadata.jsonl'] if r['source_path'] == native_path and r['source_group_path'] == group]
            lo = table.start() + loop.start(); hi = table.start() + loop.end()
            selected = {'source_path': path, 'source_table_span': span(text, table.start(), table.end()), 'loop_lexeme_original': text[lo:hi],
                'loop_span': span(text, lo, hi), 'symbolic_group_expression_original': symbol, 'source_metadata_path': native_path,
                'source_metadata_group_path_original': group, 'template_rendered_or_runtime_values_inferred': False, 'expected_old_metadata_rows': len(targets)}
            selected_fragments.append(selected)
            f = {'sample_id': 'uswds-font-template-scope-' + digest([path, p['files'][path]['sha256'], selected])[:24], 'source_repo': p['repo'],
                'source_revision': p['revision'], 'source_path': path, 'source_file_sha256': p['files'][path]['sha256'],
                'source_table_span': selected['source_table_span'], 'loop_lexeme_original': selected['loop_lexeme_original'], 'loop_span': selected['loop_span'],
                'tokens_assignment_original': assignment.group(), 'tokens_assignment_span': span(text, assignment.start(), assignment.end()),
                'symbolic_group_expression_original': symbol, 'target_source_metadata_path': native_path, 'target_source_group_path_original': group,
                'source_original_heading_context': heading_context(text, table.start()), 'template_rendered_or_source_runtime_values_inferred': False,
                'native_font_or_external_file_license_inferred': False}
            expected_fragments.append(f); fr = ref(mf, 'literal-template-scope.jsonl', f)
            for target in targets:
                assert target['sample_id'] not in referenced; referenced.add(target['sample_id']); tr = ref(p['font_metadata_parent_manifest'], 'source-metadata.jsonl', target)
                expected_links.append({'sample_id': 'uswds-font-document-group-link-' + digest([fr, tr])[:24], 'literal_source_table_scope_ref': fr,
                    'old_source_metadata_row_ref': tr, 'source_metadata_group_path_original': group,
                    'association_type': 'literal_template_source_array_group_to_frozen_original_metadata_only', 'runtime_settings_or_font_files_available': False,
                    'source_token_or_prose_alias_names_rewritten': False, 'new_font_token_metadata_row': False})
    assert selection['inert_source_table_fragments'] == selected_fragments
    assert g['literal-template-scope.jsonl'] == expected_fragments and g['existing-metadata-group-links.jsonl'] == expected_links
    assert len(referenced) == 37 and len(expected_fragments) == 5
    exclusions = []
    for path in p['files']:
        text = source[path]
        if path == FAMILY:
            a = text.index('## Adding fonts to USWDS'); exclusions.append({'source_path': path,
                'kind': 'font_installation_instructions_and_examples_outside_this_review_scope_not_executed', 'source_span': span(text, a, len(text))})
        for block in re.finditer(r'(?ms)^```[^\n]*\n.*?^```[^\n]*(?:\n|$)', text):
            if any(e['source_path'] == path and e['source_span']['unicode_start'] <= block.start() < e['source_span']['unicode_end'] for e in exclusions):
                continue
            exclusions.append({'source_path': path, 'kind': 'sass_code_example_not_executed_not_active_configuration', 'source_span': span(text, block.start(), block.end())})
    assert selection['excluded_source_scopes'] == exclusions
    assert g['excluded-source-scopes.jsonl'] == [{**e, 'source_scope_executed_or_rendered': False} for e in exclusions]
    definitions = [ast.literal_eval(n.value) for n in ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text()).body if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets)]; assert len(definitions) == 1; expected_topics = []
    for row in g['guidance-knowledge.jsonl']:
        for topic, label, pattern in definitions[0]:
            hits = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()} for h in re.finditer(pattern, row['decoded_source_text_original'], re.I)]
            if hits:
                expected_topics.append({'sample_id': 'uswds-font-guidance-topic-' + digest([row['sample_id'], topic, hits])[:24],
                    'knowledge_sample_ref': ref(mf, 'guidance-knowledge.jsonl', row), 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_original_matches': hits, 'semantic_quality_or_human_preference_inferred': False})
    assert g['topic-index.jsonl'] == expected_topics
    counts = {'new_unique_original_guidance_samples': len(new_knowledge), 'new_original_prose_occurrences': 14,
        'new_literal_template_source_fragments': 5, 'existing_font_metadata_row_refs': 37, 'new_literal_topic_hits': len(expected_topics),
        'excluded_source_scope_records': len(exclusions), 'new_font_metadata_rows': 0}
    assert m['counts'] == counts and m['source_text_bytes_reused'] == sum(e['bytes'] for e in p['files'].values()) == 19149
    assert all(type(m[k]) is int and m[k] == 0 for k in ('new_source_download_bytes', 'new_source_candidates', 'new_original_images_archived',
        'new_independent_designs', 'new_human_preference_votes'))
    assert all(m[k] is False for k in ('raw_material_counters_advanced', 'formal_font_profiles_promoted', 'template_or_font_installation_instructions_executed'))
    assert m['model_training'] == 'not_performed'
    return {'state': 'independent_all_original_font_prose_spans_five_template_namespaces_and_37_frozen_metadata_refs_verified',
        'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts_checked': counts,
        'all_complete_prose_conditions_frontmatter_leads_headings_and_unicode_utf8_ranges_verified': True,
        'all_five_literal_template_array_groups_and_parent_typed_metadata_rows_verified_without_rendering': True,
        'all_prior_text_sha_dedup_license_source_bytes_scripts_outputs_and_classification_verified': True,
        'font_names_prose_alternate_token_alt_false_defaults_and_source_order_preserved': True,
        'source_code_or_font_installation_executed': False, 'source_network_calls': 0, 'new_font_or_image_originals': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', required=True, type=Path); parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output); raw = (json.dumps(result, indent=2) + '\n').encode()
        if args.report.exists():
            assert args.report.read_bytes() == raw, 'Preserve a different existing independent audit'
        else:
            args.report.write_bytes(raw)
        print(json.dumps(result))
