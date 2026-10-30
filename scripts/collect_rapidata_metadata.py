#!/usr/bin/env python3
"""Acquire only new, bounded, qualified fixed-revision Rapidata JSON metadata."""
import argparse
import datetime
import fcntl
import hashlib
import json
import re
import shutil
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CEILING = 19761152
PACKAGING_RESERVE = 327680
CRITERIA = {'style_preference', 'visual_coherence', 'text_image_alignment'}


def fetch(url, maximum):
    request = urllib.request.Request(url, headers={'User-Agent': 'design-corpus-metadata-intake/1.0'})
    with urllib.request.urlopen(request, timeout=40) as response:
        if response.status != 200:
            raise RuntimeError('Unexpected public metadata source status')
        data = response.read(maximum + 1)
    if len(data) > maximum:
        raise ValueError('Source exceeds metadata byte bound')
    return data


def select(candidates, seen, seen_blobs, maximum, max_files, allow_lfs=False):
    if not 0 < maximum <= CEILING - PACKAGING_RESERVE or not 0 < max_files <= 3:
        raise ValueError('Invalid metadata intake bound')
    eligible = []
    identities = set()
    for item in candidates:
        identity = (item['repo'], item['revision'], item['path'])
        if identity in identities:
            raise ValueError('Duplicate candidate identity')
        identities.add(identity)
        if (identity in seen or (item['criterion'], item['git_blob']) in seen_blobs
                or (item.get('lfs') and not allow_lfs) or not 0 < item['bytes'] <= 12 * 1024 ** 2):
            continue
        eligible.append(item)
    chosen, size, chosen_blobs = [], 0, set()
    for item in sorted(eligible, key=lambda x: (x['bytes'], x['criterion'], x['path'])):
        if len(chosen) == max_files:
            break
        blob = (item['criterion'], item['git_blob'])
        if blob in chosen_blobs or size + item['bytes'] > maximum:
            continue
        chosen.append(item)
        chosen_blobs.add(blob)
        size += item['bytes']
    return chosen


