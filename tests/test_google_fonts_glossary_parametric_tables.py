"""Complete API/table attribution, exact repeated prose and inert source boundaries."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from google_fonts_glossary_parametric_tables_source import checked_table, checked_pointer, checked_body_parts
from validate_google_fonts_glossary_parametric_tables_source import original_table, original_pointer, body_parts
import validate_google_fonts_glossary_parametric_tables as auditor


class ParametricOriginalKnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-glossary-012-plan.json').read_bytes())
        cls.q = json.loads((ROOT/cls.p['source_scope_qualification']).read_bytes())
        cls.output = ROOT/cls.p['output']; cls.m = json.loads((cls.output/'manifest.json').read_bytes())
        cls.g = {entry['path']: [json.loads(line) for line in (cls.output/entry['path']).read_bytes().splitlines()] for entry in cls.m['outputs']}
        cls.tables = cls.q['source_complete_API_axis_table_contexts']; cls.pointers = cls.q['source_complete_inert_internal_resource_pointer_contexts']
        cls.terms = {row['term_id_original']: row for row in cls.g['source-glossary-terms.jsonl']}

    def body(self, term):
        r = self.p['sources'][self.terms[term]['source_body_path']]
        return (ROOT/self.p['cache']/r['git_blob_sha']).read_bytes().decode()

    def test_whole_tables_preserve_API_attribution_all_four_columns_source_signs_strings_and_cell_whitespace(self):
        for table, default in zip(self.tables, ['88', '116']):
            text = self.body(table['term_id_original'])
            self.assertEqual(checked_table(text, table), original_table(text, table))
            self.assertEqual(table['source_data_values_original'], [default, '-1000', '2000', '0'])
            self.assertTrue(all(isinstance(value, str) for value in table['source_data_values_original']))
            self.assertEqual(table['source_header_columns_original'], ['Default:', 'Min:', 'Max:', 'Step:'])
            self.assertEqual(table['original_source_markup'], table['source_lead_original']+table['source_lead_table_gap_original']+table['source_table_original_markup'])
            for row in table['source_rows_original_in_order']:
                rebuilt = '|'+ '|'.join(cell['source_cell_lexeme_original'] for cell in row['source_cells_original_in_order'])+'|\n'
                self.assertEqual(rebuilt, row['source_row_lexeme_original'])
                for cell in row['source_cells_original_in_order']:
                    p = cell['source_cell_span']; self.assertEqual(text.encode()[p['utf8_byte_start']:p['utf8_byte_end']], cell['source_cell_lexeme_original'].encode())

    def test_partial_lead_reordered_header_changed_values_or_native_parameter_claims_are_rejected(self):
        variants = []
        for key, value in [('original_source_markup', self.tables[0]['source_table_original_markup']), ('source_lead_original', 'The axis defaults are:'),
                           ('source_data_values_original', [88, -1000, 2000, 0]), ('source_values_units_or_qualifications_rewritten_or_native_defaults_inferred', True),
                           ('source_API_URL_CSS_font_controls_or_table_data_executed', True)]:
            row = copy.deepcopy(self.tables[0]); row[key] = value; variants.append(row)
        row = copy.deepcopy(self.tables[0]); row['source_header_columns_original'].reverse(); variants.append(row)
        row = copy.deepcopy(self.tables[0]); row['source_rows_original_in_order'][2]['source_cells_original_in_order'][1]['source_cell_lexeme_original'] = ' 1000 '; variants.append(row)
        row = copy.deepcopy(self.tables[0]); row['source_table_span']['utf8_byte_end'] -= 1; variants.append(row)
        for row in variants:
            for parser in (checked_table, original_table):
                with self.subTest(parser=parser.__name__, row=row):
                    with self.assertRaises((AssertionError, ValueError)):
                        parser(self.body('xopq_axis'), row)
        for source in (self.body('xopq_axis').replace('| Default: | Min:', '| Min: | Default:'),
                       self.body('xopq_axis').replace('| -1000 |', '| 1000 |'), self.body('xopq_axis').replace('| 88 |', '| 116 |')):
            for parser in (checked_table, original_table):
                with self.assertRaises((AssertionError, ValueError)):
                    parser(source, self.tables[0])

    def test_unqualified_tables_and_pointer_cannot_become_standalone_prose(self):
        for parser in (checked_body_parts, body_parts):
            for term in ('xopq_axis', 'yopq_axis', 'parametric_axis'):
                with self.subTest(parser=parser.__name__, term=term):
                    with self.assertRaises((AssertionError, ValueError)):
                        parser(self.body(term), [], [])

    def test_complete_pointer_stays_outside_knowledge_targets_and_does_not_invent_a_guide_relation(self):
        pointer = self.pointers[0]; text = self.body('parametric_axis')
        self.assertEqual(checked_pointer(text, pointer), original_pointer(text, pointer))
        for key, value in [('source_resource_URL_original', '/lesson/new_guide'), ('source_resource_pointer_promoted_to_standalone_knowledge_or_new_guide', True),
                           ('source_resource_instructions_executed_or_URL_navigated', True), ('original_source_markup', 'Introducing parametric axes.')]:
            altered = copy.deepcopy(pointer); altered[key] = value
            for parser in (checked_pointer, original_pointer):
                with self.assertRaises((AssertionError, ValueError)):
                    parser(text, altered)
        self.assertNotIn(pointer['original_source_markup'], [row['decoded_source_text_original'] for row in self.g['original-knowledge.jsonl']])
        relations = self.g['term-existing-guide-relations.jsonl']
        self.assertEqual((len(relations), len({row['related_lesson_id_original'] for row in relations})), (7, 3))
        self.assertFalse(self.g['inert-internal-resource-pointer-contexts.jsonl'][0]['source_pointer_promoted_to_original_knowledge_or_new_guide'])

    def test_exact_shared_complete_CSS_prose_keeps_two_body_hashes_and_distinct_native_contexts(self):
        occurrences = self.g['knowledge-occurrences.jsonl']; shared = self.q['exact_in_batch_prose_reuse_occurrences'][0]
        first = shared['canonical_first_source']
        a = next(row for row in occurrences if row['source_path'] == first['source_body_path'] and row['source_span'] == first['source_span'])
        b = next(row for row in occurrences if row['source_path'] == shared['duplicate_source_body_path'] and row['source_span'] == shared['duplicate_source_span'])
        self.assertEqual(a['original_knowledge_ref'], b['original_knowledge_ref'])
        self.assertNotEqual(a['source_file_sha256'], b['source_file_sha256'])
        self.assertNotEqual(a['source_glossary_term_ref'], b['source_glossary_term_ref'])
        self.assertNotEqual(a['sample_id'], b['sample_id'])
        canonical = next(row for row in self.g['original-knowledge.jsonl'] if row['sample_id'] == a['original_knowledge_ref']['record_id'])
        self.assertTrue(canonical['decoded_source_text_original'].startswith('In line with the current CSS spec,'))
        self.assertIn('the lowercase axes have to appear first in the URL', canonical['decoded_source_text_original'])
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(occurrences)), (10, 11))
        intros = [row for row in self.g['original-knowledge.jsonl'] if row['decoded_source_text_original'].startswith('“Parametric ')]
        self.assertEqual(len(intros), 2)
        self.assertNotEqual(intros[0]['exact_text_sha256'], intros[1]['exact_text_sha256'])

    def test_original_grammar_and_YOPQ_label_code_mismatch_are_unrepaired_attributed_data(self):
        observations = self.g['source-text-quality-observations.jsonl']
        self.assertEqual([r['original_literal_occurrences'][0]['literal_original'] for r in observations], ['often be modified', 'Parametric Thin Stroke axis (`XOPQ`)'])
        for row in observations:
            self.assertFalse(row['source_text_repaired']); self.assertIsNone(row['suggested_text_replacement'])
            text = self.body(Path(row['source_path']).parent.name)
            for occurrence in row['original_literal_occurrences']:
                p = occurrence['source_span']; self.assertEqual(text.encode()[p['utf8_byte_start']:p['utf8_byte_end']], occurrence['literal_original'].encode())
        self.assertEqual(self.terms['xopq_axis']['source_term_name_original'], 'Parametric Thick Stroke axis (XOPQ)')
        self.assertTrue(all(row['source_instructions_executed'] is False and row['universal_aesthetic_or_independently_measured_truth'] is False for row in self.g['original-knowledge.jsonl']))

    def test_source_axis_concepts_and_qualifiers_remain_distinct_without_rendering_or_alias_inference(self):
        text = self.body('axis_in_type_design')
        self.assertIn('the axis usually refers to the direction', text)
        self.assertIn('don’t necessarily have a visible axis.', text)
        self.assertIn('Gerrit Noordzij’s theory', text)
        originals = [r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl']]
        self.assertTrue(any('found in some' in r and 'XOPQ' in r for r in originals))
        self.assertTrue(any('typically in the X dimension' in r and 'often the thick strokes are not perfectly aligned' in r for r in originals))
        self.assertTrue(any('usually perpendicular' in r for r in originals))
        self.assertNotIn('axis_in_variable_fonts', self.terms)
        for term in self.terms.values():
            self.assertFalse(term['per_term_author_fields_present']); self.assertIsNone(term['official_train_test_split_original'])
        self.assertTrue(all(r['source_caption_text_original'] is None and r['native_image_asset_bytes_available_or_checksum_verified'] is False for r in self.g['figure-source-associations.jsonl']))

    def test_independent_auditor_rejects_changed_table_cells_and_native_claim_promotion(self):
        real = auditor.frozen
        for field in ('source_rows_original_in_order', 'original_API_lead_or_table_cells_promoted_to_standalone_paragraphs_or_native_font_parameters'):
            def altered(path):
                m, g = real(path)
                if path.resolve() == (self.output/'manifest.json').resolve():
                    g = copy.deepcopy(g); row = g['original-API-axis-table-contexts.jsonl'][0]
                    if field == 'source_rows_original_in_order': row[field][2]['source_cells_original_in_order'][0]['source_cell_lexeme_original'] = ' 116 '
                    else: row[field] = True
                return m, g
            with self.subTest(field=field), patch.object(auditor, 'frozen', side_effect=altered):
                with self.assertRaises(AssertionError): auditor.validate(self.output)

    def test_full_body_source_order_gaps_table_leads_and_every_UTF8_byte_are_reconstructed(self):
        records = {(name, row['sample_id']): row for name, rows in self.g.items() for row in rows}
        terms = {row['sample_id']: term for term, row in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = terms[context['source_glossary_term_ref']['record_id']]; text = self.body(term); pieces = []
            for block in context['source_block_refs_in_original_order']:
                rr = block['source_record_ref']; row = records[(Path(rr['path']).name, rr['record_id'])]
                self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
                p = row.get('source_span', row.get('source_figure_span')); pieces.append((p['unicode_start'], text[p['unicode_start']:p['unicode_end']]))
            pieces.extend((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']) for gap in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(value for _, value in sorted(pieces)).encode(), text.encode())
            if term.endswith('opq_axis'):
                self.assertEqual(context['source_block_refs_in_original_order'][1]['source_block_kind'], 'complete_original_API_attribution_lead_and_axis_parameter_table')

    def test_standalone_parsers_exclude_both_API_leads_while_prior_context_and_caption_hashes_stay_frozen(self):
        source = []
        for term in self.terms:
            tables = [r for r in self.tables if r['term_id_original'] == term]; pointers = self.pointers if term == 'parametric_axis' else []
            a = checked_body_parts(self.body(term), tables, pointers); b = body_parts(self.body(term), tables, pointers)
            self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in a[0]], b[0]); source.extend(original for original, _ in b[0])
        self.assertEqual(len(source), 11)
        for table in self.tables: self.assertNotIn(table['source_lead_original'], source)
        fp = self.m['input_fingerprint']
        self.assertEqual(fp['exact_prior_complete_new_context_string_reuses'], [0, 0, 0])
        self.assertEqual(len(fp['prior_caption_font_metadata_manifests']), 2)
        for path, value in fp['prior_caption_font_metadata_manifests'].items(): self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(), value)


if __name__ == '__main__':
    unittest.main()
