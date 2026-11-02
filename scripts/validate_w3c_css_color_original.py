#!/usr/bin/env python3
"""Independent raw-block, source-line, inert-rendering and full-NOTICE audit."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PLAN_SHA = '1140979090dc70fe496d5b3025f0f44e071e76f05933603d2df0e19124fdd741'
PRIOR_SHA = '8d96eb4b81099cfc27bc8b2e70c40a1aa9a572b44ee1d1777df7b34f2b023251'
REPO = 'w3c/csswg-drafts'
REV = 'fc3afa7b2f8ae4efe724da7f88f42b00499ce94c'
DOC = 'css-color-4/Overview.bs'
MEMBERS = {'original-knowledge.jsonl', 'source-occurrences.jsonl', 'document-contexts.jsonl',
           'topic-index.jsonl', 'license-context.jsonl', 'LICENSE-NOTICE.txt'}


def sha(raw): return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    assert len(pairs) == len({x[0] for x in pairs}), 'Duplicate JSON keys'
    return dict(pairs)


def read(path): return json.loads(path.read_bytes(), object_pairs_hook=unique)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def ident(value): return sha(canonical(value).encode())[:24]


def checked_jsonl(path, entry):
    raw = path.read_bytes()
    assert len(raw) == entry['bytes'] and sha(raw) == entry['sha256']
    return [json.loads(x, object_pairs_hook=unique) for x in raw.decode().splitlines()]


def independent_plain(raw):
    """Token scanning rather than importing the producer's HTMLParser."""
    atoms = re.findall(r'<<[^<>]+>>|<[^>]*>|[^<]+|<', raw)
    assert ''.join(atoms) == raw
    stack, parts = [], []
    for token in atoms:
        if token.startswith('<<') and token.endswith('>>'):
            parts.append(token)
        elif token.startswith('<'):
            match = re.fullmatch(r'<(/?)(a|abbr|dfn|em|strong|code|span|b|i)(\s[^<>]*?)?>', token, re.S)
            assert match, 'Unreviewed markup in primary paragraph'
            closing, tag, attrs = match.groups()
            if closing:
                assert not attrs and stack and stack.pop() == tag
            else:
                assert not re.search(r'\b(?:on\w+|style|src)\s*=|(?:javascript|data)\s*:', attrs or '', re.I)
                stack.append(tag)
        else:
            parts.append(html.unescape(token))
    assert not stack
    return ' '.join(''.join(parts).split())


def strings(value):
    if isinstance(value, str):
        if len(value) >= 40: yield value
    elif isinstance(value, dict):
        for x in value.values(): yield from strings(x)
    elif isinstance(value, list):
        for x in value: yield from strings(x)


