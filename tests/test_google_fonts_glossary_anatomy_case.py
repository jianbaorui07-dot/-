"""Complete alternate purposes and original anatomy/case/diacritic source semantics."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from google_fonts_glossary_alternate_purposes_source import checked_purposes, checked_body_parts
from validate_google_fonts_glossary_alternate_purposes_source import original_purposes, body_parts
import validate_google_fonts_glossary_alternate_purposes as auditor


class AnatomyCaseOriginalKnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-glossary-016-plan.json').read_bytes())
        cls.q = json.loads((ROOT/cls.p['source_scope_qualification']).read_bytes()); cls.context = cls.q['source_complete_alternate_purpose_contexts'][0]
        cls.output = ROOT/cls.p['output']; cls.m = json.loads((cls.output/'manifest.json').read_bytes())
        cls.g = {entry['path']: [json.loads(line) for line in (cls.output/entry['path']).read_bytes().splitlines()] for entry in cls.m['outputs']}
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}

    def body(self, term):
        r = self.p['sources'][self.terms[term]['source_body_path']]
        return (ROOT/self.p['cache']/r['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == rid) for rid in ids]

    def test_whole_two_purpose_context_retains_usually_example_preference_wording_and_following_figure_boundary(self):
        text = self.body('alternates'); context = self.context
        self.assertEqual(checked_purposes(text, context), original_purposes(text, context))
        self.assertEqual(context['source_lead_original'], 'They usually serve one of two purposes:')
        self.assertEqual([r['source_item_marker_original'] for r in context['source_items_original_in_order']], ['1.', '2.'])
        self.assertIn('for example, you might use', context['source_items_original_in_order'][0]['source_item_content_original'])
        self.assertIn('end user’s preference', context['source_items_original_in_order'][1]['source_item_content_original'])
        self.assertIn('[Yanone Kaffeesatz](https://fonts.google.com/specimen/Yanone+Kaffeesatz)', context['original_source_markup'])
        self.assertEqual(context['original_source_markup'], context['source_lead_original']+context['source_lead_list_gap_original']+''.join(r['source_item_lexeme_original'] for r in context['source_items_original_in_order']))
        p = context['source_span']; self.assertEqual(text[p['unicode_end']:p['unicode_end']+9], '\n<figure>')
        self.assertEqual(text.encode()[p['utf8_byte_start']:p['utf8_byte_end']], context['original_source_markup'].encode())

    def test_partial_or_reordered_purposes_rewritten_qualification_and_vote_claims_are_rejected(self):
        variants = []
        for key, value in [('original_source_markup', self.context['source_list_original_markup']), ('source_lead_original', 'They serve two purposes:'),
                           ('source_item_count', 1), ('source_qualifications_examples_or_preference_wording_rewritten_or_promoted_to_independent_votes', True),
                           ('source_instructions_font_feature_controls_or_URLs_executed', True)]:
            row = copy.deepcopy(self.context); row[key] = value; variants.append(row)
        row = copy.deepcopy(self.context); row['source_items_original_in_order'].reverse(); variants.append(row)
        row = copy.deepcopy(self.context); row['source_span']['utf8_byte_end'] -= 1; variants.append(row)
        for row in variants:
            for parser in (checked_purposes, original_purposes):
                with self.subTest(parser=parser.__name__, row=row):
                    with self.assertRaises((AssertionError, ValueError)): parser(self.body('alternates'), row)
        for source in (self.body('alternates').replace('They usually serve', 'They serve'), self.body('alternates').replace('2. To account', '1. To account')):
            for parser in (checked_purposes, original_purposes):
                with self.assertRaises((AssertionError, ValueError)): parser(source, self.context)

    def test_twenty_one_standalone_targets_exclude_dependent_lead_and_purpose_items(self):
        originals = []; source_count = 0
        for term in self.terms:
            contexts = [self.context] if term == 'alternates' else []
            p, heads, _, resources = checked_body_parts(self.body(term), contexts); independent, _ = body_parts(self.body(term), contexts)
            self.assertFalse(heads or resources); self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            originals.extend(text for text, _ in independent); source_count += len(independent)
        self.assertEqual(originals, [r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl']])
        self.assertEqual((source_count, len(self.g['knowledge-occurrences.jsonl'])), (21, 21))
        self.assertNotIn(self.context['source_lead_original'], originals)
        for item in self.context['source_items_original_in_order']: self.assertNotIn(item['source_item_content_original'], originals)
        for parser in (checked_body_parts, body_parts):
            with self.assertRaises((AssertionError, ValueError)): parser(self.body('alternates'), [])

    def test_ascender_cap_height_qualifiers_and_three_case_sensitive_asset_paths_remain_source_descriptions(self):
        p = self.originals('ascenders_descenders')
        self.assertIn('usually above the [cap height]', p[0]); self.assertIn('it’s usually safe to assume', p[1])
        self.assertTrue(p[2].endswith('If they touch, the line height is too tight.'))
        cap = self.originals('cap_height'); self.assertIn('flat-topped [glyphs]', cap[0]); self.assertIn('usually slightly lower', cap[0])
        self.assertIn('round and pointed capitals', cap[1]); self.assertIn('appear as tall as the flat-topped capitals.', cap[1])
        figures = [r for r in self.g['figure-source-associations.jsonl'] if r['source_path'].endswith('/ascenders_descenders/content.md')]
        self.assertEqual([r['image_path_original'] for r in figures], ['images/thumbnail.svg', 'images/Ascenders_descenders_2.svg', 'images/Ascenders_descenders_3.svg'])

    def test_counter_and_terminal_definitions_keep_open_closed_and_serif_or_not_context_without_rendering(self):
        counter = self.originals('counter'); self.assertIn('closed, as in “o” and “d”, or open, as in “c” and “u.”', counter[0])
        self.assertIn('counterpunch makes indentations', counter[1]); self.assertIn('https://en.wikipedia.org/wiki/Punchcutting', counter[1])
        terminal = self.originals('terminal'); self.assertTrue(terminal[0].startswith('In type design, a terminal refers to the ending'))
        self.assertTrue(terminal[1].endswith('whether serifed or not.'))
        self.assertTrue(all(r['source_instructions_executed'] is False and r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))

    def test_case_and_small_caps_source_conditions_examples_and_inline_CSS_remain_complete(self):
        case = self.originals('uppercase_lowercase'); self.assertIn('two— are used', case[0])
        self.assertIn('usually beneficial', case[2]); self.assertTrue(case[2].endswith('in CSS, it’s achieved using `text-transform`.'))
        small = self.originals('small_caps'); self.assertIn('typically slightly larger', small[1])
        self.assertIn('there’s usually no need to set something like “US”', small[2]); self.assertIn('“UNESCO” will probably look better', small[2])
        self.assertIn('capitals artificially reduced in size', small[3]); self.assertIn('designed for specifically that purpose.', small[3])

    def test_diacritic_accent_Nordic_character_distinctions_and_original_alt_spelling_are_not_normalized(self):
        p = self.originals('diacritic_accent_marks')
        self.assertIn('Polish, Welsh, and Turkish', p[0]); self.assertIn('usually to alter pronunciation', p[0])
        self.assertIn('acute accent (é), or with the grave accent (è).', p[1])
        self.assertIn('the Nordic letter “ø” is not simply an “o” with a diagonal bar added as a diacritic', p[2])
        self.assertIn('it would usually be based on the forms of the “o”', p[2])
        observations = self.g['source-text-quality-observations.jsonl']
        self.assertEqual([r['original_literal_occurrences'][0]['literal_original'] for r in observations], ['two— are', '“merçi”'])
        for r in observations:
            self.assertFalse(r['source_text_repaired']); text = self.body(Path(r['source_path']).parent.name)
            for item in r['original_literal_occurrences']:
                span = item['source_span']; self.assertEqual(text.encode()[span['utf8_byte_start']:span['utf8_byte_end']], item['literal_original'].encode())

    def test_preference_word_is_source_context_without_new_vote_profile_author_or_split(self):
        row = self.g['original-alternate-purpose-contexts.jsonl'][0]
        self.assertFalse(row['source_purpose_lead_or_list_item_promoted_to_standalone_paragraph_or_preference_vote'])
        self.assertFalse(row['source_family_or_variant_link_inferred_from_example'])
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0)
        self.assertEqual(self.m['new_font_profiles_or_original_guide_articles_or_modules'], 0)
        for term in self.terms.values():
            self.assertFalse(term['per_term_author_fields_present']); self.assertIsNone(term['official_train_test_split_original'])
        self.assertEqual(len(self.g['figure-source-associations.jsonl']), 10)
        self.assertTrue(all(r['source_caption_text_original'] is None and r['native_image_asset_bytes_available_or_checksum_verified'] is False for r in self.g['figure-source-associations.jsonl']))

    def test_independent_auditor_rejects_item_reorder_and_preference_vote_promotion(self):
        real = auditor.frozen
        for kind in ('order', 'vote'):
            def altered(path):
                m, g = real(path)
                if path.resolve() == (self.output/'manifest.json').resolve():
                    g = copy.deepcopy(g); row = g['original-alternate-purpose-contexts.jsonl'][0]
                    if kind == 'order': row['source_items_original_in_order'].reverse()
                    else: row['source_purpose_lead_or_list_item_promoted_to_standalone_paragraph_or_preference_vote'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=altered):
                with self.assertRaises(AssertionError): auditor.validate(self.output)

    def test_complete_body_bytes_include_post_list_figure_positions_no_leading_counter_LF_and_all_source_gaps(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}
        terms = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = terms[context['source_glossary_term_ref']['record_id']]; text = self.body(term); pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; row = rows[(Path(rr['path']).name, rr['record_id'])]
                self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
                p = row.get('source_span', row.get('source_figure_span')); pieces.append((p['unicode_start'], text[p['unicode_start']:p['unicode_end']]))
            pieces.extend((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']) for gap in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(value for _, value in sorted(pieces)).encode(), text.encode())
            if term == 'alternates': self.assertEqual([b['source_block_kind'] for b in context['source_block_refs_in_original_order']], ['complete_original_author_prose', 'complete_original_alternate_purpose_lead_and_ordered_list', 'inert_source_figure_alt_and_caption', 'complete_original_author_prose'])
            if term == 'counter': self.assertTrue(text.startswith('A counter,'))


if __name__ == '__main__':
    unittest.main()
