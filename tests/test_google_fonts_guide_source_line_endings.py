"""Original CRLF counts are byte evidence; absent counters and receipt identities stay absent."""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import google_fonts_guide_source_receipts_line_endings as source
import validate_google_fonts_guide_source_receipts_line_endings as audit
from validate_google_fonts_knowledge import ref


class OriginalLineEndingEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-guide-native-links-004-plan.json').read_bytes())
        cls.functions = (source.qualified_receipt, audit.original_receipt_binding)

    def selected(self, rr):
        article = next(row for row in map(json.loads, (ROOT / rr['path']).read_text().splitlines()) if row['sample_id'] == rr['record_id'])
        m = json.loads((ROOT / rr['source_manifest']).read_bytes())
        return m['plan'], json.loads((ROOT / m['plan']).read_bytes()), article

    def test_real_297_CRLF_pairs_remain_exact_original_source_byte_evidence(self):
        found = []
        for path in self.plan['frozen_original_guide_knowledge_manifests']:
            m = json.loads((ROOT / path).read_bytes())
            plan = json.loads((ROOT / m['plan']).read_bytes())
            files = plan.get('source_files', plan.get('files', {}))
            for article in map(json.loads, (ROOT / path).parent.joinpath('source-articles.jsonl').read_text().splitlines()):
                for source_path in (article['source_path'], article['source_body_path']):
                    if files[source_path].get('original_crlf_pairs') != 297:
                        continue
                    rr = ref(path, 'source-articles.jsonl', article)
                    results = [fn(m['plan'], plan, article, rr, source_path) for fn in self.functions]
                    self.assertEqual(results[0], results[1])
                    receipt, binding = results[0]
                    self.assertEqual(receipt, files[source_path])
                    self.assertEqual((binding['original_crlf_pair_count_original'], binding['verified_source_CRLF_pairs']), (297, 297))
                    self.assertFalse(binding['source_line_endings_rewritten_or_absent_counter_filled'])
                    raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
                    self.assertEqual(raw.count(b'\r\n'), 297)
                    found.append(source_path)
        self.assertEqual(len(found), 1)

    def test_absent_original_line_counter_is_None_even_when_verified_bytes_have_zero_pairs(self):
        prior = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-guide-native-links-003-plan.json').read_bytes())
        rr = prior['selected_source_article_refs_in_original_order'][0]
        pp, plan, article = self.selected(rr)
        results = [fn(pp, plan, article, rr, article['source_body_path']) for fn in self.functions]
        self.assertEqual(results[0], results[1])
        receipt, binding = results[0]
        self.assertNotIn('original_crlf_pairs', receipt)
        self.assertIsNone(binding['original_crlf_pair_count_original'])
        self.assertFalse(binding['original_crlf_pair_count_field_present'])
        self.assertEqual(binding['verified_source_CRLF_pairs'], 0)
        self.assertFalse(set(receipt) & {'repo', 'revision', 'data_license'})

    def with_fixture(self, transform, action):
        rr = self.plan['selected_source_article_refs_in_original_order'][0]
        pp, plan, article = self.selected(rr)
        path = article['source_path']
        original = plan['source_files'][path]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative in (source.QUALIFICATION, rr['path'], str(Path(original['cache']) / original['git_blob_sha'])):
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, root / relative)
            plan = copy.deepcopy(plan)
            transform(plan['source_files'][path])
            (root / pp).parent.mkdir(parents=True, exist_ok=True)
            (root / pp).write_text(json.dumps(plan))
            with patch.object(source, 'ROOT', root), patch.object(audit, 'ROOT', root):
                action(pp, plan, article, rr, path)

    def test_boolean_negative_noninteger_or_byte_mismatched_counts_are_rejected(self):
        for value in (True, -1, '0', None, 1):
            def action(pp, plan, article, rr, path):
                for fn in self.functions:
                    with self.subTest(value=value, implementation=fn.__module__), self.assertRaises(AssertionError):
                        fn(pp, plan, article, rr, path)
            self.with_fixture(lambda r: r.update(original_crlf_pairs=value), action)

    def test_counter_support_does_not_accept_other_unreviewed_receipt_fields(self):
        def action(pp, plan, article, rr, path):
            for fn in self.functions:
                with self.subTest(implementation=fn.__module__), self.assertRaises(AssertionError):
                    fn(pp, plan, article, rr, path)
        self.with_fixture(lambda r: r.update(unreviewed_asset_URL='https://example.invalid/asset'), action)


if __name__ == '__main__':
    unittest.main()
