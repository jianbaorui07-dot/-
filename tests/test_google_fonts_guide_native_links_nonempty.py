"""Qualified zero evidence changes source selection only; complete original graphs remain audited."""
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
import distill_google_fonts_guide_native_links_nonempty as producer
import distill_google_fonts_guide_native_links_literal_urls as original_producer
import validate_google_fonts_guide_native_links_nonempty as audit


class NonemptyGuideGraph(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/guide-native-links-024'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())

    def test_three_positive_sources_and_22_links_are_separate_from_eight_shared_zero_proofs(self):
        self.assertEqual(self.m['source_lesson_ids_original'], ['cjk_typesetting_rules', 'japanese_typography_basics', 'the_evolution_of_hangeul_type_design'])
        counts = self.m['counts']
        self.assertEqual((counts['selected_source_articles'], counts['selected_complete_original_paragraph_occurrences'], counts['original_native_paragraph_link_occurrences'], counts['distinct_directed_article_term_pairs']), (3, 34, 22, 22))
        self.assertEqual(self.m['existing_zero_only_source_evidence_article_count_shared_not_new'], 8)
        self.assertFalse(self.m['zero_sources_materialized_as_empty_graph_batches'])
        self.assertEqual(self.m['new_original_knowledge_samples_or_occurrences'], 0)
        self.assertEqual(self.m['new_native_original_files'], 0)

    def test_zero_evidence_retains_all_original_knowledge_and_prior_source_order_rule_stays_immutable(self):
        fp = self.m['input_fingerprint']
        self.assertEqual(len(fp['prior_guide_native_link_manifests']), 23)
        self.assertEqual(fp['zero_source_qualification_proof']['existing_complete_paragraph_occurrences_verified_zero_native_links'], 64)
        self.assertEqual(fp['zero_source_qualification_proof']['new_graph_outputs_original_knowledge_or_assets_materialized_by_zero_evidence'], 0)
        count = 0
        for path in fp['frozen_original_guide_knowledge_manifests']:
            m = json.loads((ROOT / path).read_bytes())
            file = next(row for row in m['outputs'] if row['path'] == 'knowledge-occurrences.jsonl')
            count += len((ROOT / path).parent.joinpath(file['path']).read_text().splitlines())
        self.assertEqual(count, 1283)
        before = {path.name: path.read_bytes() for path in self.output.iterdir()}
        with self.assertRaises(AssertionError):
            original_producer.build(ROOT / self.m['plan'], self.output)
        self.assertEqual({path.name: path.read_bytes() for path in self.output.iterdir()}, before)

    def test_SHA_repeat_preserves_output_and_all_23_prior_graph_manifests(self):
        paths = [*self.output.iterdir(), *(ROOT / path for path in self.m['input_fingerprint']['prior_guide_native_link_manifests'])]
        before = {str(path): path.read_bytes() for path in paths}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            producer.build(ROOT / self.m['plan'], self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_plan_parent_script_reference_and_output_SHA_verification')
        self.assertEqual({path: Path(path).read_bytes() for path in before}, before)

    def test_full_independent_audit_rejects_changed_zero_proof_or_lost_positive_reference(self):
        real = audit.frozen
        for kind in ('proof_hash', 'zero_body_hash', 'lost_link', 'label'):
            def changed(path):
                m, groups = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    m, groups = copy.deepcopy(m), copy.deepcopy(groups)
                    proof = m['input_fingerprint']['zero_source_qualification_proof']
                    if kind == 'proof_hash':
                        proof['qualification_sha256'] = '0' * 64
                    elif kind == 'zero_body_hash':
                        proof['source_body_sha256_verified'][next(iter(proof['source_body_sha256_verified']))] = '0' * 64
                    elif kind == 'lost_link':
                        groups['source-native-link-occurrences.jsonl'].pop()
                        m['counts']['original_native_paragraph_link_occurrences'] -= 1
                        m['counts']['exact_native_target_link_occurrences'] -= 1
                    else:
                        groups['source-native-link-occurrences.jsonl'][0]['source_link_label_original'] = 'Changed source label'
                return m, groups
            with self.subTest(kind=kind), patch.object(audit, 'frozen', side_effect=changed), self.assertRaises(AssertionError):
                audit.validate(self.output)


if __name__ == '__main__': unittest.main()
