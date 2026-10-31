import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_rico_annotation_metadata import digest
from google_fonts_knowledge_existing_module import exact_existing_module


class ExactExistingSourceModuleGuards(unittest.TestCase):
    def test_same_title_or_first_module_is_not_an_exact_source_identity(self):
        selected = {'sample_id': 'choose', 'source_path': 'choosing_type/module.textproto', 'source_revision': 'fixed', 'fields': ['original']}
        other = {**selected, 'sample_id': 'read', 'source_path': 'readability/module.textproto'}
        reference = {'record_id': 'choose', 'record_sha256': digest(selected)}
        self.assertEqual(exact_existing_module(selected, [(other, {'record_id': 'read', 'record_sha256': digest(other)}), (selected, reference)]), reference)
        for expected in [{**selected, 'source_revision': 'replacement'}, {**selected, 'fields': ['repaired']}]:
            with self.assertRaises(ValueError): exact_existing_module(expected, [(selected, reference)])

    def test_missing_ambiguous_or_corrupted_module_reference_rejects(self):
        row = {'sample_id': 'm', 'source_path': 'module.textproto'}; ref = {'record_id': 'm', 'record_sha256': digest(row)}
        for candidates in [[], [(row, ref), (row, ref)], [(row, {**ref, 'record_sha256': 'corrupt'})], [(row, {**ref, 'record_id': 'different'})]]:
            with self.assertRaises(ValueError): exact_existing_module(row, candidates)


if __name__ == '__main__': unittest.main()
