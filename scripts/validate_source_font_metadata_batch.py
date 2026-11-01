#!/usr/bin/env python3
"""Independently reconstruct a source-only font batch with no new design links."""
import argparse
import collections
import fcntl
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re

from gfmetadata import FamilyProto
from google_fonts_family_language_comments import literal_metadata_fields
from validate_uswds_font_metadata import frozen, sha

ROOT = Path(__file__).resolve().parents[1]
REV = 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def validate(cache, output):
    cache, output = cache.resolve(), output.resolve()
    mf = str((output / 'manifest.json').relative_to(ROOT))
    m, groups = frozen(output / 'manifest.json')
    assert (m['source_repo'], m['source_revision']) == ('google/fonts', REV)
    assert m['builder_sha256'] == sha((ROOT / 'scripts/distill_source_font_metadata.py').read_bytes())
    assert m['parser_helper_sha256'] == sha((ROOT / 'scripts/distill_font_knowledge.py').read_bytes())
    assert m['gfmetadata_version'] == importlib.metadata.version('gfmetadata')
    assert m['protobuf_version'] == importlib.metadata.version('protobuf')
    assert {file.name for file in output.iterdir()} == {'manifest.json', 'family-profiles.jsonl', 'design-source-links.jsonl'}
    sources = json.loads((cache / 'sources.json').read_bytes())
    assert 0 < len(sources) <= 6 and len(sources) % 2 == 0
    assert len({(row['revision'], row['path']) for row in sources}) == len(sources)
    raw = {}
    for source in sources:
        assert (source['repo'], source['revision']) == ('google/fonts', REV)
        assert re.fullmatch(r'ofl/[a-z0-9]+/(METADATA\.pb|OFL\.txt)', source['path'])
        data = (cache / source['git_blob_sha']).read_bytes()
        assert 0 < len(data) == source['bytes'] <= 16384 and sha(data) == source['sha256']
        assert hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest() == source['git_blob_sha']
        raw[source['path']] = data
    assert sum(len(data) for data in raw.values()) <= 65536
    assert m['inputs'] == {row['path']: row['sha256'] for row in sources}
    previous = m['prior_source_only_manifest_sha256']
    ordinal = int(output.name.rsplit('-', 1)[1])
    assert list(previous) == [f'catalog/distilled/font-knowledge/source-only-batch-{n:03d}/manifest.json' for n in range(1, ordinal)]
    old_ids, old_source_keys, old_profiles = set(), set(), 0
    for path, expected in previous.items():
        assert sha((ROOT / path).read_bytes()) == expected
        _, old = frozen(ROOT / path)
        for row in old['family-profiles.jsonl']:
            assert row['profile_id'] not in old_ids
            old_ids.add(row['profile_id'])
            reference = row['metadata_reference']
            old_source_keys.add((reference['repo'], reference['revision'], reference['path']))
            old_profiles += 1
    formal_path = ROOT / 'catalog/distilled/font-knowledge/manifest.json'
    assert sha(formal_path.read_bytes()) == m['prior_reference_manifest_sha256']
    _, formal = frozen(formal_path)
    refs = formal_path.parent / 'design-font-references.jsonl'
    assert sha(refs.read_bytes()) == m['prior_reference_sha256']
    assert len(formal['font-families.jsonl']) == 334
    profiles, contexts = [], []
    by_path = {row['path']: row for row in sources}
    for source in sources:
        if not source['path'].endswith('/METADATA.pb'):
            continue
        directory = str(Path(source['path']).parent)
        assert (source['repo'], source['revision'], source['path']) not in old_source_keys
        text = raw[source['path']].decode()
        parsed = literal_metadata_fields(text)
        fields = parsed['literal_scalar_fields_original']
        def values(scope, name):
            return [row['decoded_value_original'] for row in fields if row['source_scope_original'] == scope and row['source_field_original'] == name]
        def one(scope, name):
            result = values(scope, name)
            assert len(result) == 1
            return result[0]
        def message_scope(name, index):
            return [{'message_name_original': name, 'message_occurrence_ordinal': index}]
        def message_count(name):
            return sum(len(row['source_scope_original']) == 1 and row['source_scope_original'][0]['message_name_original'] == name for row in parsed['message_blocks_original'])
        notice_path = directory + '/OFL.txt'
        notice_source = by_path[notice_path]
        notice = raw[notice_path].decode()
        assert one([], 'license') == 'OFL' and 'SIL OPEN FONT LICENSE Version 1.1' in notice
        assert 'Permission is hereby granted' in notice and '"Font Software" refers to the set of files' in notice
        prefix_end = notice.index('This Font Software is licensed under')
        notice_prefix = notice[:prefix_end]
        assert notice_prefix.startswith('Copyright')
        variants = []
        for index in range(message_count('fonts')):
            scope = message_scope('fonts', index)
            variant = {name: one(scope, name) for name in ('name', 'style', 'weight', 'filename', 'post_script_name', 'full_name')}
            assert Path(variant['filename']).name == variant['filename'] and '..' not in variant['filename']
            variant['source_path'] = directory + '/' + variant['filename']
            variants.append(variant)
        axes = [{name: one(message_scope('axes', index), name) for name in ('tag', 'min_value', 'max_value')}
                for index in range(message_count('axes'))]
        root_fields = {row['source_field_original'] for row in fields if not row['source_scope_original']}
        root_fields.update(row['source_scope_original'][0]['message_name_original'] for row in parsed['message_blocks_original'] if len(row['source_scope_original']) == 1)
        encoded = json.dumps([source['path'], source['sha256']], ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
        profile = {'profile_id': 'source-font-family-' + hashlib.sha256(encoded).hexdigest()[:24],
                   **{name: one([], name) for name in ('name', 'designer', 'license', 'date_added')},
                   'category': values([], 'category'), 'subsets': values([], 'subsets'), 'axes': axes, 'font_variants': variants,
                   'source_fields_present': [field.name for field in FamilyProto.DESCRIPTOR.fields if field.name in root_fields],
                   'evidence_type': 'publisher_metadata_only_no_formal_asset_promotion', 'glyph_coverage_independently_checked': False,
                   'metadata_reference': source, 'family_notice_reference': notice_source,
                   'native_font_availability_rechecked': False, 'native_variant_or_visual_verification_performed': False}
        assert profile['profile_id'] not in old_ids
        profiles.append(profile)
        contexts.append({'metadata_reference': source, 'family_notice_reference': notice_source,
                         **parsed, 'notice_copyright_prefix_original': notice_prefix,
                         'notice_prefix_utf8_bytes': len(notice_prefix.encode()), 'notice_original_CRLF_count': notice.count('\r\n'),
                         'source_urls_archives_font_filenames_or_config_paths_executed': False})
    assert profiles == groups['family-profiles.jsonl']
    # Rebuild the narrow, observed empty-link scope independently of the producer.
    def normalized(name):
        import unicodedata
        match = re.fullmatch(r'(.+)--([0-9]{1,4})', name)
        return ' '.join(unicodedata.normalize('NFC', match[1] if match else name).casefold().split())
    new_names = {normalized(row['name']) for row in profiles}
    candidates = [row for row in formal['design-font-references.jsonl'] if row['match_state'] == 'unmatched' and normalized(row['source_font_reference']) in new_names]
    assert not candidates and groups['design-source-links.jsonl'] == [] and m['new_source_only_design_family_links'] == 0
    assert m['source_family_profiles'] == len(profiles) and m['declared_variants'] == sum(len(row['font_variants']) for row in profiles)
    assert all(m[key] == 0 for key in ('formal_font_profiles_promoted', 'native_fonts_downloaded', 'human_preference_labels_created'))
    assert m['raw_material_counters_advanced'] is False
    assert sum(file.stat().st_size for file in output.iterdir()) <= 524288
    return {'state': 'independent_source_only_profile_literal_metadata_notice_provenance_and_empty_design_link_scope_verified',
            'manifest': mf, 'manifest_sha256': sha((output / 'manifest.json').read_bytes()),
            'source_paths': len(sources), 'source_text_bytes': sum(len(data) for data in raw.values()),
            'source_only_profiles': len(profiles), 'declared_variants': m['declared_variants'],
            'literal_metadata_field_occurrences': sum(len(row['literal_scalar_fields_original']) for row in contexts),
            'original_message_blocks': sum(len(row['message_blocks_original']) for row in contexts),
            'frozen_prior_source_only_manifests': len(previous), 'frozen_prior_source_only_profiles': old_profiles,
            'new_design_source_links': 0, 'formal_font_profiles_promoted': 0, 'native_fonts_downloaded': 0,
            'metadata_original_source_contexts': contexts, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
            'validator_sha256': sha(Path(__file__).read_bytes()),
            'independent_literal_source_helper_sha256': sha((ROOT / 'scripts/google_fonts_family_language_comments.py').read_bytes())}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        result = validate(args.cache, args.output)
        raw = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode()
        if args.report.exists():
            assert args.report.read_bytes() == raw
        else:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_bytes(raw)
        print(json.dumps({key: value for key, value in result.items() if key != 'metadata_original_source_contexts'}))
