"""Complete contexts, disjoint source spans, immutable repeat and independent mutation rejection."""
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
import distill_google_fonts_glossary_context_links as producer
import validate_google_fonts_glossary_context_links as auditor


class CompleteContextLinks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-context-links-001'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())

    def test_full_independent_audit_preserves_three_complete_contexts_without_new_prose(self):
        r = auditor.validate(self.output)
        self.assertEqual(r['counts']['original_literal_link_occurrences'], 18)
        self.assertEqual(r['counts']['distinct_context_target_pairs'], 18)
        self.assertTrue(r['three_original_plan_license_field_absences_retained_with_explicit_data_qualification_bindings'])
        self.assertEqual(self.m['new_original_knowledge_samples_or_occurrences'], 0)
        self.assertEqual(self.m['new_native_original_files'], 0)

    def test_unchanged_repeat_preserves_outputs_and_all_glossary_manifests(self):
        paths = [*self.output.iterdir(), *(ROOT / p for p in self.m['input_fingerprint']['frozen_original_glossary_manifests'])]
        before = {str(p): p.read_bytes() for p in paths}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream): producer.build(ROOT / self.m['plan'], self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_complete_context_source_plan_parent_script_and_output_SHA_verification')
        self.assertEqual({p: Path(p).read_bytes() for p in before}, before)

    def reject(self, kind):
        original = auditor.frozen

        def changed(path):
            m, g = original(path)
            if path.resolve() == (self.output / 'manifest.json').resolve():
                m, g = copy.deepcopy(m), copy.deepcopy(g)
                row = g['source-context-native-link-occurrences.jsonl'][0]
                if kind == 'dependent_claim': row['dependent_prose_or_list_items_promoted_to_new_standalone_knowledge_or_votes'] = True
                elif kind == 'lost_context': row['full_lead_list_continuation_and_qualifications_kept_in_original_context_ref'] = False
                elif kind == 'label': row['source_link_label_original'] = 'Corrected label'
                elif kind == 'span': row['source_link_span']['utf8_byte_start'] += 1
                elif kind == 'missing':
                    g['source-context-native-link-occurrences.jsonl'].pop()
                    m['counts']['original_literal_link_occurrences'] -= 1
                    m['counts']['exact_canonical_target_link_occurrences'] -= 1
                elif kind == 'target': row['target_existing_glossary_term_ref']['record_sha256'] = '0' * 64
                elif kind == 'index': g['context-target-pair-index.jsonl'][0]['source_link_occurrence_refs_in_original_order'][0]['record_sha256'] = '0' * 64
                else: raise AssertionError(kind)
            return m, g

        with patch.object(auditor, 'frozen', side_effect=changed), self.assertRaises(AssertionError): auditor.validate(self.output)

    def test_dependent_claim_and_lost_complete_context_are_rejected(self):
        for kind in ('dependent_claim', 'lost_context'):
            with self.subTest(kind=kind): self.reject(kind)

    def test_original_label_and_UTF8_span_cannot_be_repaired(self):
        for kind in ('label', 'span'):
            with self.subTest(kind=kind): self.reject(kind)

    def test_missing_link_and_coherent_count_edit_are_rejected(self): self.reject('missing')

    def test_target_and_index_references_must_match_exact_frozen_records(self):
        for kind in ('target', 'index'):
            with self.subTest(kind=kind): self.reject(kind)


if __name__ == '__main__': unittest.main()
