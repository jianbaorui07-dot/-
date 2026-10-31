#!/usr/bin/env python3
"""Materialize existing exact source sections as context-dependent training candidates.

No text is executed or rewritten. Missing screenshots and uncertain authorship stay explicit.
"""
import argparse
import ast
import collections
import hashlib
import json
import re
from pathlib import Path

from audit_uicrit_attribution import review

def topic_rules():
    # Reuse only the literal taxonomy. Importing the legacy image pipeline would
    # unnecessarily require native-image dependencies for this offline text job.
    tree = ast.parse((Path(__file__).parent / 'prepare_distillation.py').read_text())
    assignments = [node.value for node in tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == 'TOPICS' for target in node.targets)]
    if len(assignments) != 1:
        raise ValueError('Expected one literal legacy TOPICS assignment')
    rules = ast.literal_eval(assignments[0])
    if any(len(rule) != 3 or any(not isinstance(value, str) for value in rule) for rule in rules):
        raise ValueError('Legacy topic schema differs')
    for _, _, pattern in rules:
        re.compile(pattern)
    return rules


TOPICS = topic_rules()

KINDS = ['source_expected_standard', 'source_current_design_observation', 'source_proposed_fix']
sha = lambda data: hashlib.sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def load(folder):
    manifest = json.loads((folder / 'manifest.json').read_text())
    groups = collections.defaultdict(list)
    for entry in manifest['outputs']:
        if Path(entry['path']).name != entry['path']:
            raise ValueError('Unsafe prior output path')
        data = (folder / entry['path']).read_bytes()
        if len(data) != entry['bytes'] or sha(data) != entry['sha256']:
            raise ValueError('Prior artifact checksum differs')
        groups[entry['path'].rsplit('-', 1)[0] if re.search(r'-\d+\.jsonl$', entry['path']) else entry['path'].removesuffix('.jsonl')].extend(
            json.loads(line) for line in data.splitlines())
    return manifest, groups


def indexed(rows, key):
    result = {r[key]: r for r in rows}
    if len(result) != len(rows):
        raise ValueError('Duplicate source identity')
    return result


def task(comment, rating, audit, span_record):
    if audit != review(comment):
        raise ValueError('Attribution overlay differs from original comment')
    if not audit['human_only_candidate_after_conflict_filter']:
        raise ValueError('Excluded source attribution cannot enter this candidate set')
    text = comment['comment_original']
    if sha(text.encode()) != comment['comment_sha256'] or any(
            span_record[k] != comment[k] for k in ['comment_sha256', 'rico_id', 'source_row', 'comment_index']):
        raise ValueError('Comment or source-span identity differs')
    if span_record['comment_sample_id'] != comment['sample_id'] or rating['sample_id'] != comment['rating_sample_id']:
        raise ValueError('Parent comment/rating association differs')
    if rating['source_row'] != comment['source_row'] or rating['rico_id'] != comment['rico_id']:
        raise ValueError('Parent rating context differs')
    sections = span_record['sections']
    if span_record['span_state'] != 'exact_original_spans_indexed' or [s['kind'] for s in sections] != KINDS:
        raise ValueError('Only unique ordered source sections can be materialized')
    extracted, previous_end = {}, 0
    for section in sections:
        start, end = section['start'], section['end']
        if type(start) is not int or type(end) is not int or not (previous_end <= start < end <= len(text)):
            raise ValueError('Source Unicode offsets differ')
        value = text[start:end]
        if sha(value.encode()) != section['exact_text_sha256']:
            raise ValueError('Source section hash differs')
        if not value.strip():
            raise ValueError('Whitespace-only source section requires separate review')
        extracted[section['kind']] = value  # No stripping or punctuation repair.
        previous_end = end
    sid = 'uicrit-source-task-' + sha(encode([comment['sample_id'], comment['comment_sha256'], sections]).encode())[:24]
    candidate = {
        'sample_id': sid, 'task_type': 'source_proposed_fix_from_source_standard_and_observation',
        'parent_comment_sample_id': comment['sample_id'], 'parent_comment_sha256': comment['comment_sha256'],
        'rating_sample_id': rating['sample_id'], 'rating_source_cells_sha256': rating['source_cells_sha256'],
        'source_row': comment['source_row'], 'comment_index': comment['comment_index'],
        'rico_id': comment['rico_id'], 'grouping_key': 'rico:' + comment['rico_id'],
        'input_source_fields': {'task_original': rating['task_original'],
                                'source_expected_standard': extracted[KINDS[0]],
                                'source_current_design_observation': extracted[KINDS[1]]},
        'target_source_proposed_fix_original': extracted[KINDS[2]],
        'source_sections': sections, 'source_bbox_original_normalized': comment['bbox_original_normalized'],
        'source_comment_flags': comment['flags'], 'original_source_label': comment['source_label'],
        'attribution_overlay_state': audit['attribution_review_state'],
        'authorship_independently_verified': False, 'official_split': comment['official_split'],
        'suggested_split': None, 'visual_context_available': False, 'image_conditioned_training_ready': False,
        'readiness': 'source_text_candidate_requires_missing_visual_context_review',
        'source_proposal_is_universal_rule': False, 'new_comment_created': False,
        'new_human_preference_vote': False, 'original_text_rewritten': False,
    }
    hits = []
    for section in sections:
        value = extracted[section['kind']]
        for topic, _, pattern in TOPICS:
            for match in re.finditer(pattern, value, re.I):
                start, end = section['start'] + match.start(), section['start'] + match.end()
                hits.append({'task_sample_id': sid, 'comment_sample_id': comment['sample_id'],
                             'comment_sha256': comment['comment_sha256'], 'topic': topic,
                             'source_section_kind': section['kind'], 'start': start, 'end': end,
                             'offset_unit': 'unicode_code_point', 'exact_match_sha256': sha(text[start:end].encode()),
                             'association_type': 'literal_existing_topic_regex_hit',
                             'independent_semantic_classification': False})
    return candidate, hits


