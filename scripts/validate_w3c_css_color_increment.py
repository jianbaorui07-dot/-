#!/usr/bin/env python3
"""Independent cumulative source/paragraph audit; never import either producer."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re

import validate_w3c_css_color_original as first

ROOT = Path(__file__).resolve().parents[1]
INITIAL_PLAN_SHA = 'e842c29aebe80ad3ba16ee0fdfe01e7395f22daff8d754139fe44e1f59ba2c4e'


def sha(raw): return hashlib.sha256(raw).hexdigest()
def read(path): return json.loads(path.read_bytes(), object_pairs_hook=first.unique)


def members(mf):
    m = read(mf); assert {x.name for x in mf.parent.iterdir()} == first.MEMBERS | {'manifest.json'}
    assert len(m['outputs']) == len(first.MEMBERS) and {e['path'] for e in m['outputs']} == first.MEMBERS
    g = {}
    for e in m['outputs']:
        assert Path(e['path']).name == e['path']; path = mf.parent / e['path']; raw = path.read_bytes()
        assert len(raw) == e['bytes'] and sha(raw) == e['sha256']
        g[e['path']] = first.checked_jsonl(path, e) if path.suffix == '.jsonl' else raw.decode()
    return m, g


def validate(output, verified=None):
    output = output.resolve(); mf = output / 'manifest.json'
    verified = {} if verified is None else verified
    if str(mf) in verified: return verified[str(mf)]
    base_mf = ROOT / 'catalog/distilled/w3c-css-color4/original-001/manifest.json'
    if str(base_mf) not in verified: verified[str(base_mf)] = first.validate(base_mf.parent)
    base, old = members(base_mf); m, g = members(mf); fp = m['input_fingerprint']
    n = m['increment_ordinal']; assert type(n) is int and 2 <= n <= 16
    assert m['state'] == 'fixed_licensed_informative_original_CSS_Color_paragraph_increment_prepared'
    assert (m['source_repo'], m['source_revision'], m['data_license']) == (first.REPO, first.REV, base['data_license'])
    plan_path = ROOT / m['plan']; assert sha(plan_path.read_bytes()) == fp['plan_sha256']; p = read(plan_path)
    assert p['increment_ordinal'] == n
    if n == 2: assert fp['plan_sha256'] == INITIAL_PLAN_SHA
    assert p['original_scope_plan'] == base['plan'] and p['original_scope_plan_sha256'] == first.PLAN_SHA
    bp = read(ROOT / base['plan'])
    for key in ('repo', 'revision', 'document_path', 'data_license', 'cache', 'files', 'legal_grant_source', 'full_notice',
                'maximum_source_document_bytes', 'maximum_new_download_bytes', 'minimum_free_bytes', 'pending_archive_limit_bytes',
                'maximum_new_payload_bytes', 'document_title_original', 'document_status_original', 'document_editor_lines_original'):
        assert type(p[key]) == type(bp[key]) and p[key] == bp[key]
    assert p['new_independent_source_candidates'] == 0 and p['raw_material_counters_advanced'] is False
    assert set(fp) == {'plan_sha256', 'original_scope_plan_sha256', 'prior_original_knowledge_scope_sha256',
                       'source_document_sha256', 'legal_HTML_sha256', 'full_NOTICE_sha256', 'previous_original_manifests', 'scripts'}
    assert fp['original_scope_plan_sha256'] == first.PLAN_SHA
    assert fp['prior_original_knowledge_scope_sha256'] == p['prior_original_knowledge_scope_sha256'] == first.PRIOR_SHA
    assert p['prior_original_knowledge_scope'] == 'intake/discovery/20261102-w3c-css-color4-prior-text-scope-001.json'
    for key in ('source_document_sha256', 'legal_HTML_sha256', 'full_NOTICE_sha256'): assert fp[key] == base['input_fingerprint'][key]
    assert set(fp['scripts']) == {'distill_w3c_css_color_increment.py', 'distill_w3c_css_color_original.py'}
    for name, h in fp['scripts'].items(): assert Path(name).name == name and sha((ROOT/'scripts'/name).read_bytes()) == h
    for e in p['prior_adapter_validation'].values(): assert sha((ROOT/e['path']).read_bytes()) == e['sha256']
    expected = [f'catalog/distilled/w3c-css-color4/original-{v:03}/manifest.json' for v in range(1,n)]
    assert p['previous_original_version_manifests'] == expected and set(fp['previous_original_manifests']) == set(expected)
    assert p['execution_anchor_manifest'] == expected[-1]
    known, previous_count = set(), 0
    prior = read(ROOT/p['prior_original_knowledge_scope'])
    for name, e in prior['files'].items():
        for row in first.checked_jsonl(ROOT/name,e): known.update(sha(s.encode()) for s in first.strings(row))
    previous_manifests = []
    for v, name in enumerate(expected,1):
        path = ROOT/name; assert sha(path.read_bytes()) == fp['previous_original_manifests'][name]
        pm, pg = members(path); previous_manifests.append(pm)
        if v > 1: validate(path.parent, verified)
        assert (pm['source_repo'], pm['source_revision'], pm['data_license']) == (first.REPO, first.REV, base['data_license'])
        previous_count += pm['counts']['new_unique_original_knowledge_samples']
        for row in pg['original-knowledge.jsonl']: known.update(sha(s.encode()) for s in first.strings(row))
    assert sha((ROOT/expected[-1]).read_bytes()) == p['execution_anchor_manifest_sha256']
    # The actual preceding accepted iteration authorizes this exact plan; changing a local plan hash alone cannot qualify it.
    previous_plan_name = Path(previous_manifests[-1]['plan']).name
    iteration_path = ROOT / f'catalog/iteration-{previous_plan_name[:8]}-w3c-css-color4-original-{n-1:03}.json'
    parent = read(iteration_path)
    assert parent['manifest'] == expected[-1] and parent['independent_validation']['manifest_sha256'] == p['execution_anchor_manifest_sha256']
    assert parent['next_work']['plan'] == m['plan'] and parent['next_work']['plan_sha256'] == fp['plan_sha256']
    text = (ROOT/p['cache']/p['files'][p['document_path']]['git_blob_sha']).read_text()
    ss = p['selected_complete_original_paragraphs']; assert type(p['maximum_selected_original_paragraphs']) is int
    assert 1 <= len(ss) == p['maximum_selected_original_paragraphs'] <= 32
    # Independent split enumeration retains blank-line delimiters, without producer helper imports.
    blocks = {}; offset = 0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'): blocks[offset,offset+len(part)] = part
        offset += len(part)
    assert offset == len(text)
    scope = p['source_scope_boundaries']; assert scope['all_selected_sections_informative'] is True
    heads = {match[1]: match.start() for match in re.finditer(r'<h[23] id="([a-z0-9-]+)" class="informative">', text)}
    expected_k, expected_o, expected_c, expected_t = [], [], [], []
    patterns = [('color-space-and-gamut', r'\b(?:color space|gamut|sRGB|RGB)\b'),
                ('perception-and-measurement', r'\b(?:perception|colorimetry|measured|spectr[ao])'),
                ('luminance-and-additivity', r'\b(?:luminance|additive|gamma|linear)'),
                ('chromaticity-and-calibration', r'\b(?:chromaticit|white point|calibrat)')]
    previous_end = -1; new_hashes = set(); raw_bytes = 0
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end']; assert type(a) is type(b) is int and previous_end<a<b
        raw=blocks[a,b]; previous_end=b; plain=first.independent_plain(raw); h=sha(raw.encode())
        assert h==s['source_raw_block_sha256'] and h not in new_hashes and h not in known and sha(plain.encode()) not in known
        new_hashes.add(h); raw_bytes += len(raw.encode()); assert len(raw.encode())<=8192
        assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end'])
        assert (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
        assert ' '.join(raw.split()).startswith(s['minimal_start_evidence'])
        section=s['section_id_original']; start=scope['section_starts_original'][section]; end=scope['section_ends_original'][section]
        assert text[heads[section]:].startswith(start) and start==f'<h3 id="{section}" class="informative">'
        assert heads[section]<a<b<text.index(end,heads[section]+len(start))
        assert s['section_informative_marker_original']=='This section is not normative.' and s['section_informative_marker_original'] in text[heads[section]:a]
        kid='w3c-color-original-'+first.ident([first.REPO,first.REV,first.DOC,h]);oid='w3c-color-occurrence-'+first.ident([kid,s])
        k=copy.deepcopy(old['original-knowledge.jsonl'][0]);k.update(sample_id=kid,source_raw_block_original=raw,source_raw_block_sha256=h,derived_plain_text=plain);expected_k.append(k)
        o=copy.deepcopy(old['source-occurrences.jsonl'][0]);o.update(occurrence_id=oid,knowledge_sample_id=kid,source_selector_original=s);expected_o.append(o)
        c=copy.deepcopy(old['document-contexts.jsonl'][0]);c.update(context_id='w3c-color-context-'+first.ident([oid,section]),original_knowledge_sample_id=kid,
            original_source_occurrence_id=oid,section_id_original=section,section_informative_marker_original=s['section_informative_marker_original']);expected_c.append(c)
        for label,pattern in patterns:
            hits=[{'unicode_start':m.start(),'unicode_end':m.end(),'exact_match_original':m.group()} for m in re.finditer(pattern,plain,re.I)]
            if hits: expected_t.append({'sample_id':kid,'topic':label,'literal_pattern':pattern,'derived_text_literal_matches':hits,'classification_is_independently_verified_semantics':False})
    assert g['original-knowledge.jsonl']==expected_k and g['source-occurrences.jsonl']==expected_o
    assert g['document-contexts.jsonl']==expected_c and g['topic-index.jsonl']==expected_t
    assert g['license-context.jsonl']==old['license-context.jsonl'] and g['LICENSE-NOTICE.txt']==old['LICENSE-NOTICE.txt']
    counts={'new_unique_original_knowledge_samples':len(ss),'new_original_source_occurrences':len(ss),'new_document_contexts':len(ss),
        'literal_topic_entries':len(expected_t),'original_raw_paragraph_bytes':raw_bytes,'original_informative_occurrences':len(ss),'exact_prior_text_matches':0,'human_preference_votes_or_native_assets':0}
    assert m['counts']==counts and all(type(v) is int for v in m['counts'].values())
    assert m['cumulative_CSS_original_paragraphs']==previous_count+len(ss)
    for key in ('new_network_bytes','new_independent_designs','new_independent_source_candidates','new_original_images_archived','new_human_preference_votes'):
        assert type(m[key]) is int and m[key]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed'
    assert sum(p.stat().st_size for p in output.iterdir())<=p['maximum_new_payload_bytes']
    report={'state':'independent_cumulative_original_CSS_paragraph_increment_and_full_notices_verified',
        'manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),
        'counts_checked':counts,'cumulative_CSS_original_paragraphs':m['cumulative_CSS_original_paragraphs'],
        'complete_raw_UTF8_line_draft_informative_scope_and_inert_rendering_verified':True,
        'accepted_original_versions_independently_audited':n-1,'exact_prior_text_reuse_and_full_notices_verified':True,
        'latest_preceding_iteration_authorizes_exact_current_plan':True,'producer_imported_or_executed_by_auditor':False,
        'source_network_calls':0,'validator_sha256':sha(Path(__file__).read_bytes()),
        'independent_helper_fingerprints':{'validate_w3c_css_color_original.py':sha((ROOT/'scripts/validate_w3c_css_color_original.py').read_bytes())}}
    verified[str(mf)]=report;return report


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True,type=Path);parser.add_argument('--report',type=Path);args=parser.parse_args();v=validate(args.output)
    if args.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if args.report.exists(): assert args.report.read_bytes()==raw,'Preserve accepted audit report bytes'
        else: args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
