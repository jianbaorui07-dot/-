"""Regression checks for a third batch with a different new/prior edge count."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import validate_google_fonts_glossary_native_target_resolution_prefix as audit
from distill_rico_annotation_metadata import digest


class CompletePrefixAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-native-target-resolutions-003-plan.json').read_bytes())
        cls.output = ROOT / cls.plan['output']
        cls.original_frozen = staticmethod(audit.frozen)

    def test_nine_new_edges_after_twenty_eight_prior_edges_pass_independent_reconstruction(self):
        result = audit.validate(self.output)
        counts = result['counts']
        self.assertEqual((counts['new_exact_native_ID_target_resolution_edges'], counts['frozen_prior_target_resolution_edges']), (9, 28))
        self.assertTrue(result['actual_base_127_links_72_historical_nulls_indexes_entire_ordered_prior_resolution_prefix_source_plans_scripts_outputs_and_same_revision_licensed_targets_frozen'])

    def test_wrong_new_or_prior_count_is_rejected_despite_valid_row_bytes(self):
        for key, wrong in [('new_exact_native_ID_target_resolution_edges', 21), ('frozen_prior_target_resolution_edges', 7)]:
            def changed(path):
                manifest, groups = self.original_frozen(path)
                if Path(path).resolve() == self.output / 'manifest.json':
                    manifest = copy.deepcopy(manifest)
                    manifest['counts'][key] = wrong
                return manifest, groups
            with self.subTest(key=key), patch.object(audit, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError):
                    audit.validate(self.output)

    def test_duplicate_original_link_in_second_prior_overlay_is_rejected(self):
        previous = ROOT / list(self.plan['frozen_prior_native_target_resolution_manifests'])[-1]
        def changed(path):
            manifest, groups = self.original_frozen(path)
            if Path(path).resolve() == previous:
                groups = copy.deepcopy(groups)
                groups['native-target-resolution-overlays.jsonl'].append(copy.deepcopy(groups['native-target-resolution-overlays.jsonl'][0]))
            return manifest, groups
        with patch.object(audit, 'frozen', side_effect=changed):
            with self.assertRaises(AssertionError):
                audit.validate(self.output)

    def test_only_canonical_new_definition_records_target_old_null_links(self):
        manifest, groups = self.original_frozen(self.output / 'manifest.json')
        prior_ids = set()
        for path in self.plan['frozen_prior_native_target_resolution_manifests']:
            _, previous = self.original_frozen(ROOT / path)
            prior_ids.update(row['original_unresolved_source_link_ref']['record_id'] for row in previous['native-target-resolution-overlays.jsonl'])
        def resolve(reference):
            rows = [json.loads(line) for line in (ROOT / reference['path']).read_bytes().splitlines()]
            row = next(row for row in rows if row['sample_id'] == reference['record_id'])
            self.assertEqual(digest(row), reference['record_sha256'])
            return row
        current_ids = set()
        for row in groups['native-target-resolution-overlays.jsonl']:
            original = resolve(row['original_unresolved_source_link_ref'])
            target = resolve(row['accepted_new_target_term_ref'])
            self.assertIsNone(original['target_existing_glossary_term_ref'])
            self.assertEqual(target['term_id_original'], original['source_link_native_term_id_original'])
            self.assertEqual(original['source_link_URL_original'], '/glossary/' + target['term_id_original'])
            self.assertTrue(row['accepted_new_target_term_ref']['path'].endswith('/source-glossary-terms.jsonl'))
            self.assertEqual(row['source_link_label_original'], original['source_link_label_original'])
            current_ids.add(original['sample_id'])
        self.assertFalse(prior_ids & current_ids)
        self.assertEqual((len(prior_ids), len(current_ids)), (28, 9))
        self.assertEqual(set(groups), {'native-target-resolution-overlays.jsonl', 'source-target-pair-index-deltas.jsonl'})
        self.assertFalse(manifest['raw_material_counters_advanced'])


if __name__ == '__main__':
    unittest.main()
