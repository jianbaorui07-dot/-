#!/usr/bin/env python3
"""Read four existing source tables offline, preserving row contexts and exact cells."""
import argparse
import collections
import contextlib
import fcntl
import io
import json
import shutil
from pathlib import Path

from collect_govuk_guidance_metadata import ROOT
from distill_govuk_guidance import build as verify_frozen_prose, verified_inputs
from distill_rico_annotation_metadata import digest, encode, sha
from literal_design_tables import macro_table, static_table

PLAN = ROOT / 'intake/discovery/20261031-govuk-guidance-static-tables-plan.json'
SCRIPTS = ['distill_govuk_tables.py', 'literal_design_tables.py', 'distill_govuk_guidance.py',
           'collect_govuk_guidance_metadata.py', 'distill_rico_annotation_metadata.py']


def parent_inputs():
    plan = json.loads(PLAN.read_text())
    if plan['source_manifest'] != 'catalog/distilled/govuk-guidance/prose-001/manifest.json':
        raise ValueError('Unreviewed parent metadata path')
    parent = ROOT / plan['source_manifest']
    if not parent.exists() or plan['maximum_new_download_bytes'] != 0 or plan['data_license'] != 'OGL-UK-3.0':
        raise ValueError('Expected verified offline parent and data license')
    with contextlib.redirect_stdout(io.StringIO()): verify_frozen_prose(parent.parent)
    p, cache, receipts, contents, standard = verified_inputs()
    m = json.loads(parent.read_text())
    if (plan['repo'], plan['revision']) != (m['source_repo'], m['source_revision']):
        raise ValueError('Fixed table plan differs from verified source parent')
    groups = {}
    for entry in m['outputs']:
        raw = (parent.parent / entry['path']).read_bytes()
        if len(raw) != entry['bytes'] or sha(raw) != entry['sha256']: raise ValueError('Frozen parent output differs')
        if entry['path'].endswith('.jsonl'): groups[entry['path'].removesuffix('.jsonl')] = [json.loads(line) for line in raw.splitlines()]
    return plan, parent, m, contents, groups


def source_span(text, start, end):
    return {'unicode_start': start, 'unicode_end': end, 'utf8_byte_start': len(text[:start].encode()),
            'utf8_byte_end': len(text[:end].encode()), 'exact_source_sha256': sha(text[start:end].encode())}


def macro_cell(node, text):
    if not isinstance(node.value, dict) or not set(node.value) <= {'text', 'html', 'format'}:
        raise ValueError('Unreviewed source table cell schema')
    if not ({'text', 'html'} & set(node.value)) or {'text', 'html'} <= set(node.value):
        raise ValueError('Expected one original source cell content field')
    return {'source_cell_kind': 'literal_object', 'source_cell_original': node.value,
            'source_span': source_span(text, node.start, node.end)}


def html_cell(cell, text):
    value = {'text_original': cell['text_original'], 'tag_original': cell['tag_original'],
             'attributes_original': cell['attributes_original']}
    return {'source_cell_kind': 'static_html_cell', 'source_cell_original': value,
            'source_span': source_span(text, cell['start'], cell['end'])}