def run(root, batch, maximum, max_files, allow_lfs=False):
    if re.fullmatch(r'batch-[0-9]{3}', batch) is None:
        raise ValueError('Invalid batch name')
    work = root / '.collection-work'
    work.mkdir(exist_ok=True)
    with (work / 'rapidata-metadata-intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        existing = list((root / 'intake/discovery').glob('*-rapidata-annotation-' + batch + '.json'))
        if len(existing) > 1:
            raise ValueError('Ambiguous existing batch specifications')
        cache = work / 'metadata-cache' / ('rapidata-' + batch)
        cache.mkdir(parents=True, exist_ok=True)
        seen, seen_blobs = set(), set()
        for path in (root / 'intake/discovery').glob('*-rapidata-annotation-batch-*.json'):
            if existing and path == existing[0]:
                continue
            for source in json.loads(path.read_text())['sources']:
                seen.add((source['repo'], source['revision'], source['path']))
                seen_blobs.add((source['criterion'], source['git_blob']))
        if existing:
            spec = json.loads(existing[0].read_text())
            chosen = spec['sources']
            if sum(s['bytes'] for s in chosen) > maximum:
                raise ValueError('Existing batch exceeds requested byte bound')
        else:
            plan = json.loads((root / 'catalog/source-expansion-20261026.json').read_text())
            candidates = []
            for source in plan['priority_sources']:
                if source.get('criterion') not in CRITERIA:
                    continue
                if source['data_license'].lower() != 'cdla-permissive-2.0':
                    raise ValueError('Unqualified annotation data license')
                tree_url = 'https://huggingface.co/api/datasets/' + source['repo'] + '/tree/' + source['revision'] + '/raw_files'
                tree = json.loads(fetch(tree_url, 1024 ** 2))
                for item in tree:
                    if item['path'] not in source['preferred_input_files']['criterion_annotations']:
                        continue
                    candidates.append({'repo': source['repo'], 'revision': source['revision'],
                        'path': item['path'], 'criterion': source['criterion'], 'git_blob': item['oid'],
                        'bytes': item['size'], 'lfs': item.get('lfs')})
            chosen = select(candidates, seen, seen_blobs, maximum, max_files, allow_lfs)
            if not chosen:
                return {'state': 'no_unprocessed_qualified_file_fits_bound', 'new_source_files': 0}
        if shutil.disk_usage(root).free < 6 * 1024 ** 3 + sum(s['bytes'] for s in chosen) * 3:
            raise RuntimeError('Cloud free-disk reserve reached')
        entries = []
        for item in chosen:
            identity = (item['repo'], item['revision'], item['path'])
            if identity in seen or (item['criterion'], item['git_blob']) in seen_blobs:
                raise ValueError('Source file or same-criterion Git blob was processed previously')
            lfs_sha = item.get('lfs_sha256') or (item.get('lfs') or {}).get('oid')
            if lfs_sha and (not allow_lfs or not item['path'].endswith('.json')
                            or re.fullmatch('[0-9a-f]{64}', lfs_sha) is None):
                raise ValueError('LFS intake requires an explicitly selected bounded JSON source')
            name = item.get('cache_file') or hashlib.sha256(json.dumps(identity).encode()).hexdigest() + '.json'
            if Path(name).name != name:
                raise ValueError('Cache filename leaves metadata cache')
            target = cache / name
            if target.exists():
                data = target.read_bytes()
            else:
                url = 'https://huggingface.co/datasets/' + item['repo'] + '/resolve/' + item['revision'] + '/' + urllib.parse.quote(item['path'])
                data = fetch(url, item['bytes'])
            object_bytes = data
            if lfs_sha:
                object_bytes = ('version https://git-lfs.github.com/spec/v1\n'
                                'oid sha256:' + lfs_sha + '\nsize ' + str(item['bytes']) + '\n').encode()
            git_blob = hashlib.sha1(b'blob ' + str(len(object_bytes)).encode() + b'\0' + object_bytes).hexdigest()
            digest = hashlib.sha256(data).hexdigest()
            if len(data) != item['bytes'] or git_blob != item['git_blob'] or item.get('sha256', digest) != digest:
                raise ValueError('Pinned metadata Git blob, SHA or byte length mismatch')
            if lfs_sha and (digest != lfs_sha or (item.get('lfs') or {}).get('size', len(data)) != len(data)):
                raise ValueError('LFS annotation bytes differ from the publisher SHA/size')
            if not isinstance(json.loads(data).get('results'), list):
                raise ValueError('Unsupported source annotation document')
            if not target.exists():
                target.write_bytes(data)
            entry = {k: item[k] for k in ('repo', 'revision', 'path', 'criterion', 'git_blob', 'bytes')}
            entries.append({**entry, 'sha256': digest, 'cache_file': name, 'data_license': 'CDLA-Permissive-2.0',
                'license_evidence': 'intake/discovery/20261026-rapidata-evidence.json',
                'status': 'annotation_metadata_cached_only_images_not_downloaded'})
            if lfs_sha:
                entries[-1]['lfs_sha256'] = lfs_sha
                entries[-1]['source_storage'] = 'git_lfs_json'
        original = json.loads((root / 'intake/discovery/20261026-rapidata-annotation-batch-001.json').read_text())
        notice = original['license_text']
        data = (root / 'catalog/distilled/rapidata/batch-001/CDLA-Permissive-2.0.txt').read_bytes()
        if hashlib.sha256(data).hexdigest() != notice['sha256']:
            raise ValueError('Existing license notice SHA mismatch')
        (cache / notice['cache_file']).write_bytes(data)
        if not existing:
            now = datetime.datetime.now(ZoneInfo('Asia/Shanghai'))
            spec = {'created_at': now.isoformat(), 'kind': 'bounded_annotation_metadata_subset', 'sources': entries,
                'new_metadata_bytes': sum(s['bytes'] for s in entries),
                'conservative_metadata_ceiling_from_last_verified_queue_bytes': CEILING,
                'reserved_packaging_bytes': PACKAGING_RESERVE,
                'metadata_budget_scope': 'Current-workspace metadata cache only; historical unavailable raw queue not modified or promoted.',
                'original_queue_currently_reverified': False, 'raw_images_downloaded': 0,
                'license_text': notice,
                'source_identity_deduplication': 'All previous batch specs, repo/revision/path and same-criterion Git blob.'}
            destination = root / 'intake/discovery' / (now.strftime('%Y%m%d') + '-rapidata-annotation-' + batch + '.json')
            destination.write_text(json.dumps(spec, indent=2) + '\n')
        return {'state': 'existing_batch_cache_verified' if existing else 'new_fixed_revision_metadata_collected',
                'batch': batch, 'source_files': len(entries), 'metadata_bytes': sum(s['bytes'] for s in entries),
                'new_raw_images': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch', required=True)
    parser.add_argument('--max-bytes', type=int, default=CEILING - PACKAGING_RESERVE)
    parser.add_argument('--max-files', type=int, default=3)
    parser.add_argument('--include-lfs-json', action='store_true', help='Also allow bounded qualified JSON payloads verified by LFS SHA and pointer Git blob')
    args = parser.parse_args()
    print(json.dumps(run(ROOT, args.batch, args.max_bytes, args.max_files, args.include_lfs_json), indent=2))
