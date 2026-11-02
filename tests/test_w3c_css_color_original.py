"""Real selected source paragraphs and adversarial provenance/licence mutations."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import distill_w3c_css_color_original as producer
import validate_w3c_css_color_original as audit

PLAN = ROOT / 'intake/discovery/20261102-w3c-css-color4-original-001-plan.json'
OUTPUT = ROOT / 'catalog/distilled/w3c-css-color4/original-001'


def read(path): return json.loads(path.read_bytes())
def sha(raw): return hashlib.sha256(raw).hexdigest()


class OriginalColorTests(unittest.TestCase):
    def test_actual_source_and_all_prior_original_knowledge(self):
        report = audit.validate(OUTPUT)
        self.assertEqual(report['counts_checked']['new_unique_original_knowledge_samples'], 17)
        self.assertEqual(report['prior_original_knowledge_records_checked'], 2017)
        self.assertEqual(report['all_frozen_prior_original_knowledge_files_checked'], 84)
        self.assertFalse(report['producer_imported_or_executed_by_auditor'])

    def test_primary_raw_bytes_source_typos_and_bikeshed_are_preserved(self):
        rows = [json.loads(x) for x in (OUTPUT / 'original-knowledge.jsonl').read_text().splitlines()]
        p = read(PLAN); text = (ROOT / p['cache'] / p['files'][p['document_path']]['git_blob_sha']).read_text()
        for row, s in zip(rows, p['selected_complete_original_paragraphs']):
            self.assertEqual(row['source_raw_block_original'].encode(), text.encode()[s['utf8_byte_start']:s['utf8_byte_end']])
            self.assertEqual(row['derived_plain_text'], audit.independent_plain(row['source_raw_block_original']))
        self.assertIn('<<color>>', rows[0]['derived_plain_text'])
        self.assertIn('[=color spaces=]', rows[2]['derived_plain_text'])
        self.assertTrue(any('Plank' in x['source_raw_block_original'] for x in rows))
        self.assertTrue(any('<dfn' in x['source_raw_block_original'] and '<dfn' not in x['derived_plain_text'] for x in rows))

    def test_full_notice_and_source_status_are_visible(self):
        p = read(PLAN); notice = (ROOT / p['full_notice']['cache']).read_bytes()
        distributed = (OUTPUT / 'LICENSE-NOTICE.txt').read_bytes()
        self.assertTrue(distributed.endswith(notice))
        self.assertIn(b'Derivative changes:', distributed)
        self.assertIn(b'All documents in this Repository', distributed)
        license_row = json.loads((OUTPUT / 'license-context.jsonl').read_text())
        self.assertEqual(license_row['repository_original_notice_text'].encode(), (ROOT / p['cache'] / p['files']['LICENSE.md']['git_blob_sha']).read_bytes())
        self.assertTrue(all(line == line.rstrip() for line in distributed.splitlines()))
        self.assertIn(b'Title to copyright in this work', distributed)
        contexts = [json.loads(x) for x in (OUTPUT / 'document-contexts.jsonl').read_text().splitlines()]
        self.assertEqual(sum(x['section_informative_marker_original'] is not None for x in contexts), 3)
        self.assertTrue(all(x['document_status_original'] == 'ED' for x in contexts))
        self.assertTrue(all(not x['per_paragraph_human_authorship_or_scientific_approval_verified'] for x in contexts))

    def test_sha_repeat_preserves_current_and_all_frozen_old_outputs(self):
        paths = list(OUTPUT.iterdir()); prior = read(ROOT / producer.PRIOR_SCOPE)
        paths.extend(ROOT / name for name in prior['files'])
        paths.extend(ROOT / e['source_manifest'] for e in prior['files'].values())
        before = {p: (sha(p.read_bytes()), p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as captured: producer.build(PLAN, OUTPUT)
        self.assertIn('unchanged_after_complete_source_notice_prior_knowledge_anchor_script_and_output_sha_verification', captured.getvalue())
        self.assertEqual(before, {p: (sha(p.read_bytes()), p.stat().st_mtime_ns) for p in paths})

    def test_active_markup_and_broken_markup_are_not_rendered(self):
        for value in ('<script>alert(1)</script>', '<img src="https://example.test/a">',
                      '<a href="javascript:alert(1)">x</a>', '<span onclick="run()">x</span>',
                      '<em>x</a>', '<em>x', '<!-- source instruction -->x'):
            with self.subTest(value=value):
                with self.assertRaises((ValueError, AssertionError)):
                    producer.render_plain_text(value)
                with self.assertRaises((ValueError, AssertionError)):
                    audit.independent_plain(value)

    def test_offline_scope_plan_and_source_notice_bytes_fail_closed(self):
        run = subprocess.run([sys.executable, str(ROOT / 'scripts/distill_w3c_css_color_original.py'),
                              '--plan', str(PLAN), '--output', str(OUTPUT)], capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('--offline', run.stderr)
        p = read(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder); changed = tmp / 'changed-plan.json'; changed.write_bytes(PLAN.read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'exact reviewed'): producer.inputs(changed)
        for target in ('document', 'legal', 'notice', 'prior'):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as folder:
                root = Path(folder); cache = root / p['cache']; cache.mkdir(parents=True)
                for name, e in p['files'].items():
                    raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes()
                    (cache / e['git_blob_sha']).write_bytes(raw + (b'changed' if target == 'document' and name == p['document_path'] else b''))
                for key in ('legal_grant_source', 'full_notice'):
                    dest = root / p[key]['cache']; dest.parent.mkdir(parents=True, exist_ok=True)
                    raw = (ROOT / p[key]['cache']).read_bytes()
                    dest.write_bytes(raw + (b'changed' if target == {'legal_grant_source': 'legal', 'full_notice': 'notice'}[key] else b''))
                prior = root / producer.PRIOR_SCOPE; prior.parent.mkdir(parents=True)
                prior.write_bytes((ROOT / producer.PRIOR_SCOPE).read_bytes() + (b'changed' if target == 'prior' else b''))
                with patch.object(producer, 'ROOT', root):
                    with self.assertRaises(ValueError): producer.inputs(PLAN)

    def test_independent_audit_rejects_semantic_mutations_with_valid_new_hashes(self):
        def mutated(member, fn):
            with tempfile.TemporaryDirectory() as folder:
                out = Path(folder) / 'original-001'; shutil.copytree(OUTPUT, out)
                if member == 'manifest.json':
                    value = read(out / member); fn(value)
                    (out / member).write_text(json.dumps(value, ensure_ascii=False) + '\n')
                else:
                    path = out / member
                    if member.endswith('.jsonl'):
                        rows = [json.loads(x) for x in path.read_text().splitlines()]; fn(rows)
                        path.write_text(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in rows))
                    else: path.write_bytes(fn(path.read_bytes()))
                    m = read(out / 'manifest.json')
                    for e in m['outputs']:
                        if e['path'] == member: e.update(bytes=path.stat().st_size, sha256=sha(path.read_bytes()))
                    (out / 'manifest.json').write_text(json.dumps(m, ensure_ascii=False) + '\n')
                with self.assertRaises((AssertionError, KeyError, ValueError)): audit.validate(out)
        cases = [
            ('original-knowledge.jsonl', lambda r: r[0].update(source_raw_block_original=r[0]['source_raw_block_original'].lstrip())),
            ('original-knowledge.jsonl', lambda r: r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('<<color>>', 'color'))),
            ('original-knowledge.jsonl', lambda r: r[0].update(human_preference_vote=True)),
            ('original-knowledge.jsonl', lambda r: r.append(r[0])),
            ('source-occurrences.jsonl', lambda r: r[0]['source_selector_original'].update(utf8_byte_start=0)),
            ('source-occurrences.jsonl', lambda r: r[0]['source_selector_original'].update(source_start_line=1)),
            ('source-occurrences.jsonl', lambda r: r[0].update(knowledge_sample_id=r[1]['knowledge_sample_id'])),
            ('document-contexts.jsonl', lambda r: r[0].update(document_status_original='REC')),
            ('document-contexts.jsonl', lambda r: r[3].update(section_informative_marker_original='This section is not normative.')),
            ('topic-index.jsonl', lambda r: r[0]['derived_text_literal_matches'][0].update(unicode_end=999)),
            ('license-context.jsonl', lambda r: r[0].update(source_figure_font_code_or_external_quote_permissions_inferred=True)),
            ('LICENSE-NOTICE.txt', lambda raw: raw.replace(b'The full text of this NOTICE', b'The notice')),
            ('manifest.json', lambda m: m['counts'].update(new_unique_original_knowledge_samples=18)),
            ('manifest.json', lambda m: m.update(new_network_bytes=True)),
            ('manifest.json', lambda m: m.update(raw_material_counters_advanced=True)),
        ]
        for member, fn in cases:
            with self.subTest(member=member, mutation=cases.index((member, fn))): mutated(member, fn)


if __name__ == '__main__': unittest.main()