def table_data(spec, text):
    raw = text[spec['start']:spec['end']]
    if len(raw) != spec['source_chars'] or sha(raw.encode()) != spec['exact_source_sha256']:
        raise ValueError('Previously verified source table locator differs')
    if spec['data_kind'] == 'literal_table_macro_argument':
        root = macro_table(raw, spec['start'])
        if not isinstance(root.value['caption'], str) or not isinstance(root.value['captionClasses'], str):
            raise ValueError('Original table caption schema differs')
        headers = [macro_cell(n, text) for n in root.children['head'].children]
        rows = [{'source_row_span': source_span(text, row.start, row.end),
                 'cells': [macro_cell(n, text) for n in row.children]} for row in root.children['rows'].children]
        return {'caption_original': root.value['caption'], 'caption_source_span': source_span(text, root.children['caption'].start, root.children['caption'].end),
                'caption_metadata_original': {'captionClasses': root.value['captionClasses']},
                'header_cells': headers, 'rows': rows}
    if spec['data_kind'] != 'static_html_table': raise ValueError('Unreviewed table source data kind')
    table = static_table(raw, spec['start'])
    header_rows = [row for row in table.rows if row['section'] == 'thead']
    if len(header_rows) != 1: raise ValueError('Expected exactly one original header row')
    headers = [html_cell(c, text) for c in header_rows[0]['cells']]
    rows = [{'source_row_span': source_span(text, row['start'], row['end']),
             'cells': [html_cell(c, text) for c in row['cells']]} for row in table.rows if row['section'] == 'tbody']
    return {'caption_original': table.caption['text_original'], 'caption_source_span': source_span(text, table.caption['start'], table.caption['end']),
            'caption_metadata_original': {'attributes_original': table.caption['attributes_original'], 'table_attributes_original': table.table['attributes_original']},
            'header_cells': headers, 'rows': rows}


def write(output, files, manifest):
    if any(len(raw) > 2 * 1024**2 for raw in files.values()): raise ValueError('Table metadata needs bounded partitions')
    manifest['outputs'] = [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())): raise RuntimeError('Cloud disk reserve reached')
    output.mkdir(parents=True)
    for name, raw in files.items(): (output / name).write_bytes(raw)


