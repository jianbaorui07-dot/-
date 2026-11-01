"""Complete example/pointer and original text-flow knowledge boundaries."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_text_flow_source import checked_body_parts, checked_examples, checked_pointer
from validate_google_fonts_glossary_text_flow_source import body_parts, examples_from_lines, pointer_from_lines


class TextFlowKnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-010-plan.json').read_bytes())
        cls.qualification = json.loads((ROOT / cls.plan['source_scope_qualification']).read_bytes())
        cls.examples = cls.qualification['source_complete_hyphenation_example_contexts']
        cls.pointers = cls.qualification['source_inert_external_resource_pointer_contexts']
        cls.output = ROOT / cls.plan['output']
        cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.groups = {entry['path']: [json.loads(line) for line in (cls.output / entry['path']).read_bytes().splitlines()]
                      for entry in cls.manifest['outputs']}
        cls.terms = {row['term_id_original']: row for row in cls.groups['source-glossary-terms.jsonl']}

    def body(self, term):
        receipt = self.plan['sources'][self.terms[term]['source_body_path']]
        return (ROOT / self.plan['cache'] / receipt['git_blob_sha']).read_bytes().decode()

    def test_whole_original_examples_preserve_lead_qualification_fence_and_absent_language(self):
        text = self.body('hyphenation')
        self.assertEqual(checked_examples(text, self.examples), examples_from_lines(text, self.examples))
        self.assertEqual([row['source_example_text_original'] for row in self.examples], ['Is this a dog-friendly park?', 'Sister-in-law'])
        self.assertIn('Generally, they can be used', self.examples[0]['source_lead_original'])
        for row in self.examples:
            self.assertIsNone(row['source_language_label_original'])
            self.assertEqual(row['original_source_markup'], row['source_lead_original'] + row['source_lead_example_gap_original'] + row['source_example_fence_original_markup'])
            self.assertEqual(row['source_example_fence_original_markup'], '```\n' + row['source_example_text_original'] + '\n```')
            p = row['source_span']
            self.assertEqual(text.encode()[p['utf8_byte_start']:p['utf8_byte_end']], row['original_source_markup'].encode())
        self.assertGreater(self.examples[1]['source_span']['utf8_byte_start'], self.examples[1]['source_span']['unicode_start'])

    def test_partial_relabelled_reordered_or_rewritten_example_qualifications_are_rejected(self):
        variants = []
        x = copy.deepcopy(self.examples); x[0]['original_source_markup'] = x[0]['source_example_fence_original_markup']; variants.append(x)
        x = copy.deepcopy(self.examples); x[0]['source_lead_original'] = x[0]['source_lead_original'].replace('Generally, ', ''); variants.append(x)
        x = copy.deepcopy(self.examples); x[0]['source_language_label_original'] = 'text'; variants.append(x)
        x = copy.deepcopy(self.examples); x[0]['source_example_text_original'] = 'Is this a dog friendly park?'; variants.append(x)
        x = copy.deepcopy(self.examples); x[0]['source_span']['utf8_byte_end'] -= 1; variants.append(x)
        x = copy.deepcopy(self.examples); x[1]['source_unlabelled_fence_executed_or_relabelled'] = True; variants.append(x)
        variants.append(list(reversed(copy.deepcopy(self.examples))))
        for variant in variants:
            for parser in (checked_examples, examples_from_lines):
                with self.subTest(parser=parser.__name__, variant=variant):
                    with self.assertRaises((ValueError, AssertionError)):
                        parser(self.body('hyphenation'), variant)

    def test_unqualified_or_incomplete_paired_boundaries_cannot_become_standalone_prose(self):
        for parser in (checked_body_parts, body_parts):
            for examples, pointers in [([], []), (self.examples[:1], self.pointers), (self.examples, []), ([], self.pointers)]:
                with self.subTest(parser=parser.__name__, examples=len(examples), pointers=len(pointers)):
                    with self.assertRaises((ValueError, AssertionError)):
                        parser(self.body('hyphenation'), examples, pointers)
        for changed in (self.body('hyphenation').replace('```\nIs this', '```css\nIs this'),
                        self.body('hyphenation').replace('Generally, they can be used', 'They can be used')):
            for parser in (checked_body_parts, body_parts):
                with self.assertRaises((ValueError, AssertionError)):
                    parser(changed, self.examples, self.pointers)

    def test_complete_resource_pointer_keeps_exact_inert_url_and_cannot_infer_external_rights(self):
        text = self.body('hyphenation'); pointer = self.pointers[0]
        self.assertEqual(checked_pointer(text, pointer), pointer_from_lines(text, pointer))
        self.assertEqual(pointer['source_external_resource_URL_original'], 'https://material.io/design/communication/writing.html')
        for key, value in [('original_source_markup', 'Check out the Material IO Guidelines.'),
                           ('source_external_resource_URL_original', 'https://m3.material.io/'),
                           ('external_source_downloaded_embedded_or_license_inferred', True),
                           ('source_resource_instructions_executed', True)]:
            changed = copy.deepcopy(pointer); changed[key] = value
            for parser in (checked_pointer, pointer_from_lines):
                with self.assertRaises((ValueError, AssertionError)):
                    parser(text, changed)
        delivered = self.groups['inert-external-resource-pointer-contexts.jsonl'][0]
        self.assertFalse(delivered['source_resource_pointer_promoted_to_knowledge_target'])

    def test_ten_standalone_paragraphs_exclude_dependent_leads_examples_and_resource_pointer(self):
        actual = [row['decoded_source_text_original'] for row in self.groups['original-knowledge.jsonl']]
        source = []
        for term in self.terms:
            examples = self.examples if term == 'hyphenation' else []
            pointers = self.pointers if term == 'hyphenation' else []
            prose, headings, _, resources = checked_body_parts(self.body(term), examples, pointers)
            independent, _ = body_parts(self.body(term), examples, pointers)
            self.assertFalse(headings or resources)
            self.assertEqual([(row['decoded_source_text_original'], row['source_span']) for row in prose], independent)
            source.extend(row['decoded_source_text_original'] for row in prose)
        self.assertEqual(source, actual)
        self.assertEqual(len(actual), 10)
        for row in self.examples:
            self.assertNotIn(row['source_lead_original'], actual)
            self.assertNotIn(row['source_example_text_original'], actual)
        self.assertNotIn(self.pointers[0]['original_source_markup'], actual)
        self.assertEqual(len(self.groups['original-hyphenation-example-contexts.jsonl']), 2)

    def test_original_wording_rag_final_space_and_attributed_normative_statement_are_preserved(self):
        originals = [row['decoded_source_text_original'] for row in self.groups['original-knowledge.jsonl']]
        self.assertTrue(any('aligned to both and left and right margins' in original for original in originals))
        rag = next(original for original in originals if original.startswith('The rag refers to'))
        self.assertTrue(rag.endswith(' '))
        self.assertEqual(rag, self.body('rag').split('\n\n')[0])
        self.assertTrue(any(original.startswith('There is no situation in which using a double hyphen is acceptable.') for original in originals))
        self.assertTrue(all(row['universal_aesthetic_or_independently_measured_truth'] is False and row['source_instructions_executed'] is False for row in self.groups['original-knowledge.jsonl']))
        self.assertEqual(len(self.groups['source-text-quality-observations.jsonl']), 2)
        for row in self.groups['source-text-quality-observations.jsonl']:
            body = self.body(Path(row['source_path']).parent.name)
            self.assertFalse(row['source_text_repaired'])
            for occurrence in row['original_literal_occurrences']:
                p = occurrence['source_span']
                self.assertEqual(body.encode()[p['utf8_byte_start']:p['utf8_byte_end']], occurrence['literal_original'].encode())

    def test_alternative_orphan_meanings_original_baseline_units_and_metadata_relations_remain_distinct(self):
        originals = [row['decoded_source_text_original'] for row in self.groups['original-knowledge.jsonl']]
        self.assertTrue(any('An orphan is a single word (or syllable)' in original for original in originals))
        self.assertTrue(any(original.startswith('Additionally, an orphan can refer to the first line') for original in originals))
        self.assertTrue(any('a 16 pixel baseline grid means there’s a baseline every 16 vertical pixels.' in original for original in originals))
        relations = self.groups['term-existing-guide-relations.jsonl']
        self.assertEqual((len(relations), len({row['related_lesson_id_original'] for row in relations})), (5, 4))
        repeated = [row for row in relations if row['related_lesson_id_original'] == 'avoiding_widows_orphans']
        self.assertEqual(len(repeated), 2)
        self.assertNotEqual(repeated[0]['source_glossary_term_ref'], repeated[1]['source_glossary_term_ref'])
        for term in self.terms.values():
            self.assertFalse(term['per_term_author_fields_present'])
            self.assertIsNone(term['official_train_test_split_original'])

    def test_two_descriptive_captions_are_source_context_without_font_or_visual_identity_links(self):
        figures = self.groups['figure-source-associations.jsonl']
        captions = [row['source_caption_text_original'] for row in figures if row['source_caption_text_original'] is not None]
        self.assertEqual(len(captions), 2)
        self.assertTrue(any('“Cutting-edge” is connected with a hyphen' in caption for caption in captions))
        self.assertTrue(any('On the right, both examples are corrected.' in caption for caption in captions))
        self.assertTrue(all(row['native_image_asset_bytes_available_or_checksum_verified'] is False for row in figures))
        self.assertNotIn('caption-font-metadata-reference-links.jsonl', self.groups)

    def test_full_body_reconstruction_preserves_examples_pointer_order_and_utf8_bytes(self):
        terms = {row['sample_id']: term for term, row in self.terms.items()}
        records = {(name, row['sample_id']): row for name, rows in self.groups.items() for row in rows}
        for context in self.groups['term-training-contexts.jsonl']:
            term = terms[context['source_glossary_term_ref']['record_id']]; body = self.body(term); pieces = []; kinds = []
            for block in context['source_block_refs_in_original_order']:
                reference = block['source_record_ref']; row = records[(Path(reference['path']).name, reference['record_id'])]
                self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), reference['record_sha256'])
                p = row.get('source_span', row.get('source_figure_span'))
                pieces.append((p['unicode_start'], body[p['unicode_start']:p['unicode_end']]))
                kinds.append(block['source_block_kind'])
            pieces.extend((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']) for gap in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(original for _, original in sorted(pieces)).encode(), body.encode())
            if term == 'hyphenation':
                self.assertEqual(kinds, ['complete_original_author_prose', 'inert_source_figure_alt_and_caption', 'complete_original_author_prose',
                                         'complete_original_hyphenation_lead_and_example', 'complete_original_hyphenation_lead_and_example',
                                         'complete_original_author_prose', 'complete_inert_original_external_resource_pointer'])

    def test_historical_parents_complete_optical_context_and_four_native_overlays_remain_frozen(self):
        for path, expected in {**self.plan['prior_original_glossary_manifests'],
                               self.plan['frozen_native_link_association_manifest']: self.plan['frozen_native_link_association_manifest_sha256'],
                               **self.plan['frozen_native_target_resolution_manifests']}.items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), expected)
            manifest = json.loads((ROOT / path).read_bytes())
            for entry in manifest['outputs']:
                self.assertEqual(hashlib.sha256((ROOT / path).parent.joinpath(entry['path']).read_bytes()).hexdigest(), entry['sha256'])
        self.assertEqual(len(self.plan['prior_original_glossary_manifests']), 9)
        self.assertEqual(len(self.plan['frozen_native_target_resolution_manifests']), 4)
        self.assertEqual(self.manifest['counts']['frozen_separate_native_target_resolution_edges'], 49)
        self.assertNotIn('original-optical-comparison-contexts.jsonl', self.groups)
        self.assertEqual(self.manifest['new_native_font_or_image_originals'], 0)
        self.assertFalse(self.manifest['raw_material_counters_advanced'])
        self.assertEqual(self.manifest['model_training'], 'not_performed')


if __name__ == '__main__':
    unittest.main()
