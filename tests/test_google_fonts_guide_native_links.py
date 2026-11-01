"""Guide source attribution, exact paragraph boundaries and independent corruption detection."""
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
import distill_google_fonts_guide_native_links as producer
import validate_google_fonts_guide_native_links as audit
from google_fonts_glossary_native_links import paragraph_links
from validate_google_fonts_glossary_native_links import source_links


class GuideNativeLinks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/guide-native-links-001'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.g = {entry['path']: [json.loads(line) for line in (cls.output / entry['path']).read_text().splitlines()] for entry in cls.m['outputs']}
        cls.links = cls.g['source-native-link-occurrences.jsonl']
        cls.pairs = cls.g['resolved-article-term-pair-index.jsonl']

    def resolve(self, rr):
        row = next(row for row in map(json.loads, (ROOT / rr['path']).read_text().splitlines()) if row['sample_id'] == rr['record_id'])
        raw = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), rr['record_sha256'])
        return row

    def test_three_existing_articles_are_distinct_from_glossary_source_terms_and_metadata_navigation(self):
        self.assertEqual(self.m['source_lesson_ids_original'], ['pairing_typefaces', 'pairing_typefaces_within_a_family_superfamily', 'pairing_typefaces_by_the_same_type_designer_or_type_foundry'])
        self.assertEqual((len(self.links), len(self.pairs), self.m['counts']['selected_complete_original_paragraph_occurrences']), (32, 32, 29))
        for row in self.links:
            self.assertNotIn('source_glossary_term_ref', row)
            article = self.resolve(row['source_article_ref'])
            paragraph = self.resolve(row['source_original_paragraph_occurrence_ref'])
            self.assertEqual(article['lesson_id_original'], row['source_lesson_id_original'])
            self.assertEqual(paragraph['source_article_ref'], row['source_article_ref'])
            self.assertEqual(paragraph['source_path'], article['source_body_path'])
            self.assertNotIn('source_field_original', row)

    def test_font_target_occurs_in_three_article_pairs_without_collapsing_distinct_sources(self):
        pairs = [row for row in self.pairs if row['target_native_term_id_original'] == 'font']
        self.assertEqual(len(pairs), 3)
        self.assertEqual(len({row['sample_id'] for row in pairs}), 3)
        self.assertEqual(len({row['source_article_ref']['record_id'] for row in pairs}), 3)
        self.assertEqual(len({row['target_existing_glossary_term_ref']['record_id'] for row in pairs}), 1)
        for row in pairs:
            refs = row['source_link_occurrence_refs_in_original_order']
            self.assertEqual(row['source_occurrence_count'], len(refs))
            self.assertEqual({self.resolve(rr)['source_article_ref']['record_id'] for rr in refs}, {row['source_article_ref']['record_id']})

    def test_every_literal_label_URL_and_Unicode_UTF8_span_returns_to_its_complete_original_paragraph(self):
        for row in self.links:
            occurrence = self.resolve(row['source_original_paragraph_occurrence_ref'])
            original = self.resolve(row['source_original_knowledge_ref'])['decoded_source_text_original']
            receipt = self.p['source_small_text_receipts'][occurrence['source_path']]
            body = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes().decode()
            matches = source_links(original, body, occurrence['source_span'])
            matching = [link for link in matches if link['source_link_span'] == row['source_link_span']]
            self.assertEqual(len(matching), 1)
            for key, value in matching[0].items():
                self.assertEqual(row[key], value)
            target = self.resolve(row['target_existing_glossary_term_ref'])
            self.assertEqual(target['term_id_original'], row['source_link_native_term_id_original'])

    def test_linked_type_designer_and_foundry_are_not_article_authors_reviewers_or_votes(self):
        rows = [row for row in self.links if row['source_link_native_term_id_original'] in ('type_designer', 'type_foundry')]
        self.assertGreaterEqual(len(rows), 2)
        for row in rows:
            article = self.resolve(row['source_article_ref'])
            fields = article['source_fields_original_in_order']
            self.assertTrue(any(field['source_field_original'] == 'authors' for field in fields))
            self.assertFalse(row['article_authors_reviewers_or_actual_voters_inferred_from_link'])
            self.assertFalse(row['source_reference_promoted_to_new_definition_native_asset_or_human_preference'])
        for key in ('new_source_download_bytes', 'new_native_original_files', 'new_original_knowledge_samples_or_occurrences', 'new_independent_source_candidates_or_datasets', 'new_real_human_preference_votes'):
            self.assertEqual(self.m[key], 0)
        self.assertFalse(self.m['raw_material_counters_advanced'])

    def test_old_source_corpora_and_two_glossary_graph_scopes_remain_frozen(self):
        fp = self.m['input_fingerprint']
        self.assertEqual((len(fp['frozen_original_glossary_manifests']), len(fp['frozen_original_guide_knowledge_manifests']), len(fp['completed_later_glossary_native_link_manifests'])), (31, 26, 21))
        self.assertEqual((self.p['source_small_text_members_reused_without_download'], self.p['source_small_text_bytes_reused_without_download']), (6, 17092))
        for key in ('frozen_original_glossary_manifests', 'frozen_original_guide_knowledge_manifests', 'completed_later_glossary_native_link_manifests'):
            for path, expected in fp[key].items():
                self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected)
        base = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-term-relations-001/source-native-link-occurrences.jsonl'
        old = list(map(json.loads, base.read_text().splitlines()))
        self.assertEqual((len(old), sum(row['target_existing_glossary_term_ref'] is None for row in old)), (127, 72))

    def test_SHA_only_repeat_keeps_every_output_byte_identical(self):
        before = {path.name: path.read_bytes() for path in self.output.iterdir()}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            producer.build(ROOT / self.m['plan'], self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_plan_parent_script_reference_and_output_SHA_verification')
        self.assertEqual({path.name: path.read_bytes() for path in self.output.iterdir()}, before)

    def test_real_later_guide_unreviewed_link_grammar_remains_fail_closed(self):
        directory = ROOT / 'catalog/distilled/google-fonts-knowledge/web-guide-001'
        occurrences = list(map(json.loads, (directory / 'knowledge-occurrences.jsonl').read_text().splitlines()))
        paragraphs = {row['sample_id']: row for row in map(json.loads, (directory / 'original-knowledge.jsonl').read_text().splitlines())}
        occurrence = next(row for row in occurrences if row['sample_id'] == 'gf-typography-knowledge-occurrence-0804b4bdf4b46d21989ca094')
        original = paragraphs[occurrence['original_knowledge_ref']['record_id']]['decoded_source_text_original']
        manifest = json.loads((directory / 'manifest.json').read_bytes())
        plan = json.loads((ROOT / manifest['plan']).read_bytes())
        receipt = plan['source_files'][occurrence['source_path']]
        body = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes().decode()
        for parser in (paragraph_links, source_links):
            with self.subTest(parser=parser.__module__):
                with self.assertRaises((AssertionError, ValueError)):
                    parser(original, body, occurrence['source_span'])

    def test_full_independent_audit_rejects_coherent_missing_link_label_repair_alias_and_false_attribution(self):
        real = audit.frozen
        for kind in ('lost_link', 'label', 'alias', 'attribution', 'span'):
            def changed(path):
                manifest, groups = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    manifest, groups = copy.deepcopy(manifest), copy.deepcopy(groups)
                    row = groups['source-native-link-occurrences.jsonl'][0]
                    if kind == 'lost_link':
                        groups['source-native-link-occurrences.jsonl'].pop()
                        manifest['counts']['original_native_paragraph_link_occurrences'] -= 1
                        manifest['counts']['exact_native_target_link_occurrences'] -= 1
                    elif kind == 'label':
                        row['source_link_label_original'] = 'Repaired label'
                    elif kind == 'alias':
                        row['native_id_normalized_URL_decoded_or_metadata_alias_redirected'] = True
                    elif kind == 'attribution':
                        row['article_authors_reviewers_or_actual_voters_inferred_from_link'] = True
                    else:
                        row['source_link_span']['utf8_byte_start'] += 1
                return manifest, groups
            with self.subTest(kind=kind), patch.object(audit, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError):
                    audit.validate(self.output)


if __name__ == '__main__':
    unittest.main()
