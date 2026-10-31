#!/usr/bin/env python3
"""Independent original paragraph, XML/static-cell, heading and provenance verification."""
import argparse
import ast
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from validate_uswds_theme_scope import validate as validate_parent
from validate_uswds_colours import frozen

ROOT = Path(__file__).resolve().parents[1]
PATH = '_utilities/layout-grid.md'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def span(text, a, b):
    return {'unicode_start': a, 'unicode_end': b, 'utf8_byte_start': len(text[:a].encode()),
            'utf8_byte_end': len(text[:b].encode()), 'exact_source_sha256': sha(text[a:b].encode())}


def validate(output):
    m, g = frozen(output / 'manifest.json'); fp = m['input_fingerprint']
    pp, sp, parent = (ROOT / m[k] for k in ('plan', 'selection', 'parent_manifest'))
    assert sha(pp.read_bytes()) == fp['plan_sha256'] and sha(sp.read_bytes()) == fp['selection_sha256']
    assert sha(parent.read_bytes()) == fp['parent_manifest_sha256']; pm, _ = frozen(parent)
    assert validate_parent(parent.parent)['all_literal_topic_matches_and_source_parent_script_license_output_hashes_verified']
    p, selection = json.loads(pp.read_text()), json.loads(sp.read_text())
    assert (m['source_repo'], m['source_revision'], m['license']) == (p['repo'], p['revision'], p['data_license']) == (
        'uswds/uswds-site', 'af13d80f071c3d897bee422f51954d9d7d156474', 'CC0-1.0')
    assert m['sources'] == p['files'] and set(p['files']) == {PATH} and p['maximum_new_download_bytes'] == 0
    for name, h in fp['scripts'].items():
        assert Path(name).name == name and sha((ROOT / 'scripts' / name).read_bytes()) == h
    entry = p['files'][PATH]; raw = (ROOT / p['cache'] / entry['git_blob_sha']).read_bytes(); text = raw.decode()
    assert len(raw) == entry['bytes'] == 18335 and sha(raw) == entry['sha256'] == fp['source_sha256']
    assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == entry['git_blob_sha']
    assert set(fp['prior_guidance_manifests']) == {f'catalog/distilled/uswds/{n}/manifest.json' for n in ('type-spacing-001', 'colour-metadata-001', 'theme-scope-001')}
    prior_texts = set()
    for name, h in fp['prior_guidance_manifests'].items():
        path = ROOT / name; assert sha(path.read_bytes()) == h; _, groups = frozen(path)
        prior_texts.update(r['exact_text_sha256'] for r in groups['guidance-knowledge.jsonl'])
    expected_headings = []
    for line in re.finditer(r'(?m)^.*$', text):
        markdown = re.fullmatch(r'(#{1,6})[ \t]+([^\n]+)', line[0])
        html = re.fullmatch(r' *<h([23])\b[^>]*>([^<]+)</h\1>', line[0])
        if markdown:
            expected_headings.append({'level': len(markdown[1]), 'title_original': markdown[2], 'source_span': span(text, line.start(), line.end())})
        elif html:
            expected_headings.append({'level': int(html[1]), 'title_original': ET.fromstring(line[0].strip()).text,
                                      'source_span': span(text, line.start(), line.end())})
    def context(position):
        levels = {}
        for h in expected_headings:
            if h['source_span']['unicode_start'] >= position:
                break
            levels = {level: item for level, item in levels.items() if level < h['level']}
            levels[h['level']] = h
        return [levels[level] for level in sorted(levels)]
    # Reconstruct the reviewed source selection from source structure, not stored offsets.
    lead = re.search(r'(?m)^lead: (.*)$', text)
    expected_spans = [('frontmatter_lead_value', lead.start(1), lead.end(1))]
    for paragraph in re.finditer(r'<p>([\s\S]*?)</p>', text):
        if not paragraph[1].startswith('The following example row and code'):
            expected_spans.append(('original_html_paragraph_inner_source', paragraph.start(1), paragraph.end(1)))
    prefixes = [('This example code creates', 'original_example_dependent_layout_claim'),
                ('- **Containers:**', 'original_complete_container_row_column_conditions'),
                ('- **Equal-width columns:**', 'original_complete_additional_layout_conditions'),
                ('Add `grid-gap` to', 'original_gutter_defaults_and_customization'),
                ('- `grid-gap-2px`', 'original_literal_gutter_class_list'),
                ('You can redefine column', 'original_theme_customization_condition')]
    lines = list(re.finditer(r'(?m)^.*(?:\n|$)', text))
    for prefix, kind in prefixes:
        starts = [i for i, line in enumerate(lines) if line[0].startswith(prefix)]; assert len(starts) == 1
        i = starts[0]; j = i
        while j + 1 < len(lines) and lines[j + 1][0].strip() and not lines[j + 1][0].startswith('</div>'):
            j += 1
        expected_spans.append((kind, lines[i].start(), lines[j].start() + len(lines[j][0].rstrip('\n'))))
    expected_spans.sort(key=lambda s: s[1])
    assert [(s['kind'], s['start'], s['end']) for s in selection['source_spans']] == expected_spans
    cid = 'uswds-layout-context-' + digest([p['repo'], p['revision'], sha(sp.read_bytes())])[:24]
    occurrences = []; knowledge = []
    for s, (kind, a, b) in zip(selection['source_spans'], expected_spans):
        original = text[a:b]; h = sha(original.encode()); assert h == s['exact_source_sha256'] and s['source_path'] == PATH and h not in prior_texts
        sid = 'uswds-layout-original-knowledge-' + digest([p['repo'], p['revision'], h])[:24]
        oid = 'uswds-layout-source-occurrence-' + digest([p['repo'], p['revision'], PATH, a, b, h])[:24]
        occurrences.append({'occurrence_id': oid, 'knowledge_sample_id': sid, 'source_path': PATH, 'source_kind': kind,
            'source_span': span(text, a, b), 'source_heading_context': context(a), 'source_context_id': cid})
        knowledge.append({'sample_id': sid, 'text_original': original, 'exact_text_sha256': h, 'source_occurrence_ids': [oid],
            'source_context_id': cid, 'knowledge_kind': 'original_attributed_layout_guidance_html_or_markdown_source',
            'applicability': 'Original USWDS website-grid guidance and source examples; preserve responsive, default and customization conditions.',
            'source_markup_or_values_rewritten': False, 'universal_poster_layout_rule': False,
            'source_runtime_or_visual_claim_independently_verified': False,
            'source_instructions_templates_or_markup_executed': False, 'human_preference_vote': False})
    assert len({r['sample_id'] for r in knowledge}) == len(knowledge) == 17
    assert knowledge == g['guidance-knowledge.jsonl'] and occurrences == g['guidance-occurrences.jsonl']
    assert any('example of and  in-depth' in k['text_original'] for k in knowledge)
    assert any('minimum-width media queries' in k['text_original'] and 'but not at `mobile-lg`' in k['text_original'] for k in knowledge)
    assert any("don't have any gutters by default" in k['text_original'] for k in knowledge)
    table_matches = list(re.finditer(r'<table\b[^>]*>[\s\S]*?</table>', text)); assert len(table_matches) == 1
    table = table_matches[0]; a, b = table.start(), table.end(); original_table = table[0]; xml = ET.fromstring(original_table)
    assert selection['source_table'] == {'source_path': PATH, 'start': a, 'end': b, 'exact_source_sha256': sha(original_table.encode())}
    tid = 'uswds-grid-utility-table-' + digest([p['repo'], p['revision'], PATH, a, b, sha(original_table.encode())])[:24]
    table_rows = []
    for section in re.finditer(r'<(thead|tbody)\b[^>]*>([\s\S]*?)</\1>', original_table):
        section_start = a + section.start(2)
        xml_rows = xml.find(section[1]).findall('tr')
        rows = list(re.finditer(r'<tr\b[^>]*>([\s\S]*?)</tr>', section[2])); assert len(rows) == len(xml_rows)
        for row, xml_row in zip(rows, xml_rows):
            start = section_start + row.start(); cell_base = section_start + row.start(1); cells = []
            matches = list(re.finditer(r'<(th|td)\b[^>]*>([\s\S]*?)</\1>', row[1])); assert len(matches) == len(xml_row) == 3
            for c, xc in zip(matches, xml_row):
                assert c[1] == xc.tag
                cells.append({'tag_original': c[1], 'attributes_original': [list(pair) for pair in xc.attrib.items()],
                    'inner_markup_original': c[2], 'cell_source_span': span(text, cell_base + c.start(), cell_base + c.end()),
                    'inner_source_span': span(text, cell_base + c.start(2), cell_base + c.end(2))})
            table_rows.append((section[1], start, section_start + row.end(), cells))
    header = [r for r in table_rows if r[0] == 'thead']; body = [r for r in table_rows if r[0] == 'tbody']
    assert len(header) == 1 and len(body) == 5 and xml.find('caption') is None
    utility_rows = []
    for i, (_, start, finish, cells) in enumerate(body):
        utility_rows.append({'sample_id': 'uswds-grid-utility-row-' + digest([p['repo'], p['revision'], PATH, i, cells])[:24],
            'table_id': tid, 'source_row_index': i, 'source_row_span': span(text, start, finish), 'cells_in_original_order': cells,
            'source_runtime_or_rendering_verified': False, 'source_cell_attributes_or_values_rewritten': False,
            'source_examples_executed': False, 'human_preference_vote': False})
    assert utility_rows == g['utility-table-rows.jsonl'] and len({r['sample_id'] for r in utility_rows}) == 5
    assert g['utility-table-context.jsonl'] == [{'table_id': tid, 'source_path': PATH, 'source_table_span': span(text, a, b),
        'table_attributes_original': [list(pair) for pair in xml.attrib.items()], 'caption_present_in_source': False,
        'header_cells_in_original_order': header[0][3], 'source_heading_context': context(a),
        'row_sample_ids': [r['sample_id'] for r in utility_rows], 'source_context_id': cid,
        'source_data_title_attributes_are_not_silently_changed_to_header_labels': True}]
    assert any(['data-title', 'Example'] in c['attributes_original'] for r in utility_rows for c in r['cells_in_original_order'])
    assert any(' 05,' in c['inner_markup_original'] for r in utility_rows for c in r['cells_in_original_order'])
    assert g['source-context.jsonl'] == [{'context_id': cid, 'source_path': PATH, 'source_git_blob_sha': entry['git_blob_sha'],
        'source_sha256': sha(raw), 'title_original': re.search(r'(?m)^title: (.*)$', text)[1],
        'published_page_url': 'https://designsystem.digital.gov' + re.search(r'(?m)^permalink: (.*)$', text)[1],
        'source_headings': expected_headings, 'prose_occurrence_ids': [r['occurrence_id'] for r in occurrences], 'utility_table_ids': [tid],
        'scope': 'Selected original prose and static utility-table cells only; source examples, captures, Liquid loops and Sass are not run or visually certified.',
        'native_images_downloaded': 0, 'source_markup_rendered': False}]
    tree = ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text())
    rules = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets)); hits = []
    for k in knowledge:
        for topic, label, pattern in rules:
            matches = [{'unicode_start': h.start(), 'unicode_end': h.end(), 'exact_match_original': h.group()}
                       for h in re.finditer(pattern, k['text_original'], re.I)]
            if matches:
                hits.append({'sample_id': k['sample_id'], 'topic': topic, 'label': label, 'rule_regex': pattern,
                    'literal_source_matches': matches, 'classification_is_independently_verified_semantics': False})
    assert hits == g['topic-index.jsonl']
    counts = {'new_original_prose_knowledge_samples': 17, 'selected_source_prose_occurrences': 17,
        'static_source_utility_tables': 1, 'source_utility_rows': 5, 'source_table_header_cells': 3,
        'source_table_body_cells': 15, 'literal_topic_hit_records': len(hits), 'source_heading_occurrences': len(expected_headings)}
    assert m['counts'] == counts and m['license'] == pm['license'] and m['attribution'] == pm['attribution']
    for name in ('SOURCE_LICENSE.md', 'ATTRIBUTION.txt'):
        assert (output / name).read_bytes() == (parent.parent / name).read_bytes()
    assert m['new_download_bytes'] == m['new_source_candidates'] == m['new_independent_designs'] == m['new_human_preference_votes'] == 0
    assert not m['raw_material_counters_advanced'] and m['model_training'] == 'not_performed'
    assert all(e['bytes'] <= 2 * 1024**2 for e in m['outputs'])
    return {'counts_checked': counts, 'all_selected_complete_source_paragraphs_lists_and_heading_contexts_reconstructed': True,
        'all_static_cells_independently_xml_and_source_slice_verified': True,
        'original_responsive_gutter_default_typo_markup_and_accepted_value_spellings_preserved': True,
        'prior_exact_text_dedup_and_all_source_parent_script_license_output_sha_verified': True,
        'network_requests_performed': 0, 'source_instructions_templates_or_markup_executed': False,
        'raw_material_counters_advanced': False, 'model_training': 'not_performed'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True); args = parser.parse_args(); result = validate(args.output)
    args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
