"""One bounded literal glossary association inside an already retained complete guide caption."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

from collect_source_font_metadata import checked
from distill_google_fonts_knowledge_increment import checked_manifest
from distill_rico_annotation_metadata import digest, encode, sha
from google_fonts_guide_native_urls import paragraph_links
from google_fonts_knowledge_source import figure_text, source_ref

ROOT = Path(__file__).resolve().parents[1]
PLAN = 'intake/discovery/20261101-google-fonts-knowledge-guide-caption-links-001-plan.json'
PLAN_SHA = 'e7eb95debe400934555831d4c7639823414b51d1e2b64827915f55eb871562b2'
SCOPE_KEYS = ('frozen_original_glossary_manifests', 'frozen_original_guide_knowledge_manifests', 'completed_guide_paragraph_native_link_manifests')
SCRIPTS = ['distill_google_fonts_guide_caption_links.py', 'collect_source_font_metadata.py',
           'distill_google_fonts_knowledge_increment.py', 'distill_rico_annotation_metadata.py',
           'google_fonts_guide_native_urls.py', 'google_fonts_knowledge_source.py',
           'distill_uswds_type_spacing.py', 'distill_uswds_font_metadata.py']


def inputs(plan_path):
    assert str(plan_path.resolve().relative_to(ROOT)) == PLAN and sha(plan_path.read_bytes()) == PLAN_SHA
    p = json.loads(plan_path.read_bytes())
    assert (p['source_repo'], p['source_revision'], p['data_license']) == ('google/fonts', 'e7db6ca603fd4862010383ff17ffd6cc4ffac1c0', 'CC-BY-SA-4.0')
    assert (p['maximum_new_download_bytes'], p['maximum_new_payload_bytes'], p['minimum_free_bytes'], p['pending_archive_limit_bytes']) == (0, 65536, 6442450944, 8589934592)
    parent, _ = checked_manifest(ROOT / p['parent_context_link_manifest'], p['parent_context_link_manifest_sha256'])
    terms, selected, occurrences, scanned = {}, [], [], [0, 0]
    for key in SCOPE_KEYS:
        assert p[key] == parent['input_fingerprint'][key]
        for path, value in p[key].items():
            m, g = checked_manifest(ROOT / path, value)
            assert sha((ROOT / m['plan']).read_bytes()) == m['input_fingerprint']['plan_sha256']
            if key == SCOPE_KEYS[2]:
                continue
            for term in g.get('source-glossary-terms.jsonl', []):
                assert term['term_id_original'] not in terms
                terms[term['term_id_original']] = source_ref(path, 'source-glossary-terms.jsonl', term)
            occurrences.extend(g.get('knowledge-occurrences.jsonl', []))
            for row in g.get('figure-source-associations.jsonl', []):
                scanned[0] += 1; caption = row.get('source_caption_text_original'); scanned[1] += caption is not None
                if caption and '/glossary/' in caption:
                    selected.append((row, source_ref(path, 'figure-source-associations.jsonl', row)))
    assert len(terms) == 185 and scanned == [672, 305]
    assert [rr for _, rr in selected] == p['source_complete_caption_figure_refs'] and len(selected) == 1
    assert p['target_existing_glossary_term_refs'] == {'script': terms['script']}
    figure, fr = selected[0]; qb = p['source_qualification_bindings']
    for key in ('original_source_plan', 'source_qualification', 'additional_source_qualification'):
        assert sha((ROOT / qb[key]).read_bytes()) == qb[key + '_sha256']
    original_plan = json.loads((ROOT / qb['original_source_plan']).read_bytes())
    assert (original_plan['source_repo'], original_plan['source_revision'], original_plan['data_license']) == (p['source_repo'], p['source_revision'], p['data_license'])
    for key in ('source_qualification', 'additional_source_qualification'):
        assert original_plan[key] == qb[key] and original_plan[key + '_sha256'] == qb[key + '_sha256']
    assert len(p['source_small_text_receipts']) == 1 and set(p['source_small_text_receipts']) == {figure['source_path']}
    all_receipts = {**p['source_small_text_receipts'], **p['source_grant_receipts']}; raw = {}
    assert len(all_receipts) == 4
    for path, receipt in all_receipts.items():
        assert receipt == original_plan['source_files'][path]
        raw[path] = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes(); checked(raw[path], receipt)
    assert 'Everything within this folder structure is covered by that license.' in raw['cc-by-sa/README.md'].decode()
    assert 'ShareAlike 4.0 International' in raw['cc-by-sa/README.md'].decode()
    body_raw = raw[figure['source_path']]; assert len(body_raw) == 5257 and sha(body_raw) == figure['source_file_sha256']
    body = body_raw.decode(); matches = [m for m in re.finditer(r'<figure>[\s\S]*?</figure>', body) if m.start() == figure['source_figure_span']['unicode_start']]
    assert len(matches) == 1
    assert all(figure[k] == v for k, v in figure_text(body, matches[0]).items())
    for key in ('native_image_asset_bytes_available_or_checksum_verified', 'source_alt_caption_independently_visually_verified', 'native_font_permission_or_independent_design_inferred', 'source_asset_or_markup_executed'):
        assert figure[key] is False
    _, g = checked_manifest(ROOT / fr['source_manifest'], p['frozen_original_guide_knowledge_manifests'][fr['source_manifest']])
    article = next(a for a in g['source-articles.jsonl'] if source_ref(fr['source_manifest'], 'source-articles.jsonl', a) == figure['source_article_ref'])
    assert (article['source_body_path'], article['source_body_sha256']) == (figure['source_path'], figure['source_file_sha256'])
    links = paragraph_links(figure['source_caption_text_original'], body, figure['source_caption_span'])
    assert links == p['exact_source_link_evidence_not_yet_materialized'] and len(links) == 1
    for link in links:
        assert link['source_link_native_term_id_original'] == 'script'
        span = link['source_link_span']
        assert not any(row['source_path'] == figure['source_path'] and row['source_file_sha256'] == figure['source_file_sha256'] and row['source_span']['unicode_start'] < span['unicode_end'] and span['unicode_start'] < row['source_span']['unicode_end'] for row in occurrences)
    return p, figure, fr, terms['script'], links


def build(plan_path, output):
    plan_path, output = plan_path.resolve(), output.resolve()
    p, figure, fr, target, links = inputs(plan_path)
    assert str(output.relative_to(ROOT)) == p['output']
    receipts = {**p['source_small_text_receipts'], **p['source_grant_receipts']}
    fp = {'plan_sha256': PLAN_SHA, 'parent_context_link_manifest_sha256': p['parent_context_link_manifest_sha256'],
          **{key: p[key] for key in SCOPE_KEYS}, 'source_body_and_grants_sha256': {k: e['sha256'] for k, e in receipts.items()},
          'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m, _ = checked_manifest(output / 'manifest.json', sha((output / 'manifest.json').read_bytes()))
        assert m['input_fingerprint'] == fp and {x.name for x in output.iterdir()} == {'manifest.json'} | {e['path'] for e in m['outputs']}
        print(json.dumps({'state': 'unchanged_after_caption_source_grant_all_parent_script_and_output_SHA_verification', 'counts': m['counts']})); return
    mf = str((output / 'manifest.json').relative_to(ROOT))
    rows = [{'sample_id': 'gf-guide-caption-native-link-' + digest([fr, link])[:24], 'source_complete_caption_figure_ref': fr,
             'source_article_ref': figure['source_article_ref'], 'source_caption_span': figure['source_caption_span'], **link,
             'target_existing_glossary_term_ref': target, 'association_type': 'literal_native_reference_within_original_figure_caption',
             'complete_original_caption_alt_asset_and_article_context_kept_by_reference': True,
             'native_ID_or_label_alias_equivalence_inferred': False, 'image_bytes_visual_audit_or_asset_rights_inferred': False,
             'additional_prose_or_real_human_preference_vote_created': False, 'source_markup_links_or_instructions_executed': False} for link in links]
    pairs = [{'sample_id': 'gf-guide-caption-native-pair-' + digest([fr, target])[:24], 'source_complete_caption_figure_ref': fr,
              'target_native_term_id_original': 'script', 'target_existing_glossary_term_ref': target,
              'source_link_occurrence_refs_in_original_order': [source_ref(mf, 'source-caption-native-link-occurrences.jsonl', r) for r in rows],
              'source_link_occurrence_count': len(rows), 'pair_index_is_not_additional_original_knowledge_or_independent_design': True}]
    counts = {'existing_complete_caption_figure_records': 1, 'original_literal_link_occurrences': len(rows), 'exact_canonical_target_link_occurrences': len(rows),
              'distinct_caption_target_pairs': len(pairs), 'unresolved_literal_native_ID_occurrences': 0, 'overlapping_existing_standalone_paragraph_link_spans': 0}
    assert counts == p['preflight_not_yet_materialized']
    groups = {'source-caption-native-link-occurrences.jsonl': rows, 'caption-target-pair-index.jsonl': pairs}
    files = {name: ''.join(encode(row) + '\n' for row in items).encode() for name, items in groups.items()}
    m = {'state': 'original_complete_guide_caption_literal_native_reference_prepared', 'source_repo': p['source_repo'], 'source_revision': p['source_revision'],
         'license': p['data_license'], 'plan': PLAN, 'input_fingerprint': fp, 'counts': counts,
         'source_figure_scan_scope': p['source_figure_scan_scope'], 'source_small_text_members_reused_without_download': 1,
         'source_small_text_bytes_reused_without_download': 5257, 'new_source_download_bytes': 0, 'new_native_original_files': 0,
         'new_original_knowledge_samples_or_occurrences': 0, 'new_independent_source_candidates_or_datasets': 0, 'new_real_human_preference_votes': 0,
         'raw_material_counters_advanced': False, 'old_records_rewritten_or_regenerated': False, 'model_training': 'not_performed',
         'limitations': ['The complete original caption, alt, source image locator, article attribution and source spans remain in the existing figure/article references. This is one literal annotation link and one pair index, not new prose or a second independent fact.',
                         'Only original native ID script resolves the plural source label scripts. No aliases, normalization, URL execution, actual image availability, independent visual audit or native work/font permission is inferred.'],
         'outputs': [{'path': name, 'rows': len(groups[name]), 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(m, ensure_ascii=False, indent=2) + '\n').encode(); size = sum(map(len, files.values()))
    assert size <= p['maximum_new_payload_bytes'] and shutil.disk_usage(ROOT).free >= p['minimum_free_bytes'] + size
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.guide-caption-links-', dir=output.parent) as folder:
        stage = Path(folder) / 'verified'; stage.mkdir()
        for name, raw in files.items(): (stage / name).write_bytes(raw)
        stage.rename(output)
    print(json.dumps({'state': m['state'], 'counts': counts, 'payload_bytes': size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--plan', type=Path, required=True); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--offline', action='store_true', required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(args.plan, args.output)
