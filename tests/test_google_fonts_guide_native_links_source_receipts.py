"""Full graph acceptance for original identity-absent receipts and repeated source references."""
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
import distill_google_fonts_guide_native_links_source_receipts as producer
import validate_google_fonts_guide_native_links_source_receipts as audit
from validate_google_fonts_glossary_native_links import source_links


class ParentBoundGuideGraph(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/guide-native-links-003'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.links = list(map(json.loads, (cls.output / 'source-native-link-occurrences.jsonl').read_text().splitlines()))
        cls.pairs = list(map(json.loads, (cls.output / 'resolved-article-term-pair-index.jsonl').read_text().splitlines()))

    def resolve(self, rr):
        row = next(row for row in map(json.loads, (ROOT / rr['path']).read_text().splitlines()) if row['sample_id'] == rr['record_id'])
        self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
        return row

    def test_eighteen_original_identity_absences_remain_separate_from_the_explicit_data_grant(self):
        bindings = self.m['input_fingerprint']['source_small_text_identity_bindings']
        self.assertEqual(bindings, self.p['source_small_text_identity_bindings'])
        self.assertEqual(len(bindings), 6)
        self.assertEqual(sum(len(row['original_receipt_identity_fields_absent']) for row in bindings.values()), 18)
        for path, binding in bindings.items():
            receipt = self.p['source_small_text_receipts'][path]
            self.assertFalse(set(receipt) & {'repo', 'revision', 'data_license'})
            self.assertFalse(receipt['already_verified_source_reused'])
            self.assertEqual(binding['original_parent_plan_identity_fields']['data_license'], 'CC-BY-SA-4.0')
            self.assertFalse(binding['absent_receipt_fields_filled_or_renamed'])
            self.assertFalse(binding['historical_reused_flag_promoted_to_current_download_or_process_evidence'])
        self.assertEqual((self.m['counts']['selected_source_articles'], self.m['counts']['selected_complete_original_paragraph_occurrences']), (3, 44))
        self.assertEqual(self.m['new_source_download_bytes'], 0)

    def test_all_seven_repeated_references_keep_distinct_occurrences_in_the_55_pair_index(self):
        self.assertEqual((len(self.links), len(self.pairs)), (62, 55))
        self.assertEqual(sum(row['source_occurrence_count'] - 1 for row in self.pairs), 7)
        pair = next(row for row in self.pairs if row['source_lesson_id_original'] == 'exploring_x_height_the_em_square' and row['target_native_term_id_original'] == 'letterform')
        self.assertEqual(pair['source_occurrence_count'], 3)
        self.assertEqual(len({rr['record_id'] for rr in pair['source_link_occurrence_refs_in_original_order']}), 3)
        for row in self.pairs:
            refs = row['source_link_occurrence_refs_in_original_order']
            self.assertEqual(len(refs), row['source_occurrence_count'])
            for rr in refs:
                link = self.resolve(rr)
                self.assertEqual(link['source_article_ref'], row['source_article_ref'])
                self.assertEqual(link['target_existing_glossary_term_ref'], row['target_existing_glossary_term_ref'])

    def test_every_link_resolves_to_the_whole_original_paragraph_and_original_UTF8_position(self):
        for row in self.links:
            occurrence = self.resolve(row['source_original_paragraph_occurrence_ref'])
            original = self.resolve(row['source_original_knowledge_ref'])['decoded_source_text_original']
            article = self.resolve(row['source_article_ref'])
            receipt = self.p['source_small_text_receipts'][article['source_body_path']]
            body = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes().decode()
            links = source_links(original, body, occurrence['source_span'])
            matching = [link for link in links if link['source_link_span'] == row['source_link_span']]
            self.assertEqual(len(matching), 1)
            for key, value in matching[0].items():
                self.assertEqual(row[key], value)
            self.assertEqual(self.resolve(row['target_existing_glossary_term_ref'])['term_id_original'], row['source_link_native_term_id_original'])
            self.assertFalse(row['article_authors_reviewers_or_actual_voters_inferred_from_link'])

    def test_repeat_does_not_rewrite_current_output_or_the_two_accepted_graph_batches(self):
        paths = [*self.output.iterdir()]
        for ordinal in (1, 2):
            paths.extend((ROOT / f'catalog/distilled/google-fonts-knowledge/guide-native-links-{ordinal:03d}').iterdir())
        before = {str(path): path.read_bytes() for path in paths}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            producer.build(ROOT / self.m['plan'], self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_plan_parent_script_reference_and_output_SHA_verification')
        self.assertEqual({path: Path(path).read_bytes() for path in before}, before)

    def test_independent_audit_rejects_lost_repeats_grant_substitution_filled_absences_and_source_repairs(self):
        real = audit.frozen
        for kind in ('repeat', 'grant', 'filled_absence', 'historic_flag', 'label', 'attribution'):
            def changed(path):
                m, groups = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    m, groups = copy.deepcopy(m), copy.deepcopy(groups)
                    if kind in ('grant', 'filled_absence', 'historic_flag'):
                        binding = next(iter(m['input_fingerprint']['source_small_text_identity_bindings'].values()))
                        if kind == 'grant':
                            binding['original_parent_plan_identity_fields']['data_license'] = 'MIT'
                        elif kind == 'filled_absence':
                            binding['absent_receipt_fields_filled_or_renamed'] = True
                        else:
                            binding['historical_reused_flag_promoted_to_current_download_or_process_evidence'] = True
                    elif kind == 'repeat':
                        pair = next(row for row in groups['resolved-article-term-pair-index.jsonl'] if row['source_occurrence_count'] == 3)
                        pair['source_link_occurrence_refs_in_original_order'].pop()
                        pair['source_occurrence_count'] -= 1
                    elif kind == 'label':
                        groups['source-native-link-occurrences.jsonl'][0]['source_link_label_original'] = 'Repaired original wording'
                    else:
                        groups['source-native-link-occurrences.jsonl'][0]['article_authors_reviewers_or_actual_voters_inferred_from_link'] = True
                return m, groups
            with self.subTest(kind=kind), patch.object(audit, 'frozen', side_effect=changed), self.assertRaises(AssertionError):
                audit.validate(self.output)


if __name__ == '__main__':
    unittest.main()
