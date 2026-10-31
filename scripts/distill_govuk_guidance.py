#!/usr/bin/env python3
"""Materialize exact original guidance prose with source conditions and span provenance."""
import argparse
import ast
import collections
import json
import re
import shutil
from pathlib import Path

from collect_govuk_guidance_metadata import FILES, PLAN, ROOT, reviewed_plan, verified_standard
from collect_rico_train_metadata import checked
from distill_rico_annotation_metadata import digest, encode, sha


def topics():
    tree = ast.parse((ROOT / 'scripts/prepare_distillation.py').read_text())
    values = [ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and
              any(isinstance(t, ast.Name) and t.id == 'TOPICS' for t in n.targets)]
    if len(values) != 1:
        raise ValueError('Expected one literal existing topic definition')
    return values[0]


def expression_end(text, start, close):
    quote, escaped = None, False
    for i in range(start + 2, len(text)):
        c = text[i]
        if quote:
            if escaped: escaped = False
            elif c == '\\': escaped = True
            elif c == quote: quote = None
        elif c in ('"', "'"): quote = c
        elif text.startswith(close, i): return i + len(close)
    raise ValueError('Unclosed source template expression')


def parse_source(text):
    """Read literal source lines; never render Nunjucks, HTML or fenced code."""
    excluded, headings = [], []
    def add(start, end, kind):
        if any(start < r['end'] and r['start'] < end for r in excluded):
            raise ValueError('Overlapping structural source exclusions')
        excluded.append({'start': start, 'end': end, 'kind': kind,
                         'exact_source_sha256': sha(text[start:end].encode())})
    def free(start): return not any(r['start'] <= start < r['end'] for r in excluded)
    if not text.startswith('---\n'):
        raise ValueError('Expected fixed guidance frontmatter')
    end = text.find('\n---\n', 4)
    if end < 0: raise ValueError('Unclosed guidance frontmatter')
    add(0, end + 5, 'frontmatter')
    front = text[:end + 5]
    title = re.search(r'^title: (.+)$', front, re.M)
    if title is None: raise ValueError('Missing original source title')
    for match in re.finditer(r'(?m)^([ \t]*)(`{3,}|~{3,})[^\n]*\n', text):
        if not free(match.start()): continue
        marker = match.group(2)
        closing = re.search(r'(?m)^[ \t]*' + re.escape(marker[0]) + '{' + str(len(marker)) + r',}[ \t]*\r?$(?:\n|$)', text[match.end():])
        if closing is None: raise ValueError('Unclosed original fenced example')
        add(match.start(), match.end() + closing.end(), 'fenced_example_code')
    for match in re.finditer(r'<table\b[^>]*>[\s\S]*?</table>', text, re.I):
        if free(match.start()): add(match.start(), match.end(), 'static_source_table')
    for match in re.finditer(r'\{\{|\{%', text):
        if not free(match.start()): continue
        close = '}}' if match.group() == '{{' else '%}'
        finish = expression_end(text, match.start(), close)
        if match.group() == '{%':
            body = text[match.end():finish - 2].strip()
            if not re.match(r'^(from\b|include\b|call\b|endcall\b)', body):
                raise ValueError('Unreviewed template control flow needs a new parser scope')
        add(match.start(), finish, 'literal_template_expression' if close == '}}' else 'presentation_template_tag')
    excluded.sort(key=lambda r: r['start'])
    lines, cursor = [], 0
    for line in text.splitlines(keepends=True):
        start, finish = cursor, cursor + len(line); cursor = finish
        overlaps = [r for r in excluded if start < r['end'] and r['start'] < finish]
        if overlaps:
            # Standalone markup may span lines. Mixed inline expressions are held whole.
            lines.append((start, finish, 'excluded', None)); continue
        heading = re.match(r'^(#{1,6})[ \t]+(.+?)[ \t]*\r?\n?$', line)
        if heading:
            value = {'level': len(heading.group(1)), 'title_original': heading.group(2),
                     'start': start, 'end': finish, 'exact_source_sha256': sha(line.encode())}
            headings.append(value); lines.append((start, finish, 'heading', value))
        else: lines.append((start, finish, 'blank' if not line.strip() else 'prose', None))
    blocks, stack, run = [], [], []
    def flush():
        if run:
            blocks.append({'start': run[0][0], 'end': run[-1][1], 'heading_context': list(stack)})
            run.clear()
    for start, finish, role, value in lines:
        if role != 'prose':
            flush()
            if role == 'heading':
                while stack and stack[-1]['level'] >= value['level']: stack.pop()
                stack.append(value)
        else: run.append((start, finish))
    flush()
    return {'title_original': title.group(1), 'blocks': blocks, 'excluded': excluded,
            'headings': headings, 'line_roles': [(s, e, role) for s, e, role, value in lines]}


