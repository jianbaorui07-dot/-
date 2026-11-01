"""Receipt absences stay original; parent pins and explicit data grants cannot be substituted."""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import google_fonts_guide_source_receipts as source
import validate_google_fonts_guide_source_receipts as audit


class OriginalReceiptBindings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.next_plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-guide-native-links-003-plan.json').read_bytes())
        cls.article_ref = cls.next_plan['selected_source_article_refs_in_original_order'][0]
        cls.article = next(row for row in map(json.loads, (ROOT / cls.article_ref['path']).read_text().splitlines()) if row['sample_id'] == cls.article_ref['record_id'])
        manifest = json.loads((ROOT / cls.article_ref['source_manifest']).read_bytes())
        cls.plan_path = manifest['plan']
        cls.plan = json.loads((ROOT / cls.plan_path).read_bytes())
        cls.path = cls.article['source_body_path']
        cls.functions = (source.qualified_receipt, audit.original_receipt_binding)

    def fixture(self, plan, action):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative in (source.QUALIFICATION, self.article_ref['path']):
                (root / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, root / relative)
            (root / self.plan_path).parent.mkdir(parents=True, exist_ok=True)
            (root / self.plan_path).write_text(json.dumps(plan))
            with patch.object(source, 'ROOT', root), patch.object(audit, 'ROOT', root):
                action()

    def test_six_original_receipts_keep_eighteen_identity_absences_and_historic_flags(self):
        p = self.next_plan
        absent = 0
        for rr in p['selected_source_article_refs_in_original_order']:
            article = next(row for row in map(json.loads, (ROOT / rr['path']).read_text().splitlines()) if row['sample_id'] == rr['record_id'])
            manifest = json.loads((ROOT / rr['source_manifest']).read_bytes())
            plan = json.loads((ROOT / manifest['plan']).read_bytes())
            for path in (article['source_path'], article['source_body_path']):
                results = [fn(manifest['plan'], plan, article, rr, path) for fn in self.functions]
                self.assertEqual(results[0], results[1])
                receipt, binding = results[0]
                self.assertEqual(receipt, plan['source_files'][path])
                self.assertEqual(receipt, p['source_small_text_receipts'][path])
                self.assertEqual(binding, p['source_small_text_identity_bindings'][path])
                self.assertEqual(binding['original_receipt_identity_fields_absent'], ['repo', 'revision', 'data_license'])
                self.assertFalse(binding['absent_receipt_fields_filled_or_renamed'])
                self.assertFalse(binding['historical_reused_flag_promoted_to_current_download_or_process_evidence'])
                self.assertIs(receipt['already_verified_source_reused'], False)
                absent += len(binding['original_receipt_identity_fields_absent'])
        self.assertEqual(absent, 18)
        self.assertEqual(p['new_relations_already_materialized'], 0)
        self.assertEqual(p['maximum_new_download_bytes'], 0)

    def test_original_complete_receipt_format_is_retained_with_its_own_field_provenance(self):
        manifest_path = ROOT / 'catalog/distilled/google-fonts-knowledge/pairing-001/manifest.json'
        manifest = json.loads(manifest_path.read_bytes())
        plan = json.loads((ROOT / manifest['plan']).read_bytes())
        article = json.loads((manifest_path.parent / 'source-articles.jsonl').read_text().splitlines()[0])
        rr = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-guide-native-links-001-plan.json').read_bytes())['selected_source_article_refs_in_original_order'][0]
        results = [fn(manifest['plan'], plan, article, rr, article['source_body_path']) for fn in self.functions]
        self.assertEqual(results[0], results[1])
        receipt, binding = results[0]
        self.assertEqual(binding['original_receipt_identity_fields_absent'], [])
        self.assertEqual(binding['original_receipt_identity_fields_present'], {key: receipt[key] for key in ('repo', 'revision', 'data_license')})

    def test_partial_identity_conflicting_identity_unknown_shape_and_nonboolean_flag_are_rejected(self):
        mutations = [dict(repo='google/fonts'), dict(repo='google/fonts', revision='another-pin', data_license='CC-BY-SA-4.0'), dict(unreviewed_download_url='https://example.invalid/asset'), dict(already_verified_source_reused='false')]
        for change in mutations:
            plan = copy.deepcopy(self.plan)
            plan['source_files'][self.path].update(change)
            def action():
                for fn in self.functions:
                    with self.subTest(change=change, implementation=fn.__module__), self.assertRaises(AssertionError):
                        fn(self.plan_path, plan, self.article, self.article_ref, self.path)
            self.fixture(plan, action)

    def test_parent_repository_pin_and_explicit_data_license_cannot_be_replaced(self):
        for key, value in [('source_repo', 'other/repository'), ('source_revision', 'another-pin'), ('data_license', 'MIT')]:
            plan = copy.deepcopy(self.plan)
            plan[key] = value
            def action():
                for fn in self.functions:
                    with self.subTest(field=key, implementation=fn.__module__), self.assertRaises(AssertionError):
                        fn(self.plan_path, plan, self.article, self.article_ref, self.path)
            self.fixture(plan, action)

    def test_detached_modified_plan_object_is_rejected_against_original_on_disk_bytes(self):
        changed = copy.deepcopy(self.plan)
        changed['data_license'] = 'MIT'
        for fn in self.functions:
            with self.subTest(implementation=fn.__module__), self.assertRaises(AssertionError):
                fn(self.plan_path, changed, self.article, self.article_ref, self.path)

    def test_edited_article_or_cross_article_source_path_cannot_supply_the_binding(self):
        article = copy.deepcopy(self.article)
        article['source_repo'] = 'other/repository'
        for fn in self.functions:
            with self.subTest(implementation=fn.__module__), self.assertRaises(AssertionError):
                fn(self.plan_path, self.plan, article, self.article_ref, self.path)
            with self.subTest(implementation=fn.__module__, kind='unrelated_path'), self.assertRaises(AssertionError):
                fn(self.plan_path, self.plan, self.article, self.article_ref, 'cc-by-sa/knowledge/modules/other/content.md')


if __name__ == '__main__':
    unittest.main()
