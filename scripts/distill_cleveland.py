#!/usr/bin/env python3
"""Index individually CC0-flagged museum facts without inventing aesthetic labels."""
import argparse
import collections
import hashlib
import json
import shutil
import tempfile
import unicodedata
from pathlib import Path

from catalog_io import read_jsonl
from distill_pamela import digest, encoded, verified_output
from distill_imagereward import require_formal_package

ROOT = Path(__file__).resolve().parents[1]


def metadata_terms(metadata):
    fields = [(name, metadata[name]) for name in ('title', 'type', 'technique', 'creation_date') if name in metadata]
    fields.extend(('culture/'+str(i), value) for i, value in enumerate(metadata.get('culture') or []))
    for i, creator in enumerate(metadata.get('creators') or []):
        if not isinstance(creator, dict):
            raise ValueError('Creator metadata requires review')
        for key in ('description', 'role', 'qualifier', 'birth_year', 'death_year', 'name_in_original_language'):
            if key in creator:
                fields.append(('creators/'+str(i)+'/'+key, creator[key]))
    return [{'source_field': '/'+field, 'original_value': value,
             'search_key': ' '.join(unicodedata.normalize('NFC', value).casefold().split())}
            for field, value in fields if isinstance(value, str) and value]


def build_knowledge(records):
    works, terms, seen, kinds = [], [], set(), collections.Counter()
    empty_creators = multi_creators = creator_objects = 0
    for index, record in enumerate(records):
        data = record['metadata']
        source_id = record['source_record_id']
        if record.get('source') != 'cleveland' or str(data.get('id')) != source_id or source_id in seen:
            raise ValueError('Museum object identity is missing or ambiguous')
        if data.get('share_license_status') != 'CC0' or record.get('license') != 'CC0 for individually flagged records':
            raise ValueError('Museum object is not individually flagged CC0')
        if not isinstance(data.get('culture'), list) or not isinstance(data.get('creators'), list):
            raise ValueError('Source culture or creator arrays require review')
        images = [a for a in record['assets'] if a['role'] == 'image']
        if len(images) != 1 or images[0]['source_path'] != source_id+'.jpg':
            raise ValueError('Museum object image association requires review')
        seen.add(source_id)
        artwork_id = 'cleveland:'+source_id
        observation_id = 'cleveland-observation-'+hashlib.sha256(encoded([data, images]).encode()).hexdigest()[:24]
        works.append({'artwork_id': artwork_id, 'observation_id': observation_id, 'source_catalog_row': index,
                      'source_metadata': data, 'image_material': images[0], 'material_state': 'github_verified',
                      'license_status': {'source_field': '/share_license_status', 'original_value': data['share_license_status'],
                                         'designation': 'CC0-1.0', 'scope': 'this_source_object_image_and_metadata'},
                      'source_url': record['source_url'], 'usage': 'art_reference_retrieval_knowledge',
                      'source_split': None, 'evidence_type': 'museum_published_catalog_facts',
                      'aesthetic_preference_label': None, 'human_visual_review': 'not_performed'})
        terms.extend({'artwork_id': artwork_id, 'observation_id': observation_id, **term} for term in metadata_terms(data))
        kinds[str(data.get('type'))] += 1
        empty_creators += len(data['creators']) == 0
        multi_creators += len(data['creators']) > 1
        creator_objects += len(data['creators'])
    summary = {'artwork_knowledge_records': len(works), 'unique_formal_image_contents': len({r['image_material']['sha256'] for r in works}),
               'source_field_search_references': len(terms), 'source_object_types': dict(kinds),
               'records_with_empty_creator_arrays_preserved': empty_creators,
               'records_with_multiple_creator_entries_preserved': multi_creators,
               'original_creator_entries': creator_objects, 'creator_identity_merges_performed': 0,
               'date_strings_converted_to_inferred_years': 0, 'human_preference_labels_created': 0, 'new_images_downloaded': 0}
    return {'artwork-knowledge': works, 'source-field-search': terms}, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'catalog/distilled/cleveland')
    args = parser.parse_args()
    catalog = ROOT/'catalog/art-design-reference/open-museum/cleveland.jsonl'
    evidence_path = ROOT/'intake/discovery/20261026-cleveland-license-evidence.json'
    legal = ROOT/'intake/licenses/CC0-1.0.txt'
    evidence = json.loads(evidence_path.read_text())
    legal_bytes = legal.read_bytes()
    if (evidence['license_text']['sha256'] != digest(legal)
            or hashlib.sha1(b'blob '+str(len(legal_bytes)).encode()+b'\0'+legal_bytes).hexdigest() != evidence['license_text']['git_blob']):
        raise ValueError('CC0 legal text differs from the recorded publisher source')
    records = list(read_jsonl(catalog)); packages = {}
    for record in records:
        for asset in record['assets']:
            if asset['archive'] not in packages:
                packages[asset['archive']] = json.loads((ROOT/'catalog/packages'/(asset['archive']+'.json')).read_text())
            require_formal_package(asset, packages[asset['archive']])
    inputs = {'catalog': digest(catalog), 'license_evidence': digest(evidence_path), 'legal_text': digest(legal),
              'builder': digest(Path(__file__)), 'material_gate': digest(Path(__file__).with_name('distill_imagereward.py')),
              'catalog_io': digest(Path(__file__).with_name('catalog_io.py')),
              'verification_helper': digest(Path(__file__).with_name('distill_pamela.py')),
              'packages': {name: hashlib.sha256(encoded(p).encode()).hexdigest() for name, p in sorted(packages.items())}}
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        saved = json.loads((args.output/'manifest.json').read_text())
        if saved['input_fingerprint'] != fingerprint:
            raise ValueError('Inputs changed; use a new output directory')
        for entry in saved['outputs']:
            verified_output(args.output, entry)
        print(encoded({'state': 'unchanged', 'summary': saved['summary']})); return
    families, summary = build_knowledge(records)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(args.output.parent).free < 6*1024**3 + 4*1024**2:
        raise RuntimeError('Cloud free-disk reserve reached')
    with tempfile.TemporaryDirectory(prefix='.cleveland-knowledge-', dir=args.output.parent) as directory:
        stage = Path(directory)/'verified'; stage.mkdir()
        for name, rows in families.items():
            (stage/(name+'.jsonl')).write_text(''.join(encoded(r)+'\n' for r in rows), encoding='utf-8')
        shutil.copyfile(legal, stage/'SOURCE_LICENSE.txt')
        outputs = [{'path': p.name, 'bytes': p.stat().st_size, 'sha256': digest(p)} for p in sorted(stage.iterdir())]
        manifest = {'state': 'source_artwork_reference_prepared', 'input_fingerprint': fingerprint, 'inputs': inputs,
                    'summary': summary, 'outputs': outputs, 'source': 'Cleveland Museum of Art',
                    'catalog_snapshot_verified_at_commit': evidence['archived_catalog_snapshot_verified_at_commit'],
                    'license_evidence': str(evidence_path.relative_to(ROOT)), 'raw_material_counters_advanced': False,
                    'model_training': 'not_performed', 'image_pixels_reread': False,
                    'limitations': ['Only individually CC0-flagged objects already present in formal material packages are exported. This is not a blanket license for all museum works.',
                        'Metadata is the original repository catalog snapshot. Current policy evidence is separate and does not assert that the current artwork API contains identical facts.',
                        'Source metadata, creator arrays, roles, qualifiers, nulls, empty lists, approximate dates and ranges are retained. No authorship resolution, inferred numeric year or aesthetic ranking is created.',
                        'Search keys only normalize Unicode, case and whitespace; each keeps the exact original field value and path. A date search key is not a precise historical date.',
                        'No new artwork images were downloaded, archive bytes rehydrated, image pixels reread, model trained or manual visual review performed.']}
        (stage/'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n')
        stage.rename(args.output)
    print(encoded({'state': 'source_artwork_reference_prepared', 'summary': summary}))


if __name__ == '__main__':
    main()
