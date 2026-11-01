"""Exact script/language boundaries, Unicode losslessness and declared caption-name groups."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_writing_systems_caption_source import checked_body_parts, named_caption_anchors
from validate_google_fonts_glossary_writing_systems_caption_source import body_parts, named_caption_anchors as independent_anchors
from google_fonts_glossary_caption_metadata_targets import caption_targets
from validate_google_fonts_glossary_caption_metadata_targets import caption_targets as independent_targets
import validate_google_fonts_glossary_writing_systems as auditor


class WritingSystems(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-021'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}

    def body(self, term):
        path = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == i) for i in ids]

    def test_two_exact_shared_paragraphs_reuse_samples_with_distinct_native_term_body_span_occurrences(self):
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl'])), (21, 23))
        writing, script = self.originals('writing_system'), self.originals('script')
        self.assertNotEqual(writing[0], script[0])
        self.assertEqual(writing[1:], script[1:])
        for text in writing[1:]:
            sample = next(r for r in self.g['original-knowledge.jsonl'] if r['decoded_source_text_original'] == text)
            occ = [r for r in self.g['knowledge-occurrences.jsonl'] if r['original_knowledge_ref']['record_id'] == sample['sample_id']]
            self.assertEqual(len(occ), 2)
            self.assertEqual(len({r['source_file_sha256'] for r in occ}), 2)
            self.assertEqual(len({r['source_glossary_term_ref']['record_id'] for r in occ}), 2)
            self.assertEqual(len({r['source_span']['unicode_start'] for r in occ}), 2)

    def test_script_alternate_id_is_first_metadata_field_and_does_not_merge_script_style_or_orthography(self):
        r = self.g['original-alt-id-metadata-contexts.jsonl'][0]
        self.assertEqual(r['source_metadata_field_position'], 0)
        self.assertEqual(r['source_original_alt_id_field']['decoded_value_original'], 'writing_system')
        self.assertFalse(r['semantic_term_merge_profile_alias_or_navigation_action_inferred'])
        self.assertNotEqual(self.terms['writing_system']['sample_id'], self.terms['script']['sample_id'])
        self.assertIn('script_typeface_style', self.originals('writing_system')[0])
        self.assertIn('usage conventions (known as an orthography)', self.originals('script')[0])
        self.assertNotIn('script_typeface_style', self.terms)

    def test_literal_group_keeps_fourteen_anchors_sixteen_declared_names_and_both_comma_separators(self):
        anchors = self.g['caption-source-anchor-contexts.jsonl']
        links = self.g['caption-font-metadata-reference-links.jsonl']
        self.assertEqual((len(anchors), len(links)), (14, 16))
        grouped = [r for r in anchors if r['explicit_comma_list_parsed_without_URL_guess_or_fuzzy_name_alias']]
        self.assertEqual(len(grouped), 2)
        for r in grouped:
            self.assertEqual(r['source_group_label_original'], 'Noto Serif, Noto Sans')
            self.assertEqual(r['source_URL_original'], 'https://fonts.google.com/noto/fonts')
            self.assertEqual([x['name_original'] for x in r['source_declared_names_original_in_order']], ['Noto Serif', 'Noto Sans'])
            self.assertEqual([x['source_separator_original'] for x in r['source_name_separators_original']], [', '])
            refs = [x for x in links if x['source_caption_anchor_ref']['record_id'] == r['sample_id']]
            self.assertEqual(len(refs), 2)
            self.assertEqual(len({x['accepted_existing_font_metadata_ref']['record_id'] for x in refs}), 2)
            self.assertTrue(all(x['source_original_label_group'] == r['source_group_label_original'] for x in refs))

    def test_singular_typeface_prefix_has_four_names_ordinary_alphabet_caption_has_none(self):
        for f in self.g['figure-source-associations.jsonl']:
            a = named_caption_anchors(f['source_caption_text_original'])
            self.assertEqual(a, independent_anchors(f['source_caption_text_original']))
            if f['source_path'].endswith('/greek_script/content.md'):
                self.assertEqual(len(a), 4)
                self.assertTrue(all(x['source_caption_prefix_original'] == 'Typeface: ' for x in a))
            if f['source_path'].endswith('/alphabet/content.md'):
                self.assertEqual(f['source_caption_text_original'], 'Examples of the Old and Modern English alphabet.')
                self.assertEqual(a, [])

    def test_changed_URL_casefold_collapsed_group_and_reordered_names_are_rejected(self):
        caption = next(f['source_caption_text_original'] for f in self.g['figure-source-associations.jsonl'] if f['source_path'].endswith('/writing_system/content.md'))
        for changed in [caption.replace('Noto Serif, Noto Sans', 'Noto Sans'), caption.replace('Noto Serif, Noto Sans', 'Noto Sans, Noto Serif'), caption.replace('EB Garamond', 'eb garamond'), caption.replace('EB+Garamond', 'EB%20Garamond'), caption.replace('Typefaces: ', 'Typeface: ', 1)]:
            for parser in (named_caption_anchors, independent_anchors):
                with self.subTest(parser=parser.__name__, changed=changed):
                    with self.assertRaises((AssertionError, ValueError)): parser(changed)

    def test_every_absolute_caption_name_group_separator_URL_span_is_byte_exact_after_non_ASCII_source(self):
        for r in self.g['caption-source-anchor-contexts.jsonl']:
            term = next(t for t, row in self.terms.items() if row['sample_id'] == r['source_glossary_term_ref']['record_id'])
            t = self.body(term)
            values = [(r['source_anchor_original_markup'], r['source_anchor_span']), (r['source_group_label_original'], r['source_group_label_span']), (r['source_URL_original'], r['source_URL_span'])]
            values.extend((x['name_original'], x['source_name_span']) for x in r['source_declared_names_original_in_order'])
            values.extend((x['source_separator_original'], x['source_separator_span']) for x in r['source_name_separators_original'])
            for value, s in values:
                self.assertEqual(t[s['unicode_start']:s['unicode_end']], value)
                self.assertEqual(t.encode()[s['utf8_byte_start']:s['utf8_byte_end']], value.encode())
                self.assertEqual(hashlib.sha256(value.encode()).hexdigest(), s['exact_source_sha256'])

    def test_whole_bodies_and_whitespace_gaps_reconstruct_without_stripping_Cherokee_zero_width_or_quotes(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}
        names = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            t = self.body(names[context['source_glossary_term_ref']['record_id']])
            p, heads, _, fences = checked_body_parts(t, [])
            independent, _ = body_parts(t, [])
            self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            self.assertFalse(heads or fences)
            pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]
                s = r.get('source_span', r.get('source_figure_span'))
                pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((x['source_gap_span']['unicode_start'], x['source_gap_lexeme_original']) for x in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())
        self.assertIn('\u200b\u200bᎠ', self.body('letters'))
        self.assertIn('\n \n', self.body('letters'))
        self.assertIn('keyboards.  \n', self.body('alphabet'))
        self.assertIn('“Old Roman Cursive,"', self.body('latin'))
        greek = next(r for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/greek_script/content.md'))
        self.assertTrue(greek['source_alt_text_original'].endswith(' '))

    def test_language_alphabet_grapheme_history_translation_and_CJK_coverage_are_only_original_claims(self):
        self.assertIn('In practice, however', self.originals('alphabet')[-1])
        self.assertIn('just one type of grapheme', self.originals('letters')[1])
        self.assertIn('less restrictive sense', self.originals('letters')[2])
        self.assertIn('It’s unusual', self.originals('cjk')[-1])
        self.assertIn('dedicated fonts', self.originals('cjk')[-1])
        self.assertIn('likely during', self.originals('latin')[1])
        self.assertIn('Today', self.originals('cyrillic')[1])
        self.assertTrue(all(r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))
        self.assertTrue(all(r['native_image_asset_bytes_available_or_checksum_verified'] is False for r in self.g['figure-source-associations.jsonl']))

    def test_seven_existing_targets_use_exact_source_receipts_and_formal_history_is_not_current_native_proof(self):
        specs = self.p['caption_metadata_targets']
        a = caption_targets(specs); b = independent_targets(specs)
        self.assertEqual(a, b)
        self.assertEqual(len(a[0]), 7)
        row, _, kind = a[0]['Roboto Slab']
        self.assertEqual(kind, 'accepted_formal_family_metadata_no_current_native_reverification')
        self.assertFalse(row['glyph_coverage_independently_checked'])
        proof = a[1]['Roboto Slab']
        self.assertEqual(len(proof['original_source_sha256']), 2)
        self.assertFalse(proof['current_native_or_glyph_coverage_reverified'])
        self.assertEqual(self.m['new_font_profiles_or_original_guide_articles_or_modules'], 0)
        for r in self.g['caption-font-metadata-reference-links.jsonl']:
            self.assertEqual(r['metadata_target_review_state_before_current_PR'], 'accepted_on_prior_main')
            self.assertFalse(r['current_native_font_or_glyph_coverage_reverified'])
            self.assertFalse(r['caption_promoted_to_visual_font_identity_native_permission_or_preference'])

    def test_formal_archive_member_hash_and_fixed_revision_changes_are_rejected_by_both_target_checkers(self):
        specs = self.p['caption_metadata_targets']
        for mutate in ('receipt', 'reference'):
            changed = copy.deepcopy(specs)
            if mutate == 'receipt': changed['Roboto Slab']['original_source_receipts_sha256'] = '0' * 64
            else: changed['Roboto Slab']['profile_reference']['record_sha256'] = '0' * 64
            for checker in (caption_targets, independent_targets):
                with self.subTest(mutate=mutate, checker=checker.__module__):
                    with self.assertRaises((AssertionError, ValueError)): checker(changed)

    def test_video_field_occurrences_remain_inert_with_no_external_license_or_training_inference(self):
        rows = self.g['inert-related-content-url-contexts.jsonl']
        self.assertEqual(len(rows), 4)
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0)
        self.assertEqual(self.m['new_native_font_or_image_originals'], 0)
        for r in rows:
            self.assertFalse(r['external_content_downloaded_embedded_or_executed'])
            self.assertFalse(r['outside_video_license_native_availability_duration_or_preference_inferred'])

    def test_full_independent_audit_rejects_collapsed_group_and_native_permission_promotion(self):
        real = auditor.frozen
        for kind in ('group', 'native'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'group':
                        r = next(x for x in g['caption-source-anchor-contexts.jsonl'] if x['explicit_comma_list_parsed_without_URL_guess_or_fuzzy_name_alias'])
                        r['source_declared_names_original_in_order'] = r['source_declared_names_original_in_order'][:1]
                    else:
                        g['caption-font-metadata-reference-links.jsonl'][0]['current_native_font_or_glyph_coverage_reverified'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
