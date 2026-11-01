"""Full-source audit, immutable repeat and cross-evidence corruption boundaries."""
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
import distill_google_fonts_guide_metadata_terms as producer
import validate_google_fonts_guide_metadata_terms as auditor


class MetadataFieldAssociations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/guide-metadata-terms-001'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.plan = ROOT / cls.m['plan']

    def test_full_independent_audit_preserves_original_metadata_and_overlap_grains(self):
        report = auditor.validate(self.output)
        self.assertEqual(report['counts']['original_active_related_terms_field_occurrences'], 288)
        self.assertEqual(report['target_index_records'], 91)
        self.assertEqual(len(report['existing_inactive_metadata_comment_refs_verified_not_activated']), 1)
        self.assertEqual((report['counts']['endpoint_pairs_also_present_in_completed_paragraph_links'],
                          report['counts']['endpoint_pairs_also_present_in_reverse_glossary_related_lesson_fields']), (180, 72))
        self.assertEqual(self.m['new_real_human_preference_votes'], 0)

    def test_repeat_preserves_every_output_and_all_frozen_corpus_and_paragraph_manifests(self):
        fp = self.m['input_fingerprint']
        paths = [*self.output.iterdir(), *(ROOT / p for key in ('frozen_original_glossary_manifests',
                 'frozen_original_guide_knowledge_manifests', 'completed_guide_paragraph_native_link_manifests') for p in fp[key])]
        before = {str(p): p.read_bytes() for p in paths}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            producer.build(self.plan, self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_plan_script_parent_and_output_SHA_verification')
        self.assertEqual({p: Path(p).read_bytes() for p in before}, before)

    def assert_corruption_rejected(self, kind):
        original = auditor.frozen

        def changed(path):
            m, groups = original(path)
            if path.resolve() == (self.output / 'manifest.json').resolve():
                m, groups = copy.deepcopy(m), copy.deepcopy(groups)
                rows = groups['source-metadata-term-associations.jsonl']
                row = rows[0]
                if kind == 'missing_field':
                    rows.pop(0)
                    m['counts']['original_active_related_terms_field_occurrences'] -= 1
                    m['counts']['exact_native_target_field_occurrences'] -= 1
                elif kind == 'lexeme': row['source_original_related_terms_field']['source_lexeme_original'] = '"Weight"'
                elif kind == 'span': row['source_original_related_terms_field']['source_value_span']['utf8_byte_end'] -= 1
                elif kind == 'target': row['target_existing_glossary_term_ref']['record_sha256'] = '0' * 64
                elif kind == 'overlap': row['same_endpoint_existing_paragraph_pair_refs'] = []
                elif kind == 'false_vote': row['independent_design_native_permission_or_human_vote_inferred'] = True
                elif kind == 'index': groups['target-source-field-index.jsonl'][0]['source_metadata_association_refs_in_original_order'].reverse()
                else: raise AssertionError(kind)
            return m, groups

        with patch.object(auditor, 'frozen', side_effect=changed), self.assertRaises(AssertionError):
            auditor.validate(self.output)

    def test_missing_field_cannot_be_hidden_by_count_edit(self): self.assert_corruption_rejected('missing_field')

    def test_exact_lexeme_UTF8_position_and_target_hash_are_not_repaired(self):
        for kind in ('lexeme', 'span', 'target'):
            with self.subTest(kind=kind): self.assert_corruption_rejected(kind)

    def test_cross_evidence_cannot_be_dropped_or_relabelled_as_votes(self):
        for kind in ('overlap', 'false_vote'):
            with self.subTest(kind=kind): self.assert_corruption_rejected(kind)

    def test_target_index_retains_original_article_field_order(self): self.assert_corruption_rejected('index')


if __name__ == '__main__': unittest.main()
