import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_explicit_mentions import compose_span, context_field, exact_candidates, explicit_links, profile_index


class ExplicitSourceNamesAndTypedProfileGuards(unittest.TestCase):
    def test_composed_unicode_utf8_names_and_urls_preserve_prefix_and_original_case(self):
        prefix = '前缀🧪 '; text = 'É [Roboto Slab](https://fonts.google.com/specimen/Roboto+Slab).'; whole = prefix + text
        base = span(whole, len(prefix), len(whole)); link = explicit_links(text)[0]; ns = compose_span(base, text, *link['name_interval'])
        self.assertEqual(whole[ns['unicode_start']:ns['unicode_end']], 'Roboto Slab')
        self.assertEqual(whole.encode()[ns['utf8_byte_start']:ns['utf8_byte_end']].decode(), 'Roboto Slab')
        with self.assertRaises(ValueError): compose_span(base, text.lower(), *link['name_interval'])

    def test_held_alt_resources_and_image_markdown_do_not_supply_eligible_family_labels(self):
        held = {'source_caption_status': 'present_external_attribution_text_held', 'source_caption_markup_original': None}
        self.assertIsNone(context_field('accepted_unquoted_video_caption', held))
        with self.assertRaises(ValueError): context_field('accepted_unquoted_video_caption', {**held, 'source_caption_markup_original': 'leaked'})
        for kind in ['source_alt', 'held_quote', 'resource_list', 'heading_pairing']:
            with self.assertRaises(ValueError): context_field(kind, {})
        self.assertEqual(explicit_links('![Roboto](https://fonts.google.com/specimen/Roboto)'), [])
        self.assertEqual(explicit_links('[Directory](https://fonts.google.com/)'), [])

    def test_case_alias_revision_and_namespace_are_never_silently_coerced(self):
        rows = [{'name': 'Slabo 27px', 'namespace': 'formal', 'profile_id': 'font-family-1', 'source_repo': 'google/fonts', 'source_revision': 'fixed'},
            {'name': 'Font', 'namespace': 'source_only', 'profile_id': 'source-font-family-2', 'source_repo': 'google/fonts', 'source_revision': 'old'}]
        names = profile_index(rows, 'google/fonts'); self.assertEqual(exact_candidates('Slabo', names, 'fixed'), [])
        self.assertEqual(exact_candidates('slabo 27px', names, 'fixed'), []); self.assertEqual(exact_candidates('Font', names, 'fixed'), [])
        with self.assertRaises(ValueError): profile_index([{**rows[0], 'profile_id': 'source-font-family-wrong'}], 'google/fonts')

    def test_duplicate_profile_identity_and_same_namespace_ambiguity_reject(self):
        row = {'name': 'Font', 'namespace': 'formal', 'profile_id': 'font-family-1', 'source_repo': 'google/fonts', 'source_revision': 'fixed'}
        with self.assertRaises(ValueError): profile_index([row, row], 'google/fonts')
        names = profile_index([row, {**row, 'profile_id': 'font-family-2'}], 'google/fonts')
        with self.assertRaises(ValueError): exact_candidates('Font', names, 'fixed')


if __name__ == '__main__': unittest.main()
