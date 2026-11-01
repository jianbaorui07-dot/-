"""Exact axis source reuse, CSS/comment isolation and metadata/illustration boundaries."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_axis_controls_source import checked_body_parts, API_SCOPE, CSS_SCOPE, COMMENT_SCOPE, PAIR_SCOPE
from validate_google_fonts_glossary_axis_controls_source import body_parts
from google_fonts_glossary_axis_caption_targets import caption_targets
from validate_google_fonts_glossary_axis_caption_targets import caption_targets as independent_targets
import validate_google_fonts_glossary_axis_controls as auditor


class AxisControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-026'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}
        cls.contexts = cls.g['original-axis-control-contexts.jsonl']
        cls.apis = {r['term_id_original']: r for r in cls.contexts if r['scope'] == API_SCOPE}

    def body(self, term):
        path = self.terms[term]['source_body_path']
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        refs = [r['original_knowledge_ref'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        result = []
        for ref in refs:
            rows = [json.loads(l) for l in (ROOT / ref['path']).read_text().splitlines()]
            result.append(next(r['decoded_source_text_original'] for r in rows if r['sample_id'] == ref['record_id']))
        return result

    def test_twenty_one_new_samples_twenty_eight_occurrences_keep_prior_and_inbatch_case_boilerplate_reuse(self):
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl'])), (21, 28))
        self.assertEqual(len(self.q['exact_prior_prose_reuse_occurrences']), 5)
        self.assertEqual(len(self.q['exact_in_batch_prose_reuse_occurrences']), 2)
        self.assertIn('`wdth` in CSS', self.originals('width_axis')[0])
        self.assertIn('referenced in UPPERCASE', self.originals('width_axis')[-1])
        self.assertIn('referenced in lowercase', self.originals('optical_size_axis')[-1])
        self.assertEqual(self.originals('optical_size_axis')[-1], self.originals('italic_axis')[-1])
        self.assertNotEqual(self.terms['optical_size_axis']['sample_id'], self.terms['italic_axis']['sample_id'])

    def test_eight_API_snapshots_keep_all_thirty_two_numeric_literals_signs_decimals_and_raw_cells(self):
        expected = {'width_axis': ['100', '25', '200', '0.1'], 'optical_size_axis': ['14', '6', '144', '0.1'],
                    'grade_axis': ['0', '-1000', '1000', '1'], 'italic_axis': ['0', '0', '1', '0.1'],
                    'slant_axis': ['0', '-90', '90', '1'], 'monospace_axis': ['0', '0', '1', '0.01'],
                    'fill_axis': ['0', '0', '1', '0.01'], 'contrast_axis': ['0', '-100', '100', '1']}
        self.assertEqual(len(self.apis), 8)
        self.assertEqual(sum(r['source_data_cell_count'] for r in self.apis.values()), 32)
        for term, r in self.apis.items():
            self.assertEqual(r['source_data_values_original'], expected[term])
            self.assertEqual(r['source_header_columns_original'], ['Default:', 'Min:', 'Max:', 'Step:'])
            self.assertFalse(r['source_values_units_or_qualifications_rewritten_or_native_defaults_inferred'])
            for row in r['source_rows_original_in_order']:
                for cell in row['source_cells_original_in_order']:
                    t = self.body(term); s = cell['source_cell_span']
                    self.assertEqual(t[s['unicode_start']:s['unicode_end']], cell['source_cell_lexeme_original'])
                    self.assertEqual(t.encode()[s['utf8_byte_start']:s['utf8_byte_end']], cell['source_cell_lexeme_original'].encode())

    def test_MONO_FILL_share_only_complete_API_text_and_keep_distinct_native_term_body_span_and_reference_hash(self):
        a, b = self.apis['monospace_axis'], self.apis['fill_axis']
        self.assertEqual(a['original_source_markup'], b['original_source_markup'])
        self.assertEqual(a['exact_context_markup_sha256'], b['exact_context_markup_sha256'])
        self.assertIsNone(a['exact_prior_or_in_batch_API_context_markup_ref'])
        rr = b['exact_prior_or_in_batch_API_context_markup_ref']
        self.assertEqual(rr['record_id'], a['sample_id'])
        self.assertEqual(rr['record_sha256'], hashlib.sha256(json.dumps(a, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest())
        self.assertNotEqual(a['source_glossary_term_ref'], b['source_glossary_term_ref'])
        self.assertNotEqual(a['source_file_sha256'], b['source_file_sha256'])
        self.assertFalse(b['different_native_axes_or_parameter_semantics_merged'])
        self.assertEqual((self.m['counts']['new_unique_complete_API_lead_table_markup_strings'], self.m['counts']['exact_prior_or_in_batch_API_context_markup_reuse_occurrences']), (7, 1))

    def test_three_whole_CSS_lead_fences_preserve_width_percentages_optical_units_and_curly_inline_source_command(self):
        css = [r for r in self.contexts if r['scope'] == CSS_SCOPE]
        self.assertEqual(len(css), 3)
        width = next(r for r in css if r['term_id_original'] == 'width_axis')
        self.assertIn('never literally “stretched”', width['source_lead_original'])
        self.assertIn('font-stretch: 50%;', width['source_fence_original_markup'])
        self.assertIn('font-stretch: 193%;', width['source_fence_original_markup'])
        optical = [r for r in css if r['term_id_original'] == 'optical_size_axis']
        self.assertIn('1/72nd of an inch', optical[0]['source_lead_original'])
        self.assertIn('CSS `px`', optical[0]['source_lead_original'])
        self.assertIn('all modern browsers', optical[0]['source_lead_original'])
        self.assertIn("'opsz' 16", optical[1]['source_fence_original_markup'])
        self.assertIn("'opsz' 48", optical[1]['source_fence_original_markup'])
        self.assertIn('`font-variation-setting: ‘opsz’ VALUE`', self.originals('optical_size_axis')[0])
        for r in css:
            self.assertNotIn(r['source_lead_original'], self.originals(r['term_id_original']))
            self.assertFalse(r['source_instructions_URLs_CSS_or_font_features_executed'])

    def test_Slant_TODO_is_original_data_and_does_not_trigger_a_repository_link_rewrite(self):
        comments = [r for r in self.contexts if r['scope'] == COMMENT_SCOPE]
        self.assertEqual(len(comments), 1)
        self.assertIn('TO-DO: Turn that article link above', comments[0]['original_source_markup'])
        self.assertFalse(comments[0]['editorial_comment_applied_to_repository_or_promoted_to_knowledge'])
        self.assertNotIn(comments[0]['original_source_markup'], self.originals('slant_axis'))
        self.assertIn('#avoiding-fake-weights-and-styles', self.body('slant_axis'))

    def test_Fill_joint_figure_lead_has_explicit_training_span_and_step_versus_switch_stays_unreconciled(self):
        r = next(r for r in self.contexts if r['scope'] == PAIR_SCOPE)
        t = self.body('fill_axis'); lead, fig = r['source_training_block_span'], r['source_following_figure_span']
        self.assertEqual(t[lead['unicode_start']:lead['unicode_end']], r['source_lead_original'])
        self.assertLess(lead['unicode_end'], fig['unicode_start'])
        self.assertEqual(r['source_span']['unicode_end'], fig['unicode_end'])
        self.assertIn('on/off switch', r['source_following_figure_original_markup'])
        self.assertEqual(self.apis['fill_axis']['source_data_values_original'][-1], '0.01')
        self.assertIn('either turned “off” or “on”', self.originals('italic_axis')[0])
        self.assertEqual(self.apis['italic_axis']['source_data_values_original'][-1], '0.1')

    def test_Grade_conditional_contrast_example_and_Contrast_family_default_caveat_are_source_claims(self):
        grade = next(p for p in self.originals('grade_axis') if 'Medium (500)' in p)
        self.assertIn('Regular (400)', grade)
        self.assertIn('grade +100 (if the grade axis goes up to 100)', grade)
        self.assertIn('without any reflow', grade)
        contrast = self.originals('contrast_axis')
        self.assertIn('default value is expected to differ per family', contrast[1])
        self.assertIn('the thin stroke has the difference', contrast[2])
        self.assertIn('might be perceived', contrast[3])
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0)

    def test_five_literal_refs_keep_new_same_PR_Science_Gothic_separate_from_prior_accepted_targets(self):
        refs = self.g['caption-font-metadata-reference-links.jsonl']; self.assertEqual(len(refs), 5)
        science = next(r for r in refs if r['source_visible_font_name_original'] == 'Science Gothic')
        self.assertEqual(science['metadata_target_review_state_before_current_PR'], 'new_source_only_metadata_independently_validated_for_same_current_PR')
        self.assertIn('source_only_font_metadata_ref', science)
        self.assertNotIn('accepted_existing_source_only_font_metadata_ref', science)
        self.assertEqual(sum(r['metadata_target_review_state_before_current_PR'] == 'accepted_on_prior_main' for r in refs), 4)
        for r in refs:
            self.assertFalse(r['current_native_axis_defaults_glyph_coverage_or_visual_identity_reverified'])
            self.assertFalse(r['caption_promoted_to_native_permission_preference_or_axis_parameter_equivalence'])

    def test_Science_metadata_CTRS_zero_to_eighty_five_does_not_replace_API_negative_to_positive_one_hundred(self):
        spec = self.p['caption_metadata_targets']['Science Gothic']; m = json.loads((ROOT / spec['source_manifest']).read_bytes())
        profile = json.loads((ROOT / spec['profile_reference']['path']).read_text().splitlines()[0])
        axis = next(r for r in profile['axes'] if r['tag'] == 'CTRS')
        self.assertEqual((axis['min_value'], axis['max_value']), (0.0, 85.0))
        self.assertNotIn('default_value', axis)
        self.assertEqual(self.apis['contrast_axis']['source_data_values_original'], ['0', '-100', '100', '1'])
        self.assertEqual(m['native_fonts_downloaded'], 0)
        cache = ROOT / spec['original_source_cache']; sources = json.loads((cache / 'sources.json').read_bytes())
        notice = next(r for r in sources if r['path'].endswith('OFL.txt')); text = (cache / notice['git_blob_sha']).read_bytes().decode()
        self.assertIn('Copyright 2024 Font Detective LLC', text)
        self.assertIn('ADDITIONAL non-font source files', text)
        self.assertIn('Apache 2.0', text)
        metadata = next(r for r in sources if r['path'].endswith('METADATA.pb'))
        original_metadata = (cache / metadata['git_blob_sha']).read_bytes().decode()
        self.assertIn('copyright: "Copyright © 2025 The Science Gothic Project Authors', original_metadata)

    def test_Amstelvar_literal_project_URL_is_held_without_font_alias_or_native_permission(self):
        rows = self.g['caption-literal-name-holds.jsonl']; self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['source_visible_font_name_original'], 'Amstelvar')
        self.assertEqual(rows[0]['source_url_original'], 'https://github.com/googlefonts/amstelvar')
        self.assertFalse(rows[0]['native_family_project_URL_or_fuzzy_alias_inferred'])
        self.assertFalse(rows[0]['native_asset_rights_or_current_availability_inferred'])
        self.assertNotIn('Amstelvar', self.p['caption_metadata_targets'])

    def test_new_profile_cannot_be_relabelled_as_prior_main_accepted_or_given_a_fake_validation_hash(self):
        specs = self.p['caption_metadata_targets']; accepted = self.p['frozen_accepted_source_only_manifests']
        self.assertEqual(caption_targets(specs, accepted), independent_targets(specs, accepted))
        for mutate in ('review', 'audit'):
            changed = copy.deepcopy(specs)
            if mutate == 'review': changed['Science Gothic']['review_state_before_current_PR'] = 'accepted_on_prior_main'
            else: changed['Science Gothic']['independent_validation_sha256'] = '0' * 64
            for checker in (caption_targets, independent_targets):
                with self.subTest(mutate=mutate, checker=checker.__module__):
                    with self.assertRaises((AssertionError, KeyError, ValueError)): checker(changed, accepted)

    def test_partial_or_rewritten_axis_context_lists_are_rejected_by_both_source_parsers(self):
        term = 'optical_size_axis'; cs = [r for r in self.q['source_axis_control_contexts'] if r['term_id_original'] == term]
        for changed in (cs[:-1], copy.deepcopy(cs)):
            if len(changed) == len(cs): changed[0]['source_data_values_original'][1] = '-6'
            for parser in (checked_body_parts, body_parts):
                with self.assertRaises((AssertionError, ValueError)): parser(self.body(term), changed, term)

    def test_complete_body_reconstruction_including_CSS_API_comments_and_separate_Fill_figure_preserves_bytes_once(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}; names = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = names[context['source_glossary_term_ref']['record_id']]; t = self.body(term)
            cs = [r for r in self.q['source_axis_control_contexts'] if r['term_id_original'] == term]
            p, heads, _, code = checked_body_parts(t, cs, term); independent, _ = body_parts(t, cs, term)
            self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent); self.assertFalse(heads or code)
            pieces = []
            for b in context['source_block_refs_in_original_order']:
                rr = b['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]; s = r.get('source_training_block_span', r.get('source_span', r.get('source_figure_span')))
                pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'], g['source_gap_lexeme_original']) for g in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())

    def test_independent_auditor_rejects_axis_semantics_merge_TODO_execution_or_new_profile_acceptance_promotion(self):
        real = auditor.frozen
        for kind in ('semantics', 'TODO', 'acceptance'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'semantics': g['original-axis-control-contexts.jsonl'][0]['different_native_axes_or_parameter_semantics_merged'] = True
                    elif kind == 'TODO': next(r for r in g['original-axis-control-contexts.jsonl'] if r['scope'] == COMMENT_SCOPE)['editorial_comment_applied_to_repository_or_promoted_to_knowledge'] = True
                    else: next(r for r in g['caption-font-metadata-reference-links.jsonl'] if r['source_visible_font_name_original'] == 'Science Gothic')['metadata_target_review_state_before_current_PR'] = 'accepted_on_prior_main'
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
