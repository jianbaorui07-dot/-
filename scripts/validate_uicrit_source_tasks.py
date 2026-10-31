#!/usr/bin/env python3
"""Independently compare every materialized task and literal hit to pinned source CSV."""
import argparse
import ast
import collections
import csv
import hashlib
import json
import re
from pathlib import Path

sha = lambda data: hashlib.sha256(data).hexdigest()


def records(folder):
    m = json.loads((folder / 'manifest.json').read_text())
    rows = collections.defaultdict(list)
    for entry in m['outputs']:
        data = (folder / entry['path']).read_bytes()
        assert len(data) == entry['bytes'] and sha(data) == entry['sha256']
        name = re.sub(r'-\d+\.jsonl$', '', entry['path']).removesuffix('.jsonl')
        rows[name].extend(json.loads(line) for line in data.splitlines())
    return m, rows


def validate(cache, annotations, overlay, spans, output):
    am, ar = records(annotations)
    om, ore = records(overlay)
    sm, sr = records(spans)
    m, groups = records(output)
    for path, expected in m['prior_manifest_sha256'].items():
        assert sha(Path(path).read_bytes()) == expected
    for name, expected in m['script_sha256'].items():
        assert sha((Path(__file__).parent / name).read_bytes()) == expected
    contents = {}
    for r in am['sources']:
        data = (cache / r['git_blob_sha']).read_bytes()
        assert len(data) == r['bytes'] and sha(data) == r['sha256']
        assert hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest() == r['git_blob_sha']
        contents[r['path']] = data
    assert 'Creative Commons Attribution 4.0 International License' in contents['README.md'].decode()
    with (cache / next(r['git_blob_sha'] for r in am['sources'] if r['path'] == 'uicrit_public.csv')).open(newline='') as f:
        raw = list(csv.DictReader(f))
    raw_comments = {i: ast.literal_eval(row['comments']) for i, row in enumerate(raw)}
    raw_labels = {i: ast.literal_eval(row['comments_source']) for i, row in enumerate(raw)}
    comments = {r['sample_id']: r for r in ar['critiques']}
    ratings = {r['sample_id']: r for r in ar['ratings']}
    audits = {r['comment_sample_id']: r for r in ore['attribution-review']}
    sections = {r['comment_sample_id']: r for r in sr['section-spans']}
    expected = {key for key, row in sections.items() if row['span_state'] == 'exact_original_spans_indexed'}
    tasks = groups['tasks']
    assert len(tasks) == len(expected) == m['source_training_candidates']
    assert {t['parent_comment_sample_id'] for t in tasks} == expected
    assert len({t['sample_id'] for t in tasks}) == len(tasks)
    expected_hits = []
    markers = ['The expected standard is that', 'In the current design', 'To fix this', 'Bounding Box:']
    kinds = ['source_expected_standard', 'source_current_design_observation', 'source_proposed_fix']
    for task in tasks:
        parent = task['parent_comment_sample_id']
        comment = comments[parent]
        raw_row = raw[task['source_row']]
        text = raw_comments[task['source_row']][task['comment_index']]
        assert text == comment['comment_original']
        assert sha(text.encode()) == task['parent_comment_sha256'] == comment['comment_sha256']
        assert len(raw_comments[task['source_row']]) == len(raw_labels[task['source_row']])
        assert raw_labels[task['source_row']][task['comment_index']] == task['original_source_label'] == 'human'
        assert not re.match(r'^\s*LLM\s+Comment\b', text, re.I)
        assert audits[parent]['human_only_candidate_after_conflict_filter']
        assert task['attribution_overlay_state'] == audits[parent]['attribution_review_state']
        assert raw_row['rico_id'] == task['rico_id'] and task['grouping_key'] == 'rico:' + raw_row['rico_id']
        assert task['rating_sample_id'] == comment['rating_sample_id']
        rating = ratings[task['rating_sample_id']]
        assert task['rating_source_cells_sha256'] == rating['source_cells_sha256']
        assert rating['source_row'] == task['source_row'] and rating['rico_id'] == task['rico_id']
        assert task['input_source_fields']['task_original'] == raw_row['task']
        matches = [list(re.finditer(pattern, text, re.I)) for pattern in markers]
        assert all(len(row) == 1 for row in matches)
        extracted = []
        for i, section in enumerate(task['source_sections']):
            start, end = matches[i][0].end(), matches[i + 1][0].start()
            assert section['start'] == start and section['end'] == end and section['kind'] == kinds[i]
            assert section['exact_text_sha256'] == sha(text[start:end].encode())
            value = text[start:end]
            assert value.strip()
            extracted.append(value)
            for topic in m['topic_rules']:
                for hit in re.finditer(topic['regex'], value, re.I):
                    expected_hits.append((task['sample_id'], parent, task['parent_comment_sha256'], topic['topic'], kinds[i], start + hit.start(), start + hit.end()))
        assert task['input_source_fields']['source_expected_standard'] == extracted[0]
        assert task['input_source_fields']['source_current_design_observation'] == extracted[1]
        assert task['target_source_proposed_fix_original'] == extracted[2]
        assert task['source_bbox_original_normalized'] == comment['bbox_original_normalized']
        assert task['source_comment_flags'] == comment['flags'] and task['official_split'] is None and task['suggested_split'] is None
        assert not any(task[k] for k in ['visual_context_available', 'image_conditioned_training_ready', 'authorship_independently_verified',
                                        'source_proposal_is_universal_rule', 'new_comment_created', 'new_human_preference_vote', 'original_text_rewritten'])
    hits = groups['topic-hits']
    actual_hits = [(h['task_sample_id'], h['comment_sample_id'], h['comment_sha256'], h['topic'], h['source_section_kind'], h['start'], h['end']) for h in hits]
    assert collections.Counter(actual_hits) == collections.Counter(expected_hits)
    for hit in hits:
        text = comments[hit['comment_sample_id']]['comment_original']
        assert sha(text[hit['start']:hit['end']].encode()) == hit['exact_match_sha256']
        assert hit['association_type'] == 'literal_existing_topic_regex_hit' and not hit['independent_semantic_classification']
    assert m['literal_topic_hit_counts'] == dict(collections.Counter(h['topic'] for h in hits))
    assert all(e['bytes'] <= 2 * 1024**2 for e in m['outputs'])
    return {'source_csv_comments_checked': len(tasks), 'materialized_exact_source_spans_checked': 3 * len(tasks),
            'literal_topic_hit_records_checked': len(hits), 'all_source_text_offsets_labels_parent_rows_and_hashes_verified': True,
            'authorship_independently_verified': False, 'visual_context_available': False,
            'new_comments_or_preference_votes': 0, 'raw_material_counters_advanced': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['cache', 'annotations', 'overlay', 'spans', 'output', 'report']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    result = validate(a.cache, a.annotations, a.overlay, a.spans, a.output)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
