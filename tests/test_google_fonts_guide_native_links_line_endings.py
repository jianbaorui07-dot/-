"""Whole-source graph positions and original CRLF counter evidence stay byte exact."""
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import distill_google_fonts_guide_native_links_line_endings as producer
import validate_google_fonts_guide_native_links_line_endings as audit


class CRLFGuideGraph(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/guide-native-links-004'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.links = list(map(json.loads, (cls.output / 'source-native-link-occurrences.jsonl').read_text().splitlines()))

    def resolve(self, rr):
        row = next(row for row in map(json.loads, (ROOT / rr['path']).read_text().splitlines()) if row['sample_id'] == rr['record_id'])
        self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
        return row

    def test_two_articles_79_existing_paragraphs_preserve_original_zero_and_297_counters(self):
        counts = self.m['counts']
        self.assertEqual((counts['selected_source_articles'], counts['selected_complete_original_paragraph_occurrences'], len(self.links), counts['distinct_directed_article_term_pairs']), (2, 79, 46, 43))
        bindings = self.m['input_fingerprint']['source_small_text_identity_bindings']
        self.assertEqual(sorted(row['original_crlf_pair_count_original'] for row in bindings.values()), [0, 0, 0, 297])
        self.assertEqual(sum(len(row['original_receipt_identity_fields_absent']) for row in bindings.values()), 12)
        for path, binding in bindings.items():
            receipt = self.p['source_small_text_receipts'][path]
            raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
            self.assertEqual(binding['original_crlf_pair_count_original'], binding['verified_source_CRLF_pairs'])
            self.assertEqual(receipt['original_crlf_pairs'], raw.count(b'\r\n'))
            self.assertFalse(binding['source_line_endings_rewritten_or_absent_counter_filled'])
        self.assertEqual(self.m['new_source_download_bytes'], 0)

    def test_absolute_byte_and_Unicode_link_positions_include_original_CRLF_bytes(self):
        examined = 0
        for row in self.links:
            article = self.resolve(row['source_article_ref'])
            receipt = self.p['source_small_text_receipts'][article['source_body_path']]
            if receipt['original_crlf_pairs'] != 297:
                continue
            raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
            body = raw.decode()
            s = row['source_link_span']
            piece = raw[s['utf8_byte_start']:s['utf8_byte_end']]
            self.assertEqual(piece.decode(), body[s['unicode_start']:s['unicode_end']])
            self.assertEqual(hashlib.sha256(piece).hexdigest(), s['exact_source_sha256'])
            self.assertNotEqual(raw, raw.replace(b'\r\n', b'\n'))
            examined += 1
        self.assertEqual(examined, 11)

    def test_repeat_keeps_current_bytes_and_every_prior_graph_manifest_unchanged(self):
        before = {str(path): path.read_bytes() for path in self.output.iterdir()}
        for path in self.m['input_fingerprint']['prior_guide_native_link_manifests']:
            before[str(ROOT / path)] = (ROOT / path).read_bytes()
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            producer.build(ROOT / self.m['plan'], self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_plan_parent_script_reference_and_output_SHA_verification')
        self.assertEqual({path: Path(path).read_bytes() for path in before}, before)

    def test_full_auditor_rejects_count_repair_absent_counter_conversion_and_line_rewriting_claim(self):
        real = audit.frozen
        for kind in ('count', 'presence', 'null', 'rewrite'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    m = copy.deepcopy(m)
                    binding = next(row for row in m['input_fingerprint']['source_small_text_identity_bindings'].values() if row['original_crlf_pair_count_original'] == 297)
                    if kind == 'count':
                        binding['verified_source_CRLF_pairs'] = 0
                    elif kind == 'presence':
                        binding['original_crlf_pair_count_field_present'] = False
                    elif kind == 'null':
                        binding['original_crlf_pair_count_original'] = None
                    else:
                        binding['source_line_endings_rewritten_or_absent_counter_filled'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(audit, 'frozen', side_effect=changed), self.assertRaises(AssertionError):
                audit.validate(self.output)


if __name__ == '__main__':
    unittest.main()
