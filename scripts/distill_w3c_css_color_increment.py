#!/usr/bin/env python3
"""Versioned offline increments of qualified complete informative CSS paragraphs."""
import argparse
import copy
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_color_original as original

ROOT = Path(__file__).resolve().parents[1]
BASE_PLAN = 'intake/discovery/20261102-w3c-css-color4-original-001-plan.json'
SCRIPTS = ['distill_w3c_css_color_increment.py', 'distill_w3c_css_color_original.py']


def sha(raw): return hashlib.sha256(raw).hexdigest()
def load(path): return json.loads(path.read_bytes())
def digest(value): return sha(original.encode(value).encode())[:24]


def inputs(plan_path):
    p = load(plan_path); n = p['increment_ordinal']
    if type(n) is not int or not 2 <= n <= 16: raise ValueError('Bounded original increment ordinal required')
    if p['original_scope_plan'] != BASE_PLAN or p['original_scope_plan_sha256'] != original.PLAN_SHA256:
        raise ValueError('Keep the fixed accepted original source scope')
    base, docs, text, notice, prior = original.inputs(ROOT / BASE_PLAN)
    for key in ('repo', 'revision', 'document_path', 'data_license', 'cache', 'files', 'legal_grant_source', 'full_notice',
                'maximum_source_document_bytes', 'maximum_new_download_bytes', 'minimum_free_bytes', 'pending_archive_limit_bytes',
                'maximum_new_payload_bytes', 'document_title_original', 'document_status_original', 'document_editor_lines_original'):
        if type(p[key]) != type(base[key]) or p[key] != base[key]: raise ValueError('Unchanged fixed source/licence/cloud boundary differs')
    if p['new_independent_source_candidates'] != 0 or p['raw_material_counters_advanced'] is not False:
        raise ValueError('An existing document increment is not a newly discovered native source')
    if (p['prior_original_knowledge_scope'], p['prior_original_knowledge_scope_sha256']) != (original.PRIOR_SCOPE, original.PRIOR_SCOPE_SHA256):
        raise ValueError('Frozen prior original knowledge scope differs')
    for entry in p['prior_adapter_validation'].values():
        if not entry['path'].startswith(('scripts/', 'tests/')) or sha((ROOT / entry['path']).read_bytes()) != entry['sha256']:
            raise ValueError('Accepted original adapter/auditor/test SHA differs')
    expected = [f'catalog/distilled/w3c-css-color4/original-{v:03}/manifest.json' for v in range(1, n)]
    if p['previous_original_version_manifests'] != expected or p['execution_anchor_manifest'] != expected[-1]:
        raise ValueError('Every accepted earlier original version is required exactly once in order')
    old_versions = []; known_hashes = set()
    for name in prior['files']:
        for line in (ROOT / name).read_text().splitlines():
            known_hashes.update(sha(value.encode()) for value in original.text_values(json.loads(line)))
    fingerprints = {}
    for v, name in enumerate(expected, 1):
        path = ROOT / name; m, groups = original.frozen(path)
        if (m['source_repo'], m['source_revision'], m['data_license']) != (original.REPO, original.REVISION, base['data_license']):
            raise ValueError('Unrelated previous original version')
        if v > 1 and m.get('increment_ordinal') != v: raise ValueError('Wrong previous original version ordinal')
        for script, h in m['input_fingerprint']['scripts'].items():
            if Path(script).name != script or sha((ROOT / 'scripts' / script).read_bytes()) != h:
                raise ValueError('Accepted previous original script differs')
        previous_plan = ROOT / m['plan']
        if sha(previous_plan.read_bytes()) != m['input_fingerprint']['plan_sha256']:
            raise ValueError('Accepted previous paragraph plan differs')
        fingerprints[name] = sha(path.read_bytes()); old_versions.append((m, groups))
        for row in groups['original-knowledge.jsonl']:
            known_hashes.update(sha(value.encode()) for value in original.text_values(row))
    if fingerprints[expected[-1]] != p['execution_anchor_manifest_sha256']:
        raise ValueError('Accepted execution anchor differs')
    sections = p['source_scope_boundaries']
    if sections['all_selected_sections_informative'] is not True: raise ValueError('Only explicitly informative source sections in this adapter')
    starts, ends = sections['section_starts_original'], sections['section_ends_original']
    ss = p['selected_complete_original_paragraphs']; count = p['maximum_selected_original_paragraphs']
    if type(count) is not int or not 1 <= len(ss) == count <= 32: raise ValueError('Bounded selected original paragraphs required')
    blocks = {(m.start(), m.end()): m.group() for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*', text)}
    previous_end = -1; hashes = set(); raw_paragraphs = []
    for s in ss:
        a, b = s['unicode_start'], s['unicode_end']; section = s['section_id_original']
        if type(a) is not int or type(b) is not int or not previous_end < a < b: raise ValueError('Paragraph span order differs')
        raw = blocks.get((a, b)); previous_end = b
        if raw is None or len(raw.encode()) > 8192: raise ValueError('Only complete bounded raw blocks are eligible')
        if sha(raw.encode()) != s['source_raw_block_sha256'] or (len(text[:a].encode()), len(text[:b].encode())) != (s['utf8_byte_start'], s['utf8_byte_end']):
            raise ValueError('Original UTF8/hash differs')
        if (text.count('\n', 0, a)+1, text.count('\n', 0, b)+1) != (s['source_start_line'], s['source_end_line']):
            raise ValueError('Original paragraph line numbers differ')
        if not ' '.join(raw.split()).startswith(s['minimal_start_evidence']): raise ValueError('Original start evidence differs')
        start, end = starts[section], ends[section]
        if not re.fullmatch(r'<h[23] id="'+re.escape(section)+r'" class="informative">', start):
            raise ValueError('Explicit original informative heading required')
        section_start = text.index(start); section_end = text.index(end, section_start + len(start))
        if not section_start < a < b < section_end or s['section_informative_marker_original'] != 'This section is not normative.' or 'This section is not normative.' not in text[section_start:a]:
            raise ValueError('Original informative source section differs')
        plain = original.render_plain_text(raw); h = sha(raw.encode())
        if h in hashes or h in known_hashes or sha(plain.encode()) in known_hashes:
            raise ValueError('Existing text needs a separately qualified occurrence reuse scope, never count it new')
        hashes.add(h); raw_paragraphs.append((s, raw, plain))
    return p, docs, text, prior, old_versions, fingerprints, raw_paragraphs


def build(plan_path, output):
    plan_path, output = plan_path.resolve(), output.resolve()
    p, docs, text, prior, versions, previous_fps, paragraphs = inputs(plan_path); n = p['increment_ordinal']
    if output != ROOT / f'catalog/distilled/w3c-css-color4/original-{n:03}':
        raise ValueError('Keep the exact versioned original paragraph output path')
    fp = {'plan_sha256': sha(plan_path.read_bytes()), 'original_scope_plan_sha256': original.PLAN_SHA256,
        'prior_original_knowledge_scope_sha256': original.PRIOR_SCOPE_SHA256,
        'source_document_sha256': {name: sha(raw) for name, raw in docs.items()},
        'legal_HTML_sha256': p['legal_grant_source']['sha256'], 'full_NOTICE_sha256': p['full_notice']['sha256'],
        'previous_original_manifests': previous_fps, 'scripts': {name: sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m, _ = original.frozen(output/'manifest.json')
        if m['input_fingerprint'] != fp: raise ValueError('Changed input/scripts need a new version, never overwrite accepted original text')
        print(json.dumps({'state':'unchanged_after_complete_fixed_source_prior_versions_grant_plan_scripts_and_output_sha_verification','counts':m['counts']})); return
    h = load(ROOT/'catalog/handoff-20261026.json'); latest = load(ROOT/h['latest_iteration']); next_work = latest['next_work']
    if next_work['plan'] != str(plan_path.relative_to(ROOT)) or next_work['plan_sha256'] != fp['plan_sha256']:
        raise ValueError('New work must follow the latest accepted handoff next_work plan')
    # Reuse independently verified schema templates; primary raw blocks and each occurrence remain new source facts.
    old = versions[0][1]; knowledge=[]; occurrences=[]; contexts=[]; topics=[]
    patterns = [('color-space-and-gamut', r'\b(?:color space|gamut|sRGB|RGB)\b'),
        ('perception-and-measurement', r'\b(?:perception|colorimetry|measured|spectr[ao])'),
        ('luminance-and-additivity', r'\b(?:luminance|additive|gamma|linear)'),
        ('chromaticity-and-calibration', r'\b(?:chromaticit|white point|calibrat)')]
    for s, raw, plain in paragraphs:
        kh = sha(raw.encode()); kid = 'w3c-color-original-' + digest([original.REPO, original.REVISION, original.DOCUMENT, kh])
        oid = 'w3c-color-occurrence-' + digest([kid, s])
        k = copy.deepcopy(old['original-knowledge.jsonl'][0]); k.update(sample_id=kid, source_raw_block_original=raw, source_raw_block_sha256=kh, derived_plain_text=plain); knowledge.append(k)
        o = copy.deepcopy(old['source-occurrences.jsonl'][0]); o.update(occurrence_id=oid, knowledge_sample_id=kid, source_selector_original=s); occurrences.append(o)
        c = copy.deepcopy(old['document-contexts.jsonl'][0]); c.update(context_id='w3c-color-context-' + digest([oid,s['section_id_original']]), original_knowledge_sample_id=kid,
            original_source_occurrence_id=oid, section_id_original=s['section_id_original'], section_informative_marker_original=s['section_informative_marker_original']); contexts.append(c)
        for label, pattern in patterns:
            hits=[{'unicode_start':m.start(),'unicode_end':m.end(),'exact_match_original':m.group()} for m in re.finditer(pattern,plain,re.I)]
            if hits: topics.append({'sample_id':kid,'topic':label,'literal_pattern':pattern,'derived_text_literal_matches':hits,'classification_is_independently_verified_semantics':False})
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'topic-index.jsonl':topics,'license-context.jsonl':old['license-context.jsonl']}
    data={name:''.join(original.encode(row)+'\n' for row in rows).encode() for name,rows in groups.items()}
    data['LICENSE-NOTICE.txt']=old['LICENSE-NOTICE.txt'].encode()
    counts={'new_unique_original_knowledge_samples':len(knowledge),'new_original_source_occurrences':len(occurrences),'new_document_contexts':len(contexts),
        'literal_topic_entries':len(topics),'original_raw_paragraph_bytes':sum(len(raw.encode()) for _,raw,_ in paragraphs),
        'original_informative_occurrences':len(contexts),'exact_prior_text_matches':0,'human_preference_votes_or_native_assets':0}
    m={'state':'fixed_licensed_informative_original_CSS_Color_paragraph_increment_prepared','increment_ordinal':n,
        'source_repo':original.REPO,'source_revision':original.REVISION,'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),
        'input_fingerprint':fp,'counts':counts,'cumulative_CSS_original_paragraphs':sum(x[0]['counts']['new_unique_original_knowledge_samples'] for x in versions)+len(knowledge),
        'new_network_bytes':0,'new_independent_designs':0,'new_independent_source_candidates':0,'new_original_images_archived':0,'new_human_preference_votes':0,
        'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed',
        'outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
    data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size: raise ValueError('Output/cloud reserve reached')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as folder:
        ready=Path(folder)/'verified';ready.mkdir()
        for name,raw in data.items():(ready/name).write_bytes(raw)
        ready.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'cumulative_CSS_original_paragraphs':m['cumulative_CSS_original_paragraphs'],'derived_payload_bytes':size}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--plan',required=True,type=Path);parser.add_argument('--output',required=True,type=Path);parser.add_argument('--offline',action='store_true',required=True);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(args.plan,args.output)
