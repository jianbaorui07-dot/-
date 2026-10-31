#!/usr/bin/env python3
"""Audit every original guidance span, context link, literal topic hit and input hash."""
import argparse
import ast
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sha = lambda b: hashlib.sha256(b).hexdigest()
def digest(v): return sha(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def validate(output):
    m = json.loads((output / 'manifest.json').read_text())
    plan_path = ROOT / m['reviewed_plan']
    assert sha(plan_path.read_bytes()) == m['reviewed_plan_sha256']
    plan = json.loads(plan_path.read_text()); cache = ROOT / plan['cache']
    receipts = json.loads((cache / 'sources.json').read_text())
    assert receipts == m['sources'] and sha((cache / 'sources.json').read_bytes()) == m['source_receipts_sha256']
    assert len(receipts) == len(plan['files']) and {r['path'] for r in receipts} == set(plan['files'])
    original = {}
    for r in receipts:
        assert [r['git_blob_sha'], r['bytes']] == plan['files'][r['path']]
        raw = (cache / r['git_blob_sha']).read_bytes()
        assert len(raw) == r['bytes'] and sha(raw) == r['sha256'] == m['inputs'][r['path']]
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == r['git_blob_sha']
        assert (r['repo'], r['revision']) == (m['source_repo'], m['source_revision'])
        original[r['path']] = raw
    groups, actual_files = {}, {}
    for e in m['outputs']:
        assert Path(e['path']).name == e['path']
        raw = (output / e['path']).read_bytes(); actual_files[e['path']] = raw
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256'] and len(raw) <= 2 * 1024**2
        if e['path'].endswith('.jsonl'): groups[e['path'].removesuffix('.jsonl')] = [json.loads(line) for line in raw.splitlines()]
    assert {p.name for p in output.iterdir()} == {'manifest.json'} | set(actual_files)
    for name, expected in m['script_sha256'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == expected
    standard = json.loads((cache / 'license-standard/source.json').read_text())
    assert standard == m['license_standard']
    assert sha(actual_files['OGL-UK-3.0.txt']) == standard['sha256'] and len(actual_files['OGL-UK-3.0.txt']) == standard['bytes']
    assert actual_files['OGL-UK-3.0.txt'] == (cache / 'license-standard/OGL-UK-3.0.txt').read_bytes()
    assert plan['attribution'] in actual_files['ATTRIBUTION.txt'].decode() and plan['primary_license_evidence']['licence_url'] in actual_files['ATTRIBUTION.txt'].decode()
    assert m['license'] == plan['prose_license'] == 'OGL-UK-3.0'
    pages = {r['source_path']: r for r in groups['source-pages']}
    expected_paths = {path for path in original if path.startswith('src/styles/') and path.endswith('/index.md')}
    assert set(pages) == expected_paths and len(pages) == len(groups['source-pages']) == 7
    occurrences = {r['occurrence_id']: r for r in groups['source-occurrences']}
    knowledge = {r['sample_id']: r for r in groups['knowledge']}
    assert len(occurrences) == len(groups['source-occurrences']) and len(knowledge) == len(groups['knowledge'])
    exclusion_by_path = collections.defaultdict(list)
    for r in groups['excluded-source-blocks']:
        text = original[r['source_path']].decode(); a, b = r['start'], r['end']; value = text[a:b]
        assert 0 <= a < b <= len(text) and sha(value.encode()) == r['exact_source_sha256']
        kind = r['kind']
        if kind == 'frontmatter': assert a == 0 and value.startswith('---\n') and value.endswith('---\n')
        elif kind == 'fenced_example_code': assert re.match(r'[ \t]*(`{3,}|~{3,})', value)
        elif kind == 'static_source_table': assert value.lower().startswith('<table') and value.lower().endswith('</table>')
        elif kind == 'literal_template_expression': assert value.startswith('{{') and value.endswith('}}')
        elif kind == 'presentation_template_tag': assert re.match(r'\{%\s*(from\b|include\b|call\b|endcall\b)', value) and value.endswith('%}')
        else: raise AssertionError('Unexpected excluded source role')
        exclusion_by_path[r['source_path']].append(r)
    linked = collections.defaultdict(list); source_text_by_occurrence = {}; total_eligible_lines = 0
    for path, page in pages.items():
        raw = original[path]; text = raw.decode()
        assert page['source_bytes'] == len(raw) and page['source_sha256'] == sha(raw) and page['source_git_blob_sha'] == plan['files'][path][0]
        assert page['title_original'] == re.search(r'^title: (.+)$', text[:text.find('\n---\n', 4)], re.M)[1]
        assert page['published_page_url'] == 'https://design-system.service.gov.uk/styles/' + path.split('/')[2] + '/'
        spans = sorted(exclusion_by_path[path], key=lambda r: r['start'])
        assert all(a['end'] <= b['start'] for a, b in zip(spans, spans[1:]))
        rows = [occurrences[oid] for oid in page['prose_occurrence_ids']]
        assert len({r['occurrence_id'] for r in rows}) == len(rows)
        assert all(r['source_path'] == path for r in rows)
        assert all(a['unicode_end'] <= b['unicode_start'] for a, b in zip(rows, rows[1:]))
        line_positions, expected_headings, roles = [], [], collections.Counter(); cursor = 0
        for line in text.splitlines(keepends=True):
            a, b = cursor, cursor + len(line); cursor = b
            overlap = any(a < r['end'] and r['start'] < b for r in spans)
            h = re.match(r'^(#{1,6})[ \t]+(.+?)[ \t]*\r?\n?$', line)
            if overlap: roles['excluded'] += 1
            elif h:
                roles['heading'] += 1
                expected_headings.append({'level': len(h[1]), 'title_original': h[2], 'start': a, 'end': b, 'exact_source_sha256': sha(line.encode())})
            elif not line.strip(): roles['blank'] += 1
            else: roles['prose'] += 1; line_positions.append((a, b))
        assert page['source_headings'] == expected_headings and page['line_role_counts'] == dict(roles)
        observed_line_coverage = []
        for i, row in enumerate(rows):
            a, b = row['unicode_start'], row['unicode_end']; value = text[a:b]; h = sha(value.encode())
            assert 0 <= a < b <= len(text) and row['source_prose_block_index'] == i
            assert row['utf8_byte_start'] == len(text[:a].encode()) and row['utf8_byte_end'] == len(text[:b].encode())
            assert raw[row['utf8_byte_start']:row['utf8_byte_end']] == value.encode() and row['exact_text_sha256'] == h
            assert row['occurrence_id'] == 'govuk-source-occurrence-' + digest([m['source_repo'], m['source_revision'], path, a, b, h])[:24]
            assert row['previous_source_occurrence_id'] == (rows[i - 1]['occurrence_id'] if i else None)
            assert row['next_source_occurrence_id'] == (rows[i + 1]['occurrence_id'] if i + 1 < len(rows) else None)
            context = []
            for heading in expected_headings:
                if heading['start'] >= a: break
                while context and context[-1]['level'] >= heading['level']: context.pop()
                context.append(heading)
            assert row['source_heading_context'] == context
            covered_lines = [(s, e) for s, e in line_positions if a <= s and e <= b]
            assert covered_lines and covered_lines[0][0] == a and covered_lines[-1][1] == b
            assert all(x[1] == y[0] for x, y in zip(covered_lines, covered_lines[1:]))
            observed_line_coverage.extend(covered_lines); source_text_by_occurrence[row['occurrence_id']] = value
            eligible = len(value.strip()) >= 30
            assert row['context_only_short_source_block'] == (not eligible)
            if eligible:
                sid = 'govuk-original-knowledge-' + digest([m['source_repo'], m['source_revision'], h])[:24]
                assert row['knowledge_sample_id'] == sid and knowledge[sid]['source_text_original'] == value
                assert row['short_source_text_original'] is None; linked[sid].append(row['occurrence_id'])
            else: assert row['knowledge_sample_id'] is None and row['short_source_text_original'] == value
        assert observed_line_coverage == line_positions
        total_eligible_lines += len(line_positions)
    assert {oid for page in pages.values() for oid in page['prose_occurrence_ids']} == set(occurrences)
    assert len({r['exact_text_sha256'] for r in knowledge.values()}) == len(knowledge)
    for sid, r in knowledge.items():
        assert r['source_occurrence_ids'] == linked[sid] and r['exact_text_sha256'] == sha(r['source_text_original'].encode())
        assert r['license'] == 'OGL-UK-3.0' and r['attribution'] == plan['attribution']
        assert not any(r[k] for k in ['original_text_rewritten', 'universal_aesthetic_rule', 'independent_human_authorship_verification', 'source_instructions_executed', 'new_human_preference_vote'])
    tree = ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text())
    topic_rules = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets))
    expected_hits = {}
    for sid, r in knowledge.items():
        for topic, label, pattern in topic_rules:
            matches = [{'unicode_start': x.start(), 'unicode_end': x.end(), 'exact_match_original': x.group()} for x in re.finditer(pattern, r['source_text_original'], re.I)]
            if matches: expected_hits[(sid, topic)] = (label, pattern, matches)
    assert len(groups['topic-index']) == len(expected_hits)
    for r in groups['topic-index']:
        assert (r['label'], r['rule_regex'], r['literal_source_matches']) == expected_hits.pop((r['knowledge_sample_id'], r['topic']))
        assert not r['classification_is_independently_verified_semantics']
    assert not expected_hits
    assert m['counts'] == {'guidance_pages': len(pages), 'source_prose_occurrences': len(occurrences),
        'unique_original_knowledge_samples': len(knowledge), 'short_context_only_source_blocks': sum(r['context_only_short_source_block'] for r in occurrences.values()),
        'duplicate_knowledge_text_occurrences': sum(r['knowledge_sample_id'] is not None for r in occurrences.values()) - len(knowledge),
        'literal_topic_hit_records': len(groups['topic-index']), 'excluded_structural_source_blocks': len(groups['excluded-source-blocks'])}
    assert m['new_source_candidates'] == m['new_human_preference_votes'] == m['new_native_original_files_archived'] == 0
    return {'all_fixed_source_files_git_blobs_and_sha256_verified': True, 'guidance_pages_checked': len(pages),
            'all_original_prose_occurrences_checked': len(occurrences), 'unique_original_knowledge_samples_checked': len(knowledge),
            'eligible_source_line_coverage_checked': total_eligible_lines, 'all_unicode_utf8_spans_headings_and_neighbor_links_verified': True,
            'all_literal_topic_hits_checked': len(groups['topic-index']), 'license_standard_and_attribution_verified': True,
            'all_script_and_output_fingerprints_verified': True, 'universal_rules_or_source_commands_executed': False,
            'raw_material_counters_advanced': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True); p.add_argument('--report', type=Path, required=True)
    a = p.parse_args(); result = validate(a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True); a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
