#!/usr/bin/env python3
"""Independently audit table cells with Python AST data walking and XML/regex spans."""
import argparse
import ast
import collections
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sha = lambda b: hashlib.sha256(b).hexdigest()
def digest(v): return sha(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def span(text, a, b):
    return {'unicode_start': a, 'unicode_end': b, 'utf8_byte_start': len(text[:a].encode()),
            'utf8_byte_end': len(text[:b].encode()), 'exact_source_sha256': sha(text[a:b].encode())}


def data_value(node):
    if isinstance(node, ast.Dict):
        values = {}
        for key, child in zip(node.keys, node.values):
            name = key.id if isinstance(key, ast.Name) else key.value if isinstance(key, ast.Constant) and isinstance(key.value, str) else None
            if name is None or name in values: raise ValueError('Non-literal/duplicate AST object key')
            values[name] = data_value(child)
        return values
    if isinstance(node, ast.List): return [data_value(n) for n in node.elts]
    if isinstance(node, ast.Constant) and type(node.value) in (str, int, float, bool, type(None)):
        if isinstance(node.value, float) and not math.isfinite(node.value): raise ValueError('Non-finite source value')
        return node.value
    if isinstance(node, ast.Name) and node.id in ('true', 'false', 'null'): return {'true': True, 'false': False, 'null': None}[node.id]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        value = data_value(node.operand)
        if type(value) not in (int, float): raise ValueError('Non-numeric literal sign')
        return -value
    raise ValueError('AST is inspected as literal data only; no execution or name lookup')


def expected_table(spec, text):
    raw = text[spec['start']:spec['end']]
    assert sha(raw.encode()) == spec['exact_source_sha256'] and len(raw) == spec['source_chars']
    if spec['data_kind'] == 'literal_table_macro_argument':
        wrapper = re.fullmatch(r'\{\{\s*govukTable\s*\(([\s\S]*)\)\s*\}\}', raw)
        assert wrapper
        argument = wrapper[1]; leading = len(argument) - len(argument.lstrip()); argument = argument.lstrip()
        base = spec['start'] + wrapper.start(1) + leading
        root = ast.parse(argument, mode='eval').body
        assert sum(1 for _ in ast.walk(root)) <= 10000
        value = data_value(root)
        assert set(value) == {'caption', 'captionClasses', 'head', 'rows'}
        nodes = {k.id if isinstance(k, ast.Name) else k.value: v for k, v in zip(root.keys, root.values)}
        lines = argument.splitlines(keepends=True)
        def bounds(n):
            a = sum(len(s) for s in lines[:n.lineno - 1]) + len(lines[n.lineno - 1].encode()[:n.col_offset].decode())
            b = sum(len(s) for s in lines[:n.end_lineno - 1]) + len(lines[n.end_lineno - 1].encode()[:n.end_col_offset].decode())
            return base + a, base + b
        def cell(n):
            a, b = bounds(n)
            return {'source_cell_kind': 'literal_object', 'source_cell_original': data_value(n), 'source_span': span(text, a, b)}
        a, b = bounds(nodes['caption'])
        return {'caption_original': value['caption'], 'caption_source_span': span(text, a, b),
            'caption_metadata_original': {'captionClasses': value['captionClasses']},
            'header_cells': [cell(n) for n in nodes['head'].elts],
            'rows': [{'source_row_span': span(text, *bounds(row)), 'cells': [cell(n) for n in row.elts]} for row in nodes['rows'].elts]}
    assert spec['data_kind'] == 'static_html_table' and '<!' not in raw and '<?' not in raw
    root = ET.fromstring(raw)
    assert root.tag == 'table'
    caption = root.find('caption'); assert caption is not None and len(caption) == 0
    cm = re.search(r'<caption\b[^>]*>[\s\S]*?</caption\s*>', raw, re.I); assert cm
    header = list(root.find('thead')); body = list(root.find('tbody')); assert len(header) == 1
    row_matches = list(re.finditer(r'<tr\b[^>]*>[\s\S]*?</tr\s*>', raw, re.I))
    assert len(row_matches) == len(header) + len(body)
    parsed_rows = []
    for element, match in zip(header + body, row_matches):
        matches = list(re.finditer(r'<(th|td)\b[^>]*>[\s\S]*?</\1\s*>', match.group(), re.I))
        assert len(matches) == len(element)
        cells = []
        for c, match_cell in zip(element, matches):
            assert len(c) == 0 and c.tag == match_cell[1].lower()
            a = spec['start'] + match.start() + match_cell.start(); b = spec['start'] + match.start() + match_cell.end()
            cells.append({'source_cell_kind': 'static_html_cell', 'source_cell_original': {
                'text_original': c.text or '', 'tag_original': c.tag, 'attributes_original': [list(p) for p in c.attrib.items()]},
                'source_span': span(text, a, b)})
        parsed_rows.append({'source_row_span': span(text, spec['start'] + match.start(), spec['start'] + match.end()), 'cells': cells})
    return {'caption_original': caption.text or '', 'caption_source_span': span(text, spec['start'] + cm.start(), spec['start'] + cm.end()),
        'caption_metadata_original': {'attributes_original': [list(p) for p in caption.attrib.items()], 'table_attributes_original': [list(p) for p in root.attrib.items()]},
        'header_cells': parsed_rows[0]['cells'], 'rows': parsed_rows[1:]}


def validate(output):
    m = json.loads((output / 'manifest.json').read_text()); f = m['input_fingerprint']
    plan_path = ROOT / m['table_plan']; assert sha(plan_path.read_bytes()) == f['plan_sha256']
    plan = json.loads(plan_path.read_text()); parent = ROOT / m['parent_prose_manifest']
    assert sha(parent.read_bytes()) == f['parent_manifest_sha256']
    parent_m = json.loads(parent.read_text()); cache = ROOT / plan['source_cache']; contents = {}
    for r in parent_m['sources']:
        raw = (cache / r['git_blob_sha']).read_bytes()
        assert len(raw) == r['bytes'] and sha(raw) == r['sha256'] == parent_m['inputs'][r['path']]
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == r['git_blob_sha']
        contents[r['path']] = raw.decode()
    parent_groups = {}
    for e in parent_m['outputs']:
        raw = (parent.parent / e['path']).read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256']
        if e['path'].endswith('.jsonl'): parent_groups[e['path'].removesuffix('.jsonl')] = [json.loads(line) for line in raw.splitlines()]
    for name, expected in {**parent_m['script_sha256'], **f['scripts']}.items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == expected
    groups = {}
    for e in m['outputs']:
        assert Path(e['path']).name == e['path']; raw = (output / e['path']).read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256'] and len(raw) <= 2 * 1024**2
        if e['path'].endswith('.jsonl'): groups[e['path'].removesuffix('.jsonl')] = [json.loads(line) for line in raw.splitlines()]
        else: assert raw == (parent.parent / e['path']).read_bytes()
    tables, rows, samples = groups['tables'], groups['row-occurrences'], groups['knowledge']
    assert len(tables) == len(plan['source_table_locators']) == 4
    row_by_id = {r['occurrence_id']: r for r in rows}; sample_by_id = {r['sample_id']: r for r in samples}
    assert len(row_by_id) == len(rows) and len(sample_by_id) == len(samples)
    pages = {r['source_path']: r for r in parent_groups['source-pages']}; linked = collections.defaultdict(list)
    all_occurrences, cell_count = set(), 0
    for spec, table in zip(plan['source_table_locators'], tables):
        text = contents[spec['source_path']]; parsed = expected_table(spec, text)
        identity = (spec['source_path'], spec['start'], spec['end'], spec['exact_source_sha256'])
        tid = 'govuk-source-table-' + digest([plan['repo'], plan['revision'], identity])[:24]
        assert table['table_id'] == tid and table['source_path'] == spec['source_path'] and table['source_data_kind'] == spec['data_kind']
        assert table['source_span'] == span(text, spec['start'], spec['end'])
        for field in ['caption_original', 'caption_source_span', 'caption_metadata_original', 'header_cells']: assert table[field] == parsed[field]
        context = []
        for h in pages[spec['source_path']]['source_headings']:
            if h['start'] >= spec['start']: break
            while context and context[-1]['level'] >= h['level']: context.pop()
            context.append(h)
        assert table['source_heading_context'] == context
        assert table['source_page_prose_occurrence_ids'] == pages[spec['source_path']]['prose_occurrence_ids']
        assert not table['universal_typography_or_spacing_rule'] and not table['source_code_rendered_or_executed']
        assert len(table['source_row_occurrence_ids']) == len(parsed['rows'])
        headers = [c['source_cell_original'] for c in parsed['header_cells']]; cell_count += len(headers)
        for i, (oid, expected) in enumerate(zip(table['source_row_occurrence_ids'], parsed['rows'])):
            assert oid not in all_occurrences; all_occurrences.add(oid); r = row_by_id[oid]
            assert r['table_id'] == tid and r['source_row_index'] == i and r['source_row_span'] == expected['source_row_span']
            assert oid == 'govuk-table-row-occurrence-' + digest([tid, i, expected['source_row_span']['exact_source_sha256']])[:24]
            assert r['source_cells'] == expected['cells']
            values = [c['source_cell_original'] for c in expected['cells']]; cell_count += len(values)
            key = {'source_data_kind': spec['data_kind'], 'header_cells_original': headers, 'row_cells_original': values}
            content = digest(key); sid = 'govuk-table-knowledge-' + digest([plan['repo'], plan['revision'], content])[:24]
            assert r['knowledge_sample_id'] == sid and sample_by_id[sid]['structured_content_sha256'] == content
            assert all(sample_by_id[sid][k] == v for k, v in key.items())
            assert r['source_column_count_matches_header'] == (len(values) == len(headers))
            assert r['source_row_order_retained'] and not r['source_values_or_units_rewritten']; linked[sid].append(oid)
    assert all_occurrences == set(row_by_id)
    assert len({r['structured_content_sha256'] for r in samples}) == len(samples)
    for r in samples:
        assert r['source_row_occurrence_ids'] == linked[r['sample_id']]
        assert r['requires_source_table_and_page_context'] and r['source_specific_publisher_reference']
        assert not r['universal_aesthetic_rule'] and not r['source_values_or_units_rewritten'] and not r['human_preference_vote']
    counts = {'source_tables': len(tables), 'source_data_row_occurrences': len(rows), 'unique_structured_row_samples': len(samples),
              'duplicate_structured_row_occurrences': len(rows) - len(samples), 'source_cells_including_headers': cell_count}
    assert counts == m['counts'] and m['new_download_bytes'] == m['new_source_candidates'] == m['new_independent_designs'] == m['new_human_preference_votes'] == 0
    assert m['license'] == plan['data_license'] == parent_m['license'] == 'OGL-UK-3.0' and m['attribution'] == parent_m['attribution']
    return {'counts_checked': counts, 'every_cell_row_caption_and_original_unit_verified_independently': True,
            'macro_values_verified_with_ast_data_walk': True, 'static_cells_verified_with_xml_and_regex_source_spans': True,
            'all_unicode_utf8_source_offsets_contexts_and_deduplicated_row_links_verified': True,
            'all_source_parent_script_and_output_hashes_verified': True, 'network_requests_performed': 0,
            'source_code_rendered_or_executed': False, 'raw_material_counters_advanced': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True); p.add_argument('--report', type=Path, required=True)
    a = p.parse_args(); result = validate(a.output); a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(result, indent=2) + '\n'); print(json.dumps(result))
