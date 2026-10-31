import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from google_fonts_profile_links import select_links


class ExactSourceProfileLinkBoundaryTests(unittest.TestCase):
    def pair(self, a='Exact', b='Other'):
        return {'sample_id': 'pair-1', 'source_names_and_urls_original': [{'name_original': a}, {'name_original': b}],
            'separate_original_font_profile_refs': [{'source_family_name_original': a, 'exact_formal_family_profile_refs': []},
                {'source_family_name_original': b, 'exact_formal_family_profile_refs': []}]}

    def profile(self, name='Exact', identity='source-font-family-1'):
        return ({'profile_id': identity, 'name': name}, {'record_id': identity, 'record_sha256': 'checked'})

    def test_exact_source_name_only_and_unresolved_scope_preserved(self):
        links, unmatched = select_links([self.pair()], [self.profile()])
        self.assertEqual(len(links), 1); self.assertEqual(unmatched[0][1], 1)
        links, unmatched = select_links([self.pair(a='exact')], [self.profile()])
        self.assertEqual(links, []); self.assertEqual(len(unmatched), 2)

    def test_existing_formal_reference_is_not_regenerated_or_retyped(self):
        pair = self.pair(); pair['separate_original_font_profile_refs'][0]['exact_formal_family_profile_refs'] = [{'record_id': 'font-family-old'}]
        links, unmatched = select_links([pair], [self.profile()]); self.assertEqual(links, [])
        pair['separate_original_font_profile_refs'][0]['exact_formal_family_profile_refs'] = [{'record_id': 'source-font-family-old'}]
        with self.assertRaises(ValueError):
            select_links([pair], [self.profile()])

    def test_duplicate_or_ambiguous_profiles_do_not_silently_merge(self):
        for profiles in [[self.profile(), self.profile()], [self.profile(), self.profile(identity='source-font-family-2')]]:
            with self.assertRaises(ValueError):
                select_links([self.pair()], profiles)

    def test_duplicate_pairing_or_relabelled_name_is_rejected(self):
        pair = self.pair()
        with self.assertRaises(ValueError):
            select_links([pair, pair], [self.profile()])
        pair['separate_original_font_profile_refs'][0]['source_family_name_original'] = 'EXACT'
        with self.assertRaises(ValueError):
            select_links([pair], [self.profile()])


if __name__ == '__main__':
    unittest.main()
