"""Keep complete conditional context scope distinct from prior standalone paragraph links."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import prepare_google_fonts_glossary_context_links_plan as plan


class ContextQualificationTests(unittest.TestCase):
    def test_three_whole_contexts_and_eighteen_disjoint_links(self):
        p = plan.qualify()
        counts = p['preflight_not_yet_materialized']
        self.assertEqual((counts['existing_complete_source_contexts'], counts['original_literal_link_occurrences'], counts['overlapping_existing_standalone_paragraph_link_spans']), (3, 18, 0))
        self.assertEqual(p['source_small_text_bytes_reused_without_download'], 4973)
        self.assertEqual(p['new_original_knowledge_samples_assets_designs_or_human_votes'], 0)
        self.assertTrue(all(not binding['original_plan_data_license_field_present'] and not binding['absent_original_plan_license_field_filled'] for binding in p['source_scope_qualification_bindings'].values()))

    def changed_context(self, kind):
        original = plan.checked_manifest

        def changed(path, value):
            m, groups = original(path, value)
            if path.name == 'manifest.json' and path.parent.name == 'glossary-original-008':
                m, groups = copy.deepcopy(m), copy.deepcopy(groups)
                row = groups['original-optical-comparison-contexts.jsonl'][0]
                if kind == 'split':
                    row['original_source_markup'] = row['source_list_original_markup']
                elif kind == 'license':
                    row['license'] = 'MIT'
                elif kind == 'prior_overlap':
                    groups['knowledge-occurrences.jsonl'].append({'source_path': row['source_path'], 'source_file_sha256': row['source_file_sha256'], 'source_span': row['source_span']})
                else: raise AssertionError(kind)
            return m, groups

        with patch.object(plan, 'checked_manifest', side_effect=changed), self.assertRaises((AssertionError, ValueError)):
            plan.qualify()

    def test_dependent_list_cannot_replace_the_complete_comparison(self): self.changed_context('split')
    def test_code_license_cannot_replace_the_data_context_grant(self): self.changed_context('license')
    def test_previously_materialized_paragraph_link_spans_cannot_be_recounted(self): self.changed_context('prior_overlap')


if __name__ == '__main__': unittest.main()
