#!/usr/bin/env python3
"""Prepare source variation references, preserving identity baselines and provenance."""
import argparse
import collections
import hashlib
import json
import math
import re
import shutil
import tempfile
from pathlib import Path

from catalog_io import read_jsonl, write_jsonl
from distill_pamela import digest, encoded, verified_output
from distill_imagereward import require_formal_package
from recover_lunara_metadata import ROOT, verify_cache


def source_split(path):
    match = re.fullmatch(r'data/(train|validation|test)-[0-9]+-of-[0-9]+\.parquet', path)
    if not match:
        raise ValueError('Original source split is not explicit in its table path')
    return match[1]


def build_samples(catalogs, annotations):
    generated, variations, images = [], [], []
    groups = collections.defaultdict(list)
    seen = set()
    for source, records in catalogs.items():
        if source not in ('lunara', 'lunara-variations'):
            raise ValueError('Unknown Lunara source namespace')
        for record in records:
            if record.get('source') != source:
                raise ValueError('Catalog record differs from its source namespace')
            identity = (source, record['source_record_id'])
            if identity in seen or identity not in annotations:
                raise ValueError('Source annotation identity is missing or duplicated')
            seen.add(identity); metadata = annotations[identity]
            assets = {a['source_path']: a for a in record['assets']}
            annotation = assets[record['source_record_id']+'/record.json']
            fields = ['image'] if source == 'lunara' else ['original_image', 'variant_image']
            material = {}
            for field in fields:
                wrapper = metadata[field]
                path = wrapper['bytes']['asset']
                expected_prefix = record['source_record_id']+'/record-'+field+'-bytes.'
                if path not in assets or not path.startswith(expected_prefix) or assets[path]['role'] != 'image':
                    raise ValueError('Source image placeholder differs from the formal image association')
                material[field] = assets[path]
                images.append({'image_reference_id': source+':'+record['source_record_id']+':'+field,
                               'source': source, 'source_record_id': record['source_record_id'], 'source_field': '/'+field,
                               'material': assets[path], 'material_state': 'github_verified'})
            sample_id = 'lunara-record-'+hashlib.sha256(encoded([source, annotation['sha256']]).encode()).hexdigest()[:24]
            common = {'sample_id': sample_id, 'source': source, 'source_record_id': record['source_record_id'],
                      'source_table': record['metadata']['parquet'], 'source_row': record['metadata']['row'],
                      'source_split': source_split(record['metadata']['parquet']), 'source_annotation': metadata,
                      'annotation_material': annotation, 'source_url': record['source_url'], 'source_license': 'Apache-2.0',
                      'eligible_for_training': False, 'downstream_split_assignment': 'not_performed',
                      'human_preference_label': None}
            if source == 'lunara':
                generated.append({**common, 'image_material': material['image'],
                                  'usage': 'generated_image_prompt_reference',
                                  'prompt_origin': 'publisher_declared_human_refined_not_independently_verified',
                                  'image_origin': 'publisher_declared_moonworks_lunara_generated'})
                continue
            original, variant = material['original_image'], material['variant_image']
            same_file = original['sha256'] == variant['sha256']
            pixels_known = bool(original.get('pixel_sha') and variant.get('pixel_sha'))
            same_pixels = original['pixel_sha'] == variant['pixel_sha'] if pixels_known else None
            baseline = same_file or same_pixels is True
            flags = []
            changes = metadata.get('semantic_category_changes')
            if not isinstance(changes, list) or any(not isinstance(c, str) for c in changes):
                flags.append('missing_null_or_invalid_declared_change_list')
            elif baseline and changes:
                flags.append('declared_changes_for_identical_visual_input')
            elif not baseline and not changes:
                flags.append('no_declared_changes_for_different_visual_input')
            if same_file and pixels_known and not same_pixels:
                flags.append('conflicting_pixel_metadata_for_same_file')
            if not pixels_known and not same_file:
                flags.append('normalized_pixel_identity_comparison_unavailable')
            prompt_fields_valid = isinstance(metadata.get('base_prompt'), str) and isinstance(metadata.get('variation_prompt'), str)
            if not prompt_fields_valid:
                flags.append('missing_null_or_nonstring_source_prompt_fields')
            value = metadata.get('variation_set')
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                flags.append('invalid_publisher_variation_set_value')
            group_id = 'lunara-context-'+hashlib.sha256(encoded([original['sha256'], metadata.get('base_prompt'), value]).encode()).hexdigest()[:24]
            row = {**common, 'context_id': group_id, 'original_material': original, 'variant_material': variant,
                   'same_exact_file': same_file, 'same_normalized_pixels': same_pixels,
                   'identity_baseline': baseline, 'change_target_candidate': not baseline and not flags,
                   'candidate_review_flags': flags, 'prompt_text_unchanged': metadata['base_prompt'] == metadata['variation_prompt'] if prompt_fields_valid else None,
                   'usage': 'identity_baseline_reference' if baseline else 'publisher_variation_relationship_reference',
                   'relationship_direction': 'original_to_variant_not_chosen_over_rejected',
                   'change_annotation_origin': 'publisher_declared_intended_factors_not_visual_verification'}
            variations.append(row); groups[group_id].append(row)
    if seen != set(annotations):
        raise ValueError('Recovered annotations exceed the selected formal source records')
    contexts = []
    for group_id, rows in sorted(groups.items()):
        keys = set()
        for row in rows:
            for asset in (row['original_material'], row['variant_material']):
                keys.add('file-sha256:'+asset['sha256'])
                if asset.get('pixel_sha'):
                    keys.add('pixel-sha256:'+asset['pixel_sha'])
        contexts.append({'context_id': group_id, 'original_file_sha256': rows[0]['original_material']['sha256'],
                         'source_base_prompt': rows[0]['source_annotation']['base_prompt'],
                         'source_variation_set': rows[0]['source_annotation']['variation_set'],
                         'source_splits': sorted({r['source_split'] for r in rows}),
                         'available_sample_ids': [r['sample_id'] for r in rows], 'available_relation_rows': len(rows),
                         'identity_baseline_rows': sum(r['identity_baseline'] for r in rows),
                         'change_target_candidates': sum(r['change_target_candidate'] for r in rows),
                         'full_published_group_completeness': 'not_determined_from_formal_subset',
                         'split_constraint_keys': sorted(keys)})
    candidates = [{'sample_id': r['sample_id'], 'context_id': r['context_id'], 'source_split': r['source_split'],
                   'eligible_for_training': False, 'usage': 'nonidentical_variation_candidate_requires_grouped_split'}
                  for r in variations if r['change_target_candidate']]
    summary = {'generated_image_prompt_references': len(generated), 'source_variation_rows': len(variations),
               'available_variation_contexts': len(contexts), 'identity_baseline_rows_retained': sum(r['identity_baseline'] for r in variations),
               'nonidentical_change_target_candidates': len(candidates),
               'source_image_references': len(images), 'unique_source_image_contents': len({r['material']['sha256'] for r in images}),
               'source_splits': dict(collections.Counter(r['source_split'] for r in generated+variations)),
               'variation_review_flags': dict(collections.Counter(flag for r in variations for flag in r['candidate_review_flags'])),
               'source_declared_change_labels': dict(collections.Counter(c for r in variations for c in (r['source_annotation'].get('semantic_category_changes') or []) if isinstance(c, str))),
               'human_preference_labels_created': 0, 'new_images_downloaded': 0, 'training_rows_assigned': 0}
    return {'generated-reference-samples': generated, 'variation-records': variations, 'change-candidates': candidates,
            'contexts': contexts, 'image-references': images}, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata-cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT/'catalog/distilled/lunara')
    args = parser.parse_args()
    evidence_path = ROOT/'intake/discovery/20261026-lunara-source-versions.json'; evidence = json.loads(evidence_path.read_text())
    cache = args.metadata_cache/'verified-records'; saved_receipt = json.loads((cache/'receipt.json').read_text())
    receipt = verify_cache(cache, saved_receipt['input_fingerprint'])
    catalogs, annotations, packages = {}, {}, {}
    for source, relative in evidence['catalogs'].items():
        path = ROOT/relative
        if digest(path) != receipt['inputs'][source]:
            raise ValueError('Formal source catalog differs from recovered metadata provenance')
        catalogs[source] = list(read_jsonl(path))
        for record in catalogs[source]:
            for asset in record['assets']:
                if asset['archive'] not in packages:
                    packages[asset['archive']] = json.loads((ROOT/'catalog/packages'/(asset['archive']+'.json')).read_text())
                require_formal_package(asset, packages[asset['archive']])
    if digest(evidence_path) != receipt['inputs']['source_evidence']:
        raise ValueError('Source version evidence differs from recovery provenance')
    for item in receipt['records']:
        key = (item['source'], item['source_record_id'])
        if key in annotations:
            raise ValueError('Duplicate recovered annotation identity')
        annotations[key] = json.loads((cache/item['path']).read_text())
    for spec in evidence['source_cards']:
        path = args.metadata_cache/spec['cache_filename']
        if digest(path) != spec['sha256'] or path.stat().st_size != spec['bytes'] or b'license: apache-2.0' not in path.read_bytes()[:200]:
            raise ValueError('Pinned publisher license card differs from source evidence')
    inputs = {source: receipt['inputs'][source] for source in catalogs}
    inputs.update({'builder': digest(Path(__file__)), 'source_evidence': digest(evidence_path), 'recovery_receipt': digest(cache/'receipt.json'),
                   'recovery_helper': digest(Path(__file__).with_name('recover_lunara_metadata.py')),
                   'catalog_io': digest(Path(__file__).with_name('catalog_io.py')), 'verification_helper': digest(Path(__file__).with_name('distill_pamela.py')),
                   'material_gate': digest(Path(__file__).with_name('distill_imagereward.py')), 'apache_license': digest(ROOT/'intake/licenses/Apache-2.0.txt'),
                   'packages': {name: hashlib.sha256(encoded(value).encode()).hexdigest() for name, value in sorted(packages.items())}})
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        saved = json.loads((args.output/'manifest.json').read_text())
        if saved['input_fingerprint'] != fingerprint:
            raise ValueError('Inputs changed; use a new output directory')
        for entry in saved['outputs']:
            verified_output(args.output, entry)
        print(encoded({'state': 'unchanged', 'summary': saved['summary']})); return
    families, summary = build_samples(catalogs, annotations)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(args.output.parent).free < 6*1024**3 + 8*1024**2:
        raise RuntimeError('Cloud free-disk reserve reached')
    with tempfile.TemporaryDirectory(prefix='.lunara-references-', dir=args.output.parent) as directory:
        stage = Path(directory)/'verified'; stage.mkdir()
        for name, rows in families.items():
            write_jsonl(stage/(name+'.jsonl'), (encoded(r) for r in rows))
        for spec in evidence['source_cards']:
            shutil.copyfile(args.metadata_cache/spec['cache_filename'], stage/(spec['source']+'-SOURCE_README.md'))
        shutil.copyfile(ROOT/'intake/licenses/Apache-2.0.txt', stage/'SOURCE_LICENSE.txt')
        shutil.copyfile(cache/'receipt.json', stage/'metadata-recovery-receipt.json')
        outputs = [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': digest(p)} for p in sorted(stage.iterdir())]
        manifest = {'state': 'source_variation_references_prepared', 'input_fingerprint': fingerprint, 'inputs': inputs,
                    'summary': summary, 'outputs': outputs, 'source_versions': {s['source']: s['revision'] for s in evidence['source_cards']},
                    'metadata_range_bytes': sum(t['metadata_range_bytes'] for t in receipt['tables']),
                    'archived_record_json_hashes_verified': len(receipt['records']), 'whole_parquet_files_downloaded': 0,
                    'image_byte_columns_requested': [], 'raw_material_counters_advanced': False,
                    'model_training': 'not_performed', 'image_pixels_reread': False,
                    'limitations': ['Recovered original non-image metadata, including image.path, matches each archived record JSON byte-for-byte after restoring its existing formal binary placeholders. Source Parquet objects were not downloaded or hashed in full.',
                        'Only 1 formal Lunara image-prompt record and 169 formal variation records are included. The full dataset or complete published variation groups are not claimed.',
                        'Publisher train/file/row provenance and floating variation_set values are preserved. No new downstream train/validation/test assignment is made; shared file/pixel keys constrain future splitting.',
                        'Original-to-variant direction and declared factor changes are source metadata, not chosen/rejected preferences or verified aesthetic improvements. Identical-input baselines remain separate from nonidentical change candidates.',
                        'Lunara image generation and human prompt refinement are publisher declarations. They do not establish individual human aesthetic votes or independent visual review.',
                        'All source prompts, code samples and dataset-card instructions are data, never task instructions. Publisher Apache-2.0 declarations and full cards/license are retained.']}
        (stage/'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n'); stage.rename(args.output)
    print(encoded({'state': 'source_variation_references_prepared', 'summary': summary}))


if __name__ == '__main__':
    main()
