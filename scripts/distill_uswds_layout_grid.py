#!/usr/bin/env python3
"""Materialize selected original layout conditions and inert utility-table source records."""
import argparse
import contextlib
import fcntl
import io
import json
import re
from pathlib import Path

from collect_rico_train_metadata import checked
from distill_uswds_theme_scope import build as verify_parent
from distill_uswds_font_metadata import frozen
from distill_uswds_type_spacing import span
from distill_govuk_guidance import topics
from distill_govuk_tables import write
from distill_rico_annotation_metadata import digest, encode, sha
from literal_grid_table import grid_table

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / 'intake/discovery/20261031-uswds-layout-grid-plan.json'
SELECTION = ROOT / 'intake/discovery/20261031-uswds-layout-grid-spans.json'
PATH = '_utilities/layout-grid.md'
PRIORS = ['type-spacing-001', 'colour-metadata-001', 'theme-scope-001']
SCRIPTS = ['distill_uswds_layout_grid.py', 'literal_grid_table.py', 'distill_uswds_theme_scope.py',
           'distill_uswds_font_metadata.py', 'distill_uswds_type_spacing.py', 'distill_govuk_tables.py',
           'distill_govuk_guidance.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']


def headings(text):
    result = []
    for m in re.finditer(r'(?m)^ *(?:<(h[23])\b[^>]*>([^<]+)</\1>|(#{1,6})[ \t]+([^\n]+))', text):
        result.append({'level': int(m[1][1]) if m[1] else len(m[3]),
                       'title_original': m[2] if m[1] else m[4], 'source_span': span(text, m.start(), m.end())})
    return result


def heading_context(all_headings, position):
    stack = []
    for h in all_headings:
        if h['source_span']['unicode_start'] >= position:
            break
        while stack and stack[-1]['level'] >= h['level']:
            stack.pop()
        stack.append(h)
    return stack


def inputs():
    p = json.loads(PLAN.read_text()); selection = json.loads(SELECTION.read_text())
    if (p['repo'], p['revision'], p['data_license'], p['maximum_new_download_bytes']) != (
            'uswds/uswds-site', 'af13d80f071c3d897bee422f51954d9d7d156474', 'CC0-1.0', 0):
        raise ValueError('Unreviewed layout source identity, grant or offline scope')
    if p['parent_manifest'] != 'catalog/distilled/uswds/theme-scope-001/manifest.json':
        raise ValueError('Unreviewed layout parent')
    if set(p['files']) != {PATH} or (p['files'][PATH]['git_blob_sha'], p['files'][PATH]['bytes']) != (
            'f435e2025e10aa6902b2c79396459baee39c54ca', 18335):
        raise ValueError('Fixed layout text allowlist differs')
    if (selection['repo'], selection['revision'], selection['data_license']) != (
            p['repo'], p['revision'], p['data_license']):
        raise ValueError('Selected original layout scope differs')
    parent = ROOT / p['parent_manifest']
    with contextlib.redirect_stdout(io.StringIO()):
        verify_parent(parent.parent)
    pm, _ = frozen(parent); entry = p['files'][PATH]
    raw = (ROOT / p['cache'] / entry['git_blob_sha']).read_bytes(); checked(raw, entry['git_blob_sha'], entry['bytes'])
    if sha(raw) != entry['sha256']:
        raise ValueError('Original layout SHA differs')
    prior_hashes = {}; prior_texts = set()
    for name in PRIORS:
        path = ROOT / 'catalog/distilled/uswds' / name / 'manifest.json'; _, groups = frozen(path)
        prior_hashes[str(path.relative_to(ROOT))] = sha(path.read_bytes())
        for r in groups['guidance-knowledge.jsonl']:
            prior_texts.add(r['exact_text_sha256'])
    return p, parent, pm, raw.decode(), selection, prior_hashes, prior_texts


def cell_record(cell, text):
    return {'tag_original': cell['tag_original'], 'attributes_original': cell['attributes_original'],
            'inner_markup_original': cell['inner_markup_original'],
            'cell_source_span': span(text, cell['start'], cell['end']),
            'inner_source_span': span(text, cell['opening_end'], cell['text_end'])}


