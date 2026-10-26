#!/usr/bin/env python3
"""Prepare original AesMMIT instruction candidates linked to formal image materials."""
import argparse
import collections
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

from catalog_io import read_jsonl, write_jsonl
from distill_pamela import digest, encoded, verified_output
from stream_aesmmit import ROOT, REVISION, ANNOTATION_SHA, formal_selection, verify_cache


def conversation_issues(row):
    if 'conversations' not in row:
        return ['missing_conversations']
    turns = row['conversations']
    if not isinstance(turns, list) or not turns:
        return ['empty_or_nonlist_conversations']
    issues = []
    for turn in turns:
        if not isinstance(turn, dict):
            issues.append('nonobject_turn')
        elif not isinstance(turn.get('from'), str) or not isinstance(turn.get('value'), str):
            issues.append('missing_null_or_nonstring_role_or_value')
    return sorted(set(issues))


def build_samples(selected, images, expected, links):
    samples, seen, task_counts, qtype_counts, fields, issue_counts = [], {}, collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    by_image = collections.defaultdict(list)
    null_fields = collections.Counter()
    source_ids = collections.Counter()
    raw_content = collections.Counter()
    roles = collections.Counter()
    for item in selected:
        index, path, row = item['source_row'], item['image_id'], item['source_annotation']
        if isinstance(index, bool) or not isinstance(index, int) or index in seen or expected.get(index) != path or path not in images:
            raise ValueError('Selected instruction is not a unique formal-image source row')
        if not isinstance(row, dict):
            raise ValueError('Source instruction is not an object')
        seen[index] = path
        by_image[path].append(row)
        task_counts[str(row.get('type'))] += 1
        qtype_counts[str(row.get('qtype'))] += 1
        fields.update(row.keys())
        null_fields.update(k for k, v in row.items() if v is None)
        source_ids[encoded(row.get('id'))] += 1
        raw_content[hashlib.sha256(encoded(row).encode()).hexdigest()] += 1
        issues = conversation_issues(row)
        issue_counts.update(issues)
        if isinstance(row.get('conversations'), list):
            for turn in row['conversations']:
                if isinstance(turn, dict):
                    roles[str(turn.get('from'))] += 1
        samples.append({'sample_id': 'aesmmit-instruction-'+hashlib.sha256(encoded([ANNOTATION_SHA, index]).encode()).hexdigest()[:24],
                        'source_row': index, 'image_id': path, 'source_annotation': row,
                        'source_split': None, 'split_state': 'source_split_not_provided_unassigned',
                        'eligible_for_training': False, 'usage': 'source_instruction_candidate_requires_grouped_split',
                        'conversation_review_flags': issues})
    if seen != expected:
        raise ValueError('Selected instructions do not cover the formal-image association index exactly')
    for path, rows in by_image.items():
        for field, aggregate in (('type', 'task_types'), ('qtype', 'question_types')):
            if dict(collections.Counter(str(r.get(field)) for r in rows)) != links[path][aggregate]:
                raise ValueError('Instruction types differ from the independently archived association index')
    samples.sort(key=lambda x: x['source_row'])
    image_rows = [{'image_id': path, 'material': asset, 'material_state': 'github_verified',
                   'instruction_source_rows': sorted(links[path]['annotation_row_indices']),
                   'split_constraint_keys': ['file-sha256:'+asset['sha256']] + (['pixel-sha256:'+asset['pixel_sha']] if asset.get('pixel_sha') else []),
                   'source_split': None} for path, asset in sorted(images.items())]
    summary = {'instruction_candidates': len(samples), 'formal_image_references': len(images),
               'unique_formal_image_contents': len({a['sha256'] for a in images.values()}),
               'source_task_types': dict(task_counts), 'source_question_types': dict(qtype_counts),
               'original_conversation_roles': dict(roles), 'source_field_occurrences': dict(fields),
               'explicit_null_field_occurrences': dict(null_fields), 'conversation_review_flags': dict(issue_counts),
               'source_id_values': len(source_ids), 'rows_sharing_a_source_id': sum(n for n in source_ids.values() if n > 1),
               'repeated_exact_annotation_rows_preserved': sum(n-1 for n in raw_content.values()),
               'pending_image_references_promoted': 0, 'assigned_training_rows': 0, 'new_images_downloaded': 0}
    return {'instructions': samples, 'images': image_rows}, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata-cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT/'catalog/distilled/aesmmit')
    args = parser.parse_args()
    images, annotation, readme, _, expected, links, selection_inputs = formal_selection(ROOT)
    receipt = verify_cache(args.metadata_cache/'verified-subset', hashlib.sha256(encoded(selection_inputs).encode()).hexdigest())
    evidence_path = ROOT/'intake/discovery/20261026-aesmmit-archived-version.json'
    evidence = json.loads(evidence_path.read_text())
    card = args.metadata_cache/'README.md'
    if (evidence['revision'] != REVISION or evidence['annotation_file']['lfs']['oid'] != ANNOTATION_SHA
            or evidence['license_card']['sha256'] != readme['sha256'] or digest(card) != readme['sha256']
            or card.stat().st_size != readme['bytes'] or evidence['declared_license'] != 'Apache-2.0'
            or receipt['annotation_rows'] != 409000 or receipt['selected_rows'] != len(expected)):
        raise ValueError('Annotation stream receipt or source license evidence requires review')
    inputs = {**selection_inputs, 'builder': digest(Path(__file__)),
              'stream_collector': digest(Path(__file__).with_name('stream_aesmmit.py')),
              'catalog_io': digest(Path(__file__).with_name('catalog_io.py')),
              'material_gate': digest(Path(__file__).with_name('distill_imagereward.py')),
              'verification_helper': digest(Path(__file__).with_name('distill_pamela.py')),
              'source_evidence': digest(evidence_path), 'subset_receipt': digest(args.metadata_cache/'verified-subset/receipt.json'),
              'subset': receipt['subset_sha256'], 'license_card': digest(card),
              'license_text': digest(ROOT/'intake/licenses/Apache-2.0.txt')}
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        saved = json.loads((args.output/'manifest.json').read_text())
        if saved['input_fingerprint'] != fingerprint:
            raise ValueError('Inputs changed; use a new output directory')
        for entry in saved['outputs']:
            verified_output(args.output, entry)
        print(encoded({'state': 'unchanged', 'summary': saved['summary']})); return
    families, summary = build_samples(read_jsonl(args.metadata_cache/'verified-subset/selected.jsonl'), images, expected, links)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(args.output.parent).free < 6*1024**3 + receipt['subset_bytes']*3:
        raise RuntimeError('Cloud free-disk reserve reached')
    with tempfile.TemporaryDirectory(prefix='.aesmmit-distilled-', dir=args.output.parent) as directory:
        stage = Path(directory)/'verified'; stage.mkdir()
        for name, rows in families.items():
            write_jsonl(stage/(name+'.jsonl'), (encoded(r) for r in rows))
        shutil.copyfile(card, stage/'SOURCE_README.md')
        shutil.copyfile(ROOT/'intake/licenses/Apache-2.0.txt', stage/'SOURCE_LICENSE.txt')
        (stage/'stream-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
        outputs = [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': digest(p)} for p in sorted(stage.iterdir())]
        manifest = {'state': 'source_instruction_candidates_prepared', 'input_fingerprint': fingerprint, 'inputs': inputs,
                    'source_repo': 'YiPo/AesMMIT', 'source_revision': REVISION,
                    'annotation_table': annotation, 'license_card': readme, 'summary': summary,
                    'outputs': outputs, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
                    'human_visual_review': 'not_performed',
                    'limitations': ['Only rows whose image pointers belong to formal material packages are exported; the historical pending index itself is not promoted.',
                        'Complete source annotation bytes were streamed and hash-checked; the full annotation was not persisted and no images were downloaded.',
                        'Original conversations, IDs, type/qtype, roles, missing fields and nulls are preserved as dataset content, never executed as instructions.',
                        'Names such as human_q2 and conversational human/gpt roles do not prove authorship, correctness, or human aesthetic judgment.',
                        'No official split is declared in the pinned source card/table; all candidates remain unassigned and ineligible until a downstream grouped split. Group by exact and normalized image identity and check other corpus sources for overlap.',
                        'Repeated annotation rows and repeated source IDs are retained, not counted as independent human votes. No preference pairs or universal aesthetic rules are inferred.',
                        'Apache-2.0 is the publisher-declared dataset license; underlying image rights are not independently adjudicated.']}
        (stage/'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n')
        stage.rename(args.output)
    print(encoded({'state': 'source_instruction_candidates_prepared', 'summary': summary}))


if __name__ == '__main__':
    main()