def verified_inputs():
    p = reviewed_plan(); cache = ROOT / p['cache']; standard = verified_standard(cache)
    receipts = json.loads((cache / 'sources.json').read_text())
    if len(receipts) != len(FILES) or {r['path'] for r in receipts} != set(FILES):
        raise ValueError('Guidance source receipt set differs')
    contents = {}
    for r in receipts:
        blob, size = FILES[r['path']]; raw = (cache / blob).read_bytes(); checked(raw, blob, size)
        if (r['repo'], r['revision'], r['git_blob_sha'], r['bytes'], r['sha256']) != (p['repo'], p['revision'], blob, size, sha(raw)):
            raise ValueError('Guidance source identity/hash differs')
        contents[r['path']] = raw
    return p, cache, receipts, contents, standard


def fingerprint():
    return {name: sha((ROOT / 'scripts' / name).read_bytes()) for name in [
        'distill_govuk_guidance.py', 'collect_govuk_guidance_metadata.py',
        'collect_rico_train_metadata.py', 'distill_rico_annotation_metadata.py', 'prepare_distillation.py']}


def build(output):
    p, cache, receipts, contents, standard = verified_inputs()
    input_hashes = {r['path']: r['sha256'] for r in receipts}
    standard_raw = (cache / 'license-standard/OGL-UK-3.0.txt').read_bytes()
    if output.exists():
        m = json.loads((output / 'manifest.json').read_text())
        if m['script_sha256'] != fingerprint() or m['inputs'] != input_hashes or m['reviewed_plan_sha256'] != sha(PLAN.read_bytes()) or m['license_standard'] != standard or m['source_receipts_sha256'] != sha((cache / 'sources.json').read_bytes()):
            raise ValueError('Changed guidance inputs require a new output version')
        if {x.name for x in output.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
            raise ValueError('Existing guidance output file set differs')
        for e in m['outputs']:
            if Path(e['path']).name != e['path']: raise ValueError('Guidance output path leaves its artifact directory')
            raw = (output / e['path']).read_bytes()
            if len(raw) != e['bytes'] or sha(raw) != e['sha256']:
                raise ValueError('Existing guidance output checksum differs')
        print(json.dumps({'state': 'unchanged_after_input_script_and_output_sha_verification', 'counts': m['counts']})); return
    rules = topics()
    knowledge, occurrences, excluded, pages, hits = {}, [], [], [], []
    for path, raw in contents.items():
        if not path.startswith('src/styles/') or not path.endswith('/index.md'): continue
        text = raw.decode(); parsed = parse_source(text); page_rows = []
        for i, b in enumerate(parsed['blocks']):
            original = text[b['start']:b['end']]; h = sha(original.encode())
            oid = 'govuk-source-occurrence-' + digest([p['repo'], p['revision'], path, b['start'], b['end'], h])[:24]
            eligible = len(original.strip()) >= 30
            sid = 'govuk-original-knowledge-' + digest([p['repo'], p['revision'], h])[:24] if eligible else None
            row = {'occurrence_id': oid, 'source_path': path, 'source_prose_block_index': i,
                'unicode_start': b['start'], 'unicode_end': b['end'],
                'utf8_byte_start': len(text[:b['start']].encode()), 'utf8_byte_end': len(text[:b['end']].encode()),
                'exact_text_sha256': h, 'source_heading_context': b['heading_context'],
                'knowledge_sample_id': sid, 'context_only_short_source_block': not eligible,
                'short_source_text_original': original if not eligible else None,
                'previous_source_occurrence_id': page_rows[-1]['occurrence_id'] if page_rows else None,
                'next_source_occurrence_id': None}
            if page_rows: page_rows[-1]['next_source_occurrence_id'] = oid
            page_rows.append(row)
            if eligible:
                if sid not in knowledge:
                    knowledge[sid] = {'sample_id': sid, 'source_text_original': original, 'exact_text_sha256': h,
                        'source_occurrence_ids': [], 'knowledge_kind': 'original_publisher_guidance_prose',
                        'applicability': 'Original GOV.UK/service-design guidance; preserve linked source conditions and neighboring blocks.',
                        'license': 'OGL-UK-3.0', 'attribution': p['attribution'],
                        'original_text_rewritten': False, 'universal_aesthetic_rule': False,
                        'independent_human_authorship_verification': False, 'source_instructions_executed': False,
                        'new_human_preference_vote': False, 'model_training': 'not_performed'}
                    for topic, label, pattern in rules:
                        matches = [{'unicode_start': m.start(), 'unicode_end': m.end(), 'exact_match_original': m.group()}
                                   for m in re.finditer(pattern, original, re.I)]
                        if matches:
                            hits.append({'knowledge_sample_id': sid, 'topic': topic, 'label': label,
                                         'rule_regex': pattern, 'literal_source_matches': matches,
                                         'classification_is_independently_verified_semantics': False})
                knowledge[sid]['source_occurrence_ids'].append(oid)
        occurrences.extend(page_rows)
        excluded.extend({'source_path': path, **e} for e in parsed['excluded'])
        pages.append({'source_path': path, 'source_bytes': len(raw), 'source_sha256': sha(raw),
            'source_git_blob_sha': FILES[path][0], 'title_original': parsed['title_original'],
            'published_page_url': 'https://design-system.service.gov.uk/styles/' + path.split('/')[2] + '/',
            'source_headings': parsed['headings'], 'prose_occurrence_ids': [r['occurrence_id'] for r in page_rows],
            'line_role_counts': dict(collections.Counter(role for s, e, role in parsed['line_roles']))})
    groups = {'knowledge': list(knowledge.values()), 'source-occurrences': occurrences,
              'topic-index': hits, 'source-pages': pages, 'excluded-source-blocks': excluded}
    files = {name + '.jsonl': ''.join(encode(r) + '\n' for r in rows).encode() for name, rows in groups.items()}
    files['OGL-UK-3.0.txt'] = standard_raw
    files['ATTRIBUTION.txt'] = (p['attribution'] + '\nhttps://design-system.service.gov.uk/\n' +
        p['primary_license_evidence']['licence_url'] + '\nSource revision: ' + p['repo'] + '@' + p['revision'] + '\n').encode()
    if any(len(raw) > 2 * 1024**2 for raw in files.values()):
        raise ValueError('Guidance output requires bounded partitioning')
    counts = {'guidance_pages': len(pages), 'source_prose_occurrences': len(occurrences),
              'unique_original_knowledge_samples': len(knowledge),
              'short_context_only_source_blocks': sum(r['context_only_short_source_block'] for r in occurrences),
              'duplicate_knowledge_text_occurrences': sum(r['knowledge_sample_id'] is not None for r in occurrences) - len(knowledge),
              'literal_topic_hit_records': len(hits), 'excluded_structural_source_blocks': len(excluded)}
    manifest = {'state': 'original_context_dependent_guidance_prose_and_literal_topic_index_prepared',
        'source_repo': p['repo'], 'source_revision': p['revision'], 'sources': receipts, 'inputs': input_hashes,
        'source_receipts_sha256': sha((cache / 'sources.json').read_bytes()),
        'reviewed_plan': str(PLAN.relative_to(ROOT)), 'reviewed_plan_sha256': sha(PLAN.read_bytes()),
        'script_sha256': fingerprint(), 'counts': counts, 'license': 'OGL-UK-3.0',
        'license_standard': standard, 'primary_content_license_evidence': p['primary_license_evidence'],
        'attribution': p['attribution'], 'topic_rules': [{'topic': n, 'label': label, 'regex': pattern} for n, label, pattern in rules],
        'source_candidate_already_qualified_in_parent': True, 'new_source_candidates': 0,
        'new_native_original_files_archived': 0, 'new_human_preference_votes': 0, 'raw_material_counters_advanced': False,
        'source_commands_or_templates_executed': False, 'model_training': 'not_performed',
        'limitations': ['Exact original prose, source conditions and neighboring-block links are preserved. These GOV.UK statements are not universal aesthetic judgments.',
            'Short source connective blocks remain context-only. Identical knowledge text is stored once with every original source occurrence.',
            'Fenced code, templates and static HTML tables remain only in source cache and hashed exclusion locators; nothing is rendered or executed.',
            'Topic rules are literal source-text search labels reused from prepare_distillation, not independent semantic or human preference labels.',
            'The website explicitly licenses content under OGL v3. The captured standard license is from the pinned SPDX repository; the canonical official URL returned 403 and its bytes are not claimed captured.',
            'Font binaries, branding, logos and third-party assets are outside scope. No font license/official endorsement is inferred from prose licensing.'],
        'outputs': [{'path': name, 'bytes': len(raw), 'sha256': sha(raw)} for name, raw in files.items()]}
    files['manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    if shutil.disk_usage(ROOT).free < 6 * 1024**3 + sum(map(len, files.values())):
        raise RuntimeError('Cloud disk reserve reached')
    output.mkdir(parents=True)
    for name, raw in files.items(): (output / name).write_bytes(raw)
    print(json.dumps({'state': manifest['state'], 'counts': counts}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', type=Path, required=True)
    build(p.parse_args().output)
