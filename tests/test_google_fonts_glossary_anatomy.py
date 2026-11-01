"""Exact reuse and concept/quote boundaries in original type-anatomy sources."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AnatomyKnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-009-plan.json').read_bytes())
        cls.qualification = json.loads((ROOT / cls.plan['source_scope_qualification']).read_bytes())
        cls.cache = ROOT / cls.plan['cache']
        cls.output = ROOT / cls.plan['output']
        cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.groups = {entry['path']: [json.loads(line) for line in (cls.output / entry['path']).read_bytes().splitlines()]
                      for entry in cls.manifest['outputs']}
        cls.terms = {row['term_id_original']: row for row in cls.groups['source-glossary-terms.jsonl']}
        cls.samples = {row['sample_id']: row for row in cls.groups['original-knowledge.jsonl']}

    def body(self, term):
        source = self.plan['sources'][self.terms[term]['source_body_path']]
        return (self.cache / source['git_blob_sha']).read_bytes().decode()

    def occurrences(self, term):
        return [row for row in self.groups['knowledge-occurrences.jsonl'] if row['source_path'] == self.terms[term]['source_body_path']]

    def sample(self, occurrence):
        return self.samples[occurrence['original_knowledge_ref']['record_id']]

    def test_identical_complete_last_paragraph_has_one_sample_and_two_distinct_sources(self):
        glyph, character = self.occurrences('glyph')[-1], self.occurrences('character')[-1]
        self.assertEqual(glyph['original_knowledge_ref'], character['original_knowledge_ref'])
        self.assertNotEqual(glyph['sample_id'], character['sample_id'])
        self.assertNotEqual(glyph['source_file_sha256'], character['source_file_sha256'])
        self.assertNotEqual(glyph['source_glossary_term_ref'], character['source_glossary_term_ref'])
        self.assertNotEqual(glyph['source_span'], character['source_span'])
        text = self.sample(glyph)['decoded_source_text_original']
        self.assertTrue(text.startswith('And, even for scenarios where a single character relates to a single glyph'))
        for term, occurrence in [('glyph', glyph), ('character', character)]:
            p = occurrence['source_span']; raw = self.body(term).encode()
            self.assertEqual(raw[p['utf8_byte_start']:p['utf8_byte_end']], text.encode())
            self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), p['exact_source_sha256'])
        self.assertEqual(len(self.groups['original-knowledge.jsonl']), 11)
        self.assertEqual(len(self.groups['knowledge-occurrences.jsonl']), 12)

    def test_similar_conditional_glyph_character_paragraphs_remain_distinct(self):
        glyph, character = self.occurrences('glyph')[-2], self.occurrences('character')[-2]
        a, b = self.sample(glyph)['decoded_source_text_original'], self.sample(character)['decoded_source_text_original']
        self.assertTrue(a.startswith('While “glyph“ and “character” are sometimes interchangeable'))
        self.assertTrue(b.startswith('While the two terms are sometimes interchangeable'))
        for original in (a, b):
            self.assertIn('a single character can have multiple glyphs', original)
            self.assertIn('a single glyph can represent multiple characters', original)
        self.assertNotEqual(glyph['original_knowledge_ref'], character['original_knowledge_ref'])

    def test_unicode_map_wording_and_canonical_term_ids_are_not_fuzzy_merged(self):
        glyph, character = self.occurrences('glyph')[0], self.occurrences('character')[1]
        self.assertIn('[Unicode](/glossary/unicode)', self.sample(glyph)['decoded_source_text_original'])
        self.assertIn('Unicode character map', self.sample(character)['decoded_source_text_original'])
        self.assertNotEqual(glyph['original_knowledge_ref'], character['original_knowledge_ref'])
        self.assertNotEqual(self.terms['glyph']['sample_id'], self.terms['character']['sample_id'])
        self.assertEqual(set(self.terms), {'glyph', 'character', 'letterform', 'stroke'})

    def test_original_quote_shapes_and_differing_figure_alts_remain_unrepaired(self):
        observation = self.groups['source-text-quality-observations.jsonl'][0]
        self.assertEqual([row['literal_original'] for row in observation['original_literal_occurrences']], ['“glyph“', '“character."'])
        self.assertIs(observation['source_text_repaired'], False)
        self.assertIsNone(observation['suggested_text_replacement'])
        body = self.body('glyph')
        for item in observation['original_literal_occurrences']:
            p = item['source_span']
            self.assertEqual(body[p['unicode_start']:p['unicode_end']], item['literal_original'])
            self.assertEqual(body.encode()[p['utf8_byte_start']:p['utf8_byte_end']], item['literal_original'].encode())
        figures = {Path(row['source_path']).parent.name: row for row in self.groups['figure-source-associations.jsonl']}
        self.assertNotEqual(figures['glyph']['source_alt_text_original'], figures['character']['source_alt_text_original'])
        self.assertTrue(all(row['source_caption_text_original'] is None for row in figures.values()))
        self.assertNotIn('caption-font-metadata-reference-links.jsonl', self.groups)

    def test_original_lesson_link_is_inert_and_not_an_invented_metadata_relation(self):
        first = self.sample(self.occurrences('character')[0])['decoded_source_text_original']
        self.assertIn('[punctuation](/lesson/exploring_punctuation)', first)
        self.assertNotIn('/lessons/exploring_punctuation', first)
        relations = self.groups['term-existing-guide-relations.jsonl']
        self.assertEqual(len(relations), 8)
        self.assertNotIn('exploring_punctuation', {row['related_lesson_id_original'] for row in relations})
        why = [row for row in relations if row['related_lesson_id_original'] == 'why_care_about_typography']
        self.assertEqual(len(why), 2)
        self.assertNotEqual(why[0]['source_glossary_term_ref'], why[1]['source_glossary_term_ref'])
        self.assertEqual(why[0]['existing_original_guide_article_ref'], why[1]['existing_original_guide_article_ref'])

    def test_whole_term_context_restores_original_body_bytes_after_shared_sample_deduplication(self):
        terms_by_record = {row['sample_id']: row for row in self.terms.values()}
        records = {(name, row['sample_id']): row for name, rows in self.groups.items() for row in rows}
        for context in self.groups['term-training-contexts.jsonl']:
            term = terms_by_record[context['source_glossary_term_ref']['record_id']]['term_id_original']
            body = self.body(term); fragments = []
            for block in context['source_block_refs_in_original_order']:
                ref = block['source_record_ref']; row = records[(Path(ref['path']).name, ref['record_id'])]
                self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), ref['record_sha256'])
                p = row.get('source_span', row.get('source_figure_span'))
                fragments.append((p['unicode_start'], body[p['unicode_start']:p['unicode_end']]))
            for gap in context['original_whitespace_gap_contexts']:
                fragments.append((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']))
            self.assertEqual(''.join(value for _, value in sorted(fragments)), body)

    def test_source_author_absence_excerpts_and_original_qualifiers_are_preserved(self):
        for term in self.terms.values():
            self.assertIs(term['per_term_author_fields_present'], False)
            self.assertIsNone(term['official_train_test_split_original'])
            self.assertEqual(sum(field['source_field_original'] == 'excerpt' for field in term['source_fields_original_in_order']), 1)
        stroke = self.sample(self.occurrences('stroke')[0])['decoded_source_text_original']
        self.assertIn('more metaphorical when talking about', stroke)
        self.assertTrue(all(row['universal_aesthetic_or_independently_measured_truth'] is False for row in self.samples.values()))

    def test_old_complete_optical_comparison_and_native_reference_outputs_remain_frozen(self):
        parents = self.plan['prior_original_glossary_manifests']
        self.assertEqual(len(parents), 8)
        optical = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-008/manifest.json'
        self.assertEqual(hashlib.sha256(optical.read_bytes()).hexdigest(), parents[str(optical.relative_to(ROOT))])
        old = json.loads(optical.read_bytes())
        comparison = next(entry for entry in old['outputs'] if entry['path'] == 'original-optical-comparison-contexts.jsonl')
        self.assertEqual(hashlib.sha256((optical.parent / comparison['path']).read_bytes()).hexdigest(), comparison['sha256'])
        for path, expected in {self.plan['frozen_native_link_association_manifest']: self.plan['frozen_native_link_association_manifest_sha256'], **self.plan['frozen_native_target_resolution_manifests']}.items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected)
            manifest = json.loads((ROOT / path).read_bytes())
            for entry in manifest['outputs']:
                self.assertEqual(hashlib.sha256((ROOT / path).parent.joinpath(entry['path']).read_bytes()).hexdigest(), entry['sha256'])
        self.assertEqual(len(self.plan['frozen_native_target_resolution_manifests']), 3)
        self.assertNotIn('original-optical-comparison-contexts.jsonl', self.groups)
        self.assertFalse(self.manifest['raw_material_counters_advanced'])
        self.assertEqual(self.manifest['new_native_font_or_image_originals'], 0)
        self.assertEqual(self.manifest['model_training'], 'not_performed')


if __name__ == '__main__':
    unittest.main()