def write(folder, groups, manifest):
    files = {}
    for name, rows in groups.items():
        chunk, part = bytearray(), 0
        for row in rows:
            line = (encode(row) + '\n').encode()
            if len(line) > 2 * 1024**2:
                raise ValueError('Derived record exceeds partition bound')
            if len(chunk) + len(line) > 2 * 1024**2:
                files[f'{name}-{part:03d}.jsonl'] = bytes(chunk)
                chunk.clear()
                part += 1
            chunk.extend(line)
        if chunk:
            files[f'{name}-{part:03d}.jsonl'] = bytes(chunk)
    manifest['outputs'] = [{'path': name, 'bytes': len(data), 'sha256': sha(data)} for name, data in files.items()]
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if folder.exists():
        if {p.name for p in folder.iterdir()} != set(files) or any((folder / name).read_bytes() != data for name, data in files.items()):
            raise ValueError('Changed inputs require a new output version')
        state = 'unchanged_after_hash_and_fingerprint_verification'
    else:
        folder.mkdir(parents=True)
        for name, data in files.items():
            (folder / name).write_bytes(data)
        state = 'prepared'
    print(json.dumps({'state': state, 'source_training_candidates': manifest['source_training_candidates'],
                      'literal_topic_hit_records': manifest['literal_topic_hit_records']}))


def build(annotations, overlay, spans, output):
    prior, loaded, manifests = {}, {}, {}
    for name, folder in [('annotations', annotations), ('overlay', overlay), ('spans', spans)]:
        manifests[name], loaded[name] = load(folder)
        prior[str(folder / 'manifest.json')] = sha((folder / 'manifest.json').read_bytes())
    if manifests['annotations']['license'] != 'CC-BY-4.0':
        raise ValueError('Source data license differs')
    for name in ['overlay', 'spans']:
        for path, expected in manifests[name].get('prior_manifest_sha256', {}).items():
            if sha(Path(path).read_bytes()) != expected:
                raise ValueError('Parent provenance differs')
    if manifests['overlay']['source_annotation_manifest_sha256'] != prior[str(annotations / 'manifest.json')]:
        raise ValueError('Attribution overlay belongs to another source')
    comments = indexed(loaded['annotations']['critiques'], 'sample_id')
    ratings = indexed(loaded['annotations']['ratings'], 'sample_id')
    audits = indexed(loaded['overlay']['attribution-review'], 'comment_sample_id')
    candidates, hits = [], []
    for section in loaded['spans']['section-spans']:
        if section['span_state'] != 'exact_original_spans_indexed':
            continue
        comment = comments[section['comment_sample_id']]
        candidate, matches = task(comment, ratings[comment['rating_sample_id']], audits[comment['sample_id']], section)
        candidates.append(candidate)
        hits.extend(matches)
    if len({r['sample_id'] for r in candidates}) != len(candidates):
        raise ValueError('Duplicate derived candidate identity')
    scripts = Path(__file__).parent
    manifest = {
        'state': 'traceable_context_dependent_original_critique_training_candidates_prepared',
        'source_repo': manifests['annotations']['source_repo'], 'source_revision': manifests['annotations']['source_revision'],
        'source_path': 'uicrit_public.csv', 'license': 'CC-BY-4.0',
        'license_url': 'https://creativecommons.org/licenses/by/4.0/',
        'attribution': manifests['annotations']['attribution'], 'prior_manifest_sha256': prior,
        'builder_sha256': sha(Path(__file__).read_bytes()),
        'script_sha256': {name: sha((scripts / name).read_bytes()) for name in [
            'materialize_uicrit_source_tasks.py', 'prepare_distillation.py', 'audit_uicrit_attribution.py']},
        'source_training_candidates': len(candidates), 'source_section_spans_materialized': len(candidates) * 3,
        'existing_unsegmented_source_candidates_retained_in_parent': manifests['spans']['existing_comment_candidates_indexed'] - len(candidates),
        'literal_topic_hit_records': len(hits), 'literal_topic_hit_counts': dict(collections.Counter(r['topic'] for r in hits)),
        'literal_topic_candidate_counts': {topic: len({h['task_sample_id'] for h in hits if h['topic'] == topic})
                                           for topic in sorted({h['topic'] for h in hits})},
        'topic_rules': [{'topic': name, 'label': label, 'regex': pattern} for name, label, pattern in TOPICS],
        'new_source_comments': 0, 'new_human_preference_votes': 0, 'new_screenshots_archived': 0,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': ['Targets are original context-dependent source proposals, not corrected answers or universal aesthetic rules.',
                        'The attribution overlay excludes explicit LLM-prefix conflicts. Remaining source-human labels do not establish independent human authorship.',
                        'No screenshots are present. These are text field candidates requiring missing visual-context review, not image-conditioned training-ready examples.',
                        'Official split remains null; group by external RICO ID before downstream assignment and respect cross-source split-overlap indexes.',
                        'Topic matches reuse prepare_distillation TOPICS literally; they are an exact source-text search index, not independently verified semantic labels.',
                        'Materializing existing sections does not add new comments, original designs, ratings or individual preference votes.'],
    }
    write(output, {'tasks': candidates, 'topic-hits': hits}, manifest)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ['annotations', 'overlay', 'spans', 'output']:
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    build(a.annotations, a.overlay, a.spans, a.output)