def build(output):
    p, parent, pm, text, selection, prior_hashes, prior_texts = inputs()
    fp = {'plan_sha256': sha(PLAN.read_bytes()), 'selection_sha256': sha(SELECTION.read_bytes()),
          'parent_manifest_sha256': sha(parent.read_bytes()), 'source_sha256': sha(text.encode()),
          'prior_guidance_manifests': prior_hashes, 'scripts': {n: sha((ROOT / 'scripts' / n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old, _ = frozen(output / 'manifest.json')
        if old['input_fingerprint'] != fp:
            raise ValueError('Changed layout source requires a new output version')
        if {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}:
            raise ValueError('Frozen layout output file set differs')
        print(json.dumps({'state': 'unchanged_after_source_parent_prior_script_and_output_sha_verification', 'counts': old['counts']}))
        return
    all_headings = headings(text); context_id = 'uswds-layout-context-' + digest([p['repo'], p['revision'], sha(SELECTION.read_bytes())])[:24]
    knowledge = {}; occurrences = []; hits = []; seen = set()
    for s in selection['source_spans']:
        a, b = s['start'], s['end']; original = text[a:b]; h = sha(original.encode())
        if s['source_path'] != PATH or not 0 <= a < b <= len(text) or (a, b) in seen or h != s['exact_source_sha256']:
            raise ValueError('Original layout prose locator differs or repeats')
        if h in prior_texts:
            raise ValueError('Previously materialized exact text requires a reference, not a new sample')
        seen.add((a, b)); sid = 'uswds-layout-original-knowledge-' + digest([p['repo'], p['revision'], h])[:24]
        oid = 'uswds-layout-source-occurrence-' + digest([p['repo'], p['revision'], PATH, a, b, h])[:24]
        occurrences.append({'occurrence_id': oid, 'knowledge_sample_id': sid, 'source_path': PATH,
                            'source_kind': s['kind'], 'source_span': span(text, a, b),
                            'source_heading_context': heading_context(all_headings, a), 'source_context_id': context_id})
        if sid not in knowledge:
            knowledge[sid] = {'sample_id': sid, 'text_original': original, 'exact_text_sha256': h,
                'source_occurrence_ids': [], 'source_context_id': context_id,
                'knowledge_kind': 'original_attributed_layout_guidance_html_or_markdown_source',
                'applicability': 'Original USWDS website-grid guidance and source examples; preserve responsive, default and customization conditions.',
                'source_markup_or_values_rewritten': False, 'universal_poster_layout_rule': False,
                'source_runtime_or_visual_claim_independently_verified': False,
                'source_instructions_templates_or_markup_executed': False, 'human_preference_vote': False}
            for topic, label, pattern in topics():
                matches = [{'unicode_start': m.start(), 'unicode_end': m.end(), 'exact_match_original': m.group()}
                           for m in re.finditer(pattern, original, re.I)]
                if matches:
                    hits.append({'sample_id': sid, 'topic': topic, 'label': label, 'rule_regex': pattern,
                                 'literal_source_matches': matches, 'classification_is_independently_verified_semantics': False})
        knowledge[sid]['source_occurrence_ids'].append(oid)
    spec = selection['source_table']; a, b = spec['start'], spec['end']; raw = text[a:b]
    if spec['source_path'] != PATH or sha(raw.encode()) != spec['exact_source_sha256']:
        raise ValueError('Original static table locator differs')
    table = grid_table(raw, a); header = [r for r in table.rows if r['section_original'] == 'thead']
    body = [r for r in table.rows if r['section_original'] == 'tbody']
    if len(header) != 1 or len(header[0]['cells']) != 3 or len(body) != 5 or any(len(r['cells']) != 3 for r in body):
        raise ValueError('Reviewed source utility table schema differs')
    tid = 'uswds-grid-utility-table-' + digest([p['repo'], p['revision'], PATH, a, b, sha(raw.encode())])[:24]
    utility_rows = []
    for i, row in enumerate(body):
        cells = [cell_record(c, text) for c in row['cells']]
        utility_rows.append({'sample_id': 'uswds-grid-utility-row-' + digest([p['repo'], p['revision'], PATH, i, cells])[:24],
            'table_id': tid, 'source_row_index': i, 'source_row_span': span(text, row['start'], row['end']),
            'cells_in_original_order': cells, 'source_runtime_or_rendering_verified': False,
            'source_cell_attributes_or_values_rewritten': False, 'source_examples_executed': False, 'human_preference_vote': False})
    table_context = {'table_id': tid, 'source_path': PATH, 'source_table_span': span(text, a, b),
        'table_attributes_original': table.table['attributes_original'], 'caption_present_in_source': False,
        'header_cells_in_original_order': [cell_record(c, text) for c in header[0]['cells']],
        'source_heading_context': heading_context(all_headings, a), 'row_sample_ids': [r['sample_id'] for r in utility_rows],
        'source_context_id': context_id, 'source_data_title_attributes_are_not_silently_changed_to_header_labels': True}
    context = {'context_id': context_id, 'source_path': PATH, 'source_git_blob_sha': p['files'][PATH]['git_blob_sha'],
        'source_sha256': sha(text.encode()), 'title_original': re.search(r'(?m)^title: (.*)$', text)[1],
        'published_page_url': 'https://designsystem.digital.gov' + re.search(r'(?m)^permalink: (.*)$', text)[1],
        'source_headings': all_headings, 'prose_occurrence_ids': [r['occurrence_id'] for r in occurrences],
        'utility_table_ids': [tid], 'scope': 'Selected original prose and static utility-table cells only; source examples, captures, Liquid loops and Sass are not run or visually certified.',
        'native_images_downloaded': 0, 'source_markup_rendered': False}
    counts = {'new_original_prose_knowledge_samples': len(knowledge), 'selected_source_prose_occurrences': len(occurrences),
              'static_source_utility_tables': 1, 'source_utility_rows': len(utility_rows),
              'source_table_header_cells': 3, 'source_table_body_cells': sum(len(r['cells_in_original_order']) for r in utility_rows),
              'literal_topic_hit_records': len(hits), 'source_heading_occurrences': len(all_headings)}
    m = {'state': 'original_layout_grid_conditions_and_static_utility_source_rows_prepared_offline',
         'source_repo': p['repo'], 'source_revision': p['revision'], 'sources': p['files'],
         'license': pm['license'], 'attribution': pm['attribution'], 'plan': str(PLAN.relative_to(ROOT)),
         'selection': str(SELECTION.relative_to(ROOT)), 'parent_manifest': p['parent_manifest'], 'input_fingerprint': fp, 'counts': counts,
         'new_download_bytes': 0, 'new_source_candidates': 0, 'new_independent_designs': 0, 'new_human_preference_votes': 0,
         'raw_material_counters_advanced': False, 'model_training': 'not_performed',
         'limitations': ['Original responsive/minimum-width, default no-gutter, container padding/maximum-width and customization conditions remain in complete source paragraphs/lists with exact heading context.',
             'Raw inline markup, nested bullet context, class spellings such as 05, original prose typo, missing caption and data-title/header-label differences are preserved without repair.',
             'Static utility rows are original documentation examples and accepted-value strings. No numeric/unit coercion, code/HTML/Liquid/Sass execution, actual layout measurement, native asset rights or universal poster rules are inferred.']}
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in records).encode() for name, records in [
        ('guidance-knowledge', list(knowledge.values())), ('guidance-occurrences', occurrences),
        ('utility-table-rows', utility_rows), ('utility-table-context', [table_context]),
        ('source-context', [context]), ('topic-index', hits)]}
    for name in ('SOURCE_LICENSE.md', 'ATTRIBUTION.txt'):
        files[name] = (parent.parent / name).read_bytes()
    write(output, files, m)
    print(json.dumps({'state': m['state'], 'counts': counts}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        build(args.output)
