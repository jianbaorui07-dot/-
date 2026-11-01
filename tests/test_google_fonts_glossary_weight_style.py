"""Source meanings, complete clarification paragraphs and inert font examples."""
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from google_fonts_glossary_increment_source import checked_body_parts, checked_wording_observation
from validate_google_fonts_glossary_increment_source import body_parts


class OriginalWeightStyleKnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-glossary-013-plan.json').read_bytes())
        cls.q = json.loads((ROOT/cls.p['source_scope_qualification']).read_bytes())
        cls.output = ROOT/cls.p['output']; cls.m = json.loads((cls.output/'manifest.json').read_bytes())
        cls.g = {entry['path']: [json.loads(line) for line in (cls.output/entry['path']).read_bytes().splitlines()] for entry in cls.m['outputs']}
        cls.terms = {row['term_id_original']: row for row in cls.g['source-glossary-terms.jsonl']}

    def body(self, term):
        r = self.p['sources'][self.terms[term]['source_body_path']]
        return (ROOT/self.p['cache']/r['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        terms = self.terms[term]['sample_id']; ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == terms]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == key) for key in ids]

    def test_eleven_complete_source_paragraphs_have_independent_boundaries_without_fuzzy_reuse(self):
        source = []
        for term in self.terms:
            p, heads, _, resources = checked_body_parts(self.body(term), [])
            independent, _ = body_parts(self.body(term), [])
            self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            self.assertFalse(heads or resources); source.extend(text for text, _ in independent)
        self.assertEqual(source, [r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl']])
        self.assertEqual((len(source), len(self.g['knowledge-occurrences.jsonl'])), (11, 11))
        self.assertEqual(len({hashlib.sha256(text.encode()).hexdigest() for text in source}), 11)

    def test_Regular_weight_style_and_width_meanings_and_all_three_clarification_lines_stay_complete(self):
        paragraphs = self.originals('regular_upright')
        self.assertEqual(len(paragraphs), 3)
        self.assertIn('usually assigned the `font-weight` value of 400 in CSS', paragraphs[0])
        self.assertIn('or the regular/upright/roman', paragraphs[0])
        self.assertTrue(paragraphs[1].startswith('When referring to this style it’s usually best to add clarity,'))
        self.assertEqual(paragraphs[1].count('\n'), 2)
        self.assertIn('“regular roman”, “regular italic” or “regular upright”.\nNote that in CSS,', paragraphs[1])
        self.assertTrue(paragraphs[1].endswith('`font-style: normal;`.'))
        self.assertIn('might also casually refer to type’s [width]', paragraphs[2])
        self.assertIn('although this is less often named explicitly', paragraphs[2])

    def test_Bold_source_700_and_relative_designer_discretion_are_prose_not_observed_native_parameters(self):
        paragraphs = self.originals('bold')
        self.assertIn('Bold is commonly used for emphasis.', paragraphs[0])
        self.assertIn('(usually Regular, but possibly Medium)', paragraphs[1])
        self.assertIn('is arbitrary, and down to the discretion', paragraphs[1])
        self.assertIn('in CSS, Bold has the `font-weight` value of 700.', paragraphs[1])
        self.assertEqual(self.m['new_native_font_or_image_originals'], 0)
        self.assertNotIn('family-profiles.jsonl', self.g)

    def test_Italic_oblique_and_faux_conditions_normative_wording_and_quote_shape_are_original(self):
        paragraphs = self.originals('italic')
        self.assertIn("that's almost always slanted", paragraphs[0])
        self.assertTrue(paragraphs[1].startswith('Unlike [obliques]'))
        self.assertIn('italics have a different structure informed by cursive handwriting', paragraphs[1])
        self.assertTrue(paragraphs[2].startswith('When true italics (or true obliques) are not available, software may render'))
        self.assertIn('[“faux“ italics]', paragraphs[2])
        self.assertTrue(paragraphs[2].endswith('should always be avoided.'))
        observation = self.q['source_text_quality_observations'][0]
        self.assertEqual(checked_wording_observation(self.body('italic'), observation), observation)
        p = observation['original_literal_occurrences'][0]['source_span']
        self.assertEqual(self.body('italic').encode()[p['utf8_byte_start']:p['utf8_byte_end']], '“faux“'.encode())
        self.assertFalse(observation['source_text_repaired'])
        self.assertTrue(all(r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))

    def test_family_groupings_and_all_nineteen_specimen_query_examples_stay_inert_source_prose(self):
        paragraphs = self.originals('superfamily')
        self.assertIn('share the same underlying structure to their design', paragraphs[0])
        self.assertIn('When the variants are more plentiful, especially when', paragraphs[1])
        self.assertTrue(paragraphs[1].endswith('Variable fonts make it possible to deploy an entire superfamily as a single font file.'))
        examples = '\n'.join(self.originals('italic') + paragraphs)
        urls = re.findall(r'\]\((https://fonts\.google\.com/[^)]+)\)', examples)
        self.assertEqual(len(urls), 19)
        self.assertIn('https://fonts.google.com/specimen/Source+Serif+4?sort=date&category=Serif', urls)
        self.assertIn('https://fonts.google.com/specimen/Source+Serif+4', urls)
        self.assertIn('https://fonts.google.com/?query=roboto', urls)
        self.assertIn('https://fonts.google.com/specimen/Roboto+Serif', urls)
        self.assertNotIn('caption-font-metadata-reference-links.jsonl', self.g)
        self.assertNotIn('mention-profile-reference-links.jsonl', self.g)
        self.assertEqual(self.m['new_font_profiles_or_original_guide_articles_or_modules'], 0)

    def test_metadata_excerpts_absences_and_exact_existing_guide_relationships_remain_separate(self):
        def excerpt(term): return next(r['decoded_value_original'] for r in self.terms[term]['source_fields_original_in_order'] if r['source_field_original'] == 'excerpt')
        self.assertIn('Roman style.', excerpt('italic'))
        self.assertIn('[upright](/glossary/regular_upright) style.', self.originals('italic')[0])
        self.assertNotIn('normal width', excerpt('regular_upright'))
        relations = self.g['term-existing-guide-relations.jsonl']
        self.assertEqual((len(relations), len({r['related_lesson_id_original'] for r in relations})), (7, 4))
        self.assertEqual(sum(r['related_lesson_id_original'] == 'introducing_weights_styles' for r in relations), 3)
        for term in self.terms.values():
            self.assertFalse(term['per_term_author_fields_present']); self.assertIsNone(term['official_train_test_split_original'])

    def test_four_descriptive_figure_alts_are_not_native_font_or_visual_identity(self):
        figures = self.g['figure-source-associations.jsonl']
        self.assertEqual(len(figures), 4)
        self.assertTrue(all(r['source_caption_text_original'] is None for r in figures))
        self.assertTrue(any('Source Sans, Source Serif, and Source Code' in r['source_alt_text_original'] for r in figures))
        self.assertTrue(all(r['native_image_asset_bytes_available_or_checksum_verified'] is r['source_alt_caption_independently_visually_verified'] is False for r in figures))

    def test_full_body_bytes_preserve_internal_linebreaks_original_order_gaps_and_record_hashes(self):
        records = {(name, row['sample_id']): row for name, rows in self.g.items() for row in rows}
        terms = {row['sample_id']: term for term, row in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            text = self.body(terms[context['source_glossary_term_ref']['record_id']]); pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; row = records[(Path(rr['path']).name, rr['record_id'])]
                self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
                p = row.get('source_span', row.get('source_figure_span')); pieces.append((p['unicode_start'], text[p['unicode_start']:p['unicode_end']]))
            pieces.extend((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']) for gap in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(value for _, value in sorted(pieces)).encode(), text.encode())


if __name__ == '__main__':
    unittest.main()
