"""Zero-link evidence stays separate from materialized graphs and cannot hide a positive source."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import google_fonts_guide_zero_native_links as producer
import validate_google_fonts_guide_zero_native_links as auditor
from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import frozen


class QualifiedZeroSources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-guide-native-links-024-plan.json').read_bytes())
        cls.q = json.loads((ROOT / producer.QUALIFICATION).read_bytes())
        cls.registry = {}; cls.articles = []; cls.occurrences = []; cls.plans = {}
        for path in cls.plan['frozen_original_guide_knowledge_manifests']:
            m, groups = frozen(ROOT / path)
            cls.plans[path] = (m['plan'], json.loads((ROOT / m['plan']).read_bytes()))
            for file in ('source-articles.jsonl', 'original-knowledge.jsonl', 'knowledge-occurrences.jsonl'):
                for row in groups[file]:
                    rr = ref(path, file, row); cls.registry[(rr['path'], rr['record_id'])] = row, rr
                    if file == 'source-articles.jsonl': cls.articles.append(rr)
                    if file == 'knowledge-occurrences.jsonl': cls.occurrences.append((row, rr))
        cls.functions = (producer.zero_source_refs, auditor.checked_zero_source_refs)

    def resolve(self, rr):
        row, expected = self.registry[(rr['path'], rr['record_id'])]
        self.assertEqual(rr, expected)
        return row

    def call(self, function, plan=None):
        return function(self.plan if plan is None else plan, self.articles, self.occurrences, self.resolve, self.plans)

    def fixture(self, q, action):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); path = root / producer.QUALIFICATION; path.parent.mkdir(parents=True)
            path.write_text(json.dumps(q))
            (root / 'scripts').symlink_to(ROOT / 'scripts', target_is_directory=True)
            (root / '.collection-work').symlink_to(ROOT / '.collection-work', target_is_directory=True)
            with patch.object(producer, 'ROOT', root), patch.object(auditor, 'ROOT', root): action()

    def test_eight_sources_and_64_complete_paragraphs_have_matching_independent_zero_evidence(self):
        first, second = [self.call(fn) for fn in self.functions]
        self.assertEqual(first, second)
        refs, proof = first
        self.assertEqual(len(refs), 8)
        self.assertEqual(proof['existing_complete_paragraph_occurrences_verified_zero_native_links'], 64)
        self.assertEqual(proof['new_graph_outputs_original_knowledge_or_assets_materialized_by_zero_evidence'], 0)
        self.assertEqual(self.q['new_native_graph_edges_or_original_paragraphs_or_files_or_datasets_or_votes'], 0)

    def test_next_bounded_sources_are_original_order_after_only_qualified_zero_sources(self):
        excluded, _ = self.call(producer.zero_source_refs)
        self.assertEqual(excluded, self.plan['existing_zero_only_source_article_refs'])
        self.assertTrue(all(rr not in excluded for rr in self.plan['selected_source_article_refs_in_original_order']))
        done = set()
        for path in self.plan['prior_guide_native_link_manifests']:
            done.update(json.loads((ROOT / path).read_bytes())['source_lesson_ids_original'])
        remaining = [rr for rr in self.articles if rr not in excluded and self.resolve(rr)['lesson_id_original'] not in done]
        self.assertEqual(self.plan['selected_source_article_refs_in_original_order'], [rr for rr in remaining if rr['source_manifest'] == remaining[0]['source_manifest']][:3])
        self.assertEqual(self.plan['preflight_not_yet_materialized']['original_native_paragraph_link_occurrences'], 22)
        self.assertEqual(self.plan['new_relations_already_materialized'], 0)

    def test_changed_zero_body_hash_or_paragraph_count_and_positive_source_substitution_are_rejected(self):
        for kind in ('body_hash', 'paragraph_count', 'positive_source'):
            q = copy.deepcopy(self.q); item = q['source_exclusions_qualified_after_current023_preparation'][0]
            if kind == 'body_hash': item['source_body_sha256'] = '0' * 64
            elif kind == 'paragraph_count': item['existing_complete_original_paragraph_occurrences'] += 1
            else:
                rr = self.plan['selected_source_article_refs_in_original_order'][0]; article = self.resolve(rr)
                item.update(source_article_ref=rr, lesson_id_original=article['lesson_id_original'], source_body_path=article['source_body_path'], source_body_sha256=article['source_body_sha256'], existing_complete_original_paragraph_occurrences=sum(row['source_article_ref'] == rr for row, _ in self.occurrences))
            def action():
                for fn in self.functions:
                    with self.subTest(kind=kind, implementation=fn.__module__), self.assertRaises(AssertionError): self.call(fn)
            self.fixture(q, action)

    def test_zero_evidence_cannot_be_reused_against_another_graph_prefix(self):
        plan = copy.deepcopy(self.plan)
        first = next(iter(plan['prior_guide_native_link_manifests']))
        plan['prior_guide_native_link_manifests'][first] = '0' * 64
        for fn in self.functions:
            with self.subTest(implementation=fn.__module__), self.assertRaises(AssertionError): self.call(fn, plan)


if __name__ == '__main__': unittest.main()
