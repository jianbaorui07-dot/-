import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from cooperhewitt_context_increment import reviewed_new_ids
from cooperhewitt_reference_union import reference_union


class CumulativeReferenceScopeTests(unittest.TestCase):
    def test_two_increments_union_prevents_regenerating_second_view(self):
        views = [('a/manifest.json', {'object-training-contexts.jsonl': [{'object_id_original': '001'}]}),
                 ('b/manifest.json', {'object-training-contexts.jsonl': [{'object_id_original': '002'}]})]
        objects, _, _, _ = reference_union(views)
        self.assertEqual(reviewed_new_ids({'001', '002', '003'}, objects, ['003'], 1), {'003'})
        with self.assertRaises(ValueError):
            reviewed_new_ids({'001', '002', '003'}, objects, ['002', '003'], 2)

    def test_overlapping_objects_and_roles_are_rejected(self):
        for file, row in [('object-training-contexts.jsonl', {'object_id_original': '001'}),
                          ('role-contexts.jsonl', {'context_id': 'role-1'})]:
            with self.assertRaises(ValueError):
                reference_union([('a/manifest.json', {file: [row]}), ('b/manifest.json', {file: [row]})])

    def test_prior_index_deltas_remain_separate_hash_bound_evidence(self):
        index = {'source_role_id_original': '03', 'source_role_name_original': 'Designer', 'source_role_display_name_original': ''}
        objects, roles, indexes, _ = reference_union([('a/manifest.json', {'role-index.jsonl': [index]}),
            ('b/manifest.json', {'role-index-deltas.jsonl': [{**index, 'old_role_index_rewritten': False}]})])
        refs = indexes[('03', 'Designer', '')]; self.assertEqual(len(refs), 2)
        self.assertNotEqual(refs[0]['record_sha256'], refs[1]['record_sha256'])
        self.assertNotEqual(refs[0]['source_manifest'], refs[1]['source_manifest'])

    def test_unhandled_nonempty_prior_overlays_fail_without_discarding_them(self):
        for file in ('prior-context-endpoint-deltas.jsonl', 'literal-accession-deltas.jsonl'):
            with self.assertRaises(ValueError):
                reference_union([('a/manifest.json', {file: [{'overlay_id': 'existing'}]})])


if __name__ == '__main__':
    unittest.main()