def validate(output):
    output = output.resolve(); mf = output / 'manifest.json'; m = read(mf); fp = m['input_fingerprint']
    assert {x.name for x in output.iterdir()} == MEMBERS | {'manifest.json'}
    assert len(m['outputs']) == len(MEMBERS) and {e['path'] for e in m['outputs']} == MEMBERS
    groups = {}
    for entry in m['outputs']:
        assert Path(entry['path']).name == entry['path']
        path = output / entry['path']; raw = path.read_bytes()
        assert len(raw) == entry['bytes'] and sha(raw) == entry['sha256']
        if path.suffix == '.jsonl': groups[path.name] = checked_jsonl(path, entry)
    assert m['state'] == 'fixed_licensed_original_color_draft_paragraphs_and_full_notices_prepared'
    assert (m['source_repo'], m['source_revision'], m['data_license']) == (REPO, REV, 'W3C Software and Document License (2023)')
    plan_path = ROOT / m['plan']; assert sha(plan_path.read_bytes()) == fp['plan_sha256'] == PLAN_SHA
    p = read(plan_path)
    assert (p['repo'], p['revision'], p['document_path'], p['data_license']) == (REPO, REV, DOC, m['data_license'])
    assert type(p['maximum_new_download_bytes']) is int and p['maximum_new_download_bytes'] == 0
    assert (p['maximum_source_document_bytes'], p['minimum_free_bytes'], p['pending_archive_limit_bytes'], p['maximum_new_payload_bytes']) == (524288, 6442450944, 8589934592, 262144)
    assert sum(x.stat().st_size for x in output.iterdir()) <= p['maximum_new_payload_bytes']
    assert set(fp) == {'plan_sha256', 'source_document_sha256', 'legal_HTML_sha256', 'full_NOTICE_sha256',
                       'prior_original_knowledge_scope_sha256', 'execution_anchor_manifest_sha256', 'scripts'}
    assert set(fp['scripts']) == {'distill_w3c_css_color_original.py'}
    for name, expected in fp['scripts'].items(): assert sha((ROOT / 'scripts' / name).read_bytes()) == expected
    assert p['cache'] == '.collection-work/source-checks/w3c-css-color4-001'
    assert set(p['files']) == {'LICENSE.md', 'README.markdown', DOC}
    docs = {}
    for name, e in p['files'].items():
        raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes()
        assert len(raw) == e['bytes'] <= 524288 and sha(raw) == e['sha256']
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == e['git_blob_sha']
        docs[name] = raw
    assert fp['source_document_sha256'] == {name: sha(raw) for name, raw in docs.items()}
    assert 'All documents in this Repository are licensed by contributors' in docs['LICENSE.md'].decode()
    legal = p['legal_grant_source']; original_notice = p['full_notice']
    legal_raw = (ROOT / legal['cache']).read_bytes(); notice_raw = (ROOT / original_notice['cache']).read_bytes()
    assert len(legal_raw) == legal['bytes'] and sha(legal_raw) == legal['sha256'] == fp['legal_HTML_sha256']
    assert len(notice_raw) == original_notice['bytes'] and sha(notice_raw) == original_notice['sha256'] == fp['full_NOTICE_sha256']
    assert legal['final_url'] == 'https://www.w3.org/copyright/software-license-2023/'
    for phrase in ('The full text of this NOTICE', 'Permission to copy, modify, and distribute this work',
                   'Any pre-existing intellectual property disclaimers', 'Notice of any changes or modifications',
                   'THIS WORK IS PROVIDED', 'COPYRIGHT HOLDERS WILL NOT BE LIABLE',
                   'The name and trademarks of copyright holders', 'Title to copyright in this work'):
        assert phrase in notice_raw.decode()
    text = docs[DOC].decode()
    assert 'Status: ED\n' in text and 'Title: CSS Color Module Level 4\n' in text
    assert p['document_status_original'] == 'ED' and p['document_title_original'] == 'CSS Color Module Level 4'
    assert p['document_editor_lines_original'] == [x for x in text.splitlines() if x.startswith(('Editor:', 'Former Editor:'))]
    # Enumerate every complete blank-line source block independently of the selectors.
    blocks = {(a, a + len(block)): block for a, block in
              ((match.start(), match.group()) for match in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*', text))}
    ss = p['selected_complete_original_paragraphs']; assert len(ss) == p['maximum_selected_original_paragraphs'] == 17
    assert len(groups['original-knowledge.jsonl']) == len(groups['source-occurrences.jsonl']) == len(groups['document-contexts.jsonl']) == 17
    raw_hashes, probe_hashes, raw_bytes = set(), set(), 0
    expected_knowledge, expected_occurrences, expected_contexts, expected_topics = [], [], [], []
    patterns = [('color-space-and-gamut', r'\b(?:color space|gamut|sRGB|RGB)\b'),
                ('perception-and-measurement', r'\b(?:perception|colorimetry|measured|spectr[ao])'),
                ('luminance-and-additivity', r'\b(?:luminance|additive|gamma|linear)'),
                ('chromaticity-and-calibration', r'\b(?:chromaticit|white point|calibrat)')]
    previous = -1
    for s in ss:
        a, b = s['unicode_start'], s['unicode_end']; assert type(a) is type(b) is int and previous < a < b
        previous = b; raw = blocks[a, b]; plain = independent_plain(raw); h = sha(raw.encode())
        assert (len(text[:a].encode()), len(text[:b].encode())) == (s['utf8_byte_start'], s['utf8_byte_end'])
        assert (text.count('\n', 0, a) + 1, text.count('\n', 0, b) + 1) == (s['source_start_line'], s['source_end_line'])
        assert h == s['source_raw_block_sha256'] and h not in raw_hashes and len(raw.encode()) <= 8192
        assert ' '.join(raw.split()).startswith(s['minimal_start_evidence'])
        raw_hashes.add(h); probe_hashes.update([h, sha(plain.encode())]); raw_bytes += len(raw.encode())
        section = s['section_id_original']; marker = s['section_informative_marker_original']
        if section == 'introduction':
            assert text.index('<h2 id="introduction"') < a < b < text.index('<h3 id="values"')
            assert marker == 'This section is not normative.' and marker in text[text.index('<h2 id="introduction"'):a]
        else:
            assert section == 'terminology' and marker is None
            assert text.index('<h2 id="terminology"') < a < b < text.index('<h2 id="applying-color"')
        kid = 'w3c-color-original-' + ident([REPO, REV, DOC, h]); oid = 'w3c-color-occurrence-' + ident([kid, s])
        expected_knowledge.append({'sample_id': kid, 'source_raw_block_original': raw, 'source_raw_block_sha256': h, 'derived_plain_text': plain,
            'plaintext_transformation': 'Reviewed inert inline tags removed, HTML character references decoded, whitespace collapsed; Bikeshed grammar and reference tokens remain literal. Raw original is primary.',
            'knowledge_kind': 'original_attributed_editor_draft_document_paragraph', 'original_prose_rewritten': False,
            'universal_aesthetic_rule': False, 'independent_scientific_validation': False, 'human_preference_vote': False, 'source_instructions_executed': False})
        expected_occurrences.append({'occurrence_id': oid, 'knowledge_sample_id': kid, 'source_repo': REPO, 'source_revision': REV, 'source_path': DOC,
            'source_git_blob_sha': p['files'][DOC]['git_blob_sha'], 'source_document_sha256': p['files'][DOC]['sha256'],
            'source_selector_original': s, 'source_block_bytes_or_whitespace_rewritten': False})
        expected_contexts.append({'context_id': 'w3c-color-context-' + ident([oid, section]), 'original_knowledge_sample_id': kid, 'original_source_occurrence_id': oid,
            'document_title_original': p['document_title_original'], 'document_status_original': 'ED', 'section_id_original': section,
            'section_informative_marker_original': marker, 'document_editor_lines_original': p['document_editor_lines_original'],
            'per_paragraph_human_authorship_or_scientific_approval_verified': False, 'synthetic_question_answer_or_preference_target_created': False})
        for label, pattern in patterns:
            hits = [{'unicode_start': hit.start(), 'unicode_end': hit.end(), 'exact_match_original': hit.group()} for hit in re.finditer(pattern, plain, re.I)]
            if hits: expected_topics.append({'sample_id': kid, 'topic': label, 'literal_pattern': pattern, 'derived_text_literal_matches': hits, 'classification_is_independently_verified_semantics': False})
    assert groups['original-knowledge.jsonl'] == expected_knowledge
    assert groups['source-occurrences.jsonl'] == expected_occurrences
    assert groups['document-contexts.jsonl'] == expected_contexts
    assert groups['topic-index.jsonl'] == expected_topics
    prior_path = ROOT / 'intake/discovery/20261102-w3c-css-color4-prior-text-scope-001.json'
    assert sha(prior_path.read_bytes()) == fp['prior_original_knowledge_scope_sha256'] == PRIOR_SHA
    prior = read(prior_path); record_count = string_count = 0; seen = set()
    for name, e in prior['files'].items():
        path = ROOT / name; assert name.startswith('catalog/distilled/') and path.name == 'original-knowledge.jsonl'
        pmf = ROOT / e['source_manifest']; assert pmf.parent == path.parent and sha(pmf.read_bytes()) == e['source_manifest_sha256']
        entries = [x for x in read(pmf)['outputs'] if x['path'] == path.name]
        assert len(entries) == 1 and all(entries[0][k] == e[k] for k in ('bytes', 'sha256'))
        rows = checked_jsonl(path, e); record_count += len(rows)
        for row in rows:
            for value in strings(row): seen.add(sha(value.encode())); string_count += 1
    assert not seen.intersection(probe_hashes) and prior['selected_original_or_rendered_text_hash_matches'] == []
    assert (record_count, string_count) == (prior['source_original_knowledge_records_checked'], prior['source_string_values_at_least40_characters_checked'])
    assert len(prior['files']) == m['prior_knowledge_snapshot_file_count'] == 84
    anchor = ROOT / p['execution_anchor_manifest']; am = read(anchor)
    assert sha(anchor.read_bytes()) == p['execution_anchor_manifest_sha256'] == fp['execution_anchor_manifest_sha256']
    for e in am['outputs']:
        raw = (anchor.parent / e['path']).read_bytes(); assert len(raw) == e['bytes'] and sha(raw) == e['sha256']
    for name, h in am['input_fingerprint']['scripts'].items(): assert sha((ROOT / 'scripts' / name).read_bytes()) == h
    full_notice = ('Unchanged original paragraphs selected from CSS Color Module Level 4, editor draft.\nSource: https://github.com/' + REPO + '/blob/' + REV + '/' + DOC +
        '\nDerivative changes: complete paragraph selection, deterministic plain-text rendering, provenance/context/literal-topic indices. Original paragraph bytes are unchanged; repository notice line-end whitespace is normalized only in this standalone rendering, with the exact original notice also retained in license-context.jsonl. No publication date, authorship or endorsement inferred.\n\nOriginal repository document notice:\n' +
        '\n'.join(line.rstrip() for line in docs['LICENSE.md'].decode().splitlines()) + '\n\nFull official Software and Document NOTICE (2023):\n' + notice_raw.decode())
    assert (output / 'LICENSE-NOTICE.txt').read_bytes() == full_notice.encode()
    assert groups['license-context.jsonl'] == [{'source_repo': REPO, 'source_revision': REV, 'document_path': DOC, 'document_data_licence': p['data_license'],
        'repository_document_licence_git_blob_sha': p['files']['LICENSE.md']['git_blob_sha'], 'official_legal_source': legal, 'repository_original_notice_text': docs['LICENSE.md'].decode(), 'standalone_repository_notice_trailing_whitespace_normalized': True, 'full_original_NOTICE_sha256': p['full_notice']['sha256'],
        'distributable_notice_path': 'LICENSE-NOTICE.txt', 'distributable_notice_sha256': sha(full_notice.encode()),
        'original_repo_notice_full_NOTICE_and_derivative_statement_retained': True, 'source_figure_font_code_or_external_quote_permissions_inferred': False, 'source_contact_instructions_executed': False}]
    counts = {'new_unique_original_knowledge_samples': 17, 'new_original_source_occurrences': 17, 'new_document_contexts': 17,
        'literal_topic_hits': len(expected_topics), 'original_raw_paragraph_bytes': raw_bytes, 'introductory_informative_occurrences': 3,
        'source_editor_lines_is_not_per_paragraph_authorship': 4, 'exact_prior_text_matches': 0, 'human_preference_votes_or_native_assets': 0}
    assert m['counts'] == counts and raw_bytes == 5305
    for name in ('new_network_bytes', 'new_independent_designs', 'new_original_images_archived', 'new_human_preference_votes'):
        assert type(m[name]) is int and m[name] == 0
    assert m['model_training'] == 'not_performed' and m['source_instructions_executed'] is False and m['raw_material_counters_advanced'] is False
    return {'state': 'independent_complete_original_CSS_paragraphs_provenance_inert_render_and_full_NOTICES_verified',
        'manifest': str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf), 'manifest_sha256': sha(mf.read_bytes()),
        'counts_checked': counts, 'complete_original_blocks_UTF8_line_section_draft_and_markup_preserved': True,
        'full_document_licence_notice_original_notice_and_modification_statement_verified': True,
        'all_frozen_prior_original_knowledge_files_checked': len(prior['files']), 'prior_original_knowledge_records_checked': record_count,
        'producer_imported_or_executed_by_auditor': False, 'source_network_calls': 0,
        'validator_sha256': sha(Path(__file__).read_bytes())}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', required=True, type=Path); parser.add_argument('--report', type=Path); args = parser.parse_args()
    report = validate(args.output)
    if args.report:
        payload = (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode()
        if args.report.exists(): assert args.report.read_bytes() == payload, 'Preserve existing audit report bytes'
        else: args.report.parent.mkdir(parents=True, exist_ok=True); args.report.write_bytes(payload)
    print(json.dumps(report, ensure_ascii=False))
