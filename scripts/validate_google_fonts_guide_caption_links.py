"""Independent complete figure/caption, original URL, typed reference and source-grant audit."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import re

from validate_google_fonts_guide_native_urls import source_links
from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import digest, frozen, sha, span

ROOT = Path(__file__).resolve().parents[1]
PLAN = 'intake/discovery/20261101-google-fonts-knowledge-guide-caption-links-001-plan.json'
PLAN_SHA = 'e7eb95debe400934555831d4c7639823414b51d1e2b64827915f55eb871562b2'
SCOPE_KEYS = ('frozen_original_glossary_manifests', 'frozen_original_guide_knowledge_manifests', 'completed_guide_paragraph_native_link_manifests')
SCRIPTS = ['distill_google_fonts_guide_caption_links.py', 'collect_source_font_metadata.py',
           'distill_google_fonts_knowledge_increment.py', 'distill_rico_annotation_metadata.py',
           'google_fonts_guide_native_urls.py', 'google_fonts_knowledge_source.py',
           'distill_uswds_type_spacing.py', 'distill_uswds_font_metadata.py']


def validate(output):
    output = output.resolve(); mf = str((output / 'manifest.json').relative_to(ROOT)); m, actual = frozen(output / 'manifest.json')
    assert m['state'] == 'original_complete_guide_caption_literal_native_reference_prepared'
    assert m['plan'] == PLAN and sha((ROOT / PLAN).read_bytes()) == PLAN_SHA
    p = json.loads((ROOT / PLAN).read_bytes()); fp = m['input_fingerprint']
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['source_repo'], p['source_revision'], p['data_license']) == ('google/fonts', 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0', 'CC-BY-SA-4.0')
    assert str(output.relative_to(ROOT)) == p['output'] == 'catalog/distilled/google-fonts-knowledge/guide-caption-links-001'
    assert (p['maximum_new_download_bytes'], p['maximum_new_payload_bytes'], p['minimum_free_bytes'], p['pending_archive_limit_bytes']) == (0, 65536, 6442450944, 8589934592)
    assert set(fp) == {'plan_sha256', 'parent_context_link_manifest_sha256', *SCOPE_KEYS, 'source_body_and_grants_sha256', 'scripts'}
    assert fp['plan_sha256'] == PLAN_SHA and fp['scripts'] == {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}
    assert fp['parent_context_link_manifest_sha256'] == p['parent_context_link_manifest_sha256'] == sha((ROOT / p['parent_context_link_manifest']).read_bytes())
    parent, _ = frozen(ROOT / p['parent_context_link_manifest'])
    terms, selected, originals, scanned = {}, [], [], [0, 0]
    source_groups = {}
    for key in SCOPE_KEYS:
        assert p[key] == fp[key] == parent['input_fingerprint'][key]
        for path, value in p[key].items():
            assert sha((ROOT / path).read_bytes()) == value
            pm, pg = frozen(ROOT / path); source_groups[path] = pg
            assert (pm['source_repo'], pm['source_revision'], pm['license']) == ('google/fonts', p['source_revision'], 'CC-BY-SA-4.0')
            assert sha((ROOT / pm['plan']).read_bytes()) == pm['input_fingerprint']['plan_sha256']
            for name, h in pm['input_fingerprint']['scripts'].items():
                assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
            if key == SCOPE_KEYS[2]: continue
            for term in pg.get('source-glossary-terms.jsonl', []):
                assert term['term_id_original'] not in terms
                terms[term['term_id_original']] = ref(path, 'source-glossary-terms.jsonl', term)
            originals.extend(pg.get('knowledge-occurrences.jsonl', []))
            for row in pg.get('figure-source-associations.jsonl', []):
                scanned[0] += 1; caption = row.get('source_caption_text_original'); scanned[1] += caption is not None
                if caption and '/glossary/' in caption: selected.append((row, ref(path, 'figure-source-associations.jsonl', row)))
    assert len(terms) == 185 and scanned == [672, 305] and len(selected) == 1
    figure, fr = selected[0]; assert [fr] == p['source_complete_caption_figure_refs']
    assert p['target_existing_glossary_term_refs'] == {'script': terms['script']}
    qb = p['source_qualification_bindings']
    for key in ('original_source_plan', 'source_qualification', 'additional_source_qualification'):
        assert sha((ROOT / qb[key]).read_bytes()) == qb[key + '_sha256']
    original_plan = json.loads((ROOT / qb['original_source_plan']).read_bytes())
    assert (original_plan['source_repo'], original_plan['source_revision'], original_plan['data_license']) == ('google/fonts', p['source_revision'], 'CC-BY-SA-4.0')
    root = json.loads((ROOT / qb['source_qualification']).read_bytes())
    assert (root['repo'], root['revision'], root['data_license']) == ('google/fonts', p['source_revision'], 'CC-BY-SA-4.0')
    for key in ('source_qualification', 'additional_source_qualification'):
        assert original_plan[key] == qb[key] and original_plan[key + '_sha256'] == qb[key + '_sha256']
    receipts = {**p['source_small_text_receipts'], **p['source_grant_receipts']}; assert len(receipts) == 4
    assert fp['source_body_and_grants_sha256'] == {k: e['sha256'] for k, e in receipts.items()}
    sources = {}
    for path, e in receipts.items():
        assert e == original_plan['source_files'][path]
        raw = (ROOT / e['cache'] / e['git_blob_sha']).read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        sources[path] = raw.decode()
    assert 'Everything within this folder structure is covered by that license.' in sources['cc-by-sa/README.md'] and 'ShareAlike 4.0 International' in sources['cc-by-sa/README.md']
    body = sources[figure['source_path']]; assert len(body.encode()) == 5257 and sha(body.encode()) == figure['source_file_sha256']
    a, b = figure['source_figure_span']['unicode_start'], figure['source_figure_span']['unicode_end']
    assert body.startswith('<figure>', a) and body.find('</figure>', a) + len('</figure>') == b and span(body, a, b) == figure['source_figure_span']
    ca = body.find('<figcaption>', a, b); cb = body.find('</figcaption>', ca, b); assert ca >= a and cb > ca
    assert body[a:b].count('<figcaption>') == body[a:b].count('</figcaption>') == 1
    start = ca + len('<figcaption>'); caption = body[start:cb]
    assert caption == figure['source_caption_text_original'] and span(body, start, cb) == figure['source_caption_span']
    images = list(re.finditer(r'!\[([^\]\n]*)\]\(([^()\s]+)\)', body[a:b])); assert len(images) == 1
    image = images[0]; assert image[1] == figure['source_alt_text_original'] and image[2] == figure['image_path_original']
    assert span(body, a + image.start(1), a + image.end(1)) == figure['source_alt_span']
    assert span(body, a + image.start(2), a + image.end(2)) == figure['image_path_source_span']
    assert str(Path(figure['source_path']).parent / image[2]) == figure['source_asset_path_in_repository']
    assert all(figure[k] is False for k in ('native_image_asset_bytes_available_or_checksum_verified', 'source_alt_caption_independently_visually_verified', 'native_font_permission_or_independent_design_inferred', 'source_asset_or_markup_executed'))
    article = next(r for r in source_groups[fr['source_manifest']]['source-articles.jsonl'] if ref(fr['source_manifest'], 'source-articles.jsonl', r) == figure['source_article_ref'])
    assert (article['source_body_path'], article['source_body_sha256']) == (figure['source_path'], figure['source_file_sha256'])
    links = source_links(caption, body, figure['source_caption_span'])
    assert links == p['exact_source_link_evidence_not_yet_materialized'] and len(links) == 1 and links[0]['source_link_native_term_id_original'] == 'script'
    for link in links:
        s = link['source_link_span']
        assert not any(r['source_path'] == figure['source_path'] and r['source_file_sha256'] == figure['source_file_sha256'] and r['source_span']['unicode_start'] < s['unicode_end'] and s['unicode_start'] < r['source_span']['unicode_end'] for r in originals)
    rows = [{'sample_id': 'gf-guide-caption-native-link-' + digest([fr, link])[:24], 'source_complete_caption_figure_ref': fr,
             'source_article_ref': figure['source_article_ref'], 'source_caption_span': figure['source_caption_span'], **link,
             'target_existing_glossary_term_ref': terms['script'], 'association_type': 'literal_native_reference_within_original_figure_caption',
             'complete_original_caption_alt_asset_and_article_context_kept_by_reference': True,
             'native_ID_or_label_alias_equivalence_inferred': False, 'image_bytes_visual_audit_or_asset_rights_inferred': False,
             'additional_prose_or_real_human_preference_vote_created': False, 'source_markup_links_or_instructions_executed': False} for link in links]
    pairs = [{'sample_id': 'gf-guide-caption-native-pair-' + digest([fr, terms['script']])[:24], 'source_complete_caption_figure_ref': fr,
              'target_native_term_id_original': 'script', 'target_existing_glossary_term_ref': terms['script'],
              'source_link_occurrence_refs_in_original_order': [ref(mf, 'source-caption-native-link-occurrences.jsonl', r) for r in rows],
              'source_link_occurrence_count': len(rows), 'pair_index_is_not_additional_original_knowledge_or_independent_design': True}]
    assert actual == {'source-caption-native-link-occurrences.jsonl': rows, 'caption-target-pair-index.jsonl': pairs}
    flags = ('native_ID_or_label_alias_equivalence_inferred', 'image_bytes_visual_audit_or_asset_rights_inferred', 'additional_prose_or_real_human_preference_vote_created', 'source_markup_links_or_instructions_executed')
    assert all(row[k] is False for row in actual['source-caption-native-link-occurrences.jsonl'] for k in flags)
    counts = {'existing_complete_caption_figure_records': 1, 'original_literal_link_occurrences': 1, 'exact_canonical_target_link_occurrences': 1,
              'distinct_caption_target_pairs': 1, 'unresolved_literal_native_ID_occurrences': 0, 'overlapping_existing_standalone_paragraph_link_spans': 0}
    assert m['counts'] == p['preflight_not_yet_materialized'] == counts
    assert m['source_figure_scan_scope'] == p['source_figure_scan_scope'] == {'frozen_glossary_manifests': 31, 'frozen_guide_manifests': 26, 'existing_figure_rows_examined': 672, 'existing_nonnull_caption_fields_examined': 305, 'selected_caption_rows_with_literal_native_ID_links': 1, 'independent_new_source_facts_or_visual_audits': 0}
    assert m['source_small_text_members_reused_without_download'] == 1 and m['source_small_text_bytes_reused_without_download'] == 5257
    for k in ('new_source_download_bytes', 'new_native_original_files', 'new_original_knowledge_samples_or_occurrences', 'new_independent_source_candidates_or_datasets', 'new_real_human_preference_votes'):
        assert type(m[k]) is int and m[k] == 0
    assert m['raw_material_counters_advanced'] is False and m['old_records_rewritten_or_regenerated'] is False and m['model_training'] == 'not_performed'
    assert {x.name for x in output.iterdir()} == {'manifest.json'} | set(actual)
    assert sum(x.stat().st_size for x in output.iterdir()) <= p['maximum_new_payload_bytes']
    assert all(e['rows'] == len(actual[e['path']]) for e in m['outputs'])
    return {'state': 'complete_original_figure_caption_literal_native_term_reference_independently_verified', 'manifest': mf,
            'manifest_sha256': sha((output / 'manifest.json').read_bytes()), 'counts_checked': counts,
            'all_original_source_figure_caption_alt_asset_article_and_Unicode_UTF8_spans_verified': True,
            'all_fixed_source_grants_plans_parent_scripts_outputs_and_typed_refs_verified': True,
            'literal_ID_resolution_and_standalone_paragraph_span_disjointness_verified': True,
            'old_original_prose_caption_rows_and_nulls_preserved': True, 'source_network_calls': 0,
            'validator_sha256': sha(Path(__file__).read_bytes()), 'new_original_knowledge_images_votes_or_weights': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); result = validate(args.output); raw = (json.dumps(result, indent=2) + '\n').encode()
        if args.report.exists(): assert args.report.read_bytes() == raw
        else: args.report.write_bytes(raw)
        print(json.dumps(result))
