"""Keep one actual caption link in full original figure/article context with exact source spans."""
import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import distill_google_fonts_guide_caption_links as producer
import validate_google_fonts_guide_caption_links as auditor
from validate_uswds_font_metadata import frozen


class CompleteGuideCaptionLinkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/guide-caption-links-001'
        cls.plan = ROOT / producer.PLAN
        cls.p = json.loads(cls.plan.read_bytes())
        cls.m, cls.groups = frozen(cls.output / 'manifest.json')

    def test_complete_source_audit_and_plural_label_exact_native_ID_link(self):
        report = auditor.validate(self.output)
        self.assertEqual(report['counts_checked']['original_literal_link_occurrences'], 1)
        p, figure, fr, target, links = producer.inputs(self.plan)
        self.assertEqual((links[0]['source_link_label_original'], links[0]['source_link_native_term_id_original']), ('scripts', 'script'))
        self.assertTrue(figure['source_caption_text_original'].startswith('\n\nA montage'))
        self.assertEqual(self.groups['source-caption-native-link-occurrences.jsonl'][0]['source_complete_caption_figure_ref'], fr)
        self.assertEqual(self.groups['source-caption-native-link-occurrences.jsonl'][0]['target_existing_glossary_term_ref'], target)
        self.assertFalse(figure['native_image_asset_bytes_available_or_checksum_verified'])
        self.assertNotEqual(links[0]['source_link_span']['unicode_start'], links[0]['source_link_span']['utf8_byte_start'])
        self.assertEqual(self.m['new_original_knowledge_samples_or_occurrences'], 0)

    def test_repeat_does_not_rewrite_any_frozen_paragraph_caption_graph_or_source_receipt(self):
        paths = {str(p): p.read_bytes() for folder in [self.output] + [(ROOT / path).parent for key in producer.SCOPE_KEYS for path in self.p[key]] for p in folder.iterdir()}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream): producer.build(self.plan, self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_caption_source_grant_all_parent_script_and_output_SHA_verification')
        self.assertEqual({path: Path(path).read_bytes() for path in paths}, paths)

    def test_actual_cached_source_byte_drift_is_rejected_without_overwriting_cache(self):
        e = next(iter(self.p['source_small_text_receipts'].values())); cached = ROOT / e['cache'] / e['git_blob_sha']; original = Path.read_bytes
        def drift(path):
            raw = original(path)
            return raw + b'\n' if path.resolve() == cached.resolve() else raw
        with patch.object(Path, 'read_bytes', drift), self.assertRaises(ValueError): producer.inputs(self.plan)
        with patch.object(Path, 'read_bytes', drift), self.assertRaises(AssertionError): auditor.validate(self.output)

    def test_partial_caption_cannot_replace_the_complete_original_context(self):
        real = producer.checked_manifest; source = self.p['source_complete_caption_figure_refs'][0]['source_manifest']
        def partial(path, expected):
            m, groups = real(path, expected)
            if path.resolve() == (ROOT / source).resolve():
                groups = copy.deepcopy(groups)
                for row in groups['figure-source-associations.jsonl']:
                    if '/glossary/' in (row.get('source_caption_text_original') or ''):
                        row['source_caption_text_original'] = '[scripts](/glossary/script)'
            return m, groups
        with patch.object(producer, 'checked_manifest', side_effect=partial), self.assertRaises(AssertionError): producer.inputs(self.plan)

    def test_independent_auditor_rejects_wrong_target_spans_extra_prose_and_inferred_rights(self):
        real = auditor.frozen
        for kind in ('target_native_ID', 'target_hash', 'caption_ref', 'UTF8_span', 'label', 'duplicate', 'visual_inference', 'extra_prose', 'script_fingerprint'):
            def changed(path):
                m, groups = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    m, groups = copy.deepcopy(m), copy.deepcopy(groups); row = groups['source-caption-native-link-occurrences.jsonl'][0]
                    if kind == 'target_native_ID': row['source_link_native_term_id_original'] = 'scripts'
                    elif kind == 'target_hash': row['target_existing_glossary_term_ref']['record_sha256'] = '0' * 64
                    elif kind == 'caption_ref': row['source_complete_caption_figure_ref']['record_sha256'] = '0' * 64
                    elif kind == 'UTF8_span': row['source_link_span']['utf8_byte_start'] += 1
                    elif kind == 'label': row['source_link_label_original'] = 'script'
                    elif kind == 'duplicate':
                        groups['source-caption-native-link-occurrences.jsonl'].append(copy.deepcopy(row)); m['counts']['original_literal_link_occurrences'] = 2
                    elif kind == 'visual_inference': row['image_bytes_visual_audit_or_asset_rights_inferred'] = True
                    elif kind == 'extra_prose': row['standalone_caption_knowledge_target'] = 'an inferred new prose sample'
                    else: m['input_fingerprint']['scripts']['distill_google_fonts_guide_caption_links.py'] = '0' * 64
                return m, groups
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed), self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__': unittest.main()