def build(output):
    plan, parent, m, contents, groups = parent_inputs()
    fingerprint = {'plan_sha256': sha(PLAN.read_bytes()), 'parent_manifest_sha256': sha(parent.read_bytes()),
                   'scripts': {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        old = json.loads((output / 'manifest.json').read_text())
        if old['input_fingerprint'] != fingerprint: raise ValueError('Changed table inputs need a new output version')
        if {p.name for p in output.iterdir()} != {'manifest.json'} | {e['path'] for e in old['outputs']}: raise ValueError('Table output file set differs')
        for e in old['outputs']:
            if Path(e['path']).name != e['path']: raise ValueError('Table output path leaves artifact')
            raw = (output / e['path']).read_bytes()
            if len(raw) != e['bytes'] or sha(raw) != e['sha256']: raise ValueError('Frozen table output differs')
        print(json.dumps({'state': 'unchanged_after_parent_input_script_and_output_sha_verification', 'counts': old['counts']})); return
    pages = {r['source_path']: r for r in groups['source-pages']}
    tables, occurrences, samples = [], [], {}
    seen = set()
    for spec in plan['source_table_locators']:
        identity = (spec['source_path'], spec['start'], spec['end'], spec['exact_source_sha256'])
        if identity in seen or not any(all(e[k] == spec[k] for k in ['source_path', 'start', 'end', 'exact_source_sha256']) for e in groups['excluded-source-blocks']):
            raise ValueError('Repeated or unresolved original table locator')
        seen.add(identity); text = contents[spec['source_path']].decode(); parsed = table_data(spec, text)
        tid = 'govuk-source-table-' + digest([plan['repo'], plan['revision'], identity])[:24]
        page = pages[spec['source_path']]
        context = []
        for heading in page['source_headings']:
            if heading['start'] >= spec['start']: break
            while context and context[-1]['level'] >= heading['level']: context.pop()
            context.append(heading)
        table = {'table_id': tid, 'source_path': spec['source_path'], 'source_data_kind': spec['data_kind'],
            'source_span': source_span(text, spec['start'], spec['end']), 'caption_original': parsed['caption_original'],
            'caption_source_span': parsed['caption_source_span'], 'caption_metadata_original': parsed['caption_metadata_original'],
            'header_cells': parsed['header_cells'], 'source_heading_context': context,
            'source_page_prose_occurrence_ids': page['prose_occurrence_ids'], 'source_row_occurrence_ids': [],
            'source_scope': 'GOV.UK original typography/spacing reference; retain captions and parent page conditions.',
            'universal_typography_or_spacing_rule': False, 'source_code_rendered_or_executed': False}
        header_values = [c['source_cell_original'] for c in parsed['header_cells']]
        for i, row in enumerate(parsed['rows']):
            values = [c['source_cell_original'] for c in row['cells']]
            key = {'source_data_kind': spec['data_kind'], 'header_cells_original': header_values, 'row_cells_original': values}
            content = digest(key); sid = 'govuk-table-knowledge-' + digest([plan['repo'], plan['revision'], content])[:24]
            oid = 'govuk-table-row-occurrence-' + digest([tid, i, row['source_row_span']['exact_source_sha256']])[:24]
            table['source_row_occurrence_ids'].append(oid)
            occurrences.append({'occurrence_id': oid, 'table_id': tid, 'source_row_index': i,
                'source_row_span': row['source_row_span'], 'source_cells': row['cells'], 'knowledge_sample_id': sid,
                'source_column_count_matches_header': len(values) == len(header_values),
                'source_row_order_retained': True, 'source_values_or_units_rewritten': False})
            if sid not in samples:
                samples[sid] = {'sample_id': sid, 'structured_content_sha256': content, **key,
                    'source_row_occurrence_ids': [], 'requires_source_table_and_page_context': True,
                    'source_specific_publisher_reference': True, 'universal_aesthetic_rule': False,
                    'source_values_or_units_rewritten': False, 'human_preference_vote': False}
            samples[sid]['source_row_occurrence_ids'].append(oid)
        tables.append(table)
    counts = {'source_tables': len(tables), 'source_data_row_occurrences': len(occurrences), 'unique_structured_row_samples': len(samples),
              'duplicate_structured_row_occurrences': len(occurrences) - len(samples),
              'source_cells_including_headers': sum(len(t['header_cells']) for t in tables) + sum(len(r['source_cells']) for r in occurrences)}
    manifest = {'state': 'offline_original_table_cells_rows_and_context_relationships_prepared',
        'source_repo': plan['repo'], 'source_revision': plan['revision'], 'input_fingerprint': fingerprint,
        'parent_prose_manifest': str(parent.relative_to(ROOT)), 'table_plan': str(PLAN.relative_to(ROOT)),
        'license': 'OGL-UK-3.0', 'attribution': m['attribution'], 'counts': counts,
        'content_deduplication': 'Equal structured header/cell fields share one row sample, retaining every table/caption/source span occurrence. No raw-HTML, pixel or universal-rule equivalence is inferred.',
        'new_download_bytes': 0, 'new_source_candidates': 0, 'new_independent_designs': 0,
        'new_human_preference_votes': 0, 'raw_material_counters_advanced': False, 'model_training': 'not_performed',
        'limitations': ['Source cell values, empty strings/nulls, unit spellings, column order and table contexts are preserved without numeric coercion or new aesthetic judgments.',
            'Literal data objects and static HTML are parsed without JavaScript/Nunjucks/Sass execution or rendering. Variable/call/interpolation/unknown grammar is rejected.',
            'Font sizes/line heights and spacing values are GOV.UK-specific source references; screen conditions remain in captions and original parent prose links.',
            'Identical row fields in different screen contexts remain separate source occurrences; canonical sample counts are not source-row, design or vote counts.',
            'Raw source files, code examples, font/branding assets and original raw queue/archive state remain outside this increment.']}
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in rows).encode() for name, rows in [
        ('tables', tables), ('row-occurrences', occurrences), ('knowledge', list(samples.values()))]}
    for name in ['OGL-UK-3.0.txt', 'ATTRIBUTION.txt']: files[name] = (parent.parent / name).read_bytes()
    write(output, files, manifest)
    print(json.dumps({'state': manifest['state'], 'counts': counts}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True)
    with (ROOT / '.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); build(p.parse_args().output)
