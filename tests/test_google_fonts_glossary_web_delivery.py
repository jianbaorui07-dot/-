"""Conditional subsetting scenarios, original licensing caveats and browser-era claims."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from google_fonts_glossary_subsetting_scenarios_source import checked_body_parts, checked_scenarios
from validate_google_fonts_glossary_subsetting_scenarios_source import body_parts, original_scenarios
import validate_google_fonts_glossary_subsetting_scenarios as auditor


class WebDelivery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-023'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}
        cls.context = cls.q['source_complete_subsetting_scenario_contexts'][0]

    def source(self, term, member='content.md'):
        path = 'cc-by-sa/knowledge/glossary/terms/' + term + '/' + member
        return (ROOT / self.p['cache'] / self.p['sources'][path]['git_blob_sha']).read_bytes().decode()

    def originals(self, term):
        ids = [r['original_knowledge_ref']['record_id'] for r in self.g['knowledge-occurrences.jsonl'] if r['source_glossary_term_ref']['record_id'] == self.terms[term]['sample_id']]
        return [next(r['decoded_source_text_original'] for r in self.g['original-knowledge.jsonl'] if r['sample_id'] == i) for i in ids]

    def test_one_complete_may_be_desirable_lead_and_five_scenarios_preserve_original_scope_and_final_license_check(self):
        c = self.context; t = self.source('subsetting')
        self.assertEqual(checked_scenarios(t, c), original_scenarios(t, c))
        self.assertEqual(c['source_item_count'], 5)
        self.assertEqual(c['source_lead_original'], 'There are numerous scenarios where subsetting may be desirable:')
        self.assertEqual([r['source_item_marker_original'] for r in c['source_items_original_in_order']], ['1.', '2.', '3.', '4.', '5.'])
        self.assertTrue(all(r['source_item_content_original'].startswith('When ') for r in c['source_items_original_in_order']))
        p = self.originals('subsetting'); self.assertEqual(len(p), 2)
        self.assertIn('allows for subsetting or not', p[-1])
        self.assertNotIn(c['source_lead_original'], p)
        self.assertFalse(any(r['source_item_content_original'] in p for r in c['source_items_original_in_order']))
        self.assertIn('specifics use', c['source_items_original_in_order'][3]['source_item_content_original'])

    def test_partial_lead_reordered_items_stripped_qualifier_or_execution_claim_is_rejected(self):
        for key, value in [('source_lead_original', 'Subsetting is always desirable:'), ('original_source_markup', self.context['source_list_original_markup']), ('source_item_count', 4), ('source_instructions_font_feature_controls_or_URLs_executed', True)]:
            c = copy.deepcopy(self.context); c[key] = value
            for parser in (checked_scenarios, original_scenarios):
                with self.subTest(key=key, parser=parser.__name__):
                    with self.assertRaises((AssertionError, ValueError)): parser(self.source('subsetting'), c)
        c = copy.deepcopy(self.context); c['source_items_original_in_order'].reverse()
        for parser in (checked_scenarios, original_scenarios):
            with self.assertRaises((AssertionError, ValueError)): parser(self.source('subsetting'), c)
        for parser in (checked_body_parts, body_parts):
            with self.assertRaises((AssertionError, ValueError)): parser(self.source('subsetting'), [])

    def test_licensing_complete_prose_and_original_legal_disclaimer_are_data_without_native_permission_or_contact(self):
        p = self.originals('licensing'); self.assertEqual(len(p), 6)
        self.assertIn('doesn’t change the number of font files', p[2])
        for phrase in ['volume or kind of usage', 'desktop users', 'unique visitors', 'embedded within an app']:
            self.assertIn(phrase, p[2])
        self.assertIn('retail and open source licenses', p[3])
        self.assertIn('majority of open source fonts', p[4])
        self.assertIn("This isn't legal advice", p[5])
        self.assertTrue(p[4].endswith(' '))
        self.assertEqual(self.m['new_native_font_or_image_originals'], 0)
        self.assertEqual(self.m['new_independent_source_repositories_or_datasets'], 0)

    def test_web_font_history_licensing_generalizations_and_mismatched_metadata_quote_are_not_repaired(self):
        p = self.originals('web_font')
        self.assertIn('2009–2011', p[1])
        self.assertIn('`@font-face`', p[1])
        self.assertIn('usually contravenes', p[2])
        self.assertIn('cannot usually be installed', p[2])
        self.assertIn('potentially offset', p[3])
        excerpt = next(r['decoded_value_original'] for r in self.terms['web_font']['source_fields_original_in_order'] if r['source_field_original'] == 'excerpt')
        self.assertTrue(excerpt.endswith('“system font.'))
        self.assertFalse(excerpt.endswith('”'))
        self.assertEqual(len(self.g['inert-related-content-url-contexts.jsonl']), 1)
        self.assertFalse(self.g['inert-related-content-url-contexts.jsonl'][0]['external_content_downloaded_embedded_or_executed'])

    def test_FOIT_and_FOUT_prevention_recommendations_keep_opposite_content_visibility_caveats_and_whole_guide_pointer(self):
        p = self.originals('foit')
        self.assertIn('In almost all scenarios', p[1])
        self.assertIn('not a great user experience', p[1])
        for phrase in ['`font-display`', 'system fonts before swapping', '/lesson/using_web_fonts']:
            self.assertIn(phrase, p[2])
        f = self.originals('fout'); self.assertEqual(len(f), 2)
        self.assertIn('not recommended because it hides the content', f[1])
        self.assertIn('[FOIT](/glossary/foit)', f[1])
        self.assertEqual(self.m['new_author_pairing_examples_or_human_preference_votes'], 0)

    def test_source_era_OS_UI_and_variable_size_conditions_do_not_become_current_device_or_font_measurements(self):
        p = self.originals('system_font_web_safe_font')
        self.assertIn('assumed', p[0]); self.assertIn('In certain settings', p[2])
        for phrase in ['`font-family: system-ui`', 'Segoe on Windows', 'San Francisco on macOS', 'Roboto on Android']:
            self.assertIn(phrase, p[2])
        self.assertIn('Depending on the software', self.originals('font_picker')[1])
        self.assertFalse(self.source('font_picker', 'term.textproto').endswith('\n'))
        p = self.originals('file_size')[-1]
        for phrase in ['If we’re using multiple', 'more than the “usual”', 'almost always', 'virtually no limit', 'discreet styles']:
            self.assertIn(phrase, p)
        self.assertTrue(all(r['universal_aesthetic_or_independently_measured_truth'] is False for r in self.g['original-knowledge.jsonl']))
        self.assertEqual(self.m['new_font_profiles_or_original_guide_articles_or_modules'], 0)

    def test_every_whole_body_including_complete_scenarios_figures_and_gaps_reconstructs_original_bytes(self):
        rows = {(name, r['sample_id']): r for name, group in self.g.items() for r in group}
        names = {r['sample_id']: term for term, r in self.terms.items()}
        for context in self.g['term-training-contexts.jsonl']:
            term = names[context['source_glossary_term_ref']['record_id']]; t = self.source(term)
            cs = [self.context] if term == 'subsetting' else []
            p, heads, _, code = checked_body_parts(t, cs); independent, _ = body_parts(t, cs)
            self.assertEqual([(r['decoded_source_text_original'], r['source_span']) for r in p], independent)
            self.assertFalse(heads or code)
            pieces = []
            for b in context['source_block_refs_in_original_order']:
                rr = b['source_record_ref']; r = rows[(Path(rr['path']).name, rr['record_id'])]; s = r.get('source_span', r.get('source_figure_span'))
                pieces.append((s['unicode_start'], t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'], g['source_gap_lexeme_original']) for g in context['original_whitespace_gap_contexts'])
            self.assertEqual(''.join(v for _, v in sorted(pieces)).encode(), t.encode())
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl']), len(self.g['term-existing-guide-relations.jsonl'])), (25, 25, 13))

    def test_full_independent_auditor_rejects_unconditional_scenario_and_native_execution_promotion(self):
        real = auditor.frozen
        for kind in ('scenario', 'native'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    g = copy.deepcopy(g)
                    if kind == 'scenario': g['original-subsetting-scenario-contexts.jsonl'][0]['source_scenario_lead_or_list_item_promoted_to_standalone_paragraph_or_preference_vote'] = True
                    else: g['figure-source-associations.jsonl'][0]['native_image_asset_bytes_available_or_checksum_verified'] = True
                return m, g
            with self.subTest(kind=kind), patch.object(auditor, 'frozen', side_effect=changed):
                with self.assertRaises(AssertionError): auditor.validate(self.output)


if __name__ == '__main__':
    unittest.main()
