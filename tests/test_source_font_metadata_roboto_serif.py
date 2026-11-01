"""Source facts and native-material boundaries for a caption metadata target."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import validate_source_font_metadata_batch as audit


class RobotoSerifMetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cache = ROOT / '.collection-work/source-checks/font-metadata-087'
        cls.output = ROOT / 'catalog/distilled/font-knowledge/source-only-batch-087'
        cls.original_frozen = staticmethod(audit.frozen)

    def test_literal_metadata_preserves_source_url_ranges_notice_crlf_and_no_invented_defaults(self):
        result = audit.validate(self.cache, self.output)
        context = result['metadata_original_source_contexts'][0]
        fields = context['literal_scalar_fields_original']
        mini = [row for row in fields if row['source_field_original'] == 'minisite_url']
        self.assertEqual(mini[0]['decoded_value_original'], 'https://fonts.withgoogle.com/roboto-serif')
        negative = [row for row in fields if row['source_lexeme_original'] == '-50.0']
        self.assertEqual(len(negative), 1)
        self.assertEqual(negative[0]['decoded_value_original'], -50.0)
        self.assertEqual(context['notice_original_CRLF_count'], 93)
        self.assertTrue(context['notice_copyright_prefix_original'].endswith('\r\n\r\n'))
        self.assertFalse(context['source_urls_archives_font_filenames_or_config_paths_executed'])
        _, groups = self.original_frozen(self.output / 'manifest.json')
        profile = groups['family-profiles.jsonl'][0]
        self.assertEqual(profile['name'], 'Roboto Serif')
        self.assertEqual([row['tag'] for row in profile['axes']], ['GRAD', 'opsz', 'wdth', 'wght'])
        self.assertTrue(all(set(row) == {'tag', 'min_value', 'max_value'} for row in profile['axes']))
        self.assertEqual([row['weight'] for row in profile['font_variants']], [400, 400])

    def mutated_profile(self, change):
        def changed(path):
            manifest, groups = self.original_frozen(path)
            if Path(path).resolve() == self.output / 'manifest.json':
                groups = copy.deepcopy(groups)
                change(groups['family-profiles.jsonl'][0])
            return manifest, groups
        return changed

    def test_wrong_grade_range_rejected_by_independent_literal_source_reconstruction(self):
        def change(profile): profile['axes'][0]['min_value'] = 0.0
        with patch.object(audit, 'frozen', side_effect=self.mutated_profile(change)):
            with self.assertRaises(AssertionError): audit.validate(self.cache, self.output)

    def test_native_readiness_cannot_be_created_from_metadata_and_notice(self):
        def change(profile): profile['native_font_availability_rechecked'] = True
        with patch.object(audit, 'frozen', side_effect=self.mutated_profile(change)):
            with self.assertRaises(AssertionError): audit.validate(self.cache, self.output)

    def test_wrong_source_revision_cannot_join_a_same_name_caption_target(self):
        def change(profile): profile['metadata_reference']['revision'] = '0' * 40
        with patch.object(audit, 'frozen', side_effect=self.mutated_profile(change)):
            with self.assertRaises(AssertionError): audit.validate(self.cache, self.output)


if __name__ == '__main__':
    unittest.main()
